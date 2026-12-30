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
from . setMat_fromBlend import setMat_fromBlend

shaderFolder = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'shaders')

# name of the shader: (file in the shader folder, name of the material in this file)
shaders = {
    'ColoredSteel': ('ColoredSteel.blend', 'Blued_Steel'), # from blendersauce.com
    'EeveeToon': ('EeveeToon.blend', 'ToonShade_EV'), # created by Paul Caggegi
    'Wax': ('Wax.blend', 'Wax_PBR_SSS'), # from blendersauce.com
    'Wood': ('UCPWood.blend', 'UCP wood-v-1-1'), # created by Elbriga
}

def loadShader(shaderName, mesh):
    """
    This function gives a mesh one of the shaders in the folder "shaders" (please cite their artists, see reference.txt in that folder)

    Inputs
    shaderName: a string of either "ColoredSteel", "Wax", "Wood" or "EeveeToon". "EeveeToon" also changes the render engine to EEVEE, which needs a graphics card
    mesh: bpy.object of the mesh, the shader replaces all materials it has

    Outputs
    matNode: the node with the parameters of the shader. Use print(matNode.inputs.keys()) to see their names, and change one with, e.g. for "Wood", matNode.inputs['Groove'].default_value = 0.5
    """
    if shaderName not in shaders:
        raise ValueError(f'Error in "loadShader": there is no shader "{shaderName}", choose one of {list(shaders)}')

    if shaderName == 'EeveeToon':
        bpy.context.scene.render.engine = 'BLENDER_EEVEE'
        bpy.context.scene.render.film_transparent = True
        # this render engine has no shadow catcher, it would show the ground as a solid plane
        for obj in bpy.context.scene.objects:
            if obj.type == 'MESH' and obj.is_shadow_catcher: # it is also True for lights
                obj.hide_render = True

    blenderFileName, matName = shaders[shaderName]
    mat = setMat_fromBlend(mesh, os.path.join(shaderFolder, blenderFileName), matName)
    return mat.node_tree.nodes[-1] # in all these materials, the last node has the parameters
