// VAULT, the film. One continuous macro flight over a bank vault door, on ONE uncut voice take:
// "They locked the skill in a vault. Three numbers. Watch the dial... There... There... Got it. I'm in. No Blender. Just Claude Code.
//  Comment the three numbers. I'll send you the skill."
// THE GAME: the dial rests three times in the whole film, each time on one digit that the voice never says. Those three digits are the
// comment keyword. So: the dial is already spinning on frame 0 and spins again after the lock gives (no fourth rest), no other numeral exists
// anywhere in this world, and nothing keeps a found digit on screen after its stop.
// Camera and sound grammar = the flight deck film's (snap, hold, snap; the same drift constants).
import { F, END } from './tlv.js';

export const build = (K) => make(K);
export function make(K, OPT = {}) {
  const { THREE, RoundedBoxGeometry, D2R, clamp, lerp, seg, smooth, spring, hash, std, mesh, canvasTex, pointLight, makeEnv, scene, FPS } = K;
  const G = new THREE.Group(); scene.add(G);
  const IVORY = '#F4EBD6', REDL = '#FF4A36', GREEN = '#7DF0A0', AMBER = '#FFB34D', GOLD = '#FFD98A';
  const col = (hex, k = 1) => new THREE.Color(hex).multiplyScalar(k);
  const SNAP = (t) => Math.floor(t * FPS + 1e-6) / FPS, T = (k) => SNAP(F(k));
  const CODE = OPT.code || [2, 0, 4];      // YOUR three digits (a sample: pick your own). The ONLY place they are written; every dial angle is derived from them

  const envMap = makeEnv([
    [7, 3.5, [2.0, 2.2, 2.5], [-4, 5, 5]],        // cool softbox, upper left front
    [3, 1.4, [1.2, 0.75, 0.3], [5, -2.5, 4]],     // warm, low right
    [0.8, 5, [1.5, 1.9, 2.2], [6, 1, 3]],
    [5, 0.7, [1.0, 0.7, 0.35], [0, 6, 3]],        // warm strip from above
    [0.5, 4, [1.8, 2.0, 2.3], [-3, 2, 7]],
  ]);
  const M = {
    steel: std(0x5f6a71, 0.95, 0.50), steelD: std(0x2a3035, 0.9, 0.50), steelL: std(0x8d999f, 1, 0.38),
    brass: std(0xb08d4a, 1, 0.36), chrome: std(0xcfd8dd, 1, 0.24), enamel: std(0x0b0d0f, 0.25, 0.32), dark: std(0x050607, 0, 1),
    wall: std(0x171b1e, 0.35, 0.72), gold: std(0xc9a557, 1, 0.42),
  };
  const box = (w, h, d, r, mat, x, y, z, parent = G) => mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat, x, y, z, parent);
  const cylZ = (r, h, mat, x, y, z, parent, seg_ = 48) => mesh(new THREE.CylinderGeometry(r, r, h, seg_).rotateX(Math.PI / 2), mat, x, y, z, parent);      // a cylinder whose axis is z

  // ---- lettering: white-on-black text as a lit, engraved word (lights on its spoken word). No numerals are ever passed in here.
  const CAP = 0.55;      // cap height as a share of the text plane's height
  function txt(s, o = {}) {
    const fs = 220, font = `${fs}px ${o.font || 'DINC'}`, sp = fs * (o.track ?? 0.08), c = document.createElement('canvas'), g0 = c.getContext('2d'); g0.font = font;
    const w = Math.ceil([...s].reduce((a, ch) => a + g0.measureText(ch).width + sp, 0)) + 40; c.width = w; c.height = 280;
    const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, w, 280); g.font = font; g.fillStyle = '#fff'; g.textBaseline = 'alphabetic';
    let x = 20 + sp / 2; for (const ch of s) { g.fillText(ch, x, 217); x += g.measureText(ch).width + sp; }
    return { tex: canvasTex(c), aspect: w / 280 };
  }
  function word(parent, s, x, y, z, cap, hex, o = {}) {      // cap = the letters' cap height in world units
    const { tex, aspect } = txt(s, o), h = cap / CAP;
    const m = new THREE.MeshStandardMaterial({ map: tex, alphaMap: tex, transparent: true, depthWrite: false, color: col(hex, o.dim ?? 0.55), emissiveMap: tex, emissive: col(hex), emissiveIntensity: o.e ?? 0.07, roughness: 0.6, metalness: 0 });
    const me = mesh(new THREE.PlaneGeometry(h * aspect, h), m, x, y, z, parent); return { m, w: h * aspect, me, lo: o.e ?? 0.07, hi: o.hi ?? 1.0 };
  }
  function row(parent, items, cx, y, z, cap, gap = 0.6) {      // items: [name, text, colour, options]; gap in cap heights
    const ws = items.map(([n, s, hex, o]) => [n, word(parent, s, 0, y, z, cap, hex, o)]), pad = 40 / 280 * (cap / CAP), tot = ws.reduce((a, [, w]) => a + w.w - 2 * pad, 0) + gap * cap * (ws.length - 1);
    let x = cx - tot / 2; for (const [n, w] of ws) { w.me.position.x = x + (w.w - 2 * pad) / 2; x += w.w - 2 * pad + gap * cap; W[n] = w; }
  }
  const W = {};      // every lit word, by name
  const lit = (t, on, pop = 0.5) => (t < on ? 0 : smooth(seg(t, on, on + 0.04)) * (1 + pop * Math.exp(-(t - on) * 9)));
  const glow = (w, k) => { w.m.emissiveIntensity = lerp(w.lo, w.hi, Math.min(k, 1)) + Math.max(0, k - 1) * w.hi; };

  // =====================================================================================
  // times (film seconds)
  // =====================================================================================
  const tS = [T('there1'), SNAP(F('there2') - 0.05), T('got')];      // the three rests: each lands on (or two frames before) its word
  const SPIN = [0, 0.22, 0.20];                                       // how long the dial turns between the rests
  const tDive = SNAP(F('im') - 0.07), tIn = tDive + 0.17, tFence = SNAP(F('in2') + 0.26), tBar = tFence + 0.05;
  const tOutA = T('no') - 0.08, tHandle = tOutA - 0.10, tFlag = tOutA + 0.02, tBars = tOutA, tL3 = [0, 1, 2].map((i) => T('three') + 0.57 + i * 0.12), tDoor0 = T('no') + 0.08, tDoor1 = tDoor0 + 0.78;
  const ENDX = END + (OPT.pinned ? 1.4 : 0), tP0 = SNAP(F('end') + 0.06 + 0.24), tP = tP0 + 0.24;      // with a second line: the bar turns over 0.24 s after the end card lands, and the card holds 1.4 s longer
  const tCase = T('claude'), tCode = T('code'), tCom = T('comment'), tNum = T('the3'), tQ = SNAP(F('numbers2') + 0.16), tIll = T('ill'), tYou = T('you'), tThe = T('the4');

  // =====================================================================================
  // the world: a wall with a round opening, the door on its hinge, the room behind it
  // =====================================================================================
  const RD = 1.6, TH = 0.40, HX = -1.78, DY = 0.52, RN = 0.289, WY = DY + RN;      // door radius, thickness, hinge x; dial centre y; radius of the digits; the reading window's y
  { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); g.fillStyle = '#8a8a8a'; g.fillRect(0, 0, 1024, 1024); g.strokeStyle = '#3c3c3c'; g.lineWidth = 5;
    for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 256, 0); g.lineTo(i * 256, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i * 256); g.lineTo(1024, i * 256); g.stroke(); }
    g.fillStyle = '#b8b8b8'; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (const [dx, dy] of [[22, 22], [234, 22], [22, 234], [234, 234]]) { g.beginPath(); g.arc(i * 256 + dx, j * 256 + dy, 7, 0, 7); g.fill(); }
    const t = canvasTex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(7, 7); const wm = new THREE.MeshStandardMaterial({ color: 0x1b2024, metalness: 0.5, roughness: 0.62, map: t, envMap, envMapIntensity: 0.5 });
    mesh(new THREE.RingGeometry(RD + 0.035, 16, 128), wm, 0, 0, -0.03, G); }
  mesh(new THREE.TorusGeometry(RD + 0.13, 0.10, 20, 128), M.steelD, 0, 0, -0.02, G);                                    // the frame round the opening
  mesh(new THREE.CylinderGeometry(RD + 0.035, RD + 0.035, 1.1, 128, 1, true).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x4a5258, metalness: 0.9, roughness: 0.45, side: THREE.BackSide }), 0, 0, -0.58, G);      // the reveal of the doorway
  for (const sy of [-0.85, 0.85]) mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.42, 32), M.steelD, HX - 0.02, sy, 0.02, G);                 // two hinge barrels

  // the room behind: walls of deposit boxes, a pedestal, the case
  const ROOM = new THREE.Group(); G.add(ROOM);
  { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); g.fillStyle = '#6b6252'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const x = i * 128, y = j * 128; g.fillStyle = '#8e8470'; g.beginPath(); g.roundRect(x + 8, y + 8, 112, 112, 8); g.fill(); g.strokeStyle = '#3d372c'; g.lineWidth = 3; g.stroke();
      g.fillStyle = '#c9b98a'; g.beginPath(); g.arc(x + 64, y + 52, 9, 0, 7); g.fill(); g.fillStyle = '#2a251d'; g.fillRect(x + 61, y + 50, 6, 16); g.fillStyle = '#b3a37a'; g.fillRect(x + 40, y + 88, 48, 10); }
    const t = canvasTex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5, 3);
    mesh(new THREE.BoxGeometry(6.4, 3.7, 4.4), new THREE.MeshStandardMaterial({ color: 0x9a8e78, metalness: 0.55, roughness: 0.5, map: t, side: THREE.BackSide, envMap, envMapIntensity: 0.35 }), 0, 0.62, -3.33, ROOM); }
  const PZ = -3.1, PF = PZ + 0.36;      // the pedestal's centre and its front face
  box(1.62, 0.95, 0.72, 0.03, M.steelD, 0, -0.755, PZ, ROOM); box(1.70, 0.05, 0.80, 0.015, M.brass, 0, -0.27, PZ, ROOM); box(1.70, 0.05, 0.80, 0.015, M.brass, 0, -1.215, PZ, ROOM);
  box(1.30, 0.36, 0.5, 0.03, M.gold, 0, -0.065, PZ, ROOM);                                                              // the case
  row(ROOM, [['claude', 'CLAUDE', IVORY, { e: 0.04, hi: 0.8, dim: 0.3 }], ['code', 'CODE', IVORY, { e: 0.04, hi: 0.8, dim: 0.3 }]], 0, -0.075, PZ + 0.252, 0.15, 0.55);
  box(1.50, 0.20, 0.02, 0.01, M.enamel, 0, -0.52, PF, ROOM); box(1.50, 0.18, 0.02, 0.01, M.enamel, 0, -0.76, PF, ROOM);
  const B3 = new THREE.Group(); B3.position.set(0, -1.00, PF); ROOM.add(B3); box(1.50, 0.20, 0.02, 0.01, M.enamel, 0, 0, 0, B3);      // the last row is a bar on a pivot: it can turn over to a second line
  const PL = { dim: 0.10, e: 0.03 };      // the end plates: engraved and almost dark until their word lights them
  row(ROOM, [['comment', 'COMMENT', AMBER, PL], ['thenum', 'THE THREE NUMBERS', AMBER, PL]], 0, -0.52, PF + 0.012, 0.082, 0.6);
  W.q = [-0.17, 0, 0.17].map((x) => word(ROOM, '?', x, -0.76, PF + 0.012, 0.085, IVORY, PL));
  row(B3, [['ill', "I'LL SEND", AMBER, PL], ['you', 'YOU', AMBER, PL], ['theskill', 'THE SKILL', AMBER, PL]], 0, 0, 0.012, 0.082, 0.6);
  if (OPT.pinned) { const BK = new THREE.Group(); BK.rotation.x = Math.PI; B3.add(BK); row(BK, [['pin', OPT.pinned, AMBER, PL]], 0, 0, 0.012, 0.082, 0.6); }      // the second line, on the bar's back
  const LROOM = pointLight(ROOM, col('#ffd9a0'), 0, 0, 1.7, -2.6, 9), LROOM2 = pointLight(ROOM, col('#ffe6c0'), 0, 0, 0.3, -4.6, 6), LCASE = pointLight(ROOM, col('#fff0d0'), 0, -0.8, 1.0, PZ + 1.3, 3.4), LDOORWAY = pointLight(G, col('#ffcf8a'), 0, 0.4, 0.2, 0.5, 5);

  // the door: DG turns on the hinge, D0 holds everything in door-centre coordinates
  const DG = new THREE.Group(); DG.position.set(HX, 0, 0); G.add(DG); const D0 = new THREE.Group(); D0.position.set(-HX, 0, 0); DG.add(D0);
  mesh(new THREE.CylinderGeometry(RD, RD, TH, 128, 1, true).rotateX(Math.PI / 2), M.steel, 0, 0, -TH / 2, D0);      // the door's rim
  { const s = new THREE.Shape(); s.absarc(0, 0, RD, 0, Math.PI * 2, false); const h = new THREE.Path(); h.absarc(0, DY, 0.36, 0, Math.PI * 2, true); s.holes.push(h); mesh(new THREE.ShapeGeometry(s, 96), M.steel, 0, 0, 0, D0); }      // its face, with a real opening behind the dial: the camera goes through it
  mesh(new THREE.CircleGeometry(RD, 128).rotateY(Math.PI), M.steelD, 0, 0, -TH, D0);      // its back
  mesh(new THREE.TorusGeometry(RD - 0.07, 0.05, 16, 128), M.steelL, 0, 0, 0.0, D0); mesh(new THREE.TorusGeometry(1.16, 0.018, 12, 128), M.steelD, 0, 0, 0.004, D0);
  const STUDS = []; for (let i = 1; i < 11; i++) { const a = (i * 30 + 15) * D2R; STUDS.push(cylZ(0.052, 0.09, M.steelL, 1.36 * Math.sin(a), 1.36 * Math.cos(a), 0.035, D0, 24)); }

  // the two plates beside the dial, the instruction plate above it
  box(0.66, 0.34, 0.03, 0.012, M.brass, -0.98, DY, 0.012, D0); box(0.62, 0.30, 0.03, 0.01, M.enamel, -0.98, DY, 0.018, D0);
  W.contents = word(D0, 'CONTENTS', -0.98, DY + 0.085, 0.036, 0.034, AMBER, { e: 0.55, hi: 0.55, track: 0.2 }); W.skill = word(D0, 'THE SKILL', -0.98, DY - 0.035, 0.036, 0.088, IVORY, { e: 0.75, hi: 1.25 });
  box(0.66, 0.34, 0.03, 0.012, M.brass, 0.98, DY, 0.012, D0); box(0.62, 0.30, 0.03, 0.01, M.enamel, 0.98, DY, 0.018, D0);
  W.locked = word(D0, 'LOCKED', 0.98, DY, 0.036, 0.088, REDL, { e: 0.6, hi: 1.3 }); W.open = word(D0, 'OPEN', 0.98, DY, 0.036, 0.088, GREEN, { e: 0, hi: 1.2 });
  const LRED = pointLight(D0, col(REDL), 0, 0.98, DY, 0.32, 1.2), LGRN = pointLight(D0, col(GREEN), 0, 0.98, DY, 0.32, 1.2);
  box(0.94, 0.33, 0.03, 0.012, M.brass, 0, 1.275, 0.012, D0); box(0.90, 0.29, 0.03, 0.01, M.enamel, 0, 1.275, 0.018, D0);
  W.three = word(D0, 'THREE NUMBERS', 0, 1.343, 0.036, 0.066, AMBER); W.watch = word(D0, 'WATCH THE DIAL', 0, 1.207, 0.036, 0.066, AMBER);
  const LAMPS = [-0.14, 0, 0.14].map((x) => { cylZ(0.042, 0.03, M.steelD, x, 1.065, 0.015, D0, 24); const m = new THREE.MeshBasicMaterial({ color: 0x000000 }); mesh(new THREE.SphereGeometry(0.027, 20, 14), m, x, 1.065, 0.032, D0); return m; });

  // the dial: a fixed base, a turning number ring with a knob, a fixed reading window at twelve o'clock
  cylZ(0.42, 0.05, M.steelD, 0, DY, 0.02, D0, 96); mesh(new THREE.TorusGeometry(0.40, 0.022, 14, 96), M.brass, 0, DY, 0.045, D0);
  const DIAL = new THREE.Group(); DIAL.position.set(0, DY, 0.05); D0.add(DIAL);
  { const S = 1024, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), R = S / 2; g.fillStyle = '#0c0d0e'; g.beginPath(); g.arc(R, R, R, 0, 7); g.fill();
    g.strokeStyle = '#d8d2c4'; for (let i = 0; i < 50; i++) { const a = i * Math.PI / 25, big = i % 5 === 0; g.lineWidth = big ? 9 : 4; g.beginPath(); g.moveTo(R + Math.sin(a) * (R - 6), R - Math.cos(a) * (R - 6)); g.lineTo(R + Math.sin(a) * (R - (big ? 44 : 28)), R - Math.cos(a) * (R - (big ? 44 : 28))); g.stroke(); }
    g.fillStyle = '#f4ecd8'; g.font = '246px DINC'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    for (let d = 0; d < 10; d++) { g.save(); g.translate(R, R); g.rotate(d * 36 * D2R); g.fillText(String(d), 0, -(RN / 0.37) * R + 86); g.restore(); }      // digit d sits d x 36 degrees clockwise from the top, upright when it is turned up to the window
    const t = canvasTex(c); mesh(new THREE.CircleGeometry(0.37, 128), new THREE.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: col('#ffffff'), emissiveIntensity: 0.07, roughness: 0.55, metalness: 0.1 }), 0, 0, 0.004, DIAL); }
  cylZ(0.185, 0.16, M.chrome, 0, 0, 0.085, DIAL, 64); cylZ(0.17, 0.02, M.steelD, 0, 0, 0.17, DIAL, 64); box(0.022, 0.15, 0.012, 0.004, M.brass, 0, 0.085, 0.182, DIAL);
  for (let i = 0; i < 28; i++) { const a = i * Math.PI * 2 / 28; box(0.016, 0.02, 0.13, 0.004, M.steelL, 0.186 * Math.sin(a), 0.186 * Math.cos(a), 0.085, DIAL).rotation.z = -a; }      // the knurling
  // the window: a brass frame over the digit at the top, a red pointer above it, its own small lamp
  for (const [w, h, x, y] of [[0.185, 0.018, 0, 0.105], [0.185, 0.018, 0, -0.105], [0.018, 0.228, -0.0925, 0], [0.018, 0.228, 0.0925, 0]]) box(w, h, 0.03, 0.006, M.brass, x, WY + y, 0.075, D0);
  { const s = new THREE.Shape(); s.moveTo(-0.034, 0.055); s.lineTo(0.034, 0.055); s.lineTo(0, 0); s.closePath(); mesh(new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: col(REDL, 0.8), emissive: col(REDL), emissiveIntensity: 0.30, roughness: 0.5 }), 0, WY + 0.118, 0.06, D0); }
  mesh(new THREE.RingGeometry(0.203, 0.372, 96, 1, (90 + 19) * D2R, (360 - 38) * D2R), new THREE.MeshBasicMaterial({ color: 0x020304, transparent: true, opacity: 0.75, depthWrite: false }), 0, DY, 0.058, D0);      // a smoked guard over every digit but the one in the window
  const LWIN = pointLight(D0, col('#fff3d8'), 0, 0, WY, 0.175, 0.5);      // close over the digit in the window: its neighbours get a fifth of the light

  // the handle and the two locking bars
  const HANDLE = new THREE.Group(); HANDLE.position.set(0, -0.62, 0.06); D0.add(HANDLE);
  cylZ(0.11, 0.2, M.chrome, 0, 0, 0.04, HANDLE, 40); mesh(new THREE.TorusGeometry(0.40, 0.03, 16, 96), M.chrome, 0, 0, 0.1, HANDLE);
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5, sp = mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.40, 16), M.chrome, 0.2 * Math.sin(a), 0.2 * Math.cos(a), 0.1, HANDLE); sp.rotation.z = -a; mesh(new THREE.SphereGeometry(0.05, 20, 14), M.brass, 0.40 * Math.sin(a), 0.40 * Math.cos(a), 0.1, HANDLE); }
  cylZ(0.5, 0.03, M.steelD, 0, -0.62, 0.012, D0, 64);
  const BARS = [-1, 1].map((s) => box(0.52, 0.10, 0.06, 0.02, M.steelL, s * 1.0, -0.62, 0.03, D0)); for (const s of [-1, 1]) box(0.16, 0.2, 0.07, 0.02, M.steelD, s * 1.36, -0.62, 0.03, D0);

  // inside the lock, behind the dial: three wheels on one spindle, a fence over them, the bolt it frees
  const CH = new THREE.Group(); CH.position.set(0, 0, 0); D0.add(CH);
  mesh(new THREE.BoxGeometry(0.92, 0.90, 0.84), new THREE.MeshStandardMaterial({ color: 0x4a3c2b, metalness: 0.6, roughness: 0.55, side: THREE.BackSide }), 0, 0.55, -0.47, CH);
  const WR = 0.17, WYC = 0.46, WZ = -0.55, WHEELS = [];
  { const s = new THREE.Shape(), N = 96, gate = 0.16, depth = 0.055; for (let i = 0; i <= N; i++) { let a = i / N * Math.PI * 2, da = Math.abs(((a + Math.PI) % (Math.PI * 2)) - Math.PI), r = da < gate ? WR - depth : WR; const x = r * Math.sin(a), y = r * Math.cos(a); i ? s.lineTo(x, y) : s.moveTo(x, y); }      // a disc with one square gate at the top
    const h = new THREE.Path(); h.absarc(0, 0, 0.03, 0, Math.PI * 2, true); s.holes.push(h);
    const geo = new THREE.ExtrudeGeometry(s, { depth: 0.06, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2, curveSegments: 24 }).translate(0, 0, -0.03);
    for (const x of [-0.11, 0, 0.11]) { const piv = new THREE.Group(); piv.position.set(x, WYC, WZ); piv.rotation.y = Math.PI / 2; CH.add(piv); WHEELS.push(mesh(geo, M.brass, 0, 0, 0, piv)); } }
  mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.62, 24).rotateZ(Math.PI / 2), M.steelL, 0, WYC, WZ, CH);
  const FENCE = box(0.40, 0.045, 0.05, 0.008, M.steelL, 0, 0, WZ, CH), BOLT = box(0.36, 0.11, 0.11, 0.02, M.chrome, 0, 0.21, WZ, CH); box(0.05, 0.3, 0.05, 0.01, M.steelD, 0.215, 0.6, WZ, CH);
  const LCH = pointLight(CH, col('#ffd7a0'), 0, -0.2, 0.92, -0.2, 1.6);

  // light
  { const key = new THREE.DirectionalLight(col(0xcfe6f2), 0.8); key.position.set(-3, 3.2, 3.0); key.target.position.set(0, 0.2, 0); G.add(key, key.target); }
  { const rim = new THREE.DirectionalLight(col(0xffb34d), 0.32); rim.position.set(4, -2.5, 1.6); rim.target.position.set(0, 0.2, 0); G.add(rim, rim.target); }
  for (const [c, i, x, y, z] of [[0xffe2b8, 0.9, -1.8, 1.7, 2.3], [0xd6ecf5, 0.8, 1.7, 1.4, 2.4], [0xffe2b8, 0.7, 0.6, -1.6, 2.3], [0xd6ecf5, 0.7, -1.5, -1.1, 2.4]]) pointLight(G, col(c), i, x, y, z, 4.5);

  // =====================================================================================
  // the dial's angle, from the digits. Positive = the ring turned counter-clockwise; digit d is at the window when the angle is d x 36 degrees.
  // =====================================================================================
  const A = (d) => d * 36, W0 = 1500, DEC = 0.30;      // W0 = the free spin, degrees a second (fast enough to smear: no digit can be read)
  const P1 = A(CODE[0]) + 720, P2 = P1 + ((A(CODE[1]) - P1) % 360 + 360) % 360 + 360, P3 = P2 - ((P2 - A(CODE[2])) % 360 + 360) % 360 - 360, tFree = tFence + 0.10;      // clockwise in, counter-clockwise, clockwise
  const io = (u) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
  function dialAt(t) {
    if (OPT.dialAt != null) return A(OPT.dialAt);
    if (t < tS[0]) { const tau = tS[0] - t; return P1 + (tau >= DEC ? W0 * (tau - DEC / 2) : W0 * tau * tau / (2 * DEC)); }      // spinning from before frame 0, slowing into the first rest
    if (t < tS[1] - SPIN[1]) return P1 + 0.5 * spring(t, tS[0], 9, 16);
    if (t < tS[1]) return lerp(P1, P2, io((t - tS[1] + SPIN[1]) / SPIN[1]));
    if (t < tS[2] - SPIN[2]) return P2 - 0.5 * spring(t, tS[1], 9, 16);
    if (t < tS[2]) return lerp(P2, P3, io((t - tS[2] + SPIN[2]) / SPIN[2]));
    if (t < tFree) return P3 + 0.5 * spring(t, tS[2], 9, 16);
    const tau = t - tFree; return P3 - (tau >= DEC ? W0 * (tau - DEC / 2) : W0 * tau * tau / (2 * DEC));                              // the lock has given: the dial runs free again, so nothing rests a fourth time
  }
  const dialSpeed = (t) => Math.abs(dialAt(t + 0.004) - dialAt(t - 0.004)) / 0.008;      // degrees a second
  const RESTS = [[tS[0], tS[1] - SPIN[1]], [tS[1], tS[2] - SPIN[2]], [tS[2], tFree]];

  // =====================================================================================
  // camera: the flight deck film's model, unchanged. 'rush' = one accelerating run (the dive into the lock).
  // A pose tagged 'stop' holds its look point still and does not ring: the digit must sit sharp and in one place for its whole hold.
  // poses: [arrive, move, look, azimuth, elevation, distance, roll, kind, dip, tag]
  // =====================================================================================
  const PO = OPT.poses || [
    [-1.0, 0, [-0.30, 0.36, 0.05], -50, 12, 3.9, -14, 'snap', 0],                                    // frame 0: the door from the side, THE SKILL and LOCKED lit, the dial already spinning
    [0.17, 0.17, [-0.70, DY - 0.08, 0.05], -24, 4, 1.30, -6, 'snap', 0, 'crash'],                           // THE SKILL, the dial whirling next to it
    [T('locked') + 0.02, 0.11, [0.98, DY, 0.05], 16, 3, 0.92, 5, 'snap', 0, 'look'],                 // LOCKED, red
    [T('skill') + 0.02, 0.15, [-0.98, DY - 0.01, 0.05], -20, 4, 0.94, -5, 'whip', 0, 'name'],        // THE SKILL
    [T('a') - 0.01, 0.11, [0, DY, 0.1], 12, 8, 0.98, 4, 'snap', 0, 'look'],                          // the dial, a blur
    [T('vault') + 0.02, 0.16, [0, -0.02, 0], -9, 3, 4.6, -2, 'snap', 0, 'out'],                      // back: the whole door
    [T('vault') + 0.42, 0.12, [0.1, -0.5, 0.05], 11, 5, 2.5, 3, 'snap', 0, 'look'],                  // the handle and the bars
    [T('three') + 0.02, 0.14, [0, 1.21, 0.05], -16, 4, 1.02, -4, 'snap', 0, 'name'],                 // THREE NUMBERS, the three lamps count
    [T('three') + 0.52, 0.11, [0, 0.97, 0.05], 12, 6, 0.42, 4, 'snap', 0, 'look'],                    // the three lamps count: one, two, three
    [T('watch') + 0.02, 0.12, [0, 1.22, 0.05], -13, 3, 0.80, -4, 'snap', 0, 'name2'],                // WATCH THE DIAL
    [T('dial') + 0.02, 0.15, [0, DY + 0.07, 0.1], -10, 6, 1.0, -5, 'whip', 0, 'name'],              // the dial
    [T('dial') + 0.48, 0.11, [0, DY + 0.17, 0.1], 14, 4, 0.84, 4, 'snap', 0, 'look'],
    [tS[0], 0.12, [0, WY, 0.06], -7, 2, 0.62, 0, 'snap', 0, 'stop'],                                 // first rest
    [tS[1], 0.12, [0, WY, 0.06], 8, 3, 0.60, 0, 'snap', 0, 'stop'],                                  // second rest
    [tS[2], 0.12, [0, WY, 0.06], -4, -2, 0.58, 0, 'snap', 0, 'stop'],                                // third rest
    [tDive + 0.10, 0.10, [0, WY, -0.25], 0, 0, 0.26, 2, 'rush', 0, 'dive'],                            // nose first through the digit in the window...
    [tIn, 0.07, [0.04, 0.60, WZ], -12, 26, 0.50, 4, 'snap', 0, 'in'],                                // ...into the lock, ONE view: the last wheel turns into line, the fence drops
    [tOutA, 0.18, [0, -0.12, 0], 13, 2, 3.5, -3, 'snap', 0, 'out'],                                  // back outside: bars in, studs in, the handle spinning
    [T('just') + 0.10, 0.48, [0, 0, PZ + 0.25], -12, 6, 1.34, -4, 'whip', 0, 'name'],                 // through the doorway to the case
    [tCode + 0.02, 0.11, [0, 0, PZ + 0.25], 12, 3, 1.16, 3, 'snap', 0, 'name2'],               // CLAUDE CODE
    [tCode + 0.30, 0.12, [0, -0.38, PZ + 0.3], -6, 4, 2.3, -2, 'snap', 0, 'look'],                   // the breath: the case on its pedestal
    [tCom + 0.02, 0.13, [0, -0.70, PF], -12, 2, 1.30, -3, 'snap', 0, 'plate'],                        // COMMENT
    [T('three2') + 0.02, 0.11, [0, -0.76, PF], 22, 4, 1.5, 3, 'snap', 0, 'plate'],                // THE THREE NUMBERS, three question marks
    [tQ + 0.10, 0.10, [0, -0.76, PF], -5, 0, 0.52, -2, 'snap', 0, 'plate'],                             // the three question marks
    [tIll + 0.02, 0.12, [0, -0.98, PF], -10, 5, 1.05, -3, 'snap', 0, 'plate'],                        // I'LL SEND YOU THE SKILL
    [tYou + 0.12, 0.11, [0.04, -1.04, PF], 26, 6, 1.08, 4, 'snap', 0, 'plate'],
    [F('end') + 0.06, 0.17, [0, -0.48, PZ + 0.3], 4, 2, 2.06, 0, 'snap', 0, 'end'],                  // the end card: the case, the three lines under it
  ];
  const still = (P) => P[9] === 'stop', calm = (P) => still(P) || P[9] === 'plate';      // 'plate': the end plates keep their landing ring but not the follow-through, or a line of text slides out of frame during its hold
  const eyeOf = (L, az, el, d) => { const ca = Math.cos(az * D2R), sa = Math.sin(az * D2R), ce = Math.cos(el * D2R), se = Math.sin(el * D2R); return [L[0] + d * sa * ce, L[1] + d * se, L[2] + d * ca * ce]; };
  const EASE = { snap: (u) => 1 - (1 - u) * (1 - u), whip: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2), ease: (u) => u * u * (3 - 2 * u), spin: (u) => u * u * (3 - 2 * u), rush: (u) => Math.pow(u, 1.8) };
  const DIRS = PO.map((P, i) => { if (!i || calm(P) || P[7] === 'ease' || P[7] === 'spin' || P[7] === 'rush' || PO[i - 1][7] === 'rush') return [0, 0]; const dx = P[2][0] - PO[i - 1][2][0], dy = P[2][1] - PO[i - 1][2][1], n = Math.hypot(dx, dy); return n < 0.05 ? [0, 0] : [dx / n, dy / n]; });
  function held(i, t) { const P = PO[i], dt = Math.min(1.2, Math.max(0, t - P[0]) * (OPT.pinned && i === PO.length - 1 ? 0.9 / (ENDX - P[0]) : 1)), k = OPT.poses ? 0 : 1, v = (i === PO.length - 1 ? 0 : 0.36) * Math.min(P[5], 0.9) * dt * k;      // the constants of the flight deck film
    return { L: [P[2][0] + DIRS[i][0] * v, P[2][1] + DIRS[i][1] * v, P[2][2]], az: P[3] - Math.sign(P[3]) * 9 * dt * k, el: P[4] + 2.5 * dt * k, d: P[5] * (1 - 0.09 * dt * k), roll: P[6] * (1 - 0.14 * dt * k) }; }
  const inMove = (t) => PO.some((P, i) => i && P[7] !== 'ease' && t >= P[0] - P[1] - 0.02 && t <= P[0] + 0.03);
  function camAt(t) {
    let j = 0; while (j < PO.length - 1 && t >= PO[j + 1][0] - PO[j + 1][1]) j++;
    let c;
    if (j === 0 || t >= PO[j][0]) c = held(j, t);
    else {
      const P = PO[j], t0 = P[0] - P[1], A_ = held(j - 1, t0), u = clamp((t - t0) / P[1]), p = EASE[P[7]](u);
      c = { L: [0, 1, 2].map((q) => lerp(A_.L[q], P[2][q], p)), az: lerp(A_.az, P[3], p), el: lerp(A_.el, P[4], p), d: lerp(A_.d, P[5], p) - P[8] * Math.sin(Math.PI * p), roll: lerp(A_.roll, P[6], p) + (P[7] === 'spin' ? 360 * p : 0) };
    }
    let { L, az, el, d, roll } = c;
    for (const P of PO) if (P[7] === 'spin' && t >= P[0]) roll += 360;
    for (let i = 1; i < PO.length; i++) { const P = PO[i]; if (t < P[0] || t > P[0] + 0.6 || P[7] === 'ease' || P[7] === 'rush' || still(P)) continue; const s = spring(t, P[0], 5.5, 15), big = P[7] === 'whip' ? 1.7 : 1; roll += 2.4 * big * s * Math.sign(P[6] || 1); az += 1.1 * big * s; d *= 1 - 0.012 * big * s; }
    return { e: eyeOf(L, az, el, d), l: L, roll, d };
  }
  const keys = [];
  for (let i = -48; i <= (ENDX + 0.2) * 240; i++) { const t = i / 240, c = camAt(t); keys.push([t, c.e, c.l, c.roll]); }
  const path = (a, b) => { const o = []; for (let t = a; t <= b + 1e-6; t += 1 / 60) { const c = camAt(t); o.push([+t.toFixed(3), +c.e[0].toFixed(3), +c.e[1].toFixed(3), +c.e[2].toFixed(3)]); } return o; };
  const WKEYS = Object.keys({ they: 0, locked: 0, skill: 0, vault: 0, three: 0, numbers: 0, watch: 0, dial: 0, there1: 0, there2: 0, got: 0, im: 0, in2: 0, no: 0, blender: 0, just: 0, claude: 0, code: 0, comment: 0, the3: 0, three2: 0, numbers2: 0, ill: 0, send: 0, you: 0, the4: 0, skill2: 0 });
  // the dial's ratchet for the sound: stretches where it turns, with its speed (degrees a second) sampled every 1/60 s
  const turning = []; { let a = null; for (let t = 0; t <= ENDX; t += 1 / 60) { const on = dialSpeed(t) > 40; if (on && a === null) a = t; if (!on && a !== null) { turning.push([+a.toFixed(3), +t.toFixed(3)]); a = null; } } if (a !== null) turning.push([+a.toFixed(3), ENDX]); }
  const studT = STUDS.map((_, i) => +(tOutA + 0.02 + i * 0.022).toFixed(3));
  window.__kf = { keys, end: ENDX, moves: PO.slice(1).map((P) => [+(P[0] - P[1]).toFixed(3), +P[0].toFixed(3), P[7], P[9] || '']), words: Object.fromEntries(WKEYS.map((k) => [k, T(k)])),
    ev: { stops: tS, rests: RESTS, turning, speed: (() => { const o = []; for (let t = 0; t <= ENDX; t += 1 / 60) o.push(Math.round(dialSpeed(t))); return o; })(), lamps3: tL3.map((v) => +v.toFixed(3)),
      dive: [tDive, tIn], fence: tFence, bar: tBar, flag: tFlag, bars: tBars, studs: studT, handle: [tHandle, tHandle + 1.1], door: [tDoor0, tDoor1], caseT: tCase, code: tCode, comment: tCom, num: tNum, q: tQ, ill: tIll, you: tYou, the: tThe, pinned: OPT.pinned ? [tP0, tP] : null },
    divePath: path(tDive - 0.02, tIn + 0.06), outPath: path(tOutA - 0.2, tOutA + 0.02), inPath: path(T('just') - 0.40, T('just') + 0.12) };
  const fastf = {};      // every fast move gets three times the sub-frames; so does every frame in which the dial turns, or its ten digits strobe
  for (const [a, b] of turning) for (let f = Math.floor(a * FPS); f <= Math.ceil(b * FPS); f++) fastf[f] = 3;
  if (OPT.pinned) for (let f = Math.floor(tP0 * FPS); f <= Math.ceil((tP + 0.1) * FPS); f++) fastf[f] = 2;
  for (const P of PO.slice(1)) if (P[7] !== 'ease') for (let f = Math.floor((P[0] - P[1]) * FPS); f <= Math.ceil((P[0] + 0.04) * FPS); f++) fastf[f] = 3;

  // =====================================================================================
  // pose: everything that moves, from t alone
  // =====================================================================================
  const AL = OPT.allOn;
  function pose(t) {
    DIAL.rotation.z = dialAt(t) * D2R;
    CH.visible = !!AL || (t > tDive - 0.05 && t < tOutA + 0.03);      // the lock's inside exists only while the camera is in it (the door is thinner than the lock is deep)
    const rest = RESTS.findIndex(([a, b]) => t >= a && t < b);
    LWIN.intensity = AL ? 0.03 : 0.018 + (rest >= 0 ? 0.012 * lit(t, RESTS[rest][0], 0.8) : 0);
    LAMPS.forEach((m, i) => { const cnt = Math.abs(t - tL3[i] - 0.05) < 0.05 ? 1 : 0, on = AL ? 1 : lit(t, tS[i], 0.9); m.color.set(on > 0 ? GREEN : AMBER).multiplyScalar(on > 0 ? 1.5 * on : (cnt ? 1.6 : 0.05)); });
    glow(W.skill, AL ? 1 : 0.6 + 0.4 * lit(t, T('skill'), 0.7)); glow(W.three, AL ? 1 : lit(t, T('three'))); glow(W.watch, AL ? 1 : lit(t, T('watch')));
    const op = AL ? 1 : smooth(seg(t, tFlag, tFlag + 0.08));      // the flag turns over: LOCKED squeezes shut, OPEN comes up
    W.locked.me.scale.y = Math.max(0.001, 1 - 2 * op); W.locked.me.visible = op < 0.5; W.open.me.scale.y = Math.max(0.001, 2 * op - 1); W.open.me.visible = op >= 0.5;
    glow(W.locked, 0.55 + 0.45 * lit(t, T('locked'), 0.8)); glow(W.open, AL ? 1 : lit(t, tFlag + 0.04, 0.8));
    LRED.intensity = op < 0.5 ? 0.12 * (0.5 + 0.5 * lit(t, T('locked'), 0.8)) : 0; LGRN.intensity = op >= 0.5 ? 0.12 * (AL ? 1 : lit(t, tFlag + 0.04, 0.8)) : 0;
    // inside the lock
    WHEELS[0].rotation.z = 0.02 * spring(t, tIn, 7, 9); WHEELS[1].rotation.z = -0.02 * spring(t, tIn + 0.03, 7, 9);
    WHEELS[2].rotation.z = AL ? 0 : 1.25 * (1 - smooth(seg(t, tIn - 0.03, tIn + 0.17))) + 0.03 * spring(t, tIn + 0.17, 8, 12);
    const fd = AL ? 1 : smooth(seg(t, tFence, tFence + 0.05)); FENCE.position.y = WYC + WR + 0.03 - 0.058 * fd + 0.006 * spring(t, tFence + 0.05, 10, 16);
    BOLT.position.x = -0.16 * (AL ? 1 : smooth(seg(t, tBar, tBar + 0.09))) + 0.05; LCH.intensity = 0.16;
    // outside: bars in, studs in, the handle spinning down
    const bi = AL ? 1 : smooth(seg(t, tBars, tBars + 0.16)); BARS[0].position.x = -1.0 + 0.2 * bi; BARS[1].position.x = 1.0 - 0.2 * bi;
    STUDS.forEach((s, i) => { s.position.z = 0.035 - 0.05 * (AL ? 1 : smooth(seg(t, studT[i], studT[i] + 0.05))); });
    const hu = AL ? 1 : seg(t, tHandle, tHandle + 1.1); HANDLE.rotation.z = -2.4 * Math.PI * 2 * (1 - Math.pow(1 - hu, 2.4));
    // the door swings out on its hinge; the room's light comes up through the gap
    const du = seg(t, tDoor0, tDoor1), th = OPT.open ?? (108 * (du * du * (3 - 2 * du)) + 2.2 * spring(t, tDoor1, 3, 5)); DG.rotation.y = -th * D2R;
    const lr = AL ? 1 : smooth(seg(t, tDoor0 + 0.05, tDoor0 + 0.5)); LROOM.intensity = 13 * lr; LROOM2.intensity = 3 * lr; LDOORWAY.intensity = 1.6 * lr * (1 - 0.5 * smooth(seg(t, tCase - 0.2, tCase)));
    LCASE.intensity = 1.0 * (AL ? 1 : 0.5 * lr + 0.5 * lit(t, tCase, 0.5));
    glow(W.claude, AL ? 1 : lit(t, tCase, 0.7)); glow(W.code, AL ? 1 : lit(t, tCode, 0.7));
    glow(W.comment, AL ? 1 : lit(t, tCom)); glow(W.thenum, AL ? 1 : lit(t, tNum)); W.q.forEach((w, i) => glow(w, AL ? 1 : lit(t, tQ + i * 0.07, 0.8)));
    if (OPT.pinned) { const p = seg(t, tP0, tP), e = p * p * (3 - 2 * p); B3.rotation.x = Math.PI * e + 0.16 * spring(t, tP, 6, 13); B3.position.z = PF + 0.118 * Math.sin(Math.PI * p); glow(W.pin, AL ? 1 : lit(t, tP - 0.06, 0.9)); }      // the bar comes off the pedestal, turns over, sits back
    glow(W.ill, AL ? 1 : lit(t, tIll)); glow(W.you, AL ? 1 : lit(t, tYou)); glow(W.theskill, AL ? 1 : lit(t, tThe));
  }
  const spinning = (t) => dialSpeed(t) > 40;
  return { id: OPT.id || 'vault', t0: 0, t1: ENDX, groups: [G], keys, fov: 40, fog: 0.02, env: 0.75, envMap, exposure: 1.0,
    lens: OPT.lens ?? ((t) => lerp(0.011, 0.0035, smooth(seg(camAt(t).d, 1.3, 2.2)))),
    shutter: (t) => (inMove(t) || spinning(t) ? 0.8 : 0.45) / 30, bloom: [0.34, 0.4, 0.93], vig: 0.5, fastf, pose };
}
