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
import mathutils
from .lookAt import lookAt

def setLight_area(location, lookAtLocation = (0,0,0), size = 1, intensity = 100, color = (1,1,1)):
    """
    This function adds a square area light that points to a location

    Inputs
    location: (3,) tuple of the position of the light
    lookAtLocation: (3,) tuple of the point that the light points to
    size: edge length of the light, a larger light gives softer shadows
    intensity: power of the light in watts. The light gets weaker with the distance: 3.14 * distance^2 watts are as bright as setLight_sun with strength 1
    color: tuple of the light color (RGB or RGBA between 0 and 1)

    Outputs
    light: bpy.types.AreaLight
    """
    bpy.ops.object.light_add(type = 'AREA', location = location)
    light_obj = bpy.context.object
    lookAt(light_obj, mathutils.Vector(lookAtLocation))
    light = light_obj.data
    light.size = size
    light.energy = intensity
    light.color = color[:3]
    return light
