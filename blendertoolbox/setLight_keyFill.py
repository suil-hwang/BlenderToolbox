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
import mathutils
from .setLight_area import setLight_area

def setLight_keyFill(camera, lookAtLocation, strength = 1.5, softness = 0.5, fillRatio = 0.3, fillLoc = 'left'):
    """
    This function adds two area lights: a large key light behind and above the camera, and a smaller fill light from the side that brightens the shadows. The distance, size and power of the lights follow the distance of the camera, so the same values work for a small and a large scene

    Inputs
    camera: bpy.object of the camera
    lookAtLocation: (3,) tuple of the point that the lights point to, usually the same as in setCamera
    strength: brightness of the key light, on the same scale as the strength of setLight_sun
    softness: size of the key light divided by its distance, a larger light gives softer shadows
    fillRatio: brightness of the fill light divided by the brightness of the key light
    fillLoc: a string of either "left" or "right", the side of the fill light seen from the camera

    Outputs
    [KeyL, FillL]: bpy.types.AreaLight of the key light and of the fill light
    """
    if fillLoc not in ('left', 'right'):
        raise ValueError('"fillLoc" in "setLight_keyFill" needs to be either "left" or "right"')
    side = -1 if fillLoc == 'left' else 1

    bpy.context.view_layer.update() # makes sure that matrix_world is up to date
    rotation = camera.matrix_world.to_quaternion()
    target = mathutils.Vector(lookAtLocation)
    distance = (camera.matrix_world.translation - target).length

    # from the target to the lights, seen from the camera: (right, up, back)
    key = distance * (rotation @ mathutils.Vector((-0.5 * side, 0.8, 1.8)))
    fill = distance * (rotation @ mathutils.Vector((side, 0.3, 0.5)))

    # pi * distance^2 watts are as bright as a sun with strength 1
    KeyL = setLight_area(target + key, target, softness * key.length, strength * math.pi * key.length**2)
    FillL = setLight_area(target + fill, target, 0.5 * softness * fill.length, fillRatio * strength * math.pi * fill.length**2)
    return [KeyL, FillL]
