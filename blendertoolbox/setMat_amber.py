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
from . initColorNode import initColorNode
from . assignMaterial import assignMaterial

def setMat_amber(mesh, meshColor):
    mat = bpy.data.materials.new('MeshMaterial')
    assignMaterial(mesh, mat)
    tree = mat.node_tree

    # init color node
    BCNode = initColorNode(tree, meshColor)

    # construct amber node
    fresnel = tree.nodes.new('ShaderNodeFresnel')
    fresnel.inputs[0].default_value = 1.3

    glass = tree.nodes.new('ShaderNodeBsdfGlass')
    glass.inputs['IOR'].default_value = 1.45
    tree.links.new(BCNode.outputs['Color'], glass.inputs['Color'])

    transparent = tree.nodes.new('ShaderNodeBsdfTransparent')
    tree.links.new(BCNode.outputs['Color'], transparent.inputs['Color'])

    multiply = tree.nodes.new('ShaderNodeMix')
    multiply.data_type = 'RGBA'
    multiply.blend_type = 'MULTIPLY'
    multiply.inputs['Factor'].default_value = 1
    multiply.inputs['B'].default_value = (1,1,1,1)
    tree.links.new(fresnel.outputs['Factor'], multiply.inputs['A'])

    mix1 = tree.nodes.new('ShaderNodeMixShader')
    mix1.inputs['Factor'].default_value = 0.7
    tree.links.new(glass.outputs[0], mix1.inputs[1])
    tree.links.new(transparent.outputs[0], mix1.inputs[2])

    glossy = tree.nodes.new('ShaderNodeBsdfAnisotropic')
    glossy.inputs['Color'].default_value = (0.8, 0.72, 0.437, 1)

    mix2 = tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(multiply.outputs['Result'], mix2.inputs[0])
    tree.links.new(mix1.outputs[0], mix2.inputs[1])
    tree.links.new(glossy.outputs[0], mix2.inputs[2])

    tree.links.new(mix2.outputs[0], tree.nodes['Material Output'].inputs['Surface'])

	
