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

def shadowThreshold(alphaThreshold, interpolationMode = 'CARDINAL'):
    # a compositor effect: its input is the rendered image and its output is the final image
    tree = bpy.data.node_groups.new('Shadow Threshold', 'CompositorNodeTree')
    tree.interface.new_socket(name='Image', in_out='INPUT', socket_type='NodeSocketColor')
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')

    RAMP = tree.nodes.new('ShaderNodeValToRGB')
    RAMP.color_ramp.elements[0].color[3] = 0
    RAMP.color_ramp.elements[0].position = alphaThreshold
    RAMP.color_ramp.interpolation = interpolationMode

    REND = tree.nodes.new('NodeGroupInput')
    REND.location.x -= 400
    SEP = tree.nodes.new('CompositorNodeSeparateColor')
    SEP.location.x -= 200
    ALPHA = tree.nodes.new('CompositorNodeSetAlpha')
    ALPHA.inputs['Type'].default_value = 'Replace Alpha'
    ALPHA.location.x += 300
    OUT = tree.nodes.new('NodeGroupOutput')
    OUT.location.x += 500
    tree.links.new(REND.outputs['Image'], SEP.inputs['Image'])
    tree.links.new(SEP.outputs['Alpha'], RAMP.inputs[0])
    tree.links.new(REND.outputs['Image'], ALPHA.inputs['Image'])
    tree.links.new(RAMP.outputs['Alpha'], ALPHA.inputs['Alpha'])
    tree.links.new(ALPHA.outputs['Image'], OUT.inputs['Image'])

    # calling this function again replaces the previous threshold
    effects = bpy.context.scene.compositor_effects
    effect = effects.get('Shadow Threshold') or effects.new('Shadow Threshold')
    effect.node_group = tree
    bpy.context.scene.render.compositor_device = 'CPU' # the GPU compositor cannot render images larger than 8192 pixels