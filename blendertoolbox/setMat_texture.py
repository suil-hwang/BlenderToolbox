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
import numpy as np
from . assignMaterial import assignMaterial

def setMat_texture(mesh, texturePath, meshColor, alpha= 1.0, colorspace_settting='sRGB'):
    mat = bpy.data.materials.new('MeshMaterial')
    assignMaterial(mesh, mat)
    tree = mat.node_tree

    # set principled BSDF
    PRI = tree.nodes["Principled BSDF"]
    PRI.inputs['Roughness'].default_value = 1.0
    PRI.inputs['Sheen Tint'].default_value = [0, 0, 0, 1]
    PRI.inputs['Alpha'].default_value = alpha

    TI = tree.nodes.new('ShaderNodeTexImage')
    absTexturePath = os.path.abspath(texturePath)
    TI.image = bpy.data.images.load(absTexturePath)
    TI.image.colorspace_settings.name = colorspace_settting
    TI.extension = textureExtension(mesh)

    # set color using Hue/Saturation node
    HSVNode = tree.nodes.new('ShaderNodeHueSaturation')
    HSVNode.inputs['Saturation'].default_value = meshColor.S
    HSVNode.inputs['Value'].default_value = meshColor.V
    HSVNode.inputs['Hue'].default_value = meshColor.H

    # set color brightness/contrast
    BCNode = tree.nodes.new('ShaderNodeBrightContrast')
    BCNode.inputs['Brightness'].default_value = meshColor.B
    BCNode.inputs['Contrast'].default_value = meshColor.C

    tree.links.new(TI.outputs['Color'], HSVNode.inputs['Color'])
    tree.links.new(HSVNode.outputs['Color'], BCNode.inputs['Color'])
    tree.links.new(BCNode.outputs['Color'], PRI.inputs['Base Color'])

def textureExtension(mesh):
    # by default, blender repeats the image, so it mixes the first and the last pixels at the border of the image
    # do not repeat it if all texture coordinates are between 0 and 1
    for layer in getattr(mesh.data, 'uv_layers', []): # curves have none
        if layer.active_render:
            uv = np.zeros(2 * len(layer.uv), dtype=np.float32)
            layer.uv.foreach_get('vector', uv)
            if len(uv) > 0 and uv.min() > -1e-4 and uv.max() < 1 + 1e-4:
                return 'EXTEND'
    return 'REPEAT'
