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

def lookAt(camera, point):
	direction = point - camera.location
	rotQuat = direction.to_track_quat('-Z', 'Y')
	camera.rotation_euler = rotQuat.to_euler()
	if camera.type == 'CAMERA': # so that the camera also sees very small and very large scenes (but keep the values of the user)
		if math.isclose(camera.data.clip_start, 0.1, rel_tol=1e-6):
			camera.data.clip_start = min(0.1, direction.length / 30)
		if camera.data.clip_end == 1000:
			camera.data.clip_end = max(1000, 100 * direction.length)
