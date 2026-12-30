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
import math
import os

def setLight_hdri(hdri = 'forest', strength = 0.4, rotation = 0):
    """
    This function lights the scene with an environment map, a 360 degree photo of a real place. The map replaces the ambient light, so do not call setLight_ambient after it. It also gives a faint shadow everywhere on the ground, so call shadowThreshold with a larger alphaThreshold (0.1 to 0.2)

    Inputs
    hdri: name of a map that comes with Blender (city, courtyard, forest, interior, night, studio, sunrise, sunset), or path to your own .hdr or .exr file
    strength: brightness of the map. These values are as bright as the sun of the demos: 0.3 for city and interior, 0.4 for courtyard, forest and sunrise, 0.5 for studio, 0.6 for sunset, 2.7 for night
    rotation: angle in degrees to turn the map around the z axis, it moves the light and the shadow

    Outputs
    world: bpy.types.World with the map
    """
    folder = bpy.utils.system_resource('DATAFILES', path='studiolights/world')
    names = sorted(file[:-4] for file in os.listdir(folder) if file.endswith('.exr'))
    path = os.path.join(folder, hdri + '.exr') if hdri in names else os.path.abspath(hdri)
    if not os.path.isfile(path):
        raise ValueError('"%s" in "setLight_hdri" is neither a file nor one of the maps of Blender: %s' % (hdri, ', '.join(names)))
    image = bpy.data.images.load(path, check_existing=True)
    if image.size[0] == 0:
        raise ValueError('"setLight_hdri" cannot read the picture in %s' % path)

    bpy.context.scene.world = bpy.context.scene.world or bpy.data.worlds.new('World') # an empty file has none
    world = bpy.context.scene.world
    tree = world.node_tree
    BG = next(node for node in tree.nodes if node.type == 'BACKGROUND' and node.name != 'Visible Background') # see set_background
    if 'setLight_hdri' in tree.nodes: # the last call wins: remove the map of an earlier call
        tree.nodes.remove(tree.nodes['setLight_hdri'])

    ENV = tree.nodes.new('ShaderNodeTexEnvironment')
    ENV.name = 'setLight_hdri'
    ENV.location = (BG.location.x - 300, BG.location.y)
    ENV.image = image
    ENV.texture_mapping.vector_type = 'TEXTURE' # turn the map in the same direction as a mesh
    ENV.texture_mapping.rotation[2] = math.radians(rotation)
    tree.links.new(ENV.outputs['Color'], BG.inputs['Color'])
    BG.inputs['Strength'].default_value = strength
    return world
