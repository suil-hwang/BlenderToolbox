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

def adjustColors(H = 0.5, S = 1.0, V = 1.0, B = 0.0, C = 0.0):
    """
    This function edits the colors of the whole rendered image, its transparency (alpha) stays the same

    Inputs
    H, S, V, B, C: hue, saturation, value, brightness and contrast with the same meaning as in bt.colorObj (the default values change nothing)
    """
    # a compositor effect: its input is the rendered image and its output is the final image
    tree = bpy.data.node_groups.new('Adjust Colors', 'CompositorNodeTree')
    tree.interface.new_socket(name='Image', in_out='INPUT', socket_type='NodeSocketColor')
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')

    # rendered colors are multiplied by their alpha: divide by it first, otherwise the borders of the objects get a halo
    REND = tree.nodes.new('NodeGroupInput')
    REND.location.x -= 1000
    STRAIGHT = tree.nodes.new('CompositorNodePremulKey')
    STRAIGHT.inputs['Type'].default_value = 'To Straight'
    STRAIGHT.location.x -= 800
    SEP = tree.nodes.new('CompositorNodeSeparateColor')
    SEP.mode = 'HSV'
    SEP.location = (-600, -200)
    tree.links.new(REND.outputs['Image'], STRAIGHT.inputs['Image'])
    tree.links.new(STRAIGHT.outputs['Image'], SEP.inputs['Image'])

    # the saturation of a color cannot get larger than 1, otherwise its hue would change
    DIV = tree.nodes.new('ShaderNodeMath')
    DIV.operation = 'DIVIDE'
    DIV.inputs[0].default_value = 1
    DIV.location = (-400, -200)
    MIN = tree.nodes.new('ShaderNodeMath')
    MIN.label = 'Saturation'
    MIN.operation = 'MINIMUM'
    MIN.inputs[0].default_value = S
    MIN.location = (-200, -200)
    tree.links.new(SEP.outputs['Green'], DIV.inputs[1]) # in the mode HSV this output is the saturation
    tree.links.new(DIV.outputs['Value'], MIN.inputs[1])

    HSV = tree.nodes.new('CompositorNodeHueSat')
    HSV.inputs['Hue'].default_value = H
    HSV.inputs['Value'].default_value = V
    tree.links.new(STRAIGHT.outputs['Image'], HSV.inputs['Image'])
    tree.links.new(MIN.outputs['Value'], HSV.inputs['Saturation'])

    # brightness and contrast as in the materials, the node "Brightness/Contrast" of the compositor has another scale
    BC = tree.nodes.new('ShaderNodeVectorMath')
    BC.label = 'color * (1 + C) + B - C / 2'
    BC.operation = 'MULTIPLY_ADD'
    BC.inputs[1].default_value = (1 + C, 1 + C, 1 + C)
    BC.inputs[2].default_value = (B - C / 2, B - C / 2, B - C / 2)
    BC.location.x += 200
    MAX = tree.nodes.new('ShaderNodeVectorMath') # no negative colors
    MAX.operation = 'MAXIMUM'
    MAX.location.x += 400
    tree.links.new(HSV.outputs['Image'], BC.inputs[0])
    tree.links.new(BC.outputs['Vector'], MAX.inputs[0])

    # multiply by the alpha of the rendered image again
    ALPHA = tree.nodes.new('CompositorNodeSetAlpha')
    ALPHA.inputs['Type'].default_value = 'Apply Mask'
    ALPHA.location.x += 600
    OUT = tree.nodes.new('NodeGroupOutput')
    OUT.location.x += 800
    tree.links.new(MAX.outputs['Vector'], ALPHA.inputs['Image'])
    tree.links.new(SEP.outputs['Alpha'], ALPHA.inputs['Alpha'])
    tree.links.new(ALPHA.outputs['Image'], OUT.inputs['Image'])

    # calling this function again replaces the previous colors
    effects = bpy.context.scene.compositor_effects
    effect = effects.get('Adjust Colors') or effects.new('Adjust Colors')
    effect.node_group = tree
    # the shadow threshold always comes later, so it does not matter which function you call first
    shadow = effects.find('Shadow Threshold')
    if 0 <= shadow < effects.find(effect.name):
        bpy.ops.scene.move_compositor_effect_to_index(name = effect.name, index = shadow)
    bpy.context.scene.render.compositor_device = 'CPU' # the GPU compositor cannot render images larger than 8192 pixels
