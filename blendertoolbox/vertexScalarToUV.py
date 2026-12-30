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
from . setMat_texture import textureExtension

def vertexScalarToUV(mesh_obj, vertex_scalars, normalize_scalars=True):
    """
    This function takes a vertex scalar data and set to vertex UV (useful for render isoline)

    Inputs
    mesh_obj: bpy.object of the mesh
    vertex_scalars: |V| numpy array of vertex scalars
    normalize_scalars: True moves the scalars to the range between 0 and 1

    Outputs
    mesh_obj
    """
    C = np.array(vertex_scalars, dtype=float).flatten()
    mesh = mesh_obj.data
    nV = len(mesh.vertices)
    nC = len(C)

    # guess the type of colors
    if nC != nV:
        raise ValueError('Error in "vertexScalarToUV": input format must be a |V| array of vertex scalars')

    if not np.isfinite(C).all():
        raise ValueError('Error in "vertexScalarToUV": the scalars contain NaN or infinite values')

    uv_layer = mesh.uv_layers.get("funcUV") or mesh.uv_layers.new(name="funcUV")
    uv_layer.active_render = True # the materials use this UV map, also if the mesh has another one
    mesh.uv_layers.active = uv_layer

    if normalize_scalars:
        C -= C.min()
        if C.max() > 0:
            C /= C.max()
        else: # all scalars are the same: use the middle of the texture
            C += 0.5

    for face in mesh.polygons:
        for vIdx, loopIdx in zip(face.vertices, face.loop_indices):
            uv_layer.uv[loopIdx].vector = (C[vIdx], 0)

    # if the mesh already has a material, its textures must fit to the new UVs
    for mat in filter(None, mesh.materials):
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE':
                node.extension = textureExtension(mesh_obj)
    return mesh_obj



