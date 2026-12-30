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

def setLight_ambient(color = (0,0,0,1)):
	bpy.context.scene.world = bpy.context.scene.world or bpy.data.worlds.new('World') # an empty file has none
	tree = bpy.context.scene.world.node_tree
	BG = next(node for node in tree.nodes if node.type == 'BACKGROUND' and node.name != 'Visible Background') # see set_background
	if 'setLight_hdri' in tree.nodes: # the last call wins: remove the map
		print('WARNING: the ambient color replaces the environment map of setLight_hdri')
		tree.nodes.remove(tree.nodes['setLight_hdri'])
		BG.inputs['Strength'].default_value = 1
	BG.inputs['Color'].default_value = color
