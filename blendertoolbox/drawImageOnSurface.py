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
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from . createSurfacePoints import renderedSurface
from . noOutline import noOutline

def drawImageOnSurface(mesh, imagePath, VIdx, size = 0.3, angle = 0, offset = None):
    """
    This function puts an image flat on the surface of a mesh, at one vertex or at each vertex of a list. Call it after the subdivision, because it uses the surface that is rendered. The image has no shadow and gives no light. Its colors stay the same, only bright and saturated ones, such as yellow, orange or pure blue, become a little paler, because the default view transform (AgX) cannot show them. To keep these too, set bpy.context.scene.view_settings.view_transform = 'Standard' before (it changes the look of the whole picture). Best for images with a transparent background: thin dark lines on an opaque white background become thinner

    Inputs
    mesh: bpy.object of the mesh
    imagePath: path of the image. Transparent parts of a png stay transparent
    VIdx: index of a vertex, or a list of indices. The vertices of the mesh keep their indices after a subdivision
    size: width of the image in world units
    angle: angle in degrees to turn the image counterclockwise around the surface normal, one number or a list with one number for each vertex. At 0 the image is upright if you look from the usual camera location (3,0,2): its x-axis follows the y-axis of the world
    offset: distance between the surface and the image. None raises the image just enough that the surface does not cut through it. If the surface rises by more than half of the image width, for example at the foot of a leg, give a number

    Outputs
    planes: list of bpy.objects, one for each vertex. They are children of the mesh, so they move with the mesh
    """
    VIdx = np.atleast_1d(VIdx)
    angle = np.atleast_1d(angle)
    if len(angle) == 1:
        angle = np.repeat(angle, len(VIdx))
    if len(angle) != len(VIdx):
        raise ValueError('Error in "drawImageOnSurface": angle must be one number or a list with one number for each vertex')
    V, N, T = renderedSurface(mesh)
    if np.any(VIdx < 0) or np.any(VIdx >= len(V)):
        raise ValueError('Error in "drawImageOnSurface": VIdx must be between 0 and ' + str(len(V) - 1))
    tree = BVHTree.FromPolygons(V.tolist(), T.tolist())
    scene = bpy.context.scene

    # material: the image is an emission, so that the light does not change it
    mat = bpy.data.materials.new('MeshMaterial')
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    TI = nodes.new('ShaderNodeTexImage')
    TI.image = bpy.data.images.load(os.path.abspath(imagePath))
    TI.extension = 'EXTEND'
    EM = nodes.new('ShaderNodeEmission')
    TRANS = nodes.new('ShaderNodeBsdfTransparent')
    MIX = nodes.new('ShaderNodeMixShader')
    OUT = nodes.new('ShaderNodeOutputMaterial')
    for ii, node in enumerate([TI, EM, TRANS, MIX, OUT]):
        node.location.x = 300 * ii
    links.new(TI.outputs['Color'], EM.inputs['Color'])
    links.new(TI.outputs['Alpha'], MIX.inputs['Factor'])
    links.new(TRANS.outputs['BSDF'], MIX.inputs[1])
    links.new(EM.outputs['Emission'], MIX.inputs[2])
    links.new(MIX.outputs['Shader'], OUT.inputs['Surface'])

    # keep the colors of the image: undo what the exposure and the view transform of the scene do to them
    EM.inputs['Strength'].default_value = 1.0 / scene.cycles.film_exposure if scene.render.engine == 'CYCLES' else 1.0
    colorSpace = {'AgX': 'AgX Base sRGB', 'Filmic': 'Filmic sRGB'}
    TI.image.colorspace_settings.name = colorSpace.get(scene.view_settings.view_transform, 'sRGB')

    # a rectangle with the proportions of the image
    w = size / 2
    h = w * TI.image.size[1] / TI.image.size[0]
    data = bpy.data.meshes.new('image on surface')
    data.from_pydata([(-w,-h,0), (w,-h,0), (w,h,0), (-w,h,0)], [], [(0,1,2,3)])
    data.uv_layers.new().data.foreach_set('uv', [0,0, 1,0, 1,1, 0,1])
    data.materials.append(mat)

    planes = []
    for v, a in zip(VIdx, angle):
        # the columns of R are the x-axis of the image, the y-axis of the image and the normal of the surface
        location = Vector(V[v])
        normal = Vector(N[v])
        yAxis = normal.cross((0,1,0))
        if yAxis.length < 1e-4: # the normal is parallel to the y-axis of the world
            yAxis = Vector((0,0,1))
        yAxis.normalize()
        R = Matrix((yAxis.cross(normal), yAxis, normal)).transposed()
        R = R @ Matrix.Rotation(np.radians(a), 3, 'Z')

        height = offset
        if height is None:
            # look down on the surface from 21 x 21 places above the image to find the highest point below them
            top = max(w, h)
            starts = [location + R @ Vector((x, y, top)) for x in np.linspace(-w, w, 21) for y in np.linspace(-h, h, 21)]
            hits = [tree.ray_cast(start, -normal, top)[3] for start in starts]
            height = top - min([hit for hit in hits if hit is not None], default = top) + 0.01 * size

        plane = bpy.data.objects.new('image on surface', data)
        plane.location = location + height * normal
        plane.rotation_euler = R.to_euler()
        plane.parent = mesh
        plane.matrix_parent_inverse = mesh.matrix_world.inverted() # keeps the image where it is
        # only the camera sees the image: no shadow, no reflection and no light on the surface
        plane.visible_shadow = False
        plane.visible_diffuse = False
        plane.visible_glossy = False
        plane.visible_transmission = False
        plane.visible_volume_scatter = False
        scene.collection.objects.link(plane)
        noOutline(plane)
        planes.append(plane)
    bpy.context.view_layer.update()
    return planes
