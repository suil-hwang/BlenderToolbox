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

def setMat_matte(mesh, meshColor):
    """
    This function sets a matte material: it is fully rough and has no highlight. It looks nice with pastel colors, for example bt.colorObj(bt.pastelBlue)

    Inputs
    mesh: bpy.object of the mesh
    meshColor: color of the mesh (bt.colorObj)
    """
    mat = bpy.data.materials.new('MeshMaterial')
    assignMaterial(mesh, mat)
    tree = mat.node_tree
    tree.nodes.clear()

    PRIN = tree.nodes.new('ShaderNodeBsdfPrincipled')
    PRIN.inputs['Roughness'].default_value = 1.0
    PRIN.inputs['Specular IOR Level'].default_value = 0.0
    OUT = tree.nodes.new('ShaderNodeOutputMaterial')
    OUT.location.x = 300
    BCNode = initColorNode(tree, meshColor)
    tree.links.new(BCNode.outputs['Color'], PRIN.inputs['Base Color'])
    tree.links.new(PRIN.outputs['BSDF'], OUT.inputs['Surface'])
