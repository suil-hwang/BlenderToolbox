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

def renderAnimation(outputFolder, camera, duration):
    """
    This function renders the frames 1 to duration, see setCameraPath

    Inputs
    outputFolder: folder for the images (0001.png, 0002.png, ...). If it does not exist yet, write a / at the end. Otherwise it is the beginning of their paths: 'video/frame_' gives video/frame_0001.png, video/frame_0002.png, ...
    camera: camera object
    duration: number of frames
    """
    outputFolder = bpy.path.abspath(os.fspath(outputFolder)) # in blender, a path that starts with // begins at the folder of the .blend file
    isFolder = os.path.isdir(outputFolder or '.') or outputFolder.endswith(('/', os.sep))
    outputFolder = os.path.abspath(outputFolder)
    if isFolder:
        outputFolder = os.path.join(outputFolder, '')
    scene = bpy.context.scene
    # blender reads {...} in an output path as a template, {{ and }} are plain braces
    scene.render.filepath = outputFolder.replace('{', '{{').replace('}', '}}')
    scene.camera = camera
    scene.frame_end = duration
    bpy.ops.render.render(animation = True)
