# Copyright 2024 Oded Stein
import bpy
import math
from . noOutline import noOutline

def drawOutline(thickness = 1.0, alpha = 0.85, color = (0,0,0,1), creaseAngle = None, border = False):
    """
    This function draws lines on top of the rendering: the outer contour of every object and, if you want, its sharp edges and its open boundary. The lines are a setting of the whole scene: it does not matter whether the objects exist already, and another call replaces the lines of the previous one. The ground of "invisibleGround" and the images of "drawImageOnSurface" get no lines, see "noOutline" to leave out other meshes. The balls of "setMat_pointCloud" cannot have lines, use "drawPoints" instead

    Inputs
    thickness: width of the lines in pixels for an image with a height of 480 pixels. It scales with the height of the image, so a small test and the final image look alike
    alpha: opacity of the lines (between 0 and 1). Blender reads it as an sRGB value, thus 1 hides what is behind the line, 0.85 hides 69% of it and 0.5 hides 22%
    color: RGBA color of the lines (between 0 and 1), its A is multiplied to alpha. Lines have no shading, they look like the brightest part of a material with this color
    creaseAngle: also draw the edges where the surface bends by more than this angle in degrees (0 is flat, the edges of a cube have 90). None draws no creases. Subdivision rounds sharp edges, so better leave it out
    border: set this to True to also draw the open boundary of a mesh
    """
    if len(color) != 4 or min(color) < 0 or max(color) > 1:
        raise ValueError('Error in "drawOutline": color must be an RGBA tuple with 4 numbers between 0 and 1')
    if creaseAngle is not None and not 0 <= creaseAngle <= 180:
        raise ValueError('Error in "drawOutline": creaseAngle must be None or an angle between 0 and 180 degrees')

    scene = bpy.context.scene
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = 'RELATIVE'

    # which edges get a line
    settings = bpy.context.view_layer.freestyle_settings
    lineset = settings.linesets.active or settings.linesets.new('LineSet')
    lineset.select_silhouette = False
    lineset.select_contour = True
    lineset.select_border = border
    lineset.select_crease = creaseAngle is not None
    if creaseAngle is not None:
        settings.crease_angle = math.radians(180 - creaseAngle) # freestyle takes the angle between the two faces (180 is flat)

    # no lines for the marked faces, and for the ground (invisibleGround.py marks a ground that is made later)
    for obj in scene.objects:
        if obj.type == 'MESH' and obj.is_shadow_catcher:
            noOutline(obj)
    lineset.select_by_face_marks = True
    lineset.face_mark_negation = 'EXCLUSIVE'

    # what the lines look like
    # cycles multiplies the lines by the exposure, so divide by it first (blender does not draw more than 1)
    exposure = scene.cycles.film_exposure if scene.render.engine == 'CYCLES' else 1
    exposure = max(exposure, max(color[:3]))
    lineset.linestyle = lineset.linestyle or bpy.data.linestyles.new('LineStyle') # an empty file has none
    linestyle = lineset.linestyle
    linestyle.color = [c / exposure for c in color[:3]]
    linestyle.alpha = alpha * color[3]
    linestyle.thickness = thickness
