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

def shadowThreshold(alphaThreshold, interpolationMode = 'CARDINAL', alphaMax = 1.0):
    """
    This function re-maps the alpha of the rendered image, so that the faint gray around a shadow becomes completely transparent

    Inputs
    alphaThreshold: alpha up to this value becomes 0, a bigger value gives less shadow
    interpolationMode: how alpha grows between alphaThreshold and alphaMax (interpolation of a color ramp in blender: CARDINAL, LINEAR, EASE or CONSTANT. B_SPLINE does not reach 0 and 1)
    alphaMax: alpha from this value on becomes 1, a smaller value gives a darker shadow (and makes see-through objects less transparent)
    """
    if alphaMax > 1.0 or (alphaMax < 1.0 and alphaMax <= alphaThreshold):
        raise ValueError('Error in "shadowThreshold": alphaMax must be larger than alphaThreshold and not larger than 1')

    # a compositor effect: its input is the rendered image and its output is the final image
    tree = bpy.data.node_groups.new('Shadow Threshold', 'CompositorNodeTree')
    tree.interface.new_socket(name='Image', in_out='INPUT', socket_type='NodeSocketColor')
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')

    RAMP = tree.nodes.new('ShaderNodeValToRGB')
    RAMP.color_ramp.elements[0].color[3] = 0
    RAMP.color_ramp.elements[0].position = alphaThreshold
    RAMP.color_ramp.elements[1].position = alphaMax
    RAMP.color_ramp.interpolation = interpolationMode

    REND = tree.nodes.new('NodeGroupInput')
    REND.location.x -= 400
    SEP = tree.nodes.new('CompositorNodeSeparateColor')
    SEP.location.x -= 200
    tree.links.new(REND.outputs['Image'], SEP.inputs['Image'])
    tree.links.new(SEP.outputs['Alpha'], RAMP.inputs[0])

    # rendered colors are multiplied by their alpha: divide by the old and multiply by the new alpha,
    # otherwise see-through objects and the borders of all objects change their color
    STRAIGHT = tree.nodes.new('CompositorNodePremulKey')
    STRAIGHT.inputs['Type'].default_value = 'To Straight'
    STRAIGHT.location.y -= 250
    ALPHA = tree.nodes.new('CompositorNodeSetAlpha')
    ALPHA.inputs['Type'].default_value = 'Replace Alpha'
    ALPHA.location.x += 300
    PREMUL = tree.nodes.new('CompositorNodePremulKey')
    PREMUL.inputs['Type'].default_value = 'To Premultiplied'
    PREMUL.location.x += 500
    OUT = tree.nodes.new('NodeGroupOutput')
    OUT.location.x += 700
    tree.links.new(REND.outputs['Image'], STRAIGHT.inputs['Image'])
    tree.links.new(STRAIGHT.outputs['Image'], ALPHA.inputs['Image'])
    tree.links.new(RAMP.outputs['Alpha'], ALPHA.inputs['Alpha'])
    tree.links.new(ALPHA.outputs['Image'], PREMUL.inputs['Image'])
    tree.links.new(PREMUL.outputs['Image'], OUT.inputs['Image'])

    # calling this function again replaces the previous threshold
    effects = bpy.context.scene.compositor_effects
    effect = effects.get('Shadow Threshold') or effects.new('Shadow Threshold')
    effect.node_group = tree
    bpy.context.scene.render.compositor_device = 'CPU' # the GPU compositor cannot render images larger than 8192 pixels
