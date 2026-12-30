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

def set_background(backgroundRGBA, is_transparent = True):
	"""
	This function sets the color of the background. The color does not change the light, for that see setLight_ambient and setLight_hdri

	Inputs
	backgroundRGBA: (4,) tuple of the color
	is_transparent: True keeps the background of the image transparent, so the color is not visible. False shows it (white becomes a light gray, because blender treats it like the colors of the objects. For an exact color, keep the background transparent and put the image on this color in another program)
	"""
	bpy.context.scene.render.film_transparent = is_transparent
	bpy.context.scene.world = bpy.context.scene.world or bpy.data.worlds.new('World') # an empty file has none
	tree = bpy.context.scene.world.node_tree
	if 'Visible Background' not in tree.nodes:
		# show the color to the camera, everything else sees the background that lights the scene
		OUT = next(node for node in tree.nodes if node.type == 'OUTPUT_WORLD')
		BG = tree.nodes.new('ShaderNodeBackground')
		BG.name = 'Visible Background'
		BG.location = (OUT.location.x, OUT.location.y - 200)
		PATH = tree.nodes.new('ShaderNodeLightPath')
		PATH.location = (OUT.location.x, OUT.location.y + 400)
		MIX = tree.nodes.new('ShaderNodeMixShader')
		MIX.location = (OUT.location.x + 200, OUT.location.y)
		light = OUT.inputs['Surface'].links[0].from_socket
		OUT.location.x += 400
		tree.links.new(PATH.outputs['Is Camera Ray'], MIX.inputs['Factor'])
		tree.links.new(light, MIX.inputs[1])
		tree.links.new(BG.outputs['Background'], MIX.inputs[2])
		tree.links.new(MIX.outputs['Shader'], OUT.inputs['Surface'])
	tree.nodes['Visible Background'].inputs['Color'].default_value = backgroundRGBA
