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

def setMat_crackedCeramic(mesh, meshColor, crackScale, crackDisp):
    mat = bpy.data.materials.new('MeshMaterial')
    assignMaterial(mesh, mat)
    tree = mat.node_tree

    # init color node
    C = initColorNode(tree, meshColor)

    GLO = tree.nodes.new('ShaderNodeBsdfAnisotropic')
    GLO.inputs['Roughness'].default_value = 0.316
    DIF = tree.nodes.new('ShaderNodeBsdfDiffuse')
    tree.links.new(C.outputs['Color'], DIF.inputs['Color'])

    MIXS = tree.nodes.new('ShaderNodeMixShader')
    MIXS.inputs['Factor'].default_value = 0.327
    tree.links.new(DIF.outputs['BSDF'], MIXS.inputs[1])
    tree.links.new(GLO.outputs['BSDF'], MIXS.inputs[2])

    VOR = tree.nodes.new('ShaderNodeTexVoronoi')
    VOR.inputs['Scale'].default_value = crackScale
    VOR.location.x -= 200
    VOR.location.y -= 200

    DISP = tree.nodes.new('ShaderNodeDisplacement')
    DISP.inputs[1].default_value = 0.0
    DISP.inputs[2].default_value = crackDisp
    DISP.location.x -= 400
    DISP.location.y -= 200
    SQR = tree.nodes.new('ShaderNodeMath') # the squared distance gives round cells
    SQR.operation = 'POWER'
    SQR.inputs[1].default_value = 2.0
    SQR.location.x -= 300
    SQR.location.y -= 200
    tree.links.new(VOR.outputs['Distance'], SQR.inputs[0])
    tree.links.new(SQR.outputs[0], DISP.inputs['Height'])
    
    tree.links.new(MIXS.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
    tree.links.new(DISP.outputs[0], tree.nodes['Material Output'].inputs['Displacement'])

	
