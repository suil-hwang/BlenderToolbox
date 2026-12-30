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
def assignMaterial(mesh, mat):
    """
    This function gives a material to all faces of a mesh. The setMat functions use it. For a second material on some of the faces, add a slot and choose it before the next setMat function
        mesh.data.materials.append(None)
        mesh.active_material_index = 1
    and set mesh.data.polygons[ii].material_index = 1 for these faces

    Inputs
    mesh: bpy.object of the mesh
    mat: bpy.types.Material
    """
    if mesh.material_slots:
        slot = mesh.material_slots[mesh.active_material_index]
        if mesh.active_material_index > 0 or slot.link == 'OBJECT': # only this slot, or only this copy of the mesh
            slot.material = mat
            return
    for ii in range(len(mesh.data.materials)): # for example the materials of a file
        mesh.data.materials[ii] = mat
    mesh.data.materials.append(mat)
