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
"""
Quick test of the installed toolbox: it renders four very small pictures and checks their pixels.
It takes a few seconds and needs no GPU, no display and no network.

python tests/smoke_test.py            (the pictures go to a temporary folder)
python tests/smoke_test.py myFolder   (keep the pictures in this folder)
"""
import os
import sys
import tempfile
temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ['BLENDER_USER_RESOURCES'] = temp.name # do not use the Blender settings of this computer
import bpy
import numpy as np
import blendertoolbox as bt

folder = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else temp.name
width, height, numSamples, exposure = 64, 48, 64, 1.5
failed = []

# mean red, green, blue and alpha of each picture. If you change the look of the pictures on purpose, copy the new numbers from the output of this test
expected = {
    'mesh.png': (0.098, 0.062, 0.082, 0.176),
    'points.png': (0.064, 0.064, 0.061, 0.168),
    'plastic.exr': (0.021, 0.042, 0.051, 0.062),
    'shader.png': (0.118, 0.119, 0.113, 0.176),
}

def check(passed, text):
    print('ok    ' if passed else 'FAILED', text, flush=True)
    if not passed:
        failed.append(text)

def render(name):
    """add the usual ground, camera and lights, render the picture and return its pixels (height x width x RGBA)"""
    bt.invisibleGround(shadowBrightness=0.9)
    cam = bt.setCamera((3, 0, 2), (0, 0, 0.5), 45)
    bt.setLight_sun((6, -30, -155), 2, 0.3)
    bt.setLight_ambient(color=(0.1, 0.1, 0.1, 1))
    bt.shadowThreshold(alphaThreshold = 0.05)
    path = os.path.join(folder, name)
    if os.path.exists(path):
        os.remove(path)
    bt.renderImage(path, cam)

    image = bpy.data.images.load(path)
    check(tuple(image.size) == (width, height), f'{name}: the size is {image.size[0]} x {image.size[1]}')
    pixels = np.array(image.pixels[:]).reshape(image.size[1], image.size[0], 4)[::-1] # the first row is the top
    alpha = pixels[:, :, 3]
    border = max(alpha[0].max(), alpha[-1].max(), alpha[:, 0].max(), alpha[:, -1].max())
    shadow = (alpha > 0.1) & (alpha < 0.9) & (pixels[:, :, :3].max(axis=2) < 0.1)
    check(np.isfinite(pixels).all(), f'{name}: all values are finite numbers')
    check(border == 0, f'{name}: the border is transparent (largest alpha {border:.3f})')
    check(alpha[height//2, width//2] == 1, f'{name}: the object is in the middle (alpha {alpha[height//2, width//2]:.3f})')
    check(shadow.sum() > 10, f'{name}: the ground has a shadow ({shadow.sum()} pixels)')
    mean = pixels.mean(axis=(0, 1))
    check(np.abs(mean - expected[name]).max() < 0.005, f'{name}: the mean color and alpha are {mean.round(3)}, expected {expected[name]}')
    return pixels

def checkColor(name, pixels, column, expected):
    """compare the strongest channel of the object in this column (middle row) with 'red', 'green' or 'blue'"""
    RGB = pixels[height//2-1:height//2+2, column-1:column+2, :3].mean(axis=(0, 1))
    strongest = ('red', 'green', 'blue')[RGB.argmax()]
    check(strongest == expected, f'{name}: column {column} is {expected} (RGB {RGB.round(2)})')

print('testing', bt.__file__, 'with bpy', bpy.app.version_string, flush=True)

## a cube from numpy, vertex scalars from left (small, red) to right (large, blue)
V = np.array([[x, y, z] for x in (-0.4, 0.4) for y in (-0.4, 0.4) for z in (0, 0.8)])
F = np.array([[0,1,3,2], [4,6,7,5], [0,4,5,1], [2,3,7,6], [0,2,6,4], [1,5,7,3]])
bt.blenderInit(width, height, numSamples, exposure, use_gpu=False)
localV = np.stack([-V[:, 1], V[:, 0], V[:, 2] - 0.4], axis=1) / 2 # the scale, the rotation and the location bring it back to V
mesh = bt.readNumpyMesh(localV, F, (0, 0, 0.4), (0, 0, 270), (2, 2, 2))
bt.setMeshScalars(mesh, V[:, 1], type='vertex')
bt.setMat_VColor(mesh, bt.colorObj((0, 0, 0, 1)))
cube = render('mesh.png')
checkColor('mesh.png', cube, 24, 'red')
checkColor('mesh.png', cube, 40, 'blue')

## three points from numpy, each with its own color
P = np.array([[0, -0.7, 0.4], [0, 0, 0.4], [0, 0.7, 0.4]])
bt.blenderInit(width, height, numSamples, exposure, use_gpu=False)
points = bt.readNumpyPoints(P, (0, 0, 0), (0, 0, 0), (1, 1, 1), point_colors=0.2 + 0.6 * np.eye(3))
bt.setMat_pointCloudColored(points, bt.colorObj((0, 0, 0, 1)), 0.3)
pixels = render('points.png')
checkColor('points.png', pixels, 16, 'red')
checkColor('points.png', pixels, 32, 'green')
checkColor('points.png', pixels, 48, 'blue')

## the cube from a file, rounded by the subdivision, blue plastic, saved as float numbers to find a NaN
meshPath = os.path.join(temp.name, 'cube.obj')
with open(meshPath, 'w') as f:
    np.savetxt(f, V, 'v %g %g %g')
    np.savetxt(f, F + 1, 'f %d %d %d %d')
bt.blenderInit(width, height, numSamples, exposure, use_gpu=False)
mesh = bt.readMesh(meshPath, (0, 0, 0), (0, 0, 0), (1, 1, 1))
bpy.ops.object.shade_smooth()
bt.subdivision(mesh, level = 1)
bt.setMat_plastic(mesh, bt.colorObj(bt.derekBlue, 0.5, 1.0, 1.0, 0.0, 2.0))
pixels = render('plastic.exr')
checkColor('plastic.exr', pixels, 32, 'blue')
ratio = (pixels[:, :, 3] == 1).sum() / (cube[:, :, 3] == 1).sum()
check(ratio < 0.9, f'plastic.exr: the subdivision makes the cube smaller ({ratio:.2f} of its pixels)')

## a shader from the files in the package
bt.blenderInit(width, height, numSamples, exposure, use_gpu=False)
mesh = bt.readNumpyMesh(V, F, (0, 0, 0), (0, 0, 0), (1, 1, 1))
bt.loadShader('Wax', mesh)
render('shader.png')

if failed:
    sys.exit(f'{len(failed)} of the checks failed')
print('all checks passed')
