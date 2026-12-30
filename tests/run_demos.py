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
"""
This test runs the demos, the template and the default scripts with small images on the CPU. It needs a few minutes. Use it after a change of the toolbox, or to see whether everything works with a new version of Blender

    python tests/run_demos.py                       runs all scripts
    python tests/run_demos.py demo_stone template   runs only these scripts

It works on a copy, so the images of the repository do not change. The process ends with exit code 1 if a script stops with an error. demo_eeveeToon needs a graphics card
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

# this code runs a script, but it replaces the size of the image and the number of samples
runSmall = """
import runpy, sys
import blendertoolbox as bt
blenderInit = bt.blenderInit
def smallInit(resolution_x, resolution_y, numSamples, exposure, *args):
    blenderInit(160, round(160 * resolution_y / resolution_x), 4, exposure, False)
for module in list(sys.modules.values()):
    if getattr(module, 'blenderInit', None) is blenderInit:
        module.blenderInit = smallInit
runpy.run_path(sys.argv[1], run_name = '__main__')
"""

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scripts = sorted(glob.glob('demos/demo_*.py', root_dir=root)) + sorted(glob.glob('default_*.py', root_dir=root)) + ['template.py']
names = sys.argv[1:] or [os.path.basename(script)[:-3] for script in scripts]
unknown = set(names) - {os.path.basename(script)[:-3] for script in scripts}
if unknown:
    sys.exit('there is no script ' + ', '.join(sorted(unknown)))

failed = []
with tempfile.TemporaryDirectory() as copy:
    shutil.copytree(os.path.join(root, 'meshes'), os.path.join(copy, 'meshes'))
    os.mkdir(os.path.join(copy, 'demos'))
    env = dict(os.environ, BLENDER_USER_RESOURCES=copy) # do not use the Blender settings of this computer
    for script in scripts:
        name = os.path.basename(script)[:-3]
        if name not in names:
            continue
        path = shutil.copy(os.path.join(root, script), os.path.join(copy, script))
        start = time.time()
        result = subprocess.run([sys.executable, '-c', runSmall, path], cwd=os.path.dirname(path), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print('ok    ' if result.returncode == 0 else 'FAILED', name, '(%.0f s)' % (time.time() - start), flush=True)
        if result.returncode != 0:
            failed.append(name)
            print(result.stdout.decode(errors='replace')[-2000:])

print('%d of %d scripts failed: %s' % (len(failed), len(names), ', '.join(failed)) if failed else 'all %d scripts ran to the end' % len(names))
sys.exit(1 if failed else 0)
