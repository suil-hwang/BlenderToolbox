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
from . colorMap import colorMap
from . setMeshColors import setMeshColors

def setMeshScalars(mesh_obj, C, color_map_name = 'default', type = None, cmin=None, cmax=None):
    """
    This function set per vertex/face color of a mesh with a numpy array of scalars

    Inputs
    mesh_obj: bpy.object of the mesh
    C: |V| (|F|) numpy array of vertex (face) scalars
    color_map_name: name of the color maps (see colorMap.py)
    type: a string of either "vertex" or "face" specifying the type of colors. One can also use None to let the program figure it out
    cmin, cmax: scalars that get the first and the last color of the color map. None uses the smallest and the largest scalar

    Outputs
    mesh_obj
    """
    C = np.asarray(C)
    mesh = mesh_obj.data
    nV = len(mesh.vertices)
    nF = len(mesh.polygons)
    nC = len(C.flatten())

    # guess the type of colors
    if type is None:
        if nC == nV:
            print('you did not specify scalar type in "setMeshScalars", it guesses the scalar data is vertex scalars')
            type = 'vertex' 
        elif nC == nF:
            print('you did not specify scalar type in "setMeshScalars", it guesses the scalar data is face scalars')
            type = 'face' 
        else:
            raise ValueError('Error in "setMeshScalars": input scalar format must be either (|V|,) array of vertex scalars or (|F|,) array of face scalars')

    # check input array size
    if type == 'vertex': # if vertex colors
        if C.shape[0] != nV:
            raise ValueError('Error in "setMeshScalars": vertex scalar must have the same length as the number of vertices')
    elif type == 'face': # if face colors
        if C.shape[0] != nF:
            raise ValueError('Error in "setMeshScalars": face scalar must have the same length as the number of faces')
    else:
        raise ValueError('type needs to be either "vertex" or "face" or None')

    # turn scalar into colors
    C_RGB = colorMap(C, color_map_name, cmin=cmin, cmax=cmax)

    return setMeshColors(mesh_obj, C_RGB, type)



