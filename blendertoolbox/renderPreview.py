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
from .renderImage import renderImage

def renderPreview(outputPath, camera, scale = 0.5, numSamples = 16, region = None):
    """
    This function renders a small and noisy image for a quick look. Afterwards all settings are the same as before, so bt.renderImage still gives the final image

    Inputs
    outputPath: path of the preview image
    camera: camera object
    scale: size of the preview relative to the final image (0.5 is half the width and half the height)
    numSamples: number of samples per pixel
    region: (left, right, bottom, top) of the part to render, between 0 and 1, e.g. (0.5, 1, 0, 0.5) is the lower right quarter. None renders everything
    """
    if not 0 < scale <= 1:
        raise ValueError('Error in "renderPreview": scale must be larger than 0 and not larger than 1')
    if numSamples < 1:
        raise ValueError('Error in "renderPreview": numSamples must be at least 1')
    left, right, bottom, top = (0, 1, 0, 1) if region is None else region
    if not (0 <= left < right <= 1 and 0 <= bottom < top <= 1):
        raise ValueError('Error in "renderPreview": region must be (left, right, bottom, top) with numbers between 0 and 1')

    scene = bpy.context.scene
    render = scene.render
    settings = [(scene, 'camera'), (scene.cycles, 'samples'), (render, 'filepath'), (render, 'resolution_percentage'),
        (render.image_settings, 'media_type'), (render.image_settings, 'file_format'), (render.image_settings, 'color_mode'), (render.image_settings, 'color_depth'),
        (render, 'use_border'), (render, 'use_crop_to_border'),
        (render, 'border_min_x'), (render, 'border_max_x'), (render, 'border_min_y'), (render, 'border_max_y')]
    before = [getattr(data, name) for data, name in settings]
    try:
        render.resolution_percentage = max(round(render.resolution_percentage * scale), 1)
        scene.cycles.samples = numSamples
        render.use_border = region is not None
        render.use_crop_to_border = True # the image contains only the region
        render.border_min_x, render.border_max_x = left, right
        render.border_min_y, render.border_max_y = bottom, top
        renderImage(outputPath, camera)
    finally: # also after an error
        for (data, name), value in zip(settings, before):
            setattr(data, name, value)
