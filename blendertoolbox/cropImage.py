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
import numpy as np
import os

def cropImage(imagePath, margin = 0, outputPath = None):
    """
    This function cuts away the transparent border of a rendered image. The pixels which stay do not change

    Inputs
    imagePath: path of the image (png, tif or exr), e.g. the outputPath of bt.renderImage
    margin: number of transparent pixels to keep on every side (at most as many as the image has)
    outputPath: path of the new image, with the same file type. None overwrites the image
    """
    imagePath = os.path.abspath(imagePath)
    outputPath = imagePath if outputPath is None else os.path.abspath(outputPath)
    if margin < 0 or margin != int(margin):
        raise ValueError('Error in "cropImage": margin must be a number of pixels (0, 1, 2, ...)')
    if os.path.splitext(outputPath)[1].lower() != os.path.splitext(imagePath)[1].lower():
        raise ValueError('Error in "cropImage": outputPath must have the same file type as imagePath')

    image = bpy.data.images.load(imagePath)
    try:
        if image.depth != (128 if image.is_float else 32): # bits per pixel of an RGBA image
            raise ValueError('Error in "cropImage": this is not an image with transparency (RGBA): ' + imagePath)
        if image.is_float:
            image.colorspace_settings.name = 'Non-Color' # the numbers of the file, without a color conversion
        width, height = image.size
        pixels = np.empty(width * height * 4, dtype = np.float32)
        image.pixels.foreach_get(pixels)
        pixels = pixels.reshape(height, width, 4)

        # smallest box with all visible pixels
        rows = np.flatnonzero(pixels[:,:,3].any(axis = 1))
        cols = np.flatnonzero(pixels[:,:,3].any(axis = 0))
        if len(rows) == 0:
            raise ValueError('Error in "cropImage": the image is completely transparent: ' + imagePath)
        margin = int(margin)
        y0, y1 = max(rows[0] - margin, 0), min(rows[-1] + 1 + margin, height)
        x0, x1 = max(cols[0] - margin, 0), min(cols[-1] + 1 + margin, width)
        pixels = pixels[y0:y1, x0:x1].copy()

        if image.is_float and image.alpha_mode == 'STRAIGHT':
            # blender divides these colors by alpha when it saves the image
            alpha = pixels[:,:,3:]
            pixels[:,:,:3] *= np.where(alpha > 0, alpha, 1)
        image.scale(int(x1 - x0), int(y1 - y0))
        image.pixels.foreach_set(pixels.ravel())
        image.save(filepath = outputPath)
    finally:
        bpy.data.images.remove(image)
