'use strict';
const el = id => document.getElementById(id);
const canvas = el('scene'), picker = el('asset'), angle = el('angle');
const closeButton = el('close'), poster = el('poster'), statusLine = el('status');
let active = null;

function closeScene(reason) {
  if (active) {
    const {gl, buffers, program} = active;
    if (!gl.isContextLost()) {
      gl.useProgram(null);
      for (const buffer of buffers) gl.deleteBuffer(buffer);
      gl.deleteProgram(program);
    }
    active = null;
  }
  picker.value = '';
  angle.disabled = closeButton.disabled = canvas.hidden = true;
  poster.hidden = false;
  statusLine.textContent = reason;
}

function draw() {
  if (!active) return;
  const {gl, rotation, triangles, size} = active;
  gl.uniform1f(rotation, Number(angle.value) * Math.PI / 180);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.drawElements(gl.TRIANGLES, triangles * 3, gl.UNSIGNED_SHORT, 0);
  if (gl.getError() !== gl.NO_ERROR) throw Error('تعذّر رسم الشبكة.');
  active.draws++;
  statusLine.textContent = `الملف: ${size} بايت. المثلثات: ${triangles}. نداءات الرسم: ${active.draws}.`;
}

function show(mesh, size) {
  const gl = canvas.getContext('webgl', {alpha: false, depth: false});
  if (!gl || gl.isContextLost()) throw Error('WebGL غير متاح.');
  const program = gl.createProgram();
  if (!program) throw Error('تعذّر إنشاء برنامج الرسم.');
  active = {gl, program, buffers: [], size, triangles: mesh.indices.length / 3, draws: 0};
  function attach(type, text) {
    const shader = gl.createShader(type);
    if (!shader) throw Error('تعذّر إنشاء التظليل.');
    try {
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error('تعذّر تجميع التظليل.');
      gl.attachShader(program, shader);
    } finally {
      gl.deleteShader(shader);
    }
  }
  attach(gl.VERTEX_SHADER, `attribute vec3 pos; uniform float angle;
    void main(){vec2 p=pos.xy-vec2(0.,1.); float c=cos(angle),s=sin(angle);
    gl_Position=vec4(0.8*mat2(c,s,-s,c)*p,pos.z,1.);}`);
  attach(gl.FRAGMENT_SHADER, `precision mediump float; uniform vec3 color;
    void main(){gl_FragColor=vec4(color,1.);}`);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error('تعذّر ربط التظليل.');
  gl.useProgram(program);
  function upload(target, data) {
    const buffer = gl.createBuffer();
    if (!buffer) throw Error('تعذّر حجز مخزن الرسم.');
    active.buffers.push(buffer);
    gl.bindBuffer(target, buffer);
    gl.bufferData(target, data, gl.STATIC_DRAW);
  }
  upload(gl.ARRAY_BUFFER, mesh.positions);
  const pos = gl.getAttribLocation(program, 'pos');
  gl.enableVertexAttribArray(pos);
  gl.vertexAttribPointer(pos, 3, gl.FLOAT, false, 0, 0);
  upload(gl.ELEMENT_ARRAY_BUFFER, mesh.indices);
  active.rotation = gl.getUniformLocation(program, 'angle');
  gl.uniform3fv(gl.getUniformLocation(program, 'color'), mesh.color);
  gl.clearColor(24/255, 32/255, 48/255, 1);
  angle.value = '0';
  draw();
  angle.disabled = closeButton.disabled = canvas.hidden = false;
  poster.hidden = true;
}

let selection = 0;
picker.onchange = async () => {
  const file = picker.files[0];
  if (!file) return;
  const current = ++selection;
  closeScene('قراءة الملف المحلي…');
  try {
    if (file.size > 8192) throw Error('تجاوز الملف ميزانية العينة: 8 KiB.');
    const text = await file.text();
    if (current !== selection) return;
    show(readMesh(JSON.parse(text)), file.size);
  } catch (error) {
    if (current === selection) closeScene(`لم يُعرض الأصل: ${error.message}`);
  }
};
angle.oninput = () => { try { draw(); } catch (error) { closeScene(error.message); } };
closeButton.onclick = () => closeScene('أُغلِق المشهد. الصورة البديلة في وضع الثني.');
canvas.addEventListener('webglcontextlost', event => {
  event.preventDefault();
  ++selection;
  closeScene('فُقد سياق WebGL. أعد اختيار الملف بعد استرداد السياق.');
});
window.addEventListener('pagehide', () => { ++selection; closeScene('الصورة البديلة في وضع الثني.'); });
