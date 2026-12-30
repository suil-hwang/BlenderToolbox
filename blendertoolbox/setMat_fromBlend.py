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
import os
from . assignMaterial import assignMaterial

def setMat_fromBlend(mesh, blendPath, materialName):
    """
    This function gives a mesh a material from a .blend file, for example a material that you made in the Blender UI

    Inputs
    mesh: bpy.object of the mesh, the new material replaces all materials it has
    blendPath: path to the .blend file
    materialName: name of the material in this file

    Outputs
    mat: bpy.material of the new material. Each call loads its own copy, so you can change it without changing the file or another mesh
    """
    blendPath = os.path.abspath(blendPath)
    with bpy.data.libraries.load(blendPath) as (data_from, data_to):
        if materialName not in data_from.materials:
            raise ValueError(f'Error in "setMat_fromBlend": there is no material "{materialName}" in {blendPath}, its materials are {data_from.materials}')
        data_to.materials = [materialName]
    mat = data_to.materials[0]

    assignMaterial(mesh, mat)
    return mat
