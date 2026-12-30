import blendertoolbox as bt
import bpy
import os
import numpy as np
cwd = os.getcwd()

outputPath = os.path.join(cwd, './template.png')

## initialize blender
imgRes_x = 720 # recommend > 1080 
imgRes_y = 720 # recommend > 1080 
numSamples = 100 # recommend > 200
exposure = 1.5 
use_GPU = True
bt.blenderInit(imgRes_x, imgRes_y, numSamples, exposure, use_GPU)

## read mesh
meshPath = './meshes/spot.ply'
location = (1.12, -0.14, 0) # (GUI: click mesh > Transform > Location)
rotation = (90, 0, 227) # (GUI: click mesh > Transform > Rotation)
scale = (1.5,1.5,1.5) # (GUI: click mesh > Transform > Scale)
mesh = bt.readMesh(meshPath, location, rotation, scale)

## set shading (uncomment one of them)
bpy.ops.object.shade_smooth() # Option1: Gouraud shading
# bpy.ops.object.shade_flat() # Option2: Flat shading
# bt.edgeNormals(mesh, angle = 10) # Option3: Edge normal shading

## subdivision
bt.subdivision(mesh, level = 1)

###########################################
## Set your material here (see other demo scripts)

# bt.colorObj(RGBA, Hue, Saturation, Value, Bright, Contrast)
RGBA = (144.0/255, 210.0/255, 236.0/255, 1)
meshColor = bt.colorObj(RGBA, 0.5, 1.0, 1.0, 0.0, 2.0)
bt.setMat_plastic(mesh, meshColor)

## End material
###########################################

## set invisible plane (shadow catcher)
bt.invisibleGround(shadowBrightness=0.9)

## set camera 
## Option 1: don't change camera setting, change the mesh location above instead
camLocation = (3, 0, 2)
lookAtLocation = (0,0,0.5)
focalLength = 45 # (UI: click camera > Object Data > Focal Length)
cam = bt.setCamera(camLocation, lookAtLocation, focalLength)
## Option 2: if you really want to set camera based on the values in GUI, then
# camLocation = (3, 0, 2)
# rotation_euler = (63,0,90)
# focalLength = 45
# cam = bt.setCamera_from_UI(camLocation, rotation_euler, focalLength)

## set light
## Option1: Three Point Light System 
# bt.setLight_threePoints(radius=4, height=10, intensity=1700, softness=6, keyLoc='left')
## Option2: simple sun light
lightAngle = (6, -30, -155) 
strength = 2
shadowSoftness = 0.3
sun = bt.setLight_sun(lightAngle, strength, shadowSoftness)
## Option3: photo of a real place around the scene (then remove the ambient light below and use alphaThreshold = 0.15)
# bt.setLight_hdri('forest', strength = 0.4, rotation = 0)
## Option4: large soft light behind the camera and a weaker one from the side
# bt.setLight_keyFill(cam, lookAtLocation, strength = 1.5, softness = 0.5, fillRatio = 0.3, fillLoc = 'left')

## set ambient light
bt.setLight_ambient(color=(0.1,0.1,0.1,1)) 

## set gray shadow to completely white with a threshold (optional but recommended)
bt.shadowThreshold(alphaThreshold = 0.05, interpolationMode = 'CARDINAL') # add alphaMax = 0.6 for a darker shadow

## adjust the colors of the whole image (optional): Hue, Saturation, Value, Bright, Contrast as in bt.colorObj
# bt.adjustColors(0.5, 1.2, 1.0, 0.0, 0.0)

## save blender file so that you can adjust parameters in the UI
bpy.ops.wm.save_mainfile(filepath=os.getcwd() + '/test.blend')

## save a file with all textures to render it on another computer (type there: blender -b figure.blend -f 1)
# bt.saveBlend(os.path.join(cwd, 'figure.blend'), cam)

## quick look while you choose the parameters: small, few samples and, if you want, only a region (left, right, bottom, top)
# bt.renderPreview(os.path.join(cwd, 'preview.png'), cam, scale = 0.5, numSamples = 16, region = None)

## save rendering
bt.renderImage(outputPath, cam)

## cut the transparent border of the image away, but keep 10 pixels of it (optional)
# bt.cropImage(outputPath, margin = 10)
