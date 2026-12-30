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
import numpy as np

def readNumpyMesh(V,F,location,rotation_euler,scale):
    """
    this function creates a blender mesh from numpy array

    Inputs
    V: |V|x3 array of vertex locations
    F: |F|xn array of face indices
    location: (3,) long tuple of mesh locations (same values as UI)
    rotation: (3,) long tuple of rotation angles (same values as UI)
    scale: (3,) long tuple of per-axis mesh scaling (same values as UI)

    Output
    mesh_obj a blender object
    """
    x = rotation_euler[0] * 1.0 / 180.0 * np.pi 
    y = rotation_euler[1] * 1.0 / 180.0 * np.pi 
    z = rotation_euler[2] * 1.0 / 180.0 * np.pi 
    angle = (x,y,z)

    mesh = bpy.data.meshes.new(name='numpy mesh')
    mesh.from_pydata(V,[],F)
    mesh.update()
    mesh.validate()
    mesh_obj = bpy.data.objects.new('numpy mesh object', mesh)
    mesh_obj.location = location
    mesh_obj.rotation_euler = angle
    mesh_obj.scale = scale
    bpy.context.scene.collection.objects.link(mesh_obj)
    bpy.context.view_layer.update()
    return mesh_obj 
