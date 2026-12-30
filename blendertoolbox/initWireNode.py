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

def initWireNode(tree, mesh, thickness):
    """
    This function adds nodes to a material that find the edges of the mesh. The wireframe node of blender only knows triangles, so it also draws lines inside the faces with more than three corners. These lines are gone in the rendering, but you still see them in the 3D view of blender

    Inputs
    tree: node tree of the material
    mesh: bpy.object of the mesh. If you give the material to another mesh, the lines inside the faces are not gone there
    thickness: thickness of the edges in world units

    Outputs
    WIRE: node with the output 1 on the edges and 0 everywhere else
    """
    group = bpy.data.node_groups.get('Edge Distance') or edgeDistanceNodes()
    for obj in bpy.data.objects:
        if obj.data == mesh.data: # objects that share the mesh also share its material
            modifier = obj.modifiers.get('Edge Distance') or obj.modifiers.new('Edge Distance', 'NODES')
            modifier.node_group = group
            modifier.use_pin_to_last = True # it needs the final mesh, so later modifiers (subdivision) must come before it
            modifier.show_viewport = False # otherwise blender computes the subdivision twice, for the 3D view and for the rendering

    # the smallest of the four distances is the distance to the closest edge
    ATT = tree.nodes.new('ShaderNodeAttribute')
    ATT.attribute_name = 'edge distance'
    ATT.location = (-1000, 400)
    SEP = tree.nodes.new('ShaderNodeSeparateColor')
    SEP.location = (-800, 400)
    tree.links.new(ATT.outputs['Color'], SEP.inputs['Color'])
    closest = ATT.outputs['Alpha']
    for ii, color in enumerate(['Red', 'Green', 'Blue']):
        MIN = tree.nodes.new('ShaderNodeMath')
        MIN.operation = 'MINIMUM'
        MIN.location = (-600 + 200 * ii, 400)
        tree.links.new(closest, MIN.inputs[0])
        tree.links.new(SEP.outputs[color], MIN.inputs[1])
        closest = MIN.outputs[0]
    LINE = tree.nodes.new('ShaderNodeMath')
    LINE.label = 'half of the edge thickness'
    LINE.operation = 'LESS_THAN'
    LINE.inputs[1].default_value = thickness / 2 # the face on the other side of the edge draws the other half
    LINE.location = (0, 400)
    tree.links.new(closest, LINE.inputs[0])

    # use the wireframe node of blender where the mesh has no distances (all four are 0)
    KNOWN = tree.nodes.new('ShaderNodeMath')
    KNOWN.operation = 'GREATER_THAN'
    KNOWN.inputs[1].default_value = 0
    KNOWN.location = (0, 600)
    tree.links.new(ATT.outputs['Factor'], KNOWN.inputs[0])
    TRI = tree.nodes.new('ShaderNodeWireframe')
    TRI.inputs['Size'].default_value = thickness
    TRI.location = (0, 750)
    WIRE = tree.nodes.new('ShaderNodeMix')
    WIRE.location = (200, 400)
    tree.links.new(KNOWN.outputs[0], WIRE.inputs['Factor'])
    tree.links.new(TRI.outputs[0], WIRE.inputs['A'])
    tree.links.new(LINE.outputs[0], WIRE.inputs['B'])
    return WIRE

def edgeDistanceNodes():
    # geometry nodes that store at each corner of a face its distance to the (up to four) closest edges of this face
    tree = bpy.data.node_groups.new('Edge Distance', 'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')

    def add(nodeType, *inputs, **settings):
        # add a node, set its properties, and link or set its inputs
        node = tree.nodes.new(nodeType)
        node.location = (200 * (len(tree.nodes) // 8), -200 * (len(tree.nodes) % 8))
        for name, value in settings.items():
            setattr(node, name, value)
        for socket, value in zip([socket for socket in node.inputs if socket.enabled], inputs):
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return node.outputs

    P = add('GeometryNodeInputPosition')[0]
    at = lambda vertex: add('GeometryNodeFieldAtIndex', P, vertex, data_type='FLOAT_VECTOR', domain='POINT')[0]
    minus = lambda a, b: add('ShaderNodeVectorMath', a, b, operation='SUBTRACT')[0]
    cross = lambda a, b: add('ShaderNodeVectorMath', a, b, operation='CROSS_PRODUCT')[0]
    dot = lambda a, b: add('ShaderNodeVectorMath', a, b, operation='DOT_PRODUCT')['Value']
    norm = lambda a: add('ShaderNodeVectorMath', a, operation='LENGTH')['Value']

    # the faces with more than four corners are split, so remember at each corner its vertex and the next and the previous vertex
    geometry = add('NodeGroupInput')[0]
    vertex = {}
    for name, offset in (('vertex', 0), ('next vertex', 1), ('previous vertex', -1)):
        vertex[name] = add('GeometryNodeVertexOfCorner', add('GeometryNodeOffsetCornerInFace', None, offset)[0])[0]
        geometry = add('GeometryNodeStoreNamedAttribute', geometry, True, name, vertex[name], data_type='INT', domain='CORNER')[0]
    numCorners = add('GeometryNodeInputMeshFaceNeighbors')['Vertex Count']
    isLarge = add('FunctionNodeCompare', numCorners, 4, data_type='INT', operation='GREATER_THAN')[0]
    geometry = add('GeometryNodeStoreNamedAttribute', geometry, True, 'large face', isLarge, data_type='BOOLEAN', domain='FACE')[0]
    isLarge = add('GeometryNodeInputNamedAttribute', 'large face', data_type='BOOLEAN')[0]

    # connect the middle of these faces with their corners. Then each new face has two of the corners, and the lines there belong to four edges
    # if the middle does not see all edges (for example in a face like a U), make triangles before
    middle = add('GeometryNodeFieldOnDomain', P, data_type='FLOAT_VECTOR', domain='FACE')[0]
    normal = add('GeometryNodeFieldOnDomain', add('GeometryNodeInputNormal')[0], data_type='FLOAT_VECTOR', domain='FACE')[0]
    side = dot(cross(minus(P, middle), minus(at(vertex['next vertex']), middle)), normal)
    seesEdge = add('FunctionNodeCompare', side, 0.0, data_type='FLOAT', operation='GREATER_THAN')[0]
    seesAll = add('GeometryNodeFieldOnDomain', seesEdge, data_type='BOOLEAN', domain='CORNER')[0]
    geometry = add('GeometryNodeTriangulate', geometry, add('FunctionNodeBooleanMath', isLarge, seesAll, operation='NIMPLY')[0])[0]
    extrude = add('GeometryNodeExtrudeMesh', geometry, isLarge, (0, 0, 0), 0.0, True, mode='FACES')
    geometry = add('GeometryNodeScaleElements', extrude['Mesh'], extrude['Top'], 0.0, domain='FACE')[0]
    geometry = add('GeometryNodeDeleteGeometry', geometry, extrude['Top'], domain='FACE')[0]
    isNew = extrude['Side']

    # distances to the edges before and after the first and the third corner: these are all edges of a triangle or a quad
    toWorld = add('GeometryNodeObjectInfo', add('GeometryNodeSelfObject')[0])['Transform']
    face = add('GeometryNodeFaceOfCorner')['Face Index']
    corners = [add('GeometryNodeCornersOfFace', face, 0, ii)[0] for ii in (0, 2)]
    ends = {}
    for name in vertex:
        stored = add('GeometryNodeInputNamedAttribute', name, data_type='INT')[0]
        ends[name] = [add('GeometryNodeFieldAtIndex', stored, corner, data_type='INT', domain='CORNER')[0] for corner in corners]
    distances = []
    for ii in range(2):
        A = at(ends['vertex'][ii])
        toP = add('FunctionNodeTransformDirection', minus(P, A), toWorld)[0]
        for name in ('next vertex', 'previous vertex'):
            edge = add('FunctionNodeTransformDirection', minus(at(ends[name][ii]), A), toWorld)[0]
            length = norm(edge)
            distance = add('ShaderNodeMath', norm(cross(edge, toP)), length, operation='DIVIDE')[0]
            # this is the distance to an endless line. If the edge is not a side of the new face, it must end at A
            isOther = add('FunctionNodeCompare', ends[name][ii], ends['vertex'][1 - ii], data_type='INT', operation='NOT_EQUAL')[0]
            isBehind = add('FunctionNodeCompare', dot(edge, toP), 0.0, data_type='FLOAT', operation='LESS_THAN')[0]
            isBehind = add('FunctionNodeBooleanMath', add('FunctionNodeBooleanMath', isNew, isOther, operation='AND')[0], isBehind, operation='AND')[0]
            distance = add('GeometryNodeSwitch', isBehind, distance, norm(toP), input_type='FLOAT')[0]
            distances.append(add('GeometryNodeSwitch', length, 1e10, distance, input_type='FLOAT')[0]) # no line for an edge without length
    color = add('FunctionNodeCombineColor', *distances)[0]
    geometry = add('GeometryNodeStoreNamedAttribute', geometry, True, 'edge distance', color, data_type='FLOAT_COLOR', domain='CORNER')[0]
    add('NodeGroupOutput', geometry)
    return tree
