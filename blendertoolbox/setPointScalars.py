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
from . setPointColors import setPointColors

def setPointScalars(mesh_obj, C, color_map_name = 'default'):
    """
    This function set per point colors of a point cloud with a numpy array of scalars

    Inputs
    mesh_obj: bpy.object of the point cloud
    C: |V| numpy array of point scalars
    color_map_name: name of the color maps (see colorMap.py)

    Outputs
    mesh_obj
    """
    C = np.asarray(C)
    mesh = mesh_obj.data
    nV = len(mesh.vertices)

    # check input array size
    if C.shape[0] != nV:
        raise ValueError('Error in "setPointScalars": input scalar format must be a |P| array of point scalars')

    
    C_RGB = colorMap(C, color_map_name)

    return setPointColors(mesh_obj, C_RGB)



