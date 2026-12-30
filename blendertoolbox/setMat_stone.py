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

def setMat_stone(mesh, meshColor, noiseScale, distortion, AOStrength):
    # AOStrength: 0 is the normal ambient occlusion, larger values make the creases darker
    mat = bpy.data.materials.new('MeshMaterial')
    assignMaterial(mesh, mat)
    tree = mat.node_tree

    # init color node
    BC = initColorNode(tree, meshColor)

    TC = tree.nodes.new('ShaderNodeTexCoord')
    TN = tree.nodes.new('ShaderNodeTexNoise')
    TN.inputs['Scale'].default_value = noiseScale
    TN.inputs['Distortion'].default_value = distortion
    TN.location.x -= 200
    TN.location.y -= 200

    tree.links.new(TC.outputs[0], TN.inputs[0])
    RGB2BW = tree.nodes.new('ShaderNodeRGBToBW')
    tree.links.new(TN.outputs[0], RGB2BW.inputs[0])
    POW = tree.nodes.new('ShaderNodeMath')
    POW.operation = 'POWER'
    tree.links.new(RGB2BW.outputs[0], POW.inputs['Value'])
    MUL = tree.nodes.new('ShaderNodeMath')
    MUL.operation = 'MULTIPLY'
    tree.links.new(POW.outputs[0], MUL.inputs['Value'])
    BP = tree.nodes.new('ShaderNodeBump')
    BP.inputs['Distance'].default_value = 1.0
    BP.inputs['Filter Width'].default_value = 1.0
    tree.links.new(MUL.outputs[0], BP.inputs['Height'])
    tree.links.new(MUL.outputs[0], BP.inputs['Normal']) # the height is no normal, but this material owes its look to this link: half of the light comes from a fixed direction


    DIF1 = tree.nodes.new('ShaderNodeBsdfDiffuse')
    PRIN = tree.nodes["Principled BSDF"]
    tree.links.new(BC.outputs['Color'], DIF1.inputs['Color'])
    tree.links.new(BC.outputs['Color'], PRIN.inputs['Base Color'])
    tree.links.new(BP.outputs[0], DIF1.inputs['Normal'])

    MIX = tree.nodes.new('ShaderNodeMixShader')
    MIX.inputs['Factor'].default_value = 0.5
    tree.links.new(DIF1.outputs[0], MIX.inputs[1])
    tree.links.new(PRIN.outputs[0], MIX.inputs[2])

    AO = tree.nodes.new('ShaderNodeAmbientOcclusion')
    GM = tree.nodes.new('ShaderNodeGamma')
    MIX2 = tree.nodes.new('ShaderNodeMix')
    MIX2.data_type = 'RGBA'
    MIX2.blend_type = 'MULTIPLY'
    MIX2.inputs['Factor'].default_value = 0.5
    GM.inputs["Gamma"].default_value = AOStrength
    GM.location.x -= 600
    AO.inputs["Distance"].default_value = 10.0

    tree.links.new(BC.outputs['Color'], AO.inputs['Color'])
    tree.links.new(AO.outputs['Color'], MIX2.inputs['A'])
    tree.links.new(AO.outputs['AO'], GM.inputs['Color'])
    tree.links.new(GM.outputs['Color'], MIX2.inputs['B'])
    tree.links.new(MIX2.outputs['Result'], PRIN.inputs['Base Color'])

    tree.links.new(MIX.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
