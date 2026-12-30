# # if you want to call the toolbox the old way with `blender -b -P demo_XXX.py`, then uncomment these two lines
# import sys, os
# sys.path.append("../../BlenderToolbox/")
import blendertoolbox as bt 
import bpy
import os
import numpy as np

outputPath = os.path.abspath('./demo_eeveeToon.png') # make it abs path for windows

## initialize blender
imgRes_x = 480 
imgRes_y = 480 
numSamples = 100 
bt.blenderInit(imgRes_x, imgRes_y)

## this shader uses the render engine EEVEE, which needs a graphics card and ignores the samples and exposure of blenderInit
bpy.context.scene.eevee.taa_render_samples = numSamples

## read mesh (choose either readPLY or readOBJ)
meshPath = '../meshes/spot.ply'
location = (-0.3, 0.6, -0.04) # (UI: click mesh > Transform > Location)
rotation = (90, 0, 0) # (UI: click mesh > Transform > Rotation)
scale = (1.5,1.5,1.5) # (UI: click mesh > Transform > Scale)
mesh = bt.readMesh(meshPath, location, rotation, scale)

## set shading (uncomment one of them)
bpy.ops.object.shade_smooth() 

## subdivision
bt.subdivision(mesh, level = 2)

## set material: this shader is created by Paul Caggegi, it also changes the render engine to EEVEE
matNode = bt.loadShader('EeveeToon', mesh)
matNode.inputs['ShadowBanding'].default_value = 10.0 # a larger number gives more brightness steps
matNode.inputs['Grow/Shrink'].default_value = 0.7 # larger values make the bright areas grow
matNode.inputs['ShadowSoftness'].default_value = 0.32 # 0: hard steps, 1: smooth shading
matNode.inputs['MonoColor'].default_value = bt.derekBlue # the one color of the mesh
matNode.inputs['MonoSat'].default_value = 1.0 # 1: strong color, 0: pale color
matNode.inputs['Mono/Duo Mix'].default_value = 0.1 # 0: only MonoColor, 1: only the two colors below
matNode.inputs['ColShadow'].default_value = (0.7,0.7,0.7,1) # color of the dark areas
matNode.inputs['ColHighlight'].default_value = bt.derekBlue # color of the bright areas

## there is no invisible plane, because EEVEE has no shadow catcher

## set camera (recommend to change mesh instead of camera, unless you want to adjust the Elevation)
camLocation = (1.9, 2, 2.2)
lookAtLocation = (0,0,0.5)
focalLength = 45 # (UI: click camera > Object Data > Focal Length)
cam = bt.setCamera(camLocation, lookAtLocation, focalLength)

## set light
lightAngle = (-15, -34, -155) 
strength = 2
shadowSoftness = 0.1
sun = bt.setLight_sun(lightAngle, strength, shadowSoftness)
sun.use_shadow = False # set True to see the shadows that the mesh casts on itself

## set ambient light
bt.setLight_ambient(color=(0.05,0.05,0.05,1)) 

## save blender file so that you can adjust parameters in the UI
bpy.ops.wm.save_mainfile(filepath=os.getcwd() + '/test.blend')

## save rendering
bt.renderImage(outputPath, cam)
