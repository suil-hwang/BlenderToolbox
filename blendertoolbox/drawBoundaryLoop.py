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
import bmesh
import numpy as np
from . initColorNode import initColorNode

def drawBoundaryLoop(mesh, r, bdColor, subdivision = 2):
    bpy.context.view_layer.update() # otherwise matrix_world is out of date if the mesh was just moved
    nV = len(mesh.data.vertices)
    V = np.zeros((nV, 3), dtype = float)
    for ii in range(nV):
        V[ii,:] = mesh.matrix_world @ mesh.data.vertices[ii].co

    # the boundary edges are the edges of exactly one face
    halfE = np.array([key for face in mesh.data.polygons for key in face.edge_keys], dtype = int).reshape(-1, 2)
    E, counts = np.unique(halfE, return_counts=True, axis = 0)
    bEIdx = np.where(counts == 1)[0]
    bE = E[bEIdx,:]
    if len(bE) == 0:
        raise ValueError('Error in "drawBoundaryLoop": the mesh has no boundary')

    # Create bmesh 
    bdMesh = bpy.data.meshes.new('boundary') 
    bdObj = bpy.data.objects.new('objBoundary', bdMesh) 
    bpy.context.scene.collection.objects.link(bdObj)
    bm = bmesh.new()  
    bm.from_mesh(bdMesh) 

    unibE, idx = np.unique(bE,  return_inverse=True)
    bE_new = np.reshape(idx, (int(len(idx.flatten())/2), 2)) # credit to Sidhanth Holalkere (sholalkere) for pointing out the fix!

    # add vertices
    VList =  []
    for ii  in range(len(unibE)):
        v = bm.verts.new( V[unibE[ii],:] )
        VList.append(v)
    
    # addedges
    for ii in range(bE_new.shape[0]):
        v1 = VList[bE_new[ii,0]]
        v2 = VList[bE_new[ii,1]]
        bm.edges.new((v1, v2))
    
    # update bmesh
    bm.to_mesh(bdMesh)
    bm.free()

    # turn it into a curve
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = bdObj
    bdObj.select_set(state=True)
    bpy.ops.object.convert(target='CURVE')

    # # subdivision
    level = subdivision
    bpy.context.view_layer.objects.active = bdObj
    modifier = bdObj.modifiers.new('Subdivision', 'SUBSURF')
    modifier.render_levels = level
    modifier.levels = level 
    bdObj.data.bevel_depth = r

    # add material
    mat = bpy.data.materials.new('MeshMaterial')
    bdObj.data.materials.append(mat)
    bdObj.active_material = mat
    tree = mat.node_tree

    # init color node
    BCNode = initColorNode(tree, bdColor)

    # set principled BSDF
    tree.nodes["Principled BSDF"].inputs['Roughness'].default_value = 0.7
    tree.links.new(BCNode.outputs['Color'], tree.nodes['Principled BSDF'].inputs['Base Color'])

    return bdObj