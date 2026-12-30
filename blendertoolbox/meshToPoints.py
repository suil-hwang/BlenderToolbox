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
from mathutils import Matrix

def meshToPoints(mesh, ptSize, mat):
    """
    This function draws a ball at each vertex of a mesh, with a modifier (geometry nodes). A second call replaces the balls of the first one

    Inputs
    mesh: bpy.object of the mesh
    ptSize: radius of the balls (before the scale of the mesh)
    mat: material of the balls
    """
    # three different scales would also stretch the balls: scale the vertices instead, and keep only the mean scale
    scale = mesh.scale[:]
    mean = sum(abs(s) for s in scale) / 3
    if len(set(scale)) > 1:
        mesh.data.transform(Matrix.Diagonal([s / mean for s in scale] + [1]))
        mesh.scale = (mean, mean, mean)

    for modifier in list(mesh.modifiers):
        if modifier.type == 'NODES' and modifier.node_group and modifier.node_group.name.startswith('Point Cloud'):
            mesh.modifiers.remove(modifier)
    tree = bpy.data.node_groups.new('Point Cloud', 'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    mesh.modifiers.new('GeometryNodes', 'NODES').node_group = tree

    IN = tree.nodes.new('NodeGroupInput')
    IN.location.x -= 400
    MESH2POINT = tree.nodes.new('GeometryNodeMeshToPoints')
    MESH2POINT.location.x -= 200
    MESH2POINT.inputs['Radius'].default_value = ptSize
    MATERIAL = tree.nodes.new('GeometryNodeSetMaterial')
    MATERIAL.inputs['Material'].default_value = mat
    OUT = tree.nodes.new('NodeGroupOutput')
    OUT.location.x += 200
    tree.links.new(IN.outputs['Geometry'], MESH2POINT.inputs['Mesh'])
    tree.links.new(MESH2POINT.outputs['Points'], MATERIAL.inputs['Geometry'])
    tree.links.new(MATERIAL.outputs['Geometry'], OUT.inputs['Geometry'])
