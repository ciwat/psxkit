// Drives the PSX demo scenes.
// in:  bang = next frame | scene dungeon|city|mars|hangar|fossils|reef|statues|anatomy|colossus | reload | reset | speed 1.
//      scene <name> also plays scenes made in the scene editor (psx_<name>_scene.json) | scenes = fill the menu
//      step = new texture scramble | tempo <bpm> = step by itself on every beat, 0 = off
//      walk 1|0 = walk around with [v8 psx.walk.js], or follow the guided camera
//      set <param> <values> = override any psx.material param until "clear"
// out: 0 material  1 sky  2 jit.gl.camera  3 world matrix  4 mover matrix  5 mover mesh  6 texture  7 sky mesh  8 psx.walk.js  9 scene menu
autowatch = 1;
outlets = 10;

var walking = 0, view = { pos: [0, 0, 0], right: [1, 0, 0], up: [0, 1, 0], fwd: [0, 0, -1], tanfov: [0.829, 0.466], lap: 0 };
var seed = 0, bpm = 0, beat = 0;
var FOV = 50, ASPECT = 16 / 9;         // vertical lens angle, node width / height

function loop(points, u) {              // closed Catmull-Rom path, u in 0..1
    var n = points.length, x = (u - Math.floor(u)) * n, i = Math.floor(x), f = x - i, r = [];
    var a = points[(i + n - 1) % n], b = points[i % n], c = points[(i + 1) % n], d = points[(i + 2) % n];
    for (var k = 0; k < b.length; k++)
        r.push(0.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f
             + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f * f * f));
    return r;
}
function hills(x, z) {                  // same ground as bake_demo_scenes.py
    var d = Math.sqrt(x * x + z * z), a = Math.min(Math.max((d - 17) / 16, 0), 1);
    return a * a * (3 - 2 * a) * (2.2 + 1.8 * Math.sin(x * 0.21 + 1) * Math.cos(z * 0.17) + 1.2 * Math.sin(x * 0.4 - z * 0.33));
}

// eye x y z, target x y z
var HALL = [[0, 2.1, -3, 0, 1.9, -14], [-0.9, 1.9, -13, 0.8, 1.7, -24], [0.9, 1.7, -23, -0.3, 1.6, -34],
            [0.6, 1.8, -30.5, 0, 1.6, -38], [-1.2, 1.7, -31, -0.6, 1.7, -38], [-0.6, 2.4, -26, -3, 2.0, -20],
            [0.8, 2.3, -19, 0.2, 2.0, -8], [0.6, 2.0, -9, 0, 1.9, 1], [-0.4, 2.0, -4.5, -3.5, 2.0, -6]];

var HANGAR = [[0, 2.2, 17, 0, 2.5, 0], [-9, 2.6, 13, -2, 2, 0], [-15, 2.0, 3, -7, 1.8, -3], [-11, 3.4, -11, -1, 2.4, -2],
              [2, 4.4, -16, 0, 2, 0], [13, 3.0, -11, 5, 1.8, -2], [15.5, 2.0, 1, 8, 1.7, 2], [9, 2.2, 13, 2, 2.2, 1]];
var BONES = [[0, 2.0, 13, 0, 2.6, 0], [-6.5, 2.3, 10, -1.5, 2.4, 0], [-11, 2.6, 3, -3, 2.2, -1], [-8, 2.2, -7, 0, 2.2, -1],
             [0, 3.2, -11, 0, 2.2, 0], [8, 2.2, -8, 1, 2.2, 0], [11.5, 2.4, 2, 3.5, 2.3, 0], [6.5, 1.9, 10, 1.5, 2.6, 0]];

var SCENES = {
    hangar: {
        material: { fog_color: [0.09, 0.13, 0.2], fog_range: [12, 46], ambient: [0.3, 0.33, 0.42],
                    sun_dir: [0.3, 1, 0.4], sun_color: [0.3, 0.32, 0.36], flicker: [0] },
        sky: { zenith: [0.015, 0.02, 0.05], stars: [0] },
        frame: function (t) {                                   // the X-1 circles overhead
            var a = t * 0.35, x = 12 * Math.cos(a), z = 12 * Math.sin(a), hx = -Math.sin(a), hz = Math.cos(a);
            return { eye: loop(HANGAR, t / 48),
                position: [x, 7.2 + 0.4 * Math.sin(t * 0.8), z], rotate: [0, Math.atan2(-hx, -hz) * 180 / Math.PI, 0],
                lights: [[x - hx * 4.5, 7.2, z - hz * 4.5, 9, 1.0, 0.45, 0.1],
                         [x, 4, z, 8, 0.35, 0.4, 0.5]] };
        }
    },
    fossils: {
        material: { fog_color: [0.05, 0.035, 0.06], fog_range: [9, 34], ambient: [0.4, 0.37, 0.48],
                    sun_dir: [-0.3, 1, 0.2], sun_color: [0.1, 0.1, 0.16], flicker: [0] },
        sky: { zenith: [0.01, 0.01, 0.02], stars: [0] },
        frame: function (t) {
            var a = t * 0.5;
            return { eye: loop(BONES, t / 50),
                position: [0, 3.2 + 0.15 * Math.sin(t * 1.3), 5.5], rotate: [0, t * 40, 0],
                lights: [[7 * Math.cos(a), 1.6, 5 * Math.sin(a), 7, 0.15, 0.55, 0.8],
                         [-7 * Math.cos(a), 2.4, -5 * Math.sin(a), 7, 0.8, 0.25, 0.4]] };
        }
    },
    reef: {
        material: { fog_color: [0.05, 0.33, 0.42], fog_range: [5, 32], ambient: [0.26, 0.42, 0.5],
                    sun_dir: [0.2, 1, 0.3], sun_color: [0.42, 0.55, 0.5], flicker: [0] },
        sky: { zenith: [0.25, 0.68, 0.72], stars: [0] },
        frame: function (t) {
            var c = -t * 0.11, a = t * 0.16, r = 5.2, l = [], i;
            for (i = 0; i < 4; i++)                             // light rippling over the sea bed
                l.push([8 * Math.sin(t * (0.31 + 0.07 * i) + i * 1.7), 2.4, 8 * Math.cos(t * (0.27 + 0.05 * i) + i * 2.3), 6,
                        0.3 + 0.2 * Math.sin(t * 2.3 + i), 0.55 + 0.2 * Math.sin(t * 2.3 + i), 0.5]);
            return { eye: [13 * Math.cos(c), 2.5 + 0.7 * Math.sin(t * 0.3), 13 * Math.sin(c), 0, 1.7, 0],
                position: [r * Math.cos(a), 0.05 + 0.08 * Math.abs(Math.sin(t * 6)), r * Math.sin(a)],
                rotate: [0, -a * 180 / Math.PI + 90 + 4 * Math.sin(t * 6), 0], lights: l };   // crabs walk sideways
        }
    },
    statues: {
        material: { fog_color: [0.88, 0.5, 0.42], fog_range: [14, 52], ambient: [0.4, 0.34, 0.5],
                    sun_dir: [0.72, 0.42, 0.6], sun_color: [0.22, 0.13, 0.1], flicker: [0] },
        sky: { zenith: [0.2, 0.14, 0.42], stars: [0.5] },
        frame: function (t) {                                   // the skater laps the plinth
            var a = t * 0.6, c = t * 0.1, r = 5.9, x = r * Math.sin(a), z = r * Math.cos(a), e = 8.9 + 0.25 * Math.sin(t * 0.17);
            return { eye: [e * Math.sin(c), 2.6 + 0.9 * Math.sin(t * 0.23), e * Math.cos(c), 0, 2.9, 0],
                position: [x, 0.02, z], rotate: [0, a * 180 / Math.PI + 90 + 12 * Math.sin(t * 3), 0],
                lights: [[x * 0.85, 2.2, z * 0.85, 5, 0.3, 0.45, 0.7],
                         [0, 5, 5, 9, 0.35, 0.2, 0.1]] };
        }
    },
    anatomy: {
        material: { fog_color: [0.03, 0.09, 0.1], fog_range: [10, 34], ambient: [0.24, 0.32, 0.34],
                    sun_dir: [0.1, 1, 0.2], sun_color: [0.12, 0.16, 0.15], flicker: [0] },
        sky: { zenith: [0.01, 0.025, 0.035], stars: [0] },
        frame: function (t) {                                   // the bone helix turns, the camera drifts the other way
            var c = -t * 0.12, a = t * 0.7, e = 7.3 + 0.6 * Math.sin(t * 0.21), w = 4 * Math.sin(t * 0.14);
            return { eye: [e * Math.sin(c), 2.9 + 1.5 * Math.sin(t * 0.16), e * Math.cos(c), w * Math.sin(c + 1.6), 2.8, w * Math.cos(c + 1.6)],
                position: [0, 0.1, 0], rotate: [0, t * 16, 0],
                lights: [[10 * Math.sin(a), 3.4, 10 * Math.cos(a), 8, 0.9, 0.18, 0.12],
                         [-10 * Math.sin(a), 3.4, -10 * Math.cos(a), 8, 0.1, 0.45, 0.9],
                         [0, 7, 0, 9, 0.75, 0.8, 0.7], [0, 5, 0, 5, 0.12, 0.15, 0.12]] };
        }
    },
    colossus: {
        material: { fog_color: [0.96, 0.66, 0.54], fog_range: [18, 78], ambient: [0.36, 0.28, 0.46],
                    sun_dir: [0.82, 0.33, 0.48], sun_color: [0.16, 0.1, 0.06], flicker: [0] },
        sky: { zenith: [0.24, 0.42, 0.66], stars: [0] },
        frame: function (t) {                                   // a fish swims through the desert air
            var c = 0.5 + 0.95 * Math.sin(t * 0.085), e = 20 + 2.5 * Math.sin(t * 0.13), a = t * 0.32, r = 9.5;
            var x = r * Math.sin(a), z = r * Math.cos(a) - 1;
            return { eye: [e * Math.sin(c), 3.6 + 1.1 * Math.sin(t * 0.19), e * Math.cos(c), -0.5, 3.4, -2],
                position: [x, 6.6 + 0.9 * Math.sin(t * 0.7), z], rotate: [0, a * 180 / Math.PI + 90 + 9 * Math.sin(t * 5), 0],
                lights: [[x, 5.2, z, 6, 0.2, 0.4, 0.5]] };
        }
    },
    dungeon: {
        material: { fog_color: [0.035, 0.03, 0.075], fog_range: [5, 32], ambient: [0.2, 0.2, 0.32],
                    sun_dir: [0.2, 1, 0.3], sun_color: [0.08, 0.08, 0.14], flicker: [0.45] },
        sky: { zenith: [0.01, 0.01, 0.03], stars: [0] },
        frame: function (t) {
            var a = t * 0.7, wx = Math.sin(a) * 2, wz = -20 + 14 * Math.sin(t * 0.23);
            return { eye: loop(HALL, t / 45),
                position: [0, 2.7 + 0.15 * Math.sin(t * 2), -36.6], rotate: [0, t * 90, 0],
                lights: [[wx, 1.4 + 0.5 * Math.sin(t * 1.9), wz, 6, 0.1, 0.7, 0.45],      // green wisp
                         [0, 2.6, -35.2, 5, 0.6, 0.45, 0.2]] };
        }
    },
    city: {
        material: { fog_color: [0.1, 0.075, 0.17], fog_range: [10, 54], ambient: [0.3, 0.3, 0.46],
                    sun_dir: [-0.4, 0.7, 0.5], sun_color: [0.1, 0.13, 0.26], flicker: [0] },
        sky: { zenith: [0.01, 0.015, 0.06], stars: [1] },
        frame: function (t) {                                   // the street repeats every 30 units
            var z = -((t * 8) % 30), on = Math.floor(t * 5) % 2, sway = 0.5 * Math.sin(t * 0.4);
            if (walking) {                                      // one car on an endless street, seen from wherever you are
                var me = view.pos[2] - view.lap * 30, gap = -t * 8 - me + 64;
                z = view.pos[2] + gap - Math.floor(gap / 128) * 128 - 64;
            }
            return { eye: [0.4 + sway, 2.7, z + 8.5, 0.7, 1.3, z - 6],
                position: [0.85, 0.5 + 0.02 * Math.sin(t * 23), z], rotate: [0, 180, 0],
                lights: [[0.3, 2.0, z, 10, on ? 1.5 : 0, 0, 0.05], [1.4, 2.0, z, 10, 0, 0.1, on ? 0 : 1.8],
                         [0.85, 1.0, z - 5, 8, 0.8, 0.75, 0.6]] };
        }
    },
    mars: {
        material: { fog_color: [0.72, 0.42, 0.26], fog_range: [18, 68], ambient: [0.42, 0.34, 0.36],
                    sun_dir: [0.7, 0.45, 0.35], sun_color: [0.85, 0.65, 0.45], flicker: [0] },
        sky: { zenith: [0.3, 0.2, 0.24], stars: [0] },
        frame: function (t) {
            var c = t * 0.09, a = -t * 0.2, cx = 27 * Math.cos(c), cz = 27 * Math.sin(c);
            var x = 21 * Math.cos(a), z = 21 * Math.sin(a), blink = (t % 1.5) < 0.25 ? 2 : 0;
            var hx = Math.sin(a), hz = -Math.cos(a);            // heading
            return { eye: [cx, hills(cx, cz) + 4, cz, 0, 1.8, 0],
                position: [x, hills(x, z) + 0.45, z], rotate: [0, Math.atan2(hx, hz) * 180 / Math.PI, 0],
                lights: [[x + hx * 5, hills(x, z) + 1.5, z + hz * 5, 8, 0.9, 0.8, 0.6],
                         [11, 5.4, 11, 13, blink, blink * 0.15, 0]] };
        }
    }
};

// ---- scenes from the scene editor -------------------------------------------
var BUILTIN = ["dungeon", "city", "mars", "hangar", "fossils", "reef", "statues", "anatomy", "colossus"];

function readjson(name) {
    var f = new File(name, "read"), text = "", part;
    if (!f.isopen) return null;
    while (f.position < f.eof) {
        part = f.readstring(16384);
        if (!part) break;
        text += part;
    }
    f.close();
    try { return JSON.parse(text); } catch (e) { post("psx.scenes: " + name + " is damaged: " + e + "\n"); return null; }
}
function scenes() {                     // fill a umenu
    var list = readjson("psx_scene_list.json") || [], i;
    outlet(9, "clear");
    for (i = 0; i < BUILTIN.length; i++) outlet(9, "append", BUILTIN[i]);
    for (i = 0; i < list.length; i++) outlet(9, "append", list[i]);
}
function sundir(angle, height) {        // degrees: angle 0 = towards +z, 90 = towards +x
    var a = angle * Math.PI / 180, h = height * Math.PI / 180;
    return [Math.cos(h) * Math.sin(a), Math.sin(h), Math.cos(h) * Math.cos(a)];
}
// the "effects" of a scene's look -> shader settings
function effects(e) {
    var out = {}, k, w = e.wobble || 1;
    for (k in { silhouette: 1, scramble: 1, scramble_cells: 1, bits: 1, dither: 1 }) if (e[k] !== undefined) out[k] = [e[k]];
    if (w !== 1) out.snap = [320 / w, 180 / w];
    return out;
}
function custom(s) {                    // scene file -> an entry like those in SCENES
    var k = s.look, m = s.mover, home = m ? s.items[m.item].pos : [0, -999, 0], c = s.camera || {}, path = c.path || [];
    var seconds = c.seconds || 40, o = c.orbit || { center: [0, 1.5, 0], radius: 10, height: 3 };
    var fx = k.effects || {}, material = { fog_color: k.fog_color, fog_range: k.fog_range, ambient: k.ambient,
        sun_dir: sundir(k.sun_angle, k.sun_height), sun_color: k.sun_color, flicker: [k.flicker || 0] }, extra = effects(fx), n;
    for (n in extra) material[n] = extra[n];
    return {
        far: Math.max(150, k.fog_range[1] * 1.15),          // large maps see further
        flat: fx.warp === 0,                                // no texture warp
        material: material,
        sky: { zenith: k.zenith, stars: [k.stars || 0] },
        frame: function (t) {
            var a = t / seconds * 2 * Math.PI, eye, p = home.slice(), turn = 0, lights = [], l;
            if (path.length > 1) eye = loop(path, t / seconds);
            else if (path.length) eye = path[0];
            else eye = [o.center[0] + o.radius * Math.sin(a), o.height, o.center[2] + o.radius * Math.cos(a)].concat(o.center);
            if (m) {
                a = t * (m.speed || 0) * Math.PI / 180;
                if (m.motion == "orbit") {              // laps a point, facing the way it goes
                    p[0] += (m.radius || 0) * Math.sin(a); p[2] += (m.radius || 0) * Math.cos(a);
                    turn = a * 180 / Math.PI + 90;
                } else turn = t * (m.speed || 0);
                p[1] += (m.bob || 0) * Math.sin(t * 2);
                l = m.light;
                if (l && l.radius > 0) lights.push([p[0], p[1] + 0.5, p[2], l.radius].concat(l.color));
            }
            var params = fx.drift ? { scramble_shift: [(t * fx.drift) % 1, (t * fx.drift * 0.37) % 1] } : null;
            return { eye: eye, position: p, rotate: [0, turn, 0], lights: lights, params: params };
        }
    };
}

var current = "dungeon", clock = 0, last = 0, rate = 1, overrides = {};
var quad = new JitterMatrix(3, "float32", 6);

function send(o, name, v) { outlet.apply(this, [o, "param", name].concat(v)); }
function params() {
    var s = SCENES[current], k;
    var plain = { snap: [320, 180], bits: [5], dither: [1], silhouette: [0], scramble: [0], scramble_cells: [16], scramble_shift: [0, 0] };
    for (k in plain) if (!s.material[k]) apply(k, plain[k]);     // or the last scene's effects would stay on
    for (k in s.material) apply(k, s.material[k]);
    for (k in s.sky) send(1, k, s.sky[k]);
    send(1, "fog_color", s.material.fog_color);
    send(0, "affine", [s.flat ? 0 : walking ? 0.7 : 1]);      // full warp swims underfoot
    send(0, "fog_radial", [walking]);
    for (k in overrides) apply(k, overrides[k]);
}
function apply(k, v) {
    send(0, k, v);
    if (k == "fog_color" || k == "bits" || k == "dither") send(1, k, v);
}
// ---- camera from psx.walk.js, sent every frame through its hooks ----
function v_pos(x, y, z) { view.pos = [x, y, z]; }
function v_right(x, y, z) { view.right = [x, y, z]; }
function v_up(x, y, z) { view.up = [x, y, z]; }
function v_fwd(x, y, z) { view.fwd = [x, y, z]; }
function v_tanfov(x, y) { view.tanfov = [x, y]; }
function v_lap(n) { view.lap = n; }

function walk(v) { walking = v ? 1 : 0; camera(); }
function camera() {
    outlet(2, "locklook", walking ? 0 : 1);
    outlet(8, "walkscene", current, walking);
    if (!walking) { outlet(2, "lens_angle", FOV); outlet(2, "near_clip", 0.2); outlet(2, "far_clip", SCENES[current].far || 150); }
}
function scene(name) {
    if (BUILTIN.indexOf(name) < 0) {    // read again every time, so a rebuilt scene shows its changes
        var file = readjson("psx_" + name + "_scene.json");
        if (!file) { post("psx.scenes: no scene called " + name + "\n"); return; }
        SCENES[name] = custom(file);
    }
    current = name; reload(); reset(); bang();
}
function reload() {
    var xy = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]];
    for (var i = 0; i < 6; i++) quad.setcell1d(i, xy[i][0], xy[i][1], 0);
    outlet(7, "jit_matrix", quad.name);
    outlet(6, "read", "psx_" + current + ".png");
    outlet(3, "read", "psx_" + current + ".jxf"); outlet(3, "bang");
    outlet(4, "read", "psx_" + current + "_mover.jxf"); outlet(4, "bang");
    camera();
    params();
}
function reset() { clock = 0; last = Date.now(); }
function speed(v) { rate = v; }
function step() { seed = (seed + 1) % 65536; send(0, "scramble_seed", [seed]); }
function tempo(v) { bpm = Math.max(v, 0); beat = 0; }
function set() { var a = arrayfromargs(arguments), k = a.shift(); overrides[k] = a; apply(k, a); }
function clear() {
    overrides = {}; seed = 0; bpm = 0;
    var d = { snap: [320, 180], affine: [1], bits: [5], dither: [1], fog_amount: [1], baked: [1], silhouette: [0], flipv: [0],
              scramble: [0], scramble_seed: [0], scramble_cells: [16], scramble_shift: [0, 0] };
    for (var k in d) apply(k, d[k]);
    params();
}
function norm(v) { var l = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function mul(v, s) { return [v[0] * s, v[1] * s, v[2] * s]; }

function bang() {
    var now = Date.now();
    clock += Math.min(now - last, 250) / 1000 * rate;
    if (bpm > 0) { beat += (now - last) / 60000 * bpm; if (beat >= 1) { beat %= 1; step(); } }
    last = now;
    params();                           // resent every frame so a late shader compile can't miss them
    frame(clock);
}
function frame(t) {
    var f = SCENES[current].frame(t), e = f.eye, i;
    send(0, "time", [t]);
    if (f.params) for (var n in f.params) if (!overrides[n]) send(0, n, f.params[n]);
    for (i = 0; i < 4; i++) {
        var l = f.lights[i] || [0, 0, 0, 1, 0, 0, 0];
        send(0, "l" + i + "_pos", l.slice(0, 4)); send(0, "l" + i + "_color", l.slice(4, 7));
    }
    if (!walking) { outlet(2, "position", e[0], e[1], e[2]); outlet(2, "lookat", e[3], e[4], e[5]); }
    outlet(5, "position", f.position[0], f.position[1], f.position[2]);
    outlet(5, "rotatexyz", f.rotate[0], f.rotate[1], f.rotate[2]);
    if (walking) {
        send(1, "cam_fwd", view.fwd); send(1, "cam_right", mul(view.right, view.tanfov[0])); send(1, "cam_up", mul(view.up, view.tanfov[1]));
        return;
    }
    var h = Math.tan(FOV * Math.PI / 360);
    var fwd = norm([e[3] - e[0], e[4] - e[1], e[5] - e[2]]), right = norm(cross(fwd, [0, 1, 0])), up = cross(right, fwd);
    send(1, "cam_fwd", fwd); send(1, "cam_right", mul(right, h * ASPECT)); send(1, "cam_up", mul(up, h));
}
