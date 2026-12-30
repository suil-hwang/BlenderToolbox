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
import numpy as np

def noOutline(mesh):
    """
    This function leaves a mesh without the lines of drawOutline. It works before and after calling drawOutline

    Inputs
    mesh: bpy.object of the mesh
    """
    if mesh.type != 'MESH':
        raise ValueError('Error in "noOutline": "%s" is not a mesh, only the faces of a mesh can be marked' % mesh.name)
    marks = mesh.data.attributes.get('freestyle_face') or mesh.data.attributes.new('freestyle_face', 'BOOLEAN', 'FACE')
    marks.data.foreach_set('value', np.ones(len(marks.data), dtype=bool))
