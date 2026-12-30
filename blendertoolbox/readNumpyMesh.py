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
    rotation_euler: (3,) long tuple of rotation angles (same values as UI)
    scale: (3,) long tuple of per-axis mesh scaling (same values as UI)

    Output
    mesh_obj a blender object
    """
    if isinstance(F, np.ndarray) and F.dtype.kind == 'f': # for example from np.loadtxt
        F = F.astype(int)
    checkVertices(V, 'readNumpyMesh')

    x = rotation_euler[0] * 1.0 / 180.0 * np.pi 
    y = rotation_euler[1] * 1.0 / 180.0 * np.pi 
    z = rotation_euler[2] * 1.0 / 180.0 * np.pi 
    angle = (x,y,z)

    mesh = bpy.data.meshes.new(name='numpy mesh')
    mesh.from_pydata(V,[],F)
    mesh.update()
    mesh.validate()
    if len(mesh.polygons) != len(F):
        print('WARNING: blender removed %d faces (a vertex index out of range, twice the same vertex or twice the same face)' % (len(F) - len(mesh.polygons)))
    mesh_obj = bpy.data.objects.new('numpy mesh object', mesh)
    mesh_obj.location = location
    mesh_obj.rotation_euler = angle
    mesh_obj.scale = scale
    bpy.context.scene.collection.objects.link(mesh_obj)
    bpy.context.view_layer.update()

    # select it like an imported mesh, so that bpy.ops.object.shade_smooth() works on it
    if bpy.context.mode != 'OBJECT': # for example in a file that was saved in the edit mode
        bpy.ops.object.mode_set(mode = 'OBJECT')
    bpy.ops.object.select_all(action = 'DESELECT')
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    return mesh_obj

def checkVertices(V, name):
    # find mistakes that blender does not report
    V = np.asarray(V, dtype = float)
    if len(V) > 0 and V.shape[1:] != (3,):
        raise ValueError('Error in "%s": the vertex locations must be a |V|x3 array, not %s' % (name, V.shape))
    if not np.isfinite(V).all():
        print('WARNING: the vertex locations in "%s" contain NaN or infinite values, blender uses 0 for them' % name)
