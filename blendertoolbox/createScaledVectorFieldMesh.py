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
import mathutils

def createScaledVectorFieldMesh(mesh, P, PN, thickness, length, per_vector_scales):
    P = np.asarray(P, dtype=float)
    PN = np.asarray(PN, dtype=float)
    per_vector_scales = np.asarray(per_vector_scales, dtype=float).reshape(-1) * length
    PN = np.where(per_vector_scales[:,None] < 0, -PN, PN) # a negative scale turns the arrow around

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
    arrow_obj.location = (1e5,1e5,1e5) # move it out of the scene
    bpy.ops.object.shade_smooth()

    mat = bpy.data.materials.new('MeshMaterial')
    arrow_obj.data.materials.append(mat)
    arrow_obj.active_material = mat
    mat.diffuse_color = (1,1,1,1) # color in the viewport
    PRIN = mat.node_tree.nodes["Principled BSDF"]
    PRIN.inputs['Base Color'].default_value = (1,1,1,1) # color in the rendering
    PRIN.inputs['Specular IOR Level'].default_value = 0

    for ii in range(P.shape[0]): 
        p1_ref = mathutils.Vector((P[ii,0], P[ii,1], P[ii,2]))
        p2_ref = mathutils.Vector((P[ii,0]+PN[ii,0], P[ii,1]+PN[ii,1], P[ii,2]+PN[ii,2]))

        p1 = mesh.matrix_world @ p1_ref
        p2 = mesh.matrix_world @ p2_ref
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        dz = p2[2] - p1[2]
        dist = math.sqrt(dx**2 + dy**2 + dz**2) 
        if dist * per_vector_scales[ii] == 0: # nothing to draw
            continue

        # cylinder.duplicate
        # bpy.context.selected_objects.clear()
        # cylinder.select_set(True)
        bpy.ops.object.duplicate( linked=True)  # annoying I can't specify object i want to apply this to in here

        # bpy.context.selected_objects.clear()
        objCopy = bpy.context.active_object

        objCopy.dimensions = (thickness, thickness, dist * abs(per_vector_scales[ii]))
        objCopy.location = p1 # the origin of the arrow is at its bottom
        phi = math.atan2(dy, dx) 
        theta = math.acos(dz/dist) 
        bpy.context.object.rotation_euler[1] = theta 
        bpy.context.object.rotation_euler[2] = phi 

    return arrow_obj
