# **NEW!!** Installation with pip
To use this toolbox, please make sure to install [Blender](https://www.blender.org) (version 5.3.1) and then run the following commands from the root folder of this repository
```
conda create -n blender python=3.13
conda activate blender
pip install -e .
```
This also installs the Blender Python module `bpy` 5.3.1 (up to 430 MB) and `numpy`. Please make sure you're using python 3.13, as `bpy` 5.3.1 is only compiled for that version of python. Note that `pip install blendertoolbox` installs the release from PyPI, which was made for Blender 4.3.0.

There is no `bpy` 5.3.1 for Macs with an Intel processor. On a Linux computer without a desktop (a server or a cluster), `import bpy` may stop with a message such as `libX11.so.6: cannot open shared object file`. On Ubuntu, this installs what is missing:
```
sudo apt install libxrender1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1
```

Once it is installed successfully, one can simply type in, e.g.,
```
python template.py
```
to render the mesh.

If for some reason `pip` has difficulty installing the packages, one can still fall back to the old way: download the toolbox and import the module `blendertoolbox` manually. For this, add these two lines at the top of the script (the demos already have them as comments), with the path of the folder of this repository
```
import sys
sys.path.append("path/to/BlenderToolbox")
```
Then call the script with blender in background mode
```
blender -b -P template.py
```

(We especially want to thank [Otman Benchekroun](https://otman.ca/) for making the pip integration possible!)
<!-- 
# Blender Toolbox

This is a set of Python scripts for rendering 3D shapes in [Blender](https://www.blender.org). These scripts are just from my personal codebase for rendering paper-worthy figures. To use them, make sure you have installed Blender and you can run the demo by typing 
```
blender --background --python template.py
```
You may need to create an alias if you cannot run `blender` from the terminal.  

This toolbox contains a set of standalone demos in `./demos/` to demonstrate different rendering effects. You can browse the results of the demos in `./demos/*.png`. You can also find some documented template demos in the main folder `./`:
- The `template.py` is a customizable template script for users to plug-and-play different materials and parameters from the examples in `./demos`.
- The `template_pointCloud.py` is a demo for rendering point clouds as tiny spheres. 
- The `template_lazy.py` is the minimum version for you to render a mesh with the default camera, lighting, material. If you just want a quick rendering pipeline to visualize your triangle meshes, you can follow the lazy pipeline section below to see how easy it is to use `template_lazy.py`. -->

## Lazy Pipeline

This is the step-by-step tutorial on how to use the `default_mesh.py` to render a mesh in few minutes.

First, in `default_mesh.py`, you can set `mesh_path` to the desired mesh path you would like to render
```
"mesh_path": "path/to/your/mesh.obj"
```
Now go to your terminal, and then run the script using
```
python default_mesh.py
```
This will execute the script and you will see a message like
```
Info: Saved "test.blend"
```
Once you see this message, you do not have to wait for the rendering: you can close the terminal to stop it (`Ctrl + C` does not stop it). The purpose of running this is to create a `test.blend` file so that we can adjust the mesh position in the Blender UI. 
So now open the newly created `test.blend` file using Blender software. You should land on the default scene like this
![step1](./assets/step1.png)
The next step is to click this "camera button" (yellow arrow) to view the scene from the eye of the camera
![step2](./assets/step2.png)
The next step is to click the mesh in the scene and drag the tiny arrow towards the left
![step3](./assets/step3.png)
You should see a new window that displays the mesh information (position, rotation, scale). The final step is to adjust all these parameters to your liking. Scale the mesh to a size of about 1 to 2, because the ambient occlusion of the materials (their dark creases) is made for this size
![step4](./assets/step4.png)
Then you can copy those adjusted parameters from the Blender UI back to `mesh_position`, `mesh_rotation`, `mesh_scale` in the script respectively. The above steps are all you need in order to render a mesh, you can now re-run the script in the terminal
```
python default_mesh.py
```
This will output a `.png` file as your final rendering result. 

We also expose other commonly adjusted parameters, such as lighting angle, mesh color, image resolution, etc. For more details, please read the comments in the `default_mesh.py`.

The sample rendering pipeline works for all the demo files in the repository. Other "non-lazy" demos expose more parameters for users to tune. However, adjusting those parameters requires some background knowledge in Blender. I refer users to a quick introduction to Blender UI from Silvia's [website](https://www.silviasellan.com/blender_figure.html). There are also a ton of online tutorials which offer more advanced stuff way beyond what I have covered here.

## Paper Figures

These functions follow the advice of two SIGGRAPH guides: [Rendering a paper figure with Blender](https://research.siggraph.org/blog/guides/rendering-a-paper-figure-with-blender/) and [Explanatory paper figures with Illustrator and Blender](https://research.siggraph.org/blog/guides/explanatory-paper-figures-with-illustrator-and-blender/).
- **Light.** Besides the sun, you can use an environment map, `bt.setLight_hdri('forest')`, or soft area lights, `bt.setLight_keyFill(cam, lookAtLocation)`. A map replaces the ambient light, so do not call `bt.setLight_ambient` after it. It gives a faint shadow everywhere, so use `bt.shadowThreshold` with 0.1 to 0.2 instead of 0.05, and it needs more samples than the sun. See `demos/demo_hdri.py` and `demos/demo_areaLight.py`.
- **Explanatory figures.** `demos/demo_explanatoryFigure.py` draws a smooth surface with sharp corners (`bt.subdivision` with `keepCorners = True`) in a matte pastel color (`bt.setMat_matte`, `bt.pastelBlue`), points that are spread evenly over it or over a part of it (`bt.createSurfacePoints`), and small images that lie on it (`bt.drawImageOnSurface`). The images keep their colors (only bright and saturated ones, such as yellow and orange, become a little paler) and have no shadow. You can draw them in another program, export them as a png with a transparent background, and use the same colors in the rest of the figure.
- **Lines.** `bt.drawOutline(thickness, alpha, color, creaseAngle, border)` draws lines on top of the rendering: the outer contour of every object, with `creaseAngle` also the edges where the surface bends by more than this angle in degrees, and with `border = True` the open boundary of a mesh. To leave a mesh without lines, call `bt.noOutline(mesh)`. See `demos/demo_outlineCrease.py`.
- **Materials from .blend files.** `bt.setMat_fromBlend(mesh, 'template.blend', 'MyMaterial')` gives a mesh a material that you made in the Blender UI and saved in a .blend file. `bt.loadShader('Wood', mesh)` gives it one of the shaders that come with the toolbox: 'Wood', 'Wax', 'ColoredSteel' or 'EeveeToon'. These shaders are made by other artists, please cite them (see `blendertoolbox/shaders/reference.txt`). 'EeveeToon' uses the render engine EEVEE, which needs a graphics card. See `demos/demo_loadShader.py` and `demos/demo_eeveeToon.py`.
- **Quick look.** `bt.renderPreview` renders a small image with few samples, or only a region of the image. Afterwards, `bt.renderImage` still gives the final image.
- **Final touches.** `bt.shadowThreshold(0.05, alphaMax = 0.6)` makes the shadow darker, `bt.adjustColors` changes the hue, saturation, value, brightness and contrast of the whole image, and `bt.cropImage` cuts its transparent border away. See `demos/demo_adjustImage.py`.
- **Rendering on another computer.** `bt.saveBlend('figure.blend', cam)` saves one file with all textures. Copy it to the other computer and type `blender -b figure.blend -f 1`. This writes `figure_0001.png` next to the file. To choose the graphics card, add for example `-- --cycles-device OPTIX` at the end.
<!-- 
## Notes

Before rendering a scene, you probably need to set up the default rendering devices in the user preferences (e.g., which GPU to use). You only need to set up the user preferences once, then the script should be able to detect the GPUs automatically in the future. To set up the rendering devices, open the blender, go to `Edit` > `Preferences` > `System`, then in the `Cycles Render Devices` select your preferred devices for rendering (e.g., select `CUDA` and check every GPUs on your computer). After setting up the devices, click the `Save Preference` on bottom left.
![setDevice](./assets/setDevice.png)

For a more detailed tutorial on Blender rendering with/without scripting, please refer to [link](https://www.silviasellan.com/blender_course_scripting.html) by Silvia Sellán. -->

## Test

`python tests/smoke_test.py` renders four very small pictures on the CPU and checks them. It takes a few seconds. GitHub runs the same test on Linux, Windows and macOS for every push and pull request to `master`. `python tests/run_demos.py` runs all demos with small images, which takes a few minutes. Use it to see whether everything still works with a new version of Blender.

## Changes in Version 0.0.10

Scripts for older versions still run, but some pictures look different, because these functions had errors:
- `setMat_glass`: a larger `transparancy` is now more transparent. For the old look, use 1 minus the old value.
- `setPointColors` and `setPointScalars`: point clouds now have the same colors as meshes. Before, they were paler.
- `setMat_emission`: the hue, saturation, value, brightness and contrast of the color now have an effect.
- `setMat_edge` and the other materials with edges: they draw the edges of a quad or polygon without its diagonals. The 3D view of the Blender UI still shows the diagonals, only the rendering is exact. If two meshes should have edges, call the function for both.
- `createScaledVectorFieldMesh`: the arrows start at their points, and a negative scale turns an arrow around.
- `setLight_threePoints`: a larger `softness` makes the shadow softer again.
- `set_background`: the color no longer changes the light.
- `setLight_sun`: the strength is now the `energy` of the light, and no longer the strength of its emission node.
- `readMesh`: the vertex colors of an .obj file are now called `Col` as in a .ply file, so `setMat_VColor` shows them.
- `setCameraPath`: the camera is at `startAngle` in frame 1, the first image. Before, it was already one step further.
- `colorMap`: a wrong name of a color map is an error. Before, it gave the default colors.
- More than 100 samples now really reduce the noise, so the rendering takes longer.

## Contact

These scripts are tested on Blender 5.3.1. As the API may change, using a different version of the Blender may cause some functions not working properly. If you notice some bugs due to Blender updates or any questions/recommendations, please contact hsuehtil@gmail.com.

## BibTeX
```
@software{Liu_BlenderToolbox_2018,
  author = {Liu, Hsueh-Ti Derek},
  month = {12},
  title = {{Blender Toolbox}},
  url = {https://github.com/HTDerekLiu/BlenderToolbox},
  year = {2018}
}
```
