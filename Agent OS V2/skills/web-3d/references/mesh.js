'use strict';

// This fixture reader accepts packed Hinge geometry, never external glTF URIs.
function readMesh(doc) {
  const bad = () => { throw Error('المطلوب ملف Hinge بمخزن glTF المضمّن.'); };
  const prim = doc.meshes[0].primitives[0];
  const buf = doc.buffers[0];
  const prefix = 'data:application/octet-stream;base64,';
  if (doc.asset.version !== '2.0' || doc.buffers.length !== 1 || !buf.uri.startsWith(prefix)) bad();
  const bytes = Uint8Array.from(atob(buf.uri.slice(prefix.length)), c => c.charCodeAt(0));
  if (buf.byteLength !== bytes.length || bytes.length !== 504) bad();
  function view(id, type, componentType, count, width, ArrayType) {
    const a = doc.accessors[id], v = doc.bufferViews[a.bufferView];
    if (a.type !== type || a.componentType !== componentType || a.count !== count || a.sparse ||
        (a.byteOffset ?? 0) !== 0 || v.byteStride || v.buffer !== 0 ||
        v.byteLength !== count * width * ArrayType.BYTES_PER_ELEMENT) bad();
    return new ArrayType(bytes.buffer, v.byteOffset ?? 0, count * width);
  }
  const positions = view(prim.attributes.POSITION, 'VEC3', 5126, 6, 3, Float32Array);
  const indices = view(prim.indices, 'SCALAR', 5123, 12, 1, Uint16Array);
  const rgba = doc.materials[prim.material].pbrMetallicRoughness.baseColorFactor;
  if (!positions.every(Number.isFinite) || !indices.every(i => i < 6) || rgba.length !== 4 ||
      !rgba.every(c => Number.isFinite(c) && c >= 0 && c <= 1) || rgba[3] !== 1) bad();
  const color = rgba.slice(0, 3).map(c => c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1/2.4) - 0.055);
  return {positions, indices, color};
}

if (typeof module !== 'undefined' && require.main === module) {
  const fs = require('node:fs');
  const file = process.argv[2];
  if (!file || fs.statSync(file).size > 8192) throw Error('اختر ملف Hinge لا يتجاوز 8 KiB.');
  const {positions, indices, color} = readMesh(JSON.parse(fs.readFileSync(file, 'utf8')));
  if (indices.length !== 12 || positions.byteLength + indices.byteLength !== 96 ||
      color.map(c => Math.round(c * 255)).join(',') !== '225,160,64') throw Error('اختلفت هندسة العرض أو لونه.');
  console.log(`4 triangles; 96 geometry bytes; sRGB 225,160,64; file ${fs.statSync(file).size} bytes. WebGL not exercised.`);
}
