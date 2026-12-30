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

def renderImage(outputPath, camera):
    """
    This function renders the image

    Inputs
    outputPath: path of the image: .png, .tif or .exr. To write another format, set bpy.context.scene.render.image_settings.file_format before
    camera: camera object
    """
    scene = bpy.context.scene
    outputPath = os.path.abspath(bpy.path.abspath(os.fspath(outputPath))) # in blender, a path that starts with // begins at the folder of the .blend file
    ending = os.path.splitext(outputPath)[1].lower()
    sameFormat = {'.jpeg': '.jpg', '.tiff': '.tif'}.get(ending, ending) == scene.render.file_extension and not scene.render.is_movie_format
    if ending in bpy.path.extensions_image and not sameFormat:
        formats = {'.png': 'PNG', '.tif': 'TIFF', '.tiff': 'TIFF', '.exr': 'OPEN_EXR'}
        if ending not in formats:
            raise ValueError('Error in "renderImage": use .png, .tif or .exr instead of %s, or set bpy.context.scene.render.image_settings.file_format before' % ending)
        scene.render.image_settings.media_type = 'IMAGE' # if it was a video
        scene.render.image_settings.file_format = formats[ending]
        scene.render.image_settings.color_mode = 'RGBA'

    # blender reads {...} in an output path as a template, {{ and }} are plain braces
    scene.render.filepath = outputPath.replace('{', '{{').replace('}', '}}')
    scene.camera = camera
    bpy.ops.render.render(write_still = True)
