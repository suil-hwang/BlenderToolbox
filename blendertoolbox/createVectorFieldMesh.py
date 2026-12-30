# Copyright 2020 Hsueh-Ti Derek Liu
# 
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import bpy, bmesh
import numpy as np
import math

def createVectorFieldMesh(P, PN, thickness, length, location, rotation, scale):
    P = np.asarray(P, dtype=float)
    PN = np.asarray(PN, dtype=float)
    hasDirection = np.linalg.norm(PN, axis=1) > 0 # no arrow for a zero vector
    P = P[hasDirection]
    PN = PN[hasDirection]

    # create a reference arrow mesh
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1))
    arrow_obj = bpy.context.object
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center = 'MEDIAN') # set the object origin to the bottom
    bpy.ops.object.editmode_toggle()
    arrow_bmesh = bmesh.from_edit_mesh(arrow_obj.data)
    top = max(arrow_bmesh.verts, key = lambda v: v.co.z) # the top vertex of the UV sphere
    bpy.ops.mesh.select_all(action = 'DESELECT')
    top.select = True
    bpy.ops.transform.translate(value = (0,0,1),constraint_axis = (False, False, True),orient_type = 'GLOBAL',use_proportional_edit=True, proportional_edit_falloff='LINEAR')
    bpy.ops.object.editmode_toggle()
    # arrow_obj.scale = arrow_scale # scale it so that it looks more like an needle
    arrow_obj.location = (1e5,1e5,1e5) # move it out of the scene
    bpy.ops.object.shade_smooth()

    # create a mesh that has only the points, and store the vectors in an attribute
    bpy.ops.object.select_all(action = 'DESELECT')
    mesh = bpy.data.meshes.new(name='vector field')
    mesh.from_pydata(P,[],[])
    mesh.attributes.new(name='vector', type='FLOAT_VECTOR', domain='POINT').data.foreach_set('vector', PN.ravel())
    P_mesh = bpy.data.objects.new('vector field object', mesh)
    P_mesh.location = location
    P_mesh.rotation_euler[0] = rotation[0] / 180. * np.pi
    P_mesh.rotation_euler[1] = rotation[1] / 180. * np.pi
    P_mesh.rotation_euler[2] = rotation[2] / 180. * np.pi
    P_mesh.scale = scale
    bpy.context.scene.collection.objects.link(P_mesh)
    bpy.context.view_layer.update()

    # create geometry node for instancing
    P_mesh.modifiers.new("GeometryNode", type="NODES")
    MOD = P_mesh.modifiers[-1]
    name = "GeometryNodeTree"
    group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    #### To add a new socket
    # Taken from here
    # https://blender.stackexchange.com/questions/305827/add-or-remove-item-socket-in-nodetree-node-group-new-items-tree-blende

    group.interface.new_socket(name='NodeSocketGeometry', in_out='INPUT', socket_type='NodeSocketGeometry', )
    group.interface.new_socket(name='NodeSocketGeometry', in_out='OUTPUT', socket_type='NodeSocketGeometry', )

    IN = group.nodes.new('NodeGroupInput')
    OUT = group.nodes.new('NodeGroupOutput')
    OUT.is_active_output = True
    IN.select = False
    OUT.select = False
    IN.location.x = -200 - IN.width
    OUT.location.x = 200

    # assign to MOD
    MOD.node_group = group

    VEC = group.nodes.new("GeometryNodeInputNamedAttribute")
    VEC.data_type = "FLOAT_VECTOR"
    VEC.inputs['Name'].default_value = 'vector'
    VEC.location.x = -600
    VEC.location.y = -200

    ALIGN = group.nodes.new("FunctionNodeAlignRotationToVector")
    ALIGN.axis = "Z"
    ALIGN.location.x = -400
    ALIGN.location.y = -200

    IN2PTS = group.nodes.new(type='GeometryNodeInstanceOnPoints')
    IN2PTS.location.x = 25
    IN2PTS.inputs["Scale"].default_value[0] =thickness
    IN2PTS.inputs["Scale"].default_value[1] = thickness
    IN2PTS.inputs["Scale"].default_value[2] = length

    OBJ = group.nodes.new("GeometryNodeObjectInfo")
    OBJ.inputs['Object'].default_value = arrow_obj
    # OBJ.transform_space = "RELATIVE"
    OBJ.location.x = -150
    OBJ.location.y = -200

    group.links.new(VEC.outputs['Attribute'], ALIGN.inputs['Vector'])
    group.links.new(ALIGN.outputs['Rotation'], IN2PTS.inputs['Rotation'])
    group.links.new(IN.outputs[0], IN2PTS.inputs['Points'])
    group.links.new(OBJ.outputs['Geometry'], IN2PTS.inputs['Instance'])
    group.links.new(IN2PTS.outputs[0], OUT.inputs[0])


    return arrow_obj

