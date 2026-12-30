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
import math

def edgeNormals(mesh, angle = 10):
    # add the built-in "Smooth by Angle" modifier
    bpy.context.view_layer.objects.active = mesh
    with bpy.context.temp_override(selected_editable_objects = [mesh]):
        result = bpy.ops.object.shade_auto_smooth(angle = math.radians(angle))
    if 'FINISHED' not in result:
        raise RuntimeError('Error in "edgeNormals": cannot add the "Smooth by Angle" modifier')

    for modifier in mesh.modifiers:
        if modifier.type == 'NODES' and modifier.node_group and 'Smooth by Angle' in modifier.node_group.name:
            modifier.use_pin_to_last = False # so that a later subdivision keeps the sharp edges
            modifier.properties.inputs.Socket_1.value = True # ignore the sharpness stored in the mesh
    mesh.update_tag()
