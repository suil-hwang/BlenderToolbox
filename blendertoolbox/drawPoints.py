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
import bpy

def drawPoints(mesh, \
                ptColor, \
                ptSize, \
                emitType = 'VERT',\
                showMesh = True): 
    if emitType == 'FACE' and any(len(face.vertices) > 4 for face in mesh.data.polygons):
        raise ValueError('Error in "drawPoints": with the emitType FACE, each face must have 3 or 4 corners')

    # initialize a primitive sphere
    bpy.ops.mesh.primitive_uv_sphere_add(radius = 1.0, location = (1e7,1e7,1e7))
    sphere = bpy.context.object
    bpy.ops.object.shade_smooth()
    mat = bpy.data.materials.new(name="sphereMat")
    sphere.data.materials.append(mat)
    sphere.active_material = mat
    tree = mat.node_tree

    # HSV
    HSVNode = tree.nodes.new('ShaderNodeHueSaturation')
    HSVNode.inputs['Color'].default_value = ptColor.RGBA
    HSVNode.inputs['Saturation'].default_value = ptColor.S
    HSVNode.inputs['Value'].default_value = ptColor.V
    HSVNode.inputs['Hue'].default_value = ptColor.H

	# set color brightness/contrast
    BCNode = tree.nodes.new('ShaderNodeBrightContrast')
    BCNode.inputs['Brightness'].default_value = ptColor.B
    BCNode.inputs['Contrast'].default_value = ptColor.C

    tree.links.new(HSVNode.outputs['Color'], BCNode.inputs['Color'])
    tree.links.new(BCNode.outputs['Color'], tree.nodes['Principled BSDF'].inputs['Base Color'])

    # init particle system
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.particle_system_add()
    settings = mesh.particle_systems[-1].settings
    settings.frame_start = 0
    settings.frame_end = 0
    settings.lifetime = 1e6 # by default, the points vanish after 50 frames
    settings.render_type = 'OBJECT'
    settings.instance_object = sphere
    settings.particle_size = ptSize
    settings.physics_type = 'NO'
    settings.use_emit_random = False

    if emitType == 'VERT':
        settings.emit_from = emitType
        settings.count = len(mesh.data.vertices)
    elif emitType == 'FACE':
        settings.emit_from = emitType
        settings.count = len(mesh.data.polygons)
        settings.use_even_distribution = False
        settings.userjit = 1
    else:
        raise ValueError('emitType should be either VERT or FACE')

    # show mesh or not (True or False)
    mesh.show_instancer_for_viewport = showMesh
    mesh.show_instancer_for_render = showMesh