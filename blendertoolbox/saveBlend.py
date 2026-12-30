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

def saveBlend(filePath, camera = None):
    """
    This function saves a .blend file that can be rendered on another computer: the file contains the textures and its image is written next to it. The open scene does not change

    Inputs
    filePath: path of the .blend file
    camera: camera object, None uses the camera of the scene

    To render "figure.blend" on the other computer, type "blender -b figure.blend -f 1". This writes "figure_0001.png"
    """
    scene = bpy.context.scene
    camera = scene.camera if camera is None else camera
    if camera is None:
        raise ValueError('Error in "saveBlend": the scene has no camera, please give one')
    filePath = bpy.path.ensure_ext(os.path.abspath(filePath), '.blend')

    # textures which were made with python have no file, blender would lose them
    for image in bpy.data.images:
        if image.is_dirty:
            if image.is_float and image.alpha_mode == 'STRAIGHT':
                # blender packs these colors multiplied by alpha, and it would multiply them again when it opens the file
                pixels = np.empty((len(image.pixels) // 4, 4), dtype = np.float32)
                image.pixels.foreach_get(pixels.ravel())
                pixels[:,:3] *= pixels[:,3:]
                image.alpha_mode = 'PREMUL'
                image.pixels.foreach_set(pixels.ravel())
            image.pack()
    files = [*bpy.data.images, *bpy.data.fonts, *bpy.data.sounds, *bpy.data.volumes]
    files = [data for data in files if data.packed_file is None]
    before = scene.camera, scene.render.filepath
    os.makedirs(os.path.dirname(filePath), exist_ok = True)
    try:
        bpy.ops.file.pack_all()
        scene.camera = camera
        scene.render.filepath = '//{blend_name}_' # "//" is the folder of the .blend file, {blend_name} is its name
        bpy.ops.wm.save_as_mainfile(filepath = filePath, copy = True)
    finally: # also after an error
        scene.camera, scene.render.filepath = before
        for data in files:
            if data.packed_file is not None:
                data.unpack(method = 'REMOVE') # use the original file again
