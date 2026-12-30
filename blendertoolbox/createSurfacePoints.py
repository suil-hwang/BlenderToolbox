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
from mathutils.kdtree import KDTree

def createSurfacePoints(mesh, numPoints, seed = 0, VIdx = None):
    """
    This function spreads points evenly over the surface of a mesh. It uses the surface that is rendered, so call it after the subdivision

    Inputs
    mesh: bpy.object of the mesh
    numPoints: number of points (10000 points take a few seconds, twice as many points take four times as long)
    seed: an integer. The same seed gives the same points
    VIdx: list of vertex indices, to put the points only on the faces that have all their corners in this list. None uses the whole surface

    Outputs
    points: bpy.object of the points, for setMat_pointCloud, setPointColors and setPointScalars. It is a child of the mesh, so it moves with the mesh
    """
    numPoints = int(numPoints)
    if numPoints < 1:
        raise ValueError('Error in "createSurfacePoints": numPoints must be at least 1')
    V, _, T = renderedSurface(mesh, VIdx)
    A, B, C = V[T[:,0]], V[T[:,1]], V[T[:,2]]
    area = np.linalg.norm(np.cross(B - A, C - A), axis = 1) / 2
    if area.sum() == 0:
        raise ValueError('Error in "createSurfacePoints": there are no faces')

    # random candidates on the triangles, their number is proportional to the area
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(T), size = 10 * numPoints + 1000, p = area / area.sum())
    r = np.sqrt(rng.random((len(idx), 1)))
    s = rng.random((len(idx), 1))
    P = (1 - r) * A[idx] + r * (1 - s) * B[idx] + r * s * C[idx]
    P = P.astype(np.float32) # faster

    # squared distance from each candidate to the closest chosen point. If the surface is open, its border
    # works like a mirror: start with the distance to the mirror image. Otherwise the points line up on the border
    dist = np.full(len(P), np.inf, dtype = np.float32)
    border = borderSamples(V, T, 0.2 * np.sqrt(area.sum() / numPoints))
    if len(border) > 0:
        tree = KDTree(len(border))
        for ii in range(len(border)):
            tree.insert(border[ii], ii)
        tree.balance()
        dist = np.array([(2 * tree.find(p)[2])**2 for p in P], dtype = np.float32)

    # farthest point sampling: always choose the candidate that is farthest from the chosen points
    chosen = np.zeros(numPoints, dtype = int)
    for ii in range(numPoints):
        chosen[ii] = np.argmax(dist)
        D = P - P[chosen[ii]]
        dist = np.minimum(dist, np.einsum('ij,ij->i', D, D))

    data = bpy.data.meshes.new('surface points')
    data.from_pydata(P[chosen], [], [])
    points = bpy.data.objects.new('surface points', data)
    points.parent = mesh
    points.matrix_parent_inverse = mesh.matrix_world.inverted() # keeps the points where they are
    bpy.context.scene.collection.objects.link(points)
    bpy.context.view_layer.update()
    return points

def renderedSurface(mesh, VIdx = None):
    # vertex locations, vertex normals (both in world space) and triangles of a mesh as it is rendered, with its modifiers
    # VIdx keeps only the faces that have all their corners in this list
    # Python can only evaluate what the 3D view shows, so give the render settings to a copy of the object
    obj = mesh.copy()
    obj.hide_viewport = False
    for modifier in obj.modifiers:
        modifier.show_viewport = modifier.show_render
        if modifier.type in ['SUBSURF', 'MULTIRES']:
            modifier.levels = modifier.render_levels
    if VIdx is not None:
        obj.data = mesh.data.copy() # the vertex group is only for this copy
        group = obj.vertex_groups.new(name = 'part')
        group.add(np.asarray(VIdx, dtype = int).ravel().tolist(), 1, 'REPLACE')
        modifier = obj.modifiers.new('part', 'MASK')
        modifier.vertex_group = group.name
        modifier.threshold = 0.999 # a subdivision interpolates the numbers of the group
    bpy.context.scene.collection.objects.link(obj)
    objEval = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = objEval.to_mesh()
    V = np.empty((len(data.vertices), 3), dtype = np.float32)
    N = np.empty((len(data.vertices), 3), dtype = np.float32)
    T = np.empty((len(data.loop_triangles), 3), dtype = np.int32)
    data.vertices.foreach_get('co', V.ravel())
    data.vertex_normals.foreach_get('vector', N.ravel())
    data.loop_triangles.foreach_get('vertices', T.ravel())
    M = np.array(objEval.matrix_world)
    dataCopy = obj.data
    bpy.data.objects.remove(obj)
    if VIdx is not None:
        bpy.data.meshes.remove(dataCopy)

    V = V @ M[:3,:3].T + M[:3,3]
    N = N @ np.linalg.inv(M[:3,:3]) # the inverse transpose, which is also right if the scale is not uniform
    N = N / np.linalg.norm(N, axis = 1, keepdims = True)
    return V, N, T

def borderSamples(V, T, step):
    # points on the border of an open surface, at most "step" apart (an empty list if the surface is closed)
    # vertices at the same location count as one vertex
    _, first, same = np.unique((V / np.ptp(V, axis = 0).max()).round(5), axis = 0, return_index = True, return_inverse = True)
    E = np.sort(first[same][T][:, [0,1, 1,2, 2,0]].reshape(-1,2), axis = 1)
    E = E[E[:,0] != E[:,1]]
    # an edge on the border belongs to only one triangle
    _, first, count = np.unique(E[:,0] * len(V) + E[:,1], return_index = True, return_counts = True)
    samples = []
    for a, b in V[E[first[count == 1]]]:
        t = np.linspace(0, 1, int(np.linalg.norm(b - a) / step) + 2)
        samples.extend(a + t[:,None] * (b - a))
    return samples
