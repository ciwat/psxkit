// psxkit scene editor. Draws with the real psx.material.jxs and psx.sky.jxs, and tests scenes with the
// real psx.scenes.js and psx.walk.js, so what you see here is what the Max patch does.
const $ = id => document.getElementById(id), RAD = Math.PI / 180, clone = v => JSON.parse(JSON.stringify(v));
const SIZE = 180;                       // lines of the low-res picture, as in the patch
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

// ---------- vectors ----------
const add = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s], sub = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mul = (a, s) => a.map(v => v * s), norm = a => mul(a, 1 / (Math.hypot(...a) || 1));
const mat = (a, b) => { const r = new Float32Array(16); for (let c = 0; c < 4; c++) for (let i = 0; i < 4; i++) r[c * 4 + i] = a[i] * b[c * 4] + a[4 + i] * b[c * 4 + 1] + a[8 + i] * b[c * 4 + 2] + a[12 + i] * b[c * 4 + 3]; return r; };
const IDENT = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
const perspective = (fov, aspect, n, f) => { const t = 1 / Math.tan(fov * RAD / 2); return new Float32Array([t / aspect, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); };
const viewmat = v => new Float32Array([v.right[0], v.up[0], -v.fwd[0], 0, v.right[1], v.up[1], -v.fwd[1], 0, v.right[2], v.up[2], -v.fwd[2], 0, -dot(v.right, v.pos), -dot(v.up, v.pos), dot(v.fwd, v.pos), 1]);
const looking = (pos, at) => { const fwd = norm(sub(at, pos)), right = norm(cross(fwd, Math.abs(fwd[1]) > .9999 ? [0, 0, -1] : [0, 1, 0])); return { pos, fwd, right, up: cross(right, fwd) }; };

// ---------- shaders: the .jxs files, translated for WebGL ----------
const gl = $('gl').getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true });
if (!gl) document.body.textContent = 'This editor needs WebGL 2. Try a current version of Chrome, Edge, Firefox or Safari.';
async function material(file) {
  const text = await (await fetch('max/' + file)).text(), xml = new DOMParser().parseFromString(text, 'text/xml'), defaults = {};
  for (const p of xml.querySelectorAll('param[default]')) defaults[p.getAttribute('name')] = p.getAttribute('default').trim().split(/\s+/).map(Number);
  const prog = gl.createProgram();
  for (const p of xml.querySelectorAll('program')) {
    const type = p.getAttribute('type') === 'vertex' ? gl.VERTEX_SHADER : gl.FRAGMENT_SHADER, s = gl.createShader(type);
    const code = p.textContent.trim().replace('#version 330 core', '#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;')
      .replace(/(in|out) jit_PerVertex\s*\{([^}]*)\}\s*jit_\w+;/, (_, d, body) => body.replace(/\/\/.*/g, '').replace(/(\w+)\s+(\w+);/g, `${d} $1 v_$2;`)).replace(/jit_(in|out)\./g, 'v_');
    gl.shaderSource(s, code); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(file + ': ' + gl.getShaderInfoLog(s));
    gl.attachShader(prog, s);
  }
  ['jit_position', 'jit_texcoord', 'jit_normal', 'jit_color'].forEach((n, i) => gl.bindAttribLocation(prog, i, n));
  gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw Error(file + ': ' + gl.getProgramInfoLog(prog));
  const at = {}; for (let i = 0; i < gl.getProgramParameter(prog, gl.ACTIVE_UNIFORMS); i++) { const u = gl.getActiveUniform(prog, i); at[u.name] = [gl.getUniformLocation(prog, u.name), u.type]; }
  return { prog, defaults, set(values) {
    for (const k in values) {
      if (!at[k]) continue; const [loc, type] = at[k], v = values[k];
      if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(loc, false, v); else if (type === gl.SAMPLER_2D) gl.uniform1i(loc, 0);
      else gl['uniform' + { [gl.FLOAT]: 1, [gl.FLOAT_VEC2]: 2, [gl.FLOAT_VEC3]: 3, [gl.FLOAT_VEC4]: 4 }[type] + 'fv'](loc, v);
    } } };
}
function mesh(floats) {                 // 12 floats per vertex, like the .jxf planes
  const vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, floats, gl.DYNAMIC_DRAW);
  [[3, 0], [2, 12], [3, 20], [4, 32]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 48, o); });
  return { vao, buf, n: floats.length / 12, free() { gl.deleteVertexArray(vao); gl.deleteBuffer(buf); } };
}
async function texture(blob) {
  const img = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
  for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST);
  return t;
}

// ---------- the scene ----------
const blank = () => ({ version: 1, name: 'my-scene', max_edge: 3,
  ground: { kind: 'slabs', color: [.44, .41, .4], color2: [.3, .32, .38], bounds: [-10, -10, 10, 10], tile: 2, hills: 0 }, items: [], lights: [],
  look: { fog_color: [.16, .15, .26], fog_range: [10, 40], ambient: [.42, .4, .5], sun_color: [.45, .38, .32], sun_height: 50, sun_angle: 35, flicker: .45, zenith: [.04, .05, .14], stars: .4 },
  camera: { path: [], seconds: 40, orbit: { center: [0, 1.5, 0], radius: 11, height: 4 } }, walk: { spawn: [0, 7, 0], params: { eyeheight: 1.65, movespeed: 2.8, sprintmult: 2.4, jumpheight: 1.25, gravity: 15 } } });
let scene = blank(), sel = null, placing = null, mode = 'edit', tab = 'Object', dirty = false, built = '', library = new Map(), shapes = {};
let past = [], future = [], now = JSON.stringify(scene), landforms = {}, pictures = [];
const LAND = { flat: [0, 60], hills: [16, 80], mountains: [45, 90], valley: [40, 75], canyon: [32, 80], craters: [16, 70], island: [24, 70], dunes: [12, 45], marsh: [4, 34] };
const cam = { target: [0, 1, 0], yaw: 25, pitch: 28, dist: 17 }, FOV = 50;
const isScan = m => !m.startsWith('kaykit/') && !m.startsWith('shape/');
const title = m => m.startsWith('shape/') ? shapes[m.slice(6)] || m : (library.get(m) || {}).title || m;
const eyeview = () => { const y = cam.yaw * RAD, p = cam.pitch * RAD, d = [Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)]; return looking(add(cam.target, d, cam.dist), cam.target); };

function commit() {                     // one undo step
  const s = JSON.stringify(scene); if (s === now) return;
  past.push(now); if (past.length > 200) past.shift(); future = []; now = s; changed();
}
function changed() { dirty = true; try { localStorage.setItem('psxkit-draft', now); } catch {} status(); }
function step(from, to) { if (!from.length) return; lifted = null; to.push(now); now = from.pop(); scene = JSON.parse(now); if (sel && !chosen()) sel = null; changed(); refresh(); }
function status() { $('state').textContent = dirty ? 'Not saved' : 'Saved'; $('undo').disabled = !past.length; $('redo').disabled = !future.length; }
function toast(text, seconds = 7) { const t = $('toast'); t.textContent = text; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, seconds * 1000); }
const chosen = () => sel && { item: scene.items[sel.i], light: scene.lights[sel.i], spawn: scene.walk.spawn, stop: scene.camera.path[sel.i] }[sel.kind];
function select(kind, i) { sel = kind ? { kind, i } : null; if (kind && kind !== 'stop' && kind !== 'spawn') tab = 'Object'; if (kind === 'stop' || kind === 'spawn') tab = 'Camera'; panel(); }
function refresh() { $('name').value = scene.name; panel(); status(); }

// ---------- geometry from the converter ----------
const pieces = new Map();
const spec = t => t.ground ? { ground: t.ground, scatter: t.scatter } : { model: t.model, ...(t.model.startsWith('shape/') ? { color: t.color, ...(t.texture && { texture: t.texture, ...(t.repeat && { repeat: t.repeat }) }) } : isScan(t.model) ? { detail: t.detail || 'high', ...(t.shell && { shell: true }), ...(t.tint && { tint: t.tint }) } : {}) };
function piece(s) {
  const key = JSON.stringify(s); if (pieces.has(key)) return pieces.get(key);
  const p = { ready: false, failed: false }; pieces.set(key, p);
  if (s.ground) { const old = [...pieces.keys()].filter(k => k.startsWith('{"ground"')); for (const k of old.slice(0, -3)) pieces.delete(k); }    // each one is large
  (async () => {
    const r = await fetch('api/piece?spec=' + encodeURIComponent(key)); if (!r.ok) throw Error((await r.json()).error);
    const b = await r.arrayBuffer(), [n, png, hit] = new Uint32Array(b, 0, 3); p.tex = await texture(new Blob([new Uint8Array(b, 12 + n * 32, png)], { type: 'image/png' })); p.v = new Float32Array(b, 12, n * 8); p.hit = hit; p.ready = true; meter();
  })().catch(e => { p.failed = true; toast((s.ground ? 'The ground' : title(s.model)) + ': ' + e.message); });
  return p;
}
function rotation([x, y, z]) {          // y, then z, then x: as arrange() in build_scene.py
  const [cx, sx, cy, sy, cz, sz] = [x, y, z].flatMap(a => [Math.cos(a * RAD), Math.sin(a * RAD)]);
  return [cy * cz, -cy * sz * cx + sy * sx, cy * sz * sx + sy * cx, sz, cz * cx, -cz * sx, -sy * cz, sy * sz * cx + cy * sx, -sy * sz * sx + cy * cx];
}
function arrange(item, src) {           // 12-float vertices in world space
  const n = src.length / 8, out = new Float32Array(n * 12), R = item.ground ? rotation([0, 0, 0]) : rotation(item.turn || [0, 0, 0]), pos = item.pos || [0, 0, 0], sc = item.scale ?? 1, S = Array.isArray(sc) ? sc : [sc, sc, sc], scan = !item.ground && isScan(item.model);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], g = scan ? [1, 1, 1] : S;
  for (let i = 0; i < n; i++) {
    const a = i * 8, o = i * 12, p = [src[a] * g[0], src[a + 1] * g[1], src[a + 2] * g[2]], q = [src[a + 5] / g[0], src[a + 6] / g[1], src[a + 7] / g[2]]; let l = 0;
    for (let k = 0; k < 3; k++) { const v = R[k * 3] * p[0] + R[k * 3 + 1] * p[1] + R[k * 3 + 2] * p[2]; out[o + k] = v; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; const m = R[k * 3] * q[0] + R[k * 3 + 1] * q[1] + R[k * 3 + 2] * q[2]; out[o + 5 + k] = m; l += m * m; }
    l = Math.sqrt(l) || 1; for (let k = 5; k < 8; k++) out[o + k] /= l; out[o + 3] = src[a + 3]; out[o + 4] = src[a + 4];
  }
  const f = scan ? Math.max(...S) / Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) : 1, c = scan ? [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2] : [0, 0, 0];
  for (let o = 0; o < out.length; o += 12) for (let k = 0; k < 3; k++) out[o + k] = (out[o + k] - c[k]) * f + pos[k];
  return { a: out, lo: lo.map((v, k) => (v - c[k]) * f + pos[k]), hi: hi.map((v, k) => (v - c[k]) * f + pos[k]) };
}
function divide(a, edge) {              // split long edges, as Bake.soup does
  if (!edge) return a; const done = [], queue = []; let any = false;
  const long = t => { let k = -1, m = edge * edge; for (let i = 0; i < 3; i++) { const p = i * 12, q = (i + 1) % 3 * 12, d = (t[p] - t[q]) ** 2 + (t[p + 1] - t[q + 1]) ** 2 + (t[p + 2] - t[q + 2]) ** 2; if (d > m + 1e-6) { m = d; k = i; } } return k; };
  for (let i = 0; i < a.length; i += 36) { const t = a.subarray(i, i + 36); if (long(t) >= 0) { any = true; queue.push(t); } else done.push(t); }
  if (!any) return a;
  while (queue.length) {
    const t = queue.pop(), k = long(t); if (k < 0) { done.push(t); continue; }
    const v = i => t.subarray(i % 3 * 12, i % 3 * 12 + 12), A = v(k), B = v(k + 1), C = v(k + 2), M = A.map((x, i) => (x + B[i]) / 2), one = new Float32Array(36), two = new Float32Array(36);
    one.set(A); one.set(M, 12); one.set(C, 24); two.set(M); two.set(B, 12); two.set(C, 24); queue.push(one, two);
  }
  const out = new Float32Array(done.length * 36); done.forEach((t, i) => out.set(t, i * 36)); return out;
}
const flickerphase = (l, i) => l.flicker === true ? .05 + .09 * (i % 10) : +l.flicker || 0;
function lightup(a, glow, lights) {     // Bake.finish without the shadows
  for (let o = 0; o < a.length; o += 12) {
    let r = glow, g = glow, b = glow, best = 0, ph = 0;
    lights.forEach((l, i) => {
      const x = l.pos[0] - a[o], y = l.pos[1] - a[o + 1], z = l.pos[2] - a[o + 2], d = Math.sqrt(x * x + y * y + z * z); if (d >= l.radius) return;
      const facing = Math.max((a[o + 5] * x + a[o + 6] * y + a[o + 7] * z) / Math.max(d, 1e-6), 0), s = l.strength ?? 1, w = (d < (l.core ?? .2) ? 1.6 : (1 - d / l.radius) ** 2 * (.2 + .8 * facing) * 2) * s;
      r += w * l.color[0]; g += w * l.color[1]; b += w * l.color[2]; const m = w * Math.max(...l.color); if (m > best) { best = m; ph = flickerphase(l, i); }
    });
    a[o + 8] = Math.min(r / 2, 1); a[o + 9] = Math.min(g / 2, 1); a[o + 10] = Math.min(b / 2, 1); a[o + 11] = ph;
  }
}
const drawn = new Map();                // slot -> what is on the graphics card
function instance(slot, item) {
  const p = piece(spec(item)); let d = drawn.get(slot); if (!p.ready) return item.ground && d || null;   // keep the old ground while the new one is made
  if (d && item.ground && drag && d.p === p) return d;                                                  // too big to relight while dragging
  const shapekey = JSON.stringify(item) + '|' + scene.max_edge, lightkey = JSON.stringify(scene.lights);
  if (d && d.p === p && d.shapekey === shapekey && d.lightkey === lightkey) return d;
  const fresh = !d || d.p !== p || d.shapekey !== shapekey;
  const g = fresh ? arrange(item, p.v) : d, a = fresh ? divide(g.a, item.ground || isScan(item.model) ? 0 : item.max_edge ?? scene.max_edge) : d.a;
  lightup(a, item.glow || 0, scene.lights); if (d) d.m.free();
  d = { p, tex: p.tex, shapekey, lightkey, a, lo: g.lo, hi: g.hi, m: mesh(a), hit: item.ground ? p.hit * 12 : a.length }; drawn.set(slot, d); if (item.ground && fresh) setTimeout(settle); return d;
}
function visible() {                    // every object to draw, with the one being placed
  const r = []; const push = (slot, item, i) => { const d = instance(slot, item); if (d) r.push({ d, i }); };
  if (scene.ground.kind !== 'none') push('ground', { ground: scene.ground, scatter: scene.scatter || [] }, -1);
  scene.items.forEach((t, i) => push(i, t, i)); if (placing && placing.on) push('ghost', placing.item, -2);
  for (const [k, d] of drawn) if (k === 'ghost' ? !(placing && placing.on) : k === 'ground' ? scene.ground.kind === 'none' : k >= scene.items.length) { d.m.free(); drawn.delete(k); }
  return r;
}

// ---------- drawing ----------
let MAT, SKY, quad;
const sundir = (angle, height) => [Math.cos(height * RAD) * Math.sin(angle * RAD), Math.sin(height * RAD), Math.cos(height * RAD) * Math.cos(angle * RAD)];
function draw(view, fov, things, mat_, sky, near = .1, far = 300) {
  const c = $('gl'), box = mode === 'edit' ? $('stage') : { clientWidth: 16, clientHeight: 9 }, low = $('psx').checked || mode !== 'edit', k = low ? 1 : Math.min(devicePixelRatio, 2);
  const h = low ? SIZE : Math.round(box.clientHeight * k), w = low ? Math.round(SIZE * box.clientWidth / Math.max(box.clientHeight, 1)) : Math.round(box.clientWidth * k);
  if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } c.classList.toggle('pixel', low);
  const aspect = w / h, V = viewmat(view), P = perspective(fov, aspect, near, far), t = Math.tan(fov * RAD / 2), VP = mat(P, V);
  const sn = mat_.snap ? mat_.snap[0] / 320 : 1, plain = low ? { snap: [w * sn, h * sn] } : { snap: [0, 0], affine: [0], bits: [8], dither: [0] };
  gl.viewport(0, 0, w, h); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.activeTexture(gl.TEXTURE0);
  gl.useProgram(MAT.prog); MAT.set({ ...MAT.defaults, ...mat_, ...plain, tex0: 0, modelview: V });
  for (const o of things) { const W = o.world || IDENT; MAT.set({ mvp: mat(VP, W), world: W, modelview: mat(V, W) }); gl.bindTexture(gl.TEXTURE_2D, o.tex); gl.bindVertexArray(o.m.vao); gl.drawArrays(gl.TRIANGLES, 0, o.m.n); }
  gl.useProgram(SKY.prog); SKY.set({ ...SKY.defaults, ...sky, ...(low ? {} : { bits: [8], dither: [0] }), cam_fwd: view.fwd, cam_right: mul(view.right, t * aspect), cam_up: mul(view.up, t) }); gl.bindVertexArray(quad.vao); gl.drawArrays(gl.TRIANGLES, 0, 6);
  gl.bindVertexArray(null); shot = { VP, aspect, view, t };
}
let shot = null, things = [];
function project(p) {                   // world -> pixels on the overlay, or null when behind
  const m = shot.VP, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; if (w < .05) return null;
  const c = $('over'); return [(1 + (m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w) / 2 * c.clientWidth, (1 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w) / 2 * c.clientHeight];
}
function overlay() {
  const c = $('over'), k = devicePixelRatio, w = Math.round(c.clientWidth * k), h = Math.round(c.clientHeight * k); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  const x = c.getContext('2d'); x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, w, h); if (mode !== 'edit') return;
  const line = (pts, color, width = 1, shut) => { x.strokeStyle = color; x.lineWidth = width; x.beginPath(); let on = false; for (const p of shut ? [...pts, pts[0]] : pts) { const q = project(p); if (q) on ? x.lineTo(...q) : x.moveTo(...q); on = !!q; } x.stroke(); };
  const mark = (p, r, fill, on, label) => { const q = project(p); if (!q) return; x.beginPath(); x.arc(...q, r, 0, 7); x.fillStyle = fill; x.fill(); x.lineWidth = on ? 3 : 1.5; x.strokeStyle = on ? '#e2b33c' : '#16181c'; x.stroke(); if (label) { x.fillStyle = '#16181c'; x.font = '600 11px system-ui'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(label, ...q); } };
  const s = +$('snap').value;
  if (s && (drag || placing)) { const g = Math.max(s, 1), n = 8, o = [Math.round(cam.target[0] / g) * g, (sel && sel.kind === 'item' && !placing ? chosen().pos[1] : 0), Math.round(cam.target[2] / g) * g]; for (let i = -n; i <= n; i++) { for (let j = -n; j < n; j++) { line([[o[0] + i * g, o[1], o[2] + j * g], [o[0] + i * g, o[1], o[2] + (j + 1) * g]], '#ffffff30'); line([[o[0] + j * g, o[1], o[2] + i * g], [o[0] + (j + 1) * g, o[1], o[2] + i * g]], '#ffffff30'); } } }
  const d = sel && sel.kind === 'item' ? drawn.get(sel.i) : null;
  if (d) { const P = (i, j, k) => [i ? d.hi[0] : d.lo[0], j ? d.hi[1] : d.lo[1], k ? d.hi[2] : d.lo[2]]; for (const j of [0, 1]) line([P(0, j, 0), P(1, j, 0), P(1, j, 1), P(0, j, 1)], '#e2b33c', 1.5, true); for (const [i, k2] of [[0, 0], [1, 0], [1, 1], [0, 1]]) line([P(i, 0, k2), P(i, 1, k2)], '#e2b33c', 1.5); }
  const ring = (c_, r, color) => line(Array.from({ length: 48 }, (_, i) => [c_[0] + r * Math.sin(i * Math.PI / 24), c_[1], c_[2] + r * Math.cos(i * Math.PI / 24)]), color, 1, true);
  scene.lights.forEach((l, i) => { const on = sel && sel.kind === 'light' && sel.i === i; if (on) ring(l.pos, l.radius, '#e2b33c90'); mark(l.pos, 7, hex(l.color), on); });
  const m = scene.mover; if (m && scene.items[m.item] && m.motion === 'orbit') ring(scene.items[m.item].pos, m.radius || 0, '#7fc8e8b0');
  if (tab === 'Camera') {
    const y = scene.walk.spawn, p = [y[0], groundat(y[0], y[1]) + .05, y[1]], a = y[2] * RAD, f = [-Math.sin(a), 0, -Math.cos(a)]; line([p, add(p, f, 1.2)], '#8fd694', 3); mark(p, 9, '#8fd694', sel && sel.kind === 'spawn', 'S');
    const path = scene.camera.path; path.forEach((q, i) => { line([q.slice(0, 3), add(q.slice(0, 3), norm(sub(q.slice(3), q)), 1.2)], '#7fc8e8', 2); });
    if (path.length > 1) line(Array.from({ length: 160 }, (_, i) => along(path, i / 160).slice(0, 3)), '#7fc8e8b0', 1.5, true); path.forEach((q, i) => mark(q, 9, '#7fc8e8', sel && sel.kind === 'stop' && sel.i === i, i + 1));
  }
}
let along, effects;                     // the camera path and effects functions of psx.scenes.js

// ---------- pointing at things ----------
function ray(x, y) { const c = $('over'), v = shot.view, a = (x / c.clientWidth * 2 - 1) * shot.t * shot.aspect, b = (1 - y / c.clientHeight * 2) * shot.t; return [v.pos, norm(add(add(v.fwd, v.right, a), v.up, b))]; }
function hit(o, dir, skip) {            // nearest triangle: { t, i, n }
  let best = null;
  for (const { d, i } of things) {
    if (i === skip || i === -2) continue; let t0 = 0, t1 = best ? best.t : 1e9;
    if (i >= 0) { for (let k = 0; k < 3; k++) { const q = 1 / (dir[k] || 1e-12), a = (d.lo[k] - o[k]) * q, b = (d.hi[k] - o[k]) * q; t0 = Math.max(t0, Math.min(a, b) - 1e-4); t1 = Math.min(t1, Math.max(a, b) + 1e-4); } if (t0 > t1) continue; }
    const a = d.a;
    for (let j = 0; j < d.hit; j += 36) {
      const e = [a[j + 12] - a[j], a[j + 13] - a[j + 1], a[j + 14] - a[j + 2]], f = [a[j + 24] - a[j], a[j + 25] - a[j + 1], a[j + 26] - a[j + 2]], p = cross(dir, f), det = dot(e, p); if (Math.abs(det) < 1e-9) continue;
      const s = [o[0] - a[j], o[1] - a[j + 1], o[2] - a[j + 2]], u = dot(s, p) / det; if (u < 0 || u > 1) continue; const q = cross(s, e), v = dot(dir, q) / det; if (v < 0 || u + v > 1) continue;
      const t = dot(f, q) / det; if (t > 1e-4 && (!best || t < best.t)) best = { t, i, n: norm(cross(e, f)) };
    }
  }
  return best;
}
function under(o, dir) {                // the object pointed at; a click through a gap in a thin one still counts
  const h = hit(o, dir); if (h && h.i >= 0) return h.i; let best = -1, near = Infinity;
  for (const { d, i } of things) if (i >= 0) { let t0 = 0, t1 = h ? h.t : 1e9; for (let k = 0; k < 3; k++) { const q = 1 / (dir[k] || 1e-12), a = (d.lo[k] - o[k]) * q, b = (d.hi[k] - o[k]) * q; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); } const size = Math.hypot(...sub(d.hi, d.lo)); if (t0 <= t1 && size < near) { near = size; best = i; } }
  return best;
}
const plane = (o, d, y) => { const t = (y - o[1]) / d[1]; return t > 0 && t < 3000 ? add(o, d, t) : null; };
const snap = v => { const s = +$('snap').value; return s ? Math.round(v / s) * s : Math.round(v * 100) / 100; };
function groundat(x, z) { const g = things.filter(t => t.i === -1); if (!g.length || !(scene.ground.hills || scene.ground.shape)) return 0; const all = things; things = g; const h = hit([x, 1000, z], [0, -1, 0]); things = all; return h ? 1000 - h.t : 0; }
// Changing the land moves what stands on it: remember how far above the ground everything was.
let lifted = null;
function reshape(change) {
  const on = [...scene.items.map(t => [t.pos, 0, 2, 1]), ...scene.lights.map(l => [l.pos, 0, 2, 1]), ...scene.camera.path.map(q => [q, 0, 2, 1]), ...scene.camera.path.map(q => [q, 3, 5, 4])];
  if (!lifted) lifted = on.map(([p, x, z, y]) => ({ p, x, z, y, up: p[y] - groundat(p[x], p[z]) }));
  change(); commit(); panel();
}
function settle() {
  if (!lifted) return; const all = things; things = [{ d: drawn.get('ground'), i: -1 }];
  for (const l of lifted) l.p[l.y] = Math.round((groundat(l.p[l.x], l.p[l.z]) + l.up) * 100) / 100;
  things = all; lifted = null; now = JSON.stringify(scene); changed(); panel();
}
function surface(x, z, from, skip) { const h = hit([x, from, z], [0, -1, 0], skip); return h ? Math.round((from - h.t) * 1000) / 1000 : 0; }
function aim(x, y) {                    // where a new object would stand
  const [o, d] = ray(x, y), h = hit(o, d); let p = h ? add(o, d, h.t) : plane(o, d, 0); if (!p) return null;
  if (h && Math.abs(h.n[1]) < .7) p = add(p, dot(h.n, d) > 0 ? mul(h.n, -1) : h.n, .01);
  const q = [snap(p[0]), 0, snap(p[2])]; q[1] = surface(q[0], q[2], p[1] + .3); return q;
}
let drag = null, last = [0, 0];
const over = $('over');
over.addEventListener('contextmenu', e => e.preventDefault());
over.addEventListener('pointerdown', e => {
  over.focus(); over.setPointerCapture(e.pointerId); last = [e.offsetX, e.offsetY];
  if (mode === 'walk') { drag = { kind: 'look' }; test.walk('mouse')(e.offsetX, e.offsetY, 1, 0, 0, 0, 0); return; } if (mode !== 'edit') return;
  if (e.button === 0 && placing) {
    const p = aim(...last); if (!p) return; const t = clone(placing.item); t.pos = p; scene.items.push(t); if (!e.shiftKey) stopplacing(); select('item', scene.items.length - 1); commit(); return;
  }
  if (e.button === 0) {
    const near = p => { const q = project(p); return q && Math.hypot(q[0] - last[0], q[1] - last[1]) < 12; };
    let i = scene.lights.findIndex(l => near(l.pos)), kind = 'light';
    if (i < 0 && tab === 'Camera') { i = scene.camera.path.findIndex(near); kind = 'stop'; if (i < 0 && near([scene.walk.spawn[0], groundat(...scene.walk.spawn), scene.walk.spawn[1]])) { i = 0; kind = 'spawn'; } }
    if (i < 0) { i = under(...ray(...last)); kind = 'item'; }
    if (i >= 0) {
      select(kind, i); const c = chosen(), at = kind === 'spawn' ? [c[0], groundat(c[0], c[1]), c[1]] : kind === 'stop' ? c.slice(0, 3) : c.pos, p = plane(...ray(...last), at[1]);
      drag = { kind: 'move', at: at.slice(), from: p, moved: false, start: last }; return;
    }
    select(null); if (e.shiftKey) { drag = { kind: 'pan' }; return; }
  }
  drag = { kind: e.button === 1 || e.shiftKey ? 'pan' : 'orbit' };
});
over.addEventListener('pointermove', e => {
  const x = e.offsetX, y = e.offsetY, dx = x - last[0], dy = y - last[1];
  if (mode === 'walk') { if (drag) test.walk('mouse')(x, y, 1, 0, 0, 0, 0); return; } if (mode !== 'edit') return;
  if (placing && !drag) { const p = aim(x, y); placing.on = !!p; if (p) placing.item.pos = p; }
  last = [x, y]; if (!drag) return;
  if (drag.kind === 'orbit') { cam.yaw -= dx * .35; cam.pitch = Math.max(-20, Math.min(89, cam.pitch + dy * .35)); }
  else if (drag.kind === 'pan') { const v = shot.view, s = 2 * shot.t * cam.dist / over.clientHeight; cam.target = add(add(cam.target, v.right, -dx * s), v.up, dy * s); }
  else if (drag.kind === 'move' && drag.from) {
    if (!drag.moved && Math.hypot(x - drag.start[0], y - drag.start[1]) < 4) return; drag.moved = true;
    const p = plane(...ray(x, y), drag.at[1]), c = chosen(); if (!p) return;
    const nx = snap(drag.at[0] + p[0] - drag.from[0]), nz = snap(drag.at[2] + p[2] - drag.from[2]);
    if (sel.kind === 'spawn') { c[0] = nx; c[1] = nz; } else if (sel.kind === 'stop') { c[3] += nx - c[0]; c[5] += nz - c[2]; c[0] = nx; c[2] = nz; } else { c.pos[0] = nx; c.pos[2] = nz; }
    panel();
  }
});
const letgo = () => { if (mode === 'walk' && drag) test.walk('mouse')(0, 0, 0, 0, 0, 0, 0); if (drag && drag.moved) commit(); drag = null; };
over.addEventListener('pointerup', letgo); over.addEventListener('pointercancel', letgo);
over.addEventListener('pointerleave', () => { if (placing && !drag) placing.on = false; });
over.addEventListener('wheel', e => { e.preventDefault(); if (mode === 'edit') cam.dist = Math.max(.8, Math.min(900, cam.dist * Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .002))); }, { passive: false });
function stopplacing() { placing = null; for (const b of $('models').querySelectorAll('.on')) b.classList.remove('on'); hint(); }

// ---------- keys ----------
const MAXKEY = { ArrowLeft: 28, ArrowRight: 29, ArrowUp: 30, ArrowDown: 31, Tab: 9, Space: 32 }, maxkey = e => MAXKEY[e.code] || (/^Key/.test(e.code) ? e.code.charCodeAt(3) + 32 : e.key.length === 1 ? e.key.charCodeAt(0) : 0);
const turn = (item, by) => { const t = item.turn || (item.turn = [0, 0, 0]); t[1] = ((t[1] + by) % 360 + 360) % 360; };
const remove = () => {
  if (!sel) return; const i = sel.i;
  if (sel.kind === 'item') { scene.items.splice(i, 1); const m = scene.mover; if (m) { if (m.item === i) delete scene.mover; else if (m.item > i) m.item--; } } else if (sel.kind === 'light') scene.lights.splice(i, 1); else if (sel.kind === 'stop') scene.camera.path.splice(i, 1); else return;
  select(null); commit();
};
const duplicate = () => { if (!sel || !['item', 'light'].includes(sel.kind)) return; const list = sel.kind === 'item' ? scene.items : scene.lights, c = clone(chosen()), s = Math.max(+$('snap').value, 1); c.pos[0] += s; list.push(c); select(sel.kind, list.length - 1); commit(); };
const drop = () => { if (sel && sel.kind === 'item') { const c = chosen(), d = drawn.get(sel.i); c.pos[1] = 0; const y = surface(c.pos[0], c.pos[2], (d ? d.lo[1] : 0) + .3, sel.i); c.pos[1] = y; panel(); commit(); } };
addEventListener('keydown', e => {
  if (mode === 'walk') { if (e.key === 'Escape') return leave(); if (e.code.startsWith('Shift')) test.walk('sprint')(1); const k = maxkey(e); if (k && !e.ctrlKey && !e.metaKey) { e.preventDefault(); test.walk('keydown')(k); } return; }
  if (mode !== 'edit') { if (e.key === 'Escape') leave(); return; }
  const cmd = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
  if (cmd && k === 's') { e.preventDefault(); return void save(); }
  if (/^(INPUT|SELECT)$/.test(document.activeElement.tagName) && !['checkbox', 'range', 'color'].includes(document.activeElement.type)) return;
  if (cmd && k === 'z') { e.preventDefault(); e.shiftKey ? step(future, past) : step(past, future); return; } if (cmd && k === 'y') { e.preventDefault(); step(future, past); return; }
  if (cmd) return; if (k === 'escape') { placing ? stopplacing() : select(null); return; }
  if (k === 'r') { const t = placing ? placing.item : sel && sel.kind === 'item' && chosen(); if (t) { turn(t, e.shiftKey ? 15 : 90); if (!placing) { panel(); commit(); } } return; }
  if (!sel || placing) return; const c = chosen(), s = +$('snap').value || .1;
  const move = (a, v) => { e.preventDefault(); if (sel.kind === 'spawn') { if (a !== 1) c[a / 2] += v; } else if (sel.kind === 'stop') { c[a] += v; c[a + 3] += v; } else c.pos[a] = Math.round((c.pos[a] + v) * 1000) / 1000; panel(); commit(); };
  if (k === 'delete' || k === 'backspace') { e.preventDefault(); remove(); } else if (k === 'd') duplicate(); else if (k === 'g') drop();
  else if (k === 'f') { const p = sel.kind === 'item' && drawn.get(sel.i); cam.target = p ? mul(add(p.lo, p.hi), .5) : sel.kind === 'spawn' ? [c[0], 1, c[1]] : (c.pos || c).slice(0, 3); cam.dist = p ? Math.max(3, Math.hypot(...sub(p.hi, p.lo)) * 1.6) : 8; }
  else if (document.activeElement.type === 'range') return; else if (k === 'arrowleft') move(0, -s); else if (k === 'arrowright') move(0, s); else if (k === 'arrowup') move(2, -s); else if (k === 'arrowdown') move(2, s); else if (k === 'pageup' || k === ']') move(1, s); else if (k === 'pagedown' || k === '[') move(1, -s);
});
addEventListener('keyup', e => { if (mode === 'walk') { if (e.code.startsWith('Shift')) test.walk('sprint')(0); const k = maxkey(e); if (k) test.walk('keyup')(k); } });
addEventListener('blur', () => { if (mode === 'walk') test.walk('stop')(); });
function hint() { $('hint').textContent = mode === 'walk' ? 'WASD or arrows: move   Drag: look   Space: jump   Shift: run   F: start again   Esc: back' : mode === 'play' ? 'The guided camera, as Max plays it   Esc: back' : placing ? 'Click to place ' + title(placing.item.model) + '   R: turn   Shift+click: place several   Esc: stop' : 'Drag an object to move it   R: turn   [ and ]: height   G: drop   D: copy   Delete   Drag empty space: look   Right-drag: always looks   Shift+drag: slide'; }

// ---------- library ----------
let shown = [];
async function models() {        // everything that can be placed, asked again after adding files
  const j = await (await fetch('api/library')).json(), from = $('src').value; shapes = j.shapes; landforms = j.landforms; pictures = j.textures; library.clear();
  const rows = j.models.map(([key, t, tris, license, review]) => { const kit = Object.keys(GROUPS).find(g => key.startsWith('kaykit/' + g)), group = kit ? 'Kit: ' + GROUPS[kit] : { mine: 'My models', smithsonian: 'Smithsonian', nasa: 'NASA', khronos: 'Khronos', polyhaven: 'Poly Haven' }[key.split('/')[0]] || 'Other'; return { key, title: t, tris, license, review, group, find: (t + ' ' + key).toLowerCase() }; });
  for (const m of rows) if (m.group === 'My models') library.set(m.key, m); for (const k in shapes) library.set('shape/' + k, { key: 'shape/' + k, title: shapes[k], group: 'Shapes and crystals', find: 'shape ' + shapes[k].toLowerCase() });
  rows.sort((a, b) => a.key.startsWith('kaykit') === b.key.startsWith('kaykit') ? 0 : a.key.startsWith('kaykit') ? -1 : 1); for (const m of rows) library.set(m.key, m);
  $('src').replaceChildren(new Option('Everything', '')); for (const g of new Set(['My models', ...[...library.values()].map(m => m.group)])) $('src').add(new Option(g, g)); $('src').value = from; list();
}
async function addfiles(files) {
  let last = null;
  for (const f of files) {
    toast('Adding ' + f.name + '…');
    const r = await fetch('api/model?name=' + encodeURIComponent(f.name), { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: f }).then(r => r.json()).catch(() => ({ error: 'the editor stopped answering' }));
    if (r.error) toast(f.name + ': ' + r.error); else last = r.added;
  }
  if (last) { await models(); $('q').value = ''; $('src').value = 'My models'; list(); toast('Added to My models'); }
}
function list() {
  const q = $('q').value.trim().toLowerCase().split(/\s+/), s = $('src').value; shown = [...library.values()].filter(m => (!s || m.group === s) && q.every(w => m.find.includes(w))); $('count').textContent = shown.length.toLocaleString() + (shown.length === 1 ? ' model' : ' models'); $('models').replaceChildren(); $('models').scrollTop = 0; if (s === 'My models' && !shown.length && !$('q').value) $('models').append(el('p', { textContent: 'Nothing here yet. Drop a .glb, .stl, .obj or .ply file on this window, or put it in the models folder and press Refresh.' })); more();
}
function more() { for (const m of shown.slice($('models').children.length, $('models').children.length + 60)) {
  const b = el('button', { title: `${m.title}\n${m.key.startsWith('shape/') ? 'Built-in shape' : (m.tris ? m.tris.toLocaleString() + ' triangles, ' : '') + m.license}${m.review ? '\nMay be damaged: check it' : ''}` }, m.key.startsWith('shape/') ? el('b', { textContent: { box: '■', column: '▮', steps: '▙', crystal: '♦', cluster: '❖', arch: '∩', dome: '◓', sphere: '●', ring: '◯', ramp: '◢', tube: '⊖', knot: '∞', mobius: '∝', helix: '⧖', attractor: '∂', sponge: '▦', spiral: '๑', lattice: '⬡', gyroid: '≋', dendrite: 'Ψ', buckyball: '⚛' }[m.key.slice(6)] }) : el('img', { loading: 'lazy', alt: '', src: 'thumb/' + m.key }), el('span', { textContent: m.title }));
  b.onclick = () => { stopplacing(); b.classList.add('on'); placing = { item: newitem(m.key), on: false }; piece(spec(placing.item)); hint(); over.focus({ preventScroll: true }); }; $('models').append(b); } }
$('models').addEventListener('scroll', e => { const t = e.target; if (t.scrollTop + t.clientHeight > t.scrollHeight - 400) more(); });
function newitem(model) { const t = { model, pos: [0, 0, 0], turn: [0, 0, 0], scale: isScan(model) ? 2 : 1 }; if (isScan(model)) t.detail = 'high'; if (model.startsWith('shape/')) t.color = /crystal|cluster/.test(model) ? [.55, .45, .9] : [.6, .58, .56]; if (/crystal|cluster/.test(model)) t.glow = .5; return t; }
const GROUPS = { 'dungeon-remastered': 'Dungeon', 'city-builder-bits': 'City', 'space-base-bits': 'Space base', 'furniture-bits': 'Furniture', 'restaurant-bits': 'Restaurant', 'medieval-hexagon-pack': 'Medieval', 'character-pack-skeletons': 'Skeletons' };

// ---------- side panel ----------
const hex = c => '#' + c.map(v => Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16).padStart(2, '0')).join(''), unhex = h => [1, 3, 5].map(i => Math.round(parseInt(h.substr(i, 2), 16) / 255 * 1000) / 1000);
const row = (name, ...kids) => { const f = kids.find(k => k.tagName === 'INPUT' || k.tagName === 'SELECT'); if (f && !f.ariaLabel) f.setAttribute('aria-label', name); return el('div', { className: 'row' }, el('span', { textContent: name }), el('div', {}, ...kids)); };
const number = (get, set, step_ = .1, min = -1e4, max = 1e4, name) => { const e = el('input', { type: 'number', step: step_, value: +(+get()).toFixed(3) }); if (name) e.setAttribute('aria-label', name); e.oninput = () => { const v = parseFloat(e.value); if (isFinite(v)) set(Math.max(min, Math.min(max, v))); }; e.onchange = () => { e.value = +(+get()).toFixed(3); commit(); }; return e; };
const slider = (get, set, min, max, step_ = .01) => { const o = el('output', { textContent: +(+get()).toFixed(2) }), e = el('input', { type: 'range', min, max, step: step_, value: get() }); e.oninput = () => { set(+e.value); o.textContent = +(+get()).toFixed(2); }; e.onchange = commit; return [e, o]; };
const color = (get, set) => { const e = el('input', { type: 'color', value: hex(get()) }); e.oninput = () => set(unhex(e.value)); e.onchange = commit; return e; };
const check = (get, set) => { const e = el('input', { type: 'checkbox', checked: !!get() }); e.onchange = () => { set(e.checked); commit(); panel(); }; return e; };
const pick = (options, get, set) => { const e = el('select'); for (const [v, t] of options) e.add(new Option(t, v)); e.value = get(); e.onchange = () => { set(e.value); commit(); panel(); }; return e; };
const vec = (v, step_ = .1, names = ['x', 'y', 'z'], min, max) => v.map((_, i) => number(() => v[i], x => v[i] = x, step_, min, max, names[i]));
const press = (text, fn) => el('button', { textContent: text, onclick: fn });
const TABS = {
  Object() {
    const c = chosen(); if (!c || sel.kind === 'stop' || sel.kind === 'spawn') return [el('p', { textContent: 'Pick a model on the left and click in the view to place it. Click an object or a light to change it here.' }), el('div', { className: 'bar' }, press('Add a light', addlight))];
    if (sel.kind === 'light') return [el('h2', { textContent: 'Light' }), row('Position', ...vec(c.pos)), row('Colour', color(() => c.color, v => c.color = v)), row('Strength', ...slider(() => c.strength ?? 1, v => c.strength = v, 0, 3)), row('Reach', ...slider(() => c.radius, v => c.radius = v, 1, 30, .5)), row('Flicker', check(() => c.flicker, v => c.flicker = v)), el('div', { className: 'bar' }, press('Copy', duplicate), press('Delete', remove)), el('p', { textContent: 'Shadows from lights appear when you build, or in Play and Walk.' })];
    const m = scene.mover && scene.mover.item === sel.i ? scene.mover : null, scan = isScan(c.model), shape = c.model.startsWith('shape/'), info = library.get(c.model), t = c.turn || (c.turn = [0, 0, 0]); c.scale ??= 1;
    const r = [el('h2', { textContent: title(c.model) }), row('Position', ...vec(c.pos)), row('Turn', ...vec(t, 15)), ...(scan ? [row('Size', number(() => Array.isArray(c.scale) ? Math.max(...c.scale) : c.scale, v => c.scale = v, .1, .05, 200))] : Array.isArray(c.scale) ? [row('Size', ...vec(c.scale, .1, ['width', 'height', 'depth'], .01, 200))] : [row('Size', number(() => c.scale, v => c.scale = v, .1, .01, 200), press('Stretch', () => { c.scale = [c.scale, c.scale, c.scale]; panel(); commit(); }))])];
    if (scan) r.push(row('Detail', pick([['low', 'Low: 500 triangles'], ['high', 'High: 2,000 triangles'], ['max', 'Max: 4,500 triangles']], () => c.detail || 'high', v => c.detail = v)), row('CT scan', check(() => c.shell, v => v ? c.shell = true : delete c.shell), el('span', { textContent: 'drop hidden insides' })));
    if (shape) {
      r.push(row('Colour', color(() => c.color, v => c.color = v)));
      if (!/crystal|cluster|steps/.test(c.model)) { const p = pick([['', 'Plain colour'], ...pictures.map(n => [n, title(n)])], () => c.texture || '', v => { if (v) { if (!c.texture) c.color = [1, 1, 1]; c.texture = v; } else { delete c.texture; delete c.repeat; } }); p.setAttribute('aria-label', 'Picture'); r.push(row('Picture', p)); }
      if (c.texture && /box|column|sphere|dome|ring|tube/.test(c.model)) r.push(row('Repeats', ...['across', 'up', 'deep'].slice(0, c.model === 'shape/box' ? 3 : 2).map((n, i) => number(() => c.repeat?.[i] ?? 1, v => { c.repeat = [...(c.repeat || [1, 1, 1])]; c.repeat[i] = Math.round(v); }, 1, 1, 40, 'Repeats ' + n))));
    }
    r.push(row('Glow', ...slider(() => c.glow || 0, v => c.glow = v, 0, 2)), row('Moves', check(() => m, v => { if (v) scene.mover = { item: sel.i, motion: 'spin', speed: 45, radius: 4, bob: 0, light: { color: [1, .8, .5], radius: 0 } }; else delete scene.mover; }), el('span', { textContent: 'one object per scene' })));
    if (m) { m.light ||= { color: [1, .8, .5], radius: 0 }; r.push(row('Motion', pick([['spin', 'Turn on the spot'], ['orbit', 'Circle around']], () => m.motion, v => m.motion = v)), row('Speed', number(() => m.speed, v => m.speed = v, 5), el('span', { textContent: '° / s' })), ...(m.motion === 'orbit' ? [row('Circle', number(() => m.radius || 0, v => m.radius = v, .5, 0, 100))] : []), row('Bob', ...slider(() => m.bob || 0, v => m.bob = v, 0, 1)), row('Carries light', number(() => m.light.radius, v => m.light.radius = v, .5, 0, 40, 'Reach'), color(() => m.light.color, v => m.light.color = v))); }
    r.push(el('div', { className: 'bar' }, press('Copy', duplicate), press('Drop to floor', drop), press('Delete', remove))); if (scene.ground.kind !== 'none') r.push(el('div', { className: 'bar' }, press('Scatter copies', () => { let s = Array.isArray(c.scale) ? Math.max(...c.scale) : c.scale; if (scene.ground.shape && c.model.startsWith('kaykit/') && s <= 1.5) s *= 5;    // kit pieces are toy sized
      (scene.scatter ||= []).push({ model: c.model, count: 100, scale: [+(s * .8).toFixed(2), +(s * 1.2).toFixed(2)], slope: .8, ...(isScan(c.model) && { detail: 'low' }), ...(c.color && { color: c.color }), ...(c.glow && { glow: c.glow }) }); commit(); tab = 'Ground'; panel(); }))); if (info) r.push(el('p', { textContent: `${info.license}${info.review ? '. This model may be damaged.' : ''}` })); return r;
  },
  Look() {
    const k = scene.look, set = n => v => k[n] = v, presets = el('select'); presets.add(new Option('Copy from a demo scene…', '')); for (const n of Object.keys(LOOKS)) presets.add(new Option(n[0].toUpperCase() + n.slice(1), n)); presets.setAttribute('aria-label', 'Copy a look'); presets.onchange = () => { if (presets.value) { scene.look = clone(LOOKS[presets.value]); commit(); panel(); } };
    return [presets, el('h2', { textContent: 'Sky and fog' }), row('Fog colour', color(() => k.fog_color, set('fog_color'))), row('Fog starts', number(() => k.fog_range[0], v => k.fog_range[0] = v, 1, 0, 900)), row('Fog is total', number(() => k.fog_range[1], v => k.fog_range[1] = v, 1, 1, 1500)), row('Sky colour', color(() => k.zenith, set('zenith'))), row('Stars', ...slider(() => k.stars || 0, set('stars'), 0, 1)),
      el('h2', { textContent: 'Light' }), row('Everywhere', color(() => k.ambient, set('ambient'))), row('Sun colour', color(() => k.sun_color, set('sun_color'))), row('Sun height', ...slider(() => k.sun_height, set('sun_height'), 0, 90, 1)), row('Sun from', ...slider(() => (k.sun_angle % 360 + 360) % 360, set('sun_angle'), 0, 360, 5)), row('Flicker', ...slider(() => k.flicker || 0, set('flicker'), 0, 1)), el('div', { className: 'bar' }, press('Add a light', addlight)),
      el('h2', { textContent: 'Effects' }), ...[['Black surfaces', 'silhouette', 0, 0, 1, .01], ['Scramble', 'scramble', 0, 0, 1, .01], ['Scramble pieces', 'scramble_cells', 16, 4, 64, 4], ['Scramble drift', 'drift', 0, 0, .1, .005], ['Vertex wobble', 'wobble', 1, 1, 6, .25], ['Colour bits', 'bits', 5, 2, 8, 1], ['Dither', 'dither', 1, 0, 3, .1], ['Texture warp', 'warp', 1, 0, 1, 1]]
        .map(([label, key, plain, lo, hi, by]) => row(label, ...slider(() => k.effects?.[key] ?? plain, v => { (k.effects ||= {})[key] = v; if (v === plain) delete k.effects[key]; }, lo, hi, by)))];
  },
  Ground() {
    const g = scene.ground, land = g.shape || '';
    const form = pick([['', 'Flat or gentle'], ...Object.entries(landforms)], () => land, () => {});
    form.onchange = () => reshape(() => {
      const v = form.value; if (!v) { delete g.shape; return; }
      if (!g.shape) { Object.assign(g, { kind: 'plain', bounds: [-200, -200, 200, 200], tile: 3.2, hills: 0, color: [.32, .44, .22], colors: { steep: [.45, .4, .36] }, seed: 1 }); Object.assign(scene.look, { fog_range: [60, 330] }); Object.assign(scene.walk.params, { movespeed: 5, sprintmult: 3.5, maxslope: 1.1 }); cam.dist = 360; }
      g.shape = v; [g.height, g.feature] = LAND[v];
      if (!scene.camera.path.length) { scene.camera.orbit = { center: [0, 4, 0], radius: 140, height: g.height + 25 }; scene.camera.seconds = 150; } if (v === 'island' || v === 'marsh') g.water ??= v === 'marsh' ? -.4 : 0; else delete g.water;
    });
    const r = [row('Landform', form), row('Pattern', pick([['slabs', 'Stone slabs'], ['plain', 'Plain'], ['checks', 'Checks'], ['none', 'No ground']], () => g.kind, v => g.kind = v))]; if (g.kind === 'none') return r;
    r.push(row('Picture', pick([['', 'Use the pattern'], ...pictures.map(n => [n, title(n)])], () => g.texture || '', v => { if (v) { if (!g.texture) g.color = [1, 1, 1]; g.texture = v; } else delete g.texture; })));
    // land settings take effect when you finish typing, since each change remakes the whole map
    const set = (name, get, put, step_, min, max) => { const e = el('input', { type: 'number', step: step_, value: +(+get()).toFixed(2) }); e.setAttribute('aria-label', name); e.onchange = () => { const v = parseFloat(e.value); if (isFinite(v)) reshape(() => put(Math.max(min, Math.min(max, v)))); }; return e; };
    const size = (a, b) => set(a ? 'depth' : 'width', () => g.bounds[b] - g.bounds[a], v => { const m = (g.bounds[a] + g.bounds[b]) / 2; g.bounds[a] = m - v / 2; g.bounds[b] = m + v / 2; }, 2, 2, 800);
    const tint = (label, key) => { const c = g.colors ||= {}; return row(label, check(() => c[key], v => v ? c[key] = [.5, .46, .4] : delete c[key]), ...(c[key] ? [color(() => c[key], v => c[key] = v)] : [])); };
    r.push(row('Colour', color(() => g.color, v => g.color = v), ...(g.kind === 'checks' ? [color(() => g.color2 || g.color, v => g.color2 = v)] : [])), row('Size', size(0, 2), size(1, 3)), row('Tile size', set('tile', () => g.tile, v => g.tile = v, .2, .5, 20)));
    if (!g.shape) r.push(row('Hills', ...slider(() => g.hills || 0, v => g.hills = v, 0, 6, .1)));
    else r.push(row('Height', set('height', () => g.height ?? 10, v => g.height = v, 1, 0, 150)), row('Feature size', set('feature size', () => g.feature ?? 60, v => g.feature = v, 5, 4, 400)),
      row('Variation', set('variation', () => g.seed ?? 1, v => g.seed = Math.round(v), 1, 0, 99999), press('Another', () => reshape(() => g.seed = (g.seed ?? 1) + 1))),
      row('Water', check(() => g.water !== undefined && g.water !== null, v => v ? g.water = 0 : delete g.water), ...(g.water !== undefined && g.water !== null ? [set('water level', () => g.water, v => g.water = v, .5, -20, 100), color(() => g.water_color || [.12, .3, .42], v => g.water_color = v)] : [])),
      tint('Steep slopes', 'steep'), tint('High ground', 'high'), ...(g.colors?.high ? [row('High starts at', set('high', () => g.high ?? 12, v => g.high = v, 1, -50, 200))] : []), tint('Shore', 'shore'), ...(g.paths?.length ? [tint('Paths', 'path')] : []));
    const rules = scene.scatter || []; r.push(el('h2', { textContent: 'Scattered across the map' }));
    if (!rules.length) r.push(el('p', { textContent: 'Select an object and press "Scatter copies" to cover the land with trees, rocks and the like.' }));
    rules.forEach((s, i) => {
      s.scale ||= [1, 1]; const names = (s.models || [s.model]).map(title).join(', ');
      r.push(el('h3', { textContent: names }), row('Copies', set(names + ' copies', () => s.count, v => s.count = Math.round(v), 50, 0, 4000)), row('Size from, to', set(names + ' smallest', () => s.scale[0], v => s.scale[0] = v, .5, .05, 100), set(names + ' largest', () => s.scale[1], v => s.scale[1] = v, .5, .05, 100)),
        row('Up to slope', set(names + ' slope', () => s.slope ?? 1, v => s.slope = v, .1, 0, 5)), el('div', { className: 'bar' }, press('Rearrange', () => reshape(() => s.seed = (s.seed || 0) + 1)), press('Remove', () => reshape(() => rules.splice(i, 1)))));
    });
    return r;
  },
  Camera() {
    const c = scene.camera, w = scene.walk, o = c.orbit ||= { center: [0, 1.5, 0], radius: 10, height: 3 }, p = w.params, r = [el('h2', { textContent: 'Guided camera' })];
    r.push(el('p', { textContent: c.path.length ? 'The camera glides through these stops in a loop. Drag the numbered markers, or pick one to change it.' : 'With no stops, the camera circles the middle. Look around, then add your view as a stop to make a path.' }), el('div', { className: 'bar' }, press('Add this view as a stop', () => { const v = eyeview(); c.path.push([...v.pos, ...add(v.pos, v.fwd, Math.min(cam.dist, 8))].map(x => Math.round(x * 100) / 100)); commit(); panel(); })));
    if (c.path.length) r.push(el('div', { className: 'bar' }, ...c.path.map((q, i) => press('Stop ' + (i + 1), () => select('stop', i)))));
    if (sel && sel.kind === 'stop') { const q = chosen(); r.push(row('Stands at', ...[0, 1, 2].map(i => number(() => q[i], v => q[i] = v, .1, -1e4, 1e4, 'xyz'[i]))), row('Looks at', ...[3, 4, 5].map(i => number(() => q[i], v => q[i] = v, .1, -1e4, 1e4, 'xyz'[i - 3]))), el('div', { className: 'bar' }, press('Replace with this view', () => { const v = eyeview(); q.splice(0, 6, ...[...v.pos, ...add(v.pos, v.fwd, Math.min(cam.dist, 8))].map(x => Math.round(x * 100) / 100)); commit(); panel(); }), press('Delete stop', remove))); }
    if (!c.path.length) r.push(row('Distance', number(() => o.radius, v => o.radius = v, .5, 0, 600)), row('Height', number(() => o.height, v => o.height = v, .5)), row('Looks at', ...vec(o.center))); r.push(row('One lap', number(() => c.seconds, v => c.seconds = v, 5, 1, 600), el('span', { textContent: 'seconds' })));
    r.push(el('h2', { textContent: 'Walking' }), row('Start (S)', number(() => w.spawn[0], v => w.spawn[0] = v, .5, -1e4, 1e4, 'x'), number(() => w.spawn[1], v => w.spawn[1] = v, .5, -1e4, 1e4, 'z')), row('Facing', ...slider(() => (w.spawn[2] % 360 + 360) % 360, v => w.spawn[2] = v, 0, 360, 5)), row('Speed', ...slider(() => p.movespeed ?? 2.8, v => p.movespeed = v, .5, 20, .1)), row('Steepest climb', ...slider(() => p.maxslope || 0, v => p.maxslope = v, 0, 3, .1)), row('Jump height', ...slider(() => p.jumpheight ?? 1.25, v => p.jumpheight = v, 0, 5, .05)), row('Gravity', ...slider(() => p.gravity ?? 15, v => p.gravity = v, 1, 30, .5)), row('Eye height', ...slider(() => p.eyeheight ?? 1.65, v => p.eyeheight = v, .3, 5, .05))); return r;
  }
};
function panel() { const nav = document.querySelector('nav'); nav.replaceChildren(...Object.keys(TABS).map(n => { const b = press(n, () => { tab = n; panel(); }); b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', n === tab); return b; })); $('panel').replaceChildren(...TABS[tab]()); meter(); }
function addlight() { const p = cam.target; scene.lights.push({ pos: [snap(p[0]), Math.max(2.5, Math.round(p[1] * 10) / 10), snap(p[2])], color: [1, .75, .45], strength: 1, radius: 8, flicker: false }); select('light', scene.lights.length - 1); commit(); }
function meter() {
  let tris = 0, wait = 0; for (const { d } of things) tris += d.a.length / 36; const used = new Map(); if (scene.ground.kind !== 'none') used.set('ground', 1);
  for (const t of scene.items) { const s = spec(t), p = pieces.get(JSON.stringify(s)); if (p && !p.ready && !p.failed) wait++; if (t.model.startsWith('kaykit/')) used.set(library.get(t.model)?.group || t.model, 4); else used.set(JSON.stringify(s), t.model.startsWith('shape/') ? 1 : { low: 1, high: 4, max: 16 }[t.detail || 'high']); }
  const tex = Math.round([...used.values()].reduce((a, b) => a + b, 0) / 64 * 100), bar = (v, max) => el('meter', { min: 0, max, low: max * .6, high: max * .85, optimum: 0, value: v });
  const max = scene.ground.shape || (scene.scatter || []).length ? 600000 : 60000, g = pieces.get(JSON.stringify(spec({ ground: scene.ground, scatter: scene.scatter || [] }))); if (g && !g.ready && !g.failed) wait++;
  const text = [Math.round(tris).toLocaleString() + (wait ? ' (loading ' + wait + ')' : ''), tex + '%'].join(); if (text === meter.last && $('meter').children.length) return; meter.last = text;
  $('meter').replaceChildren(el('div', {}, el('span', { textContent: 'Triangles' }), el('span', { textContent: text.slice(0, text.lastIndexOf(',')) + ' of ' + max.toLocaleString() })), bar(tris, max), el('div', {}, el('span', { textContent: 'Texture page' }), el('span', { textContent: 'about ' + tex + '%' })), bar(tex, 100));
}

// ---------- files ----------
async function post(path) { const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(scene) }), j = await r.json(); if (!r.ok) throw Error(j.error); return j; }
async function save() { const s = JSON.stringify(scene); if (!(await mayreplace())) return false; try { await post('api/save'); home = scene.name; dirty = JSON.stringify(scene) !== s; status(); scenes(); return true; } catch (e) { toast(e.message); return false; } }
let home = null, known = [];            // the name this scene was opened or saved under
async function mayreplace() { await scenes(); return scene.name === home || !known.includes(scene.name) || confirm(`There is already a scene called "${scene.name}". Replace it?`); }
async function scenes() { const j = await (await fetch('api/scenes')).json(); known = j.scenes; const o = $('open'); o.replaceChildren(new Option('Open…', '')); const g = (label, a, pre) => { if (a.length) { const e = el('optgroup', { label }); for (const n of a) e.append(new Option(n, pre + n)); o.append(e); } }; g('Your scenes', j.scenes, 's:'); g('Start from a copy', j.templates, 't:'); }
function load(s, name) { const b = blank(); lifted = null; scene = { ...b, ...s, look: { ...b.look, ...s.look }, camera: { ...b.camera, ...s.camera }, walk: { ...b.walk, ...s.walk }, ground: { ...b.ground, ...(s.ground || { kind: 'none' }) } }; home = name; past = []; future = []; now = JSON.stringify(scene); sel = null; stopplacing(); const g = scene.ground.kind !== 'none' ? scene.ground.bounds : [-8, -8, 8, 8]; cam.target = [(g[0] + g[2]) / 2, scene.ground.shape ? (scene.ground.height || 10) * .3 : 1, (g[1] + g[3]) / 2]; cam.dist = Math.max(8, Math.min(380, Math.hypot(g[2] - g[0], g[3] - g[1]) * .65)); cam.pitch = 32; cam.yaw = 25; dirty = !name; refresh(); }
const maylose = () => !dirty || !scene.items.length || confirm('This scene has changes that are not saved. Leave them?');
$('open').onchange = async e => { const v = e.target.value; e.target.value = ''; if (!v || !maylose()) return; const mine = v[0] === 's', n = v.slice(2), r = await fetch(mine ? 'api/scene?name=' + n : 'template/' + n + '.json'), j = await r.json(); if (!r.ok) return toast(j.error); load(j, mine ? n : null); };
$('new').onclick = () => { if (maylose()) load(blank(), null); }; $('save').onclick = save; $('undo').onclick = () => step(past, future); $('redo').onclick = () => step(future, past);
$('name').onchange = e => { const v = e.target.value.trim().toLowerCase().replace(/[^a-z0-9_-]+/g, '-').replace(/^[-_]+/, '').slice(0, 40).replace(/[-_]+$/, '') || 'my-scene'; scene.name = e.target.value = v; commit(); };
async function make() {                 // build for Max; false when it failed
  if (!(await mayreplace())) return null; const b = $('build'), s = JSON.stringify(scene); b.disabled = $('play').disabled = $('walk').disabled = true; b.textContent = 'Building…';
  try { const r = await post('api/build'); built = s; home = scene.name; dirty = JSON.stringify(scene) !== s; status(); scenes(); return r; } catch (e) { toast(e.message, 12); return null; } finally { b.disabled = $('play').disabled = $('walk').disabled = false; b.textContent = 'Build for Max'; }
}
$('build').onclick = async () => { const r = await make(); if (r) toast(`Built in ${r.seconds} s: ${r.triangles.toLocaleString()} triangles, ${r.texture}% of the texture page.\nIn Max, click "scenes", then pick "${r.name}" from the menu.${r.warnings.length ? '\n' + r.warnings.join('\n') : ''}`, 14); };

// ---------- play and walk: the scripts Max runs, on the files Max reads ----------
let test = null, LOOKS = {}, sources = null;
function script(code, outlet, files, names) {
  class File { constructor(n) { this.s = files[n]; this.isopen = this.s !== undefined; this.eof = this.isopen ? this.s.length : 0; this.position = 0; } readstring(n) { const s = this.s.substr(this.position, n); this.position += s.length; return s; } close() {} }
  class JitterMatrix { constructor() { this.name = 'm'; } setcell1d() {} }
  return new Function('outlet', 'File', 'JitterMatrix', 'post', 'error', 'arrayfromargs', 'messagename', 'autowatch', 'inlets', 'outlets', code + '\n;return function (n, v) { return eval(n); };')(outlet, File, JitterMatrix, console.log, console.warn, a => Array.from(a), '', 0, 1, 1);
}
function readjxf(buf) { const v = new DataView(buf), b = new Uint8Array(buf); let i = 12; while (String.fromCharCode(...b.subarray(i, i + 4)) !== 'MTRX') i += v.getUint32(i + 4); i += v.getUint32(i + 8); const out = new Float32Array((buf.byteLength - i) / 4); for (let k = 0; k < out.length; k++) out[k] = v.getFloat32(i + k * 4); return out; }
async function trial(walking) {
  stopplacing(); if (JSON.stringify(scene) !== built && !(await make())) return;
  try {
    const base = 'max/psx_' + scene.name, get = async (u, how) => { const r = await fetch(u); if (!r.ok) throw Error('Missing ' + u); return r[how](); };
    const [a, m, png, js, walkjs] = await Promise.all([get(base + '.jxf', 'arrayBuffer'), get(base + '_mover.jxf', 'arrayBuffer'), get(base + '.png', 'blob'), get(base + '_scene.json', 'text'), get(base + '_walk.json', 'text')]), files = { [`psx_${scene.name}_scene.json`]: js, [`psx_${scene.name}_walk.json`]: walkjs };
    const t = { mat: {}, sky: {}, cam: {}, mover: {}, tex: await texture(png), still: mesh(readjxf(a)), moving: mesh(readjxf(m)) };
    t.walk = script(sources.walk, (o, ...v) => { if (o === 0) t.cam[v[0]] = v.slice(1); else if (o === 2 && v[0] === 'scn') t.scenes(v[2])(...v.slice(3)); }, files);
    t.scenes = script(sources.scenes, (o, ...v) => { if (o < 2) (o ? t.sky : t.mat)[v[1]] = v.slice(2); else if (o === 2) t.cam[v[0]] = v.slice(1); else if (o === 5) t.mover[v[0]] = v.slice(1); else if (o === 8) t.walk(v[0])(...v.slice(1)); }, files);
    for (const n of ['pos', 'right', 'up', 'fwd', 'tanfov', 'lap']) t.walk('hook')('scn', n, 'v_' + n); t.walk('viewsize')(1280, 720);
    t.scenes('scene')(scene.name); t.scenes('walk')(walking ? 1 : 0); t.free = () => { t.still.free(); t.moving.free(); gl.deleteTexture(t.tex); };
    test = t; mode = walking ? 'walk' : 'play'; $('stage').classList.add('wide'); $('leave').hidden = false; $('toast').hidden = true; hint(); over.focus();
  } catch (e) { toast(e.message); }
}
function leave() { if (test) test.free(); test = null; mode = 'edit'; drag = null; $('stage').classList.remove('wide'); $('leave').hidden = true; hint(); }
$('play').onclick = () => trial(false); $('walk').onclick = () => trial(true); $('leave').onclick = leave; $('psx').onchange = () => $('psx').blur();

function frame() {
  if (mode === 'edit') {
    const k = scene.look; things = visible();
    const fx = k.effects || {}, more = effects(fx); if (fx.drift) more.scramble_shift = [(performance.now() / 1000 * fx.drift) % 1, (performance.now() / 1000 * fx.drift * .37) % 1];
    draw(eyeview(), FOV, things.map(t => ({ m: t.d.m, tex: t.d.tex })), { ...k, ...(fx.warp === 0 && { affine: [0] }), ...more, sun_dir: sundir(k.sun_angle, k.sun_height), flicker: [k.flicker || 0], time: [performance.now() / 1000 % 1000], fog_radial: [1], ...far(k) }, { fog_color: k.fog_color, zenith: k.zenith, stars: [k.stars || 0], ...(more.bits && { bits: more.bits }), ...(more.dither && { dither: more.dither }) }, Math.max(.1, cam.dist * .008), 3000); meter();
  } else {
    if (mode === 'walk') test.walk('bang')(); test.scenes('bang')(); const p = test.mover.position || [0, 0, 0], a = (test.mover.rotatexyz || [0, 0, 0])[1] * RAD, c = Math.cos(a), s = Math.sin(a), W = new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, ...p, 1]);
    const v = mode === 'walk' ? test.scenes('view') : looking(test.cam.position, test.cam.lookat), out = [{ m: test.still, tex: test.tex }, { m: test.moving, tex: test.tex, world: W }];
    draw({ pos: v.pos, right: v.right, up: v.up, fwd: v.fwd }, 50, out, test.mat, test.sky, (test.cam.near_clip || [.1])[0], (test.cam.far_clip || [300])[0]);
  }
  overlay(); requestAnimationFrame(frame);
}
// from far away the fog would hide everything you are working on, so it starts behind the middle of the view
const far = k => { const d = Math.max(0, cam.dist - 6); return { fog_range: [k.fog_range[0] + d, k.fog_range[1] + d] }; };

(async () => {
  const text = u => fetch(u).then(r => r.text()); [MAT, SKY] = await Promise.all([material('psx.material.jxs'), material('psx.sky.jxs')]); quad = mesh(new Float32Array([[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]].flatMap(p => [...p, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])));
  sources = { scenes: await text('max/psx.scenes.js'), walk: await text('max/psx.walk.js') }; const demo = script(sources.scenes, () => {}, {}); along = demo('loop'); effects = demo('effects'); const S = demo('SCENES');
  for (const n in S) { const m = S[n].material, d = norm(m.sun_dir); LOOKS[n] = { fog_color: m.fog_color, fog_range: m.fog_range, ambient: m.ambient, sun_color: m.sun_color, sun_height: Math.round(Math.asin(d[1]) / RAD), sun_angle: Math.round(Math.atan2(d[0], d[2]) / RAD), flicker: m.flicker[0], zenith: S[n].sky.zenith, stars: S[n].sky.stars[0] }; }
  await models(); $('q').oninput = list; $('src').onchange = list; await scenes();
  $('add').onclick = () => $('file').click(); $('file').onchange = () => { addfiles([...$('file').files]); $('file').value = ''; }; $('rescan').onclick = async () => { for (const k of pieces.keys()) if (k.includes('"mine/')) pieces.delete(k); await models(); toast('Looked in the models folder again'); };
  addEventListener('dragover', e => e.preventDefault()); addEventListener('drop', e => { e.preventDefault(); if (e.dataTransfer.files.length) addfiles([...e.dataTransfer.files]); });
  let draft = null; try { draft = JSON.parse(localStorage.getItem('psxkit-draft')); } catch {} if (draft && draft.items && draft.items.length) { load(draft, null); home = known.includes(draft.name) ? draft.name : null; } else { load(blank(), null); }
  hint(); status(); addEventListener('beforeunload', e => { if (dirty && scene.items.length) e.preventDefault(); });
  window.editor = { get scene() { return scene; }, get test() { return test; }, get things() { return things; }, get mode() { return mode; }, cam, load, project, aim };   // for the console and tests
  requestAnimationFrame(frame);
})().catch(e => { document.body.textContent = 'The editor could not start: ' + e.message; });
