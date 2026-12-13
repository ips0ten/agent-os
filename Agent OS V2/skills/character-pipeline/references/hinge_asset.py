"""قياس عينة Hinge المضمّنة فقط. لا يشغّل مستوردًا أو ملف مشهد."""
import base64
import json
import math
from pathlib import Path
import struct

ASSET = Path(__file__).with_name('hinge.gltf')


def sample(seconds):
    doc = json.loads(ASSET.read_bytes())
    buf, = doc['buffers']
    prefix = 'data:application/octet-stream;base64,'
    assert buf['uri'].startswith(prefix)
    raw = base64.b64decode(buf['uri'][len(prefix):], validate=True)
    assert len(raw) == buf['byteLength'] == 504

    def unpack(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        assert v['buffer'] == 0 and 'byteStride' not in v and a.get('byteOffset', 0) == 0
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        code = {5121: 'B', 5123: 'H', 5126: 'f'}[a['componentType']]
        fmt = '<' + code * width
        start, size = v.get('byteOffset', 0), v['byteLength']
        assert size == a['count'] * struct.calcsize(fmt) and 0 <= start <= len(raw) - size
        return list(struct.iter_unpack(fmt, raw[start:start + size]))

    nodes = doc['nodes']
    root, figure = doc['scenes'][doc['scene']]['nodes']
    elbow, = nodes[root]['children']
    skin = doc['skins'][nodes[figure]['skin']]
    assert skin['skeleton'] == root and skin['joints'] == [root, elbow]
    assert nodes[elbow]['translation'] == [0, 1, 0]
    bind = unpack(skin['inverseBindMatrices'])
    identity = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
    assert bind == [identity, identity[:13] + (-1, 0, 1)]
    prim, = doc['meshes'][nodes[figure]['mesh']]['primitives']
    attrs = prim['attributes']
    points, normals, uv, joints, weights = [unpack(attrs[k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0')]
    assert len(points) == len(normals) == len(uv) == len(joints) == len(weights) == 6
    assert normals == [(0, 0, 1)] * 6 and all(0 <= n <= 1 for pair in uv for n in pair)
    assert all(z == 0 for x, y, z in points) and (min(y for x, y, z in points), max(y for x, y, z in points)) == (0, 2)
    indices = [i for i, in unpack(prim['indices'])]
    assert len(indices) == 12 and set(indices) == set(range(6))
    anim, = doc['animations']
    channel, = anim['channels']
    assert channel['target'] == {'node': elbow, 'path': 'rotation'}
    track = anim['samplers'][channel['sampler']]
    assert track['interpolation'] == 'LINEAR' and unpack(track['input']) == [(0,), (1,)] and 0 <= seconds <= 1
    start, end = unpack(track['output'])
    assert start == (0, 0, 0, 1) and end[:2] == (0, 0) and math.isclose(math.hypot(*end), 1, abs_tol=1e-6)
    angle = seconds * 2 * math.atan2(end[2], end[3])
    c, s = math.cos(angle), math.sin(angle)
    pose = []
    for (x, y, _), ids, ws in zip(points, joints, weights):
        assert all(0 <= j < 2 for j in ids) and min(ws) >= 0 and math.isclose(sum(ws), 1)
        w = sum(weight for joint, weight in zip(ids, ws) if joint == 1)
        pose.append(((1-w)*x + w*(c*x-s*(y-1)), (1-w)*y + w*(1+s*x+c*(y-1))))
    material = doc['materials'][prim['material']]['pbrMetallicRoughness']['baseColorFactor']
    return pose, indices, material


if __name__ == '__main__':
    for t, expected in [(0, (.25, 2)), (.5, (-.75/math.sqrt(2), 1+1.25/math.sqrt(2))), (1, (-1, 1.25))]:
        pose, _, _ = sample(t)
        assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(pose[5], expected))
        assert pose[:2] == [(-.25, 0), (.25, 0)]
        print(f'{t:g} s: root fixed; tip = {pose[5]} m')
    print('6 vertices, 4 triangles, 2 joints; normalized weights and bind matrices checked.')
