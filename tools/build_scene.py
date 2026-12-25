#!/usr/bin/env python3
"""Build a scene file into everything Max needs:
python tools/build_scene.py max/psx_<name>_scene.json [--library path/to/open-models] [--out max]

Writes psx_<name>.jxf, _mover.jxf, .png, _walk.json, _credits.txt and the scene list for the patch menu.
The format is described in docs/scene-file.md. Without --library, models are downloaded once and kept.
"""
import argparse, contextlib, glob, io, json, os, re, struct, time, urllib.parse, urllib.request
import numpy as np
import trimesh
from PIL import Image
from psx_bake import Bake, rot_y
from psx_shapes import SQ, checks, column, maths_quads, picture_quads, solid_quads, surface, tile
from psx_terrain import SHAPES as LANDFORMS, add_terrain, height_function, place_scatter

DEMOS = 'dungeon city mars hangar fossils reef statues anatomy colossus'.split()
REMOTE = 'https://raw.githubusercontent.com/ciwat/open-models/main/'
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'psxkit')
PAGE = 512
SHAPES = {'box': 'Box', 'column': 'Column', 'steps': 'Steps', 'crystal': 'Crystal', 'cluster': 'Crystal cluster',
          'arch': 'Arch', 'dome': 'Dome', 'sphere': 'Sphere', 'ring': 'Ring', 'ramp': 'Ramp', 'tube': 'Tube',
          'knot': 'Knot', 'mobius': 'Moebius strip', 'helix': 'Double helix', 'attractor': 'Lorenz attractor', 'sponge': 'Menger sponge', 'spiral': 'Spiral stair',
          'lattice': 'Lattice cage', 'buckyball': 'Buckyball', 'dendrite': 'Dendrite', 'gyroid': 'Gyroid'}
MATHS = ('knot', 'mobius', 'helix', 'attractor', 'sponge', 'spiral', 'lattice', 'buckyball', 'dendrite', 'gyroid')
TEXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')
DETAIL = {'low': (500, 64), 'high': (2000, 128), 'max': (4500, 256)}        # triangles, texture size

class SceneError(ValueError): pass

def check_name(name):
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,39}', name) or name.endswith(('_mover', '_walk', '_scene')):
        raise SceneError('Scene names use lower-case letters, numbers, - and _, up to 40 characters.')
    if name in DEMOS: raise SceneError('"%s" is one of the demo scenes. Pick another name.' % name)
    return name

MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
KINDS = ('.glb', '.stl', '.obj', '.ply')

def slug(name): return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:60] or 'model'

def asset_info(path):
    """What a GLB says about itself: Sketchfab writes the author, licence and address there. Also counts triangles."""
    try:
        with open(path, 'rb') as f:
            if path[-4:].lower() != '.glb' or f.read(4) != b'glTF': return {}, 0
            f.read(8); n, _ = struct.unpack('<II', f.read(8)); g = json.loads(f.read(min(n, 50_000_000)))
        acc = g.get('accessors', []); t = sum(acc[p.get('indices', p['attributes']['POSITION'])]['count']//3 for m in g.get('meshes', []) for p in m['primitives'] if p.get('mode', 4) == 4)
        x = g.get('asset', {}).get('extras'); return x if isinstance(x, dict) else {}, t
    except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error, AttributeError): return {}, 0

def my_models(folder=None):
    """Rows for the files in models/, keyed "mine/<name>"."""
    folder = folder or MODELS; rows = {}
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        stem, ext = os.path.splitext(f); p = os.path.join(folder, f)
        if ext.lower() not in KINDS or not os.path.isfile(p): continue
        key = 'mine/' + slug(stem); k = 2
        while key in rows: key = 'mine/%s-%d' % (slug(stem), k); k += 1
        x, tris = asset_info(p); note = os.path.join(folder, stem + '.txt'); text = lambda n: ' '.join(str(x.get(n) or '').split())[:200]; credit = ''
        if os.path.isfile(note):
            with open(note, encoding='utf-8', errors='replace') as h: credit = ' '.join(h.read(400).split())
        rows[key] = dict(source='mine', id=key[5:], kind='model', title=text('title') or stem, triangles=dict(after=tris), local=p, changed=os.stat(p).st_mtime_ns,
                         license=credit or text('license') or 'licence not recorded', creator='' if credit else text('author'), sourceUrl='' if credit else text('source'))
    return rows

class Library:
    """Models by "source/id", from a clone of open-models or downloaded on demand."""
    def __init__(self, root=None):
        self.root = os.path.abspath(root) if root else None
        with open(self.file('manifest.jsonl'), encoding='utf-8') as f: rows = [json.loads(l) for l in f if l.strip()]
        self.rows = {r['source'] + '/' + r['id']: r for r in rows if r.get('kind') == 'model'}; self.rescan()
    def rescan(self):
        self.rows = {**{k: r for k, r in self.rows.items() if not k.startswith('mine/')}, **my_models()}
    def file(self, rel):
        if self.root:
            p = os.path.join(self.root, *rel.split('/'))
            if not os.path.isfile(p): raise SceneError('Not in the model library: ' + rel)
            return p
        p = os.path.join(CACHE, 'open-models', *rel.split('/'))
        if not os.path.isfile(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            try:
                with urllib.request.urlopen(REMOTE + urllib.parse.quote(rel), timeout=60) as r: data = r.read()
            except OSError as e: raise SceneError('Could not download %s (%s). A local copy of open-models avoids this: --library' % (rel, e))
            with open(p + '.part', 'wb') as f: f.write(data)
            os.replace(p + '.part', p)
        return p
    def row(self, model):
        if model.startswith('mine/') and (model not in self.rows or not os.path.isfile(self.rows[model]['local'])): self.rescan()
        if model not in self.rows: raise SceneError(('Your model "%s" is not in the models folder.' % model[5:]) if model.startswith('mine/') else 'No model called "%s" in the library.' % model)     # only listed ids ever become paths
        return self.rows[model]
    def glb(self, model): r = self.row(model); return r['local'] if 'local' in r else self.file(r['path'] + '/model.glb')
    def thumb(self, model): return self.file(self.row(model)['path'] + '/thumb.webp')

def is_scan(model):
    """Scans are rebuilt at low-poly density and sized by their longest side. Kits and shapes keep their own scale."""
    return not model.startswith(('kaykit/', 'shape/'))

def rgb(c): return tuple(int(round(np.clip(v, 0, 1)*255)) for v in c)

def prism(r, h, tip, at=(0, 0, 0), lean=0., yaw=0., sides=6):
    """A pointed crystal as quads."""
    a = np.arange(sides)*2*np.pi/sides; ring = lambda y, k: np.stack([k*r*np.sin(a), 0*a + y, k*r*np.cos(a)], 1)
    lo, hi, top = ring(0, .82), ring(h - tip, 1), np.array([.12*r, h, -.08*r]); V = []
    for i in range(sides):
        j = (i + 1) % sides; V += [(lo[i], lo[j], hi[j], hi[i]), (hi[i], hi[j], top, top)]
    R = rot_y(yaw) @ trimesh.transformations.rotation_matrix(np.radians(lean), [1, 0, 0])[:3, :3]
    return np.array(V) @ R.T + np.array(at)

def textures(): return sorted({f.rsplit('.', 1)[0] for f in os.listdir(TEXTURES) if re.fullmatch(r'[a-z0-9_-]+\.(png|jpg)', f)}) if os.path.isdir(TEXTURES) else []
def picture(name, color=None):
    """A square picture from the textures folder, multiplied by a colour. Returns its page key and image."""
    if name not in textures(): raise SceneError('No picture called "%s" in the textures folder.' % str(name)[:40])
    path = os.path.join(TEXTURES, name + '.png'); img = Image.open(path if os.path.exists(path) else path[:-3] + 'jpg').convert('RGB'); c = tuple(color or (1, 1, 1))
    n = next(k for k in (128, 64, 32) if min(img.size) >= k or k == 32); w = min(img.size); img = img.crop(((img.width - w)//2, (img.height - w)//2, (img.width + w)//2, (img.height + w)//2)).resize((n, n), Image.BOX)
    return ('picture', name, c), Image.fromarray(np.clip(np.asarray(img, float)*np.array(c), 0, 255).astype('u1'))

def shape(b, kind, color, texture=None, repeat=None):
    """One of SHAPES as P, T, N; about one unit big, standing on the floor."""
    if kind not in SHAPES: raise SceneError('No shape called "%s".' % kind)
    t = Bake(); t.page = b.page; key = (kind in ('crystal', 'cluster'), rgb(color))
    if texture:
        rep = [int(v) for v in repeat or (1, 1, 1)]; k, img = picture(texture, color)
        if kind in ('box', 'column', 'sphere', 'dome', 'ring', 'tube'): V, U = picture_quads(kind, rep)
        else:
            if kind in ('crystal', 'cluster', 'steps'): raise SceneError('A %s cannot carry a picture.' % SHAPES[kind].lower())
            V = maths_quads(kind) if kind in MATHS else solid_quads(kind); U = [SQ]*len(V)
        surface(t, k, img, V, U)
    elif kind in MATHS: q = maths_quads(kind); surface(t, ('maths', rgb(color)), tile(rgb(color), 64, 9, .1), q, [SQ]*len(q))
    elif key[0]:
        g = np.asarray(tile(rgb(color), 64, 51, .1), float); g = g*np.linspace(1.2, .5, 64)[:, None, None] + np.linspace(16, 0, 64)[:, None, None]
        g[:, :2] = g[:, :2]*.6 + 90
        img = Image.fromarray(np.clip(g, 0, 255).astype('u1'))
        V = [prism(.22, 1., .3)] if kind == 'crystal' else [prism(.13*s, 1.*s, .28*s, (x, 0, z), l, y) for x, z, s, l, y in
            ((0, 0, 1., 4, 20), (.17, .05, .68, 22, 80), (-.16, .08, .74, 20, -70), (.04, -.17, .6, 24, 170), (-.05, .18, .46, 30, 5), (.2, -.14, .42, 34, 130), (-.2, -.12, .38, 36, 230))]
        surface(t, key, img, np.concatenate(V), [SQ]*sum(len(v) for v in V))
    elif kind in ('arch', 'dome', 'sphere', 'ring', 'ramp', 'tube'):
        q = solid_quads(kind); surface(t, (kind, rgb(color)), tile(rgb(color), 64, 8, .12, 32 if kind in ('arch', 'ramp', 'dome') else None), q, [SQ]*len(q))
    else:
        img = tile(rgb(color), 64, 6, .12, 32); q = []
        if kind == 'column': column(t, key, img, 0, 0, .5, 1.); a = np.arange(8)*np.pi/4; q = [[(0, 1, 0), (.5*np.sin(k), 1, .5*np.cos(k)), (.5*np.sin(k + np.pi/4), 1, .5*np.cos(k + np.pi/4)), (0, 1, 0)] for k in a]
        else:
            for i in range(4 if kind == 'steps' else 1):
                h, z0, z1 = ((i + 1)/4, .5 - i/4, -.5) if kind == 'steps' else (1., .5, -.5)
                q += [((-.5, 0, z0), (.5, 0, z0), (.5, h, z0), (-.5, h, z0)), ((-.5, h, z0), (.5, h, z0), (.5, h, z1), (-.5, h, z1)),
                      ((.5, 0, z0), (.5, 0, z1), (.5, h, z1), (.5, h, z0)), ((-.5, 0, z1), (-.5, 0, z0), (-.5, h, z0), (-.5, h, z1))]
            q.append(((.5, 0, -.5), (-.5, 0, -.5), (-.5, 1, -.5), (.5, 1, -.5)))
        surface(t, key, img, q, [SQ]*len(q))
    A = np.concatenate(t.parts); keep = np.linalg.norm(np.cross(A[:, 1, :3] - A[:, 0, :3], A[:, 2, :3] - A[:, 0, :3]), axis=1) > 1e-9; A = A[keep]
    n = np.cross(A[:, 1, :3] - A[:, 0, :3], A[:, 2, :3] - A[:, 0, :3]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    return A[..., :3], A[..., 3:5], np.repeat(n[:, None], 3, 1)

def piece(b, lib, item):
    """An item's own geometry as P, T, N, with its texture added to b.page."""
    m = item['model']
    if m.startswith('shape/'): return shape(b, m[6:], item.get('color') or ((1, 1, 1) if item.get('texture') else (.6, .6, .65)), item.get('texture'), item.get('repeat'))
    path = lib.glb(m)
    if not is_scan(m): return b.load(path)[:3]
    tris, slot = DETAIL[item.get('detail', 'high')]; tint = item.get('tint')
    try: return b.rebuild(path, tris, slot, tuple(tint) if tint else None, bool(item.get('shell')))[:3]
    except Exception as e:
        if not m.startswith('mine/') or 'page is full' in str(e): raise
        raise SceneError('Could not read your model "%s": %s' % (m[5:], str(e)[:160] or type(e).__name__))

def arrange(item, P, N, pos=None):
    """Turn, size and position. editor.js has the same function: keep them alike."""
    x, y, z = item.get('turn') or (0, 0, 0); r = trimesh.transformations.rotation_matrix; s = item.get('scale', 1)
    R = rot_y(y) @ r(np.radians(z), [0, 0, 1])[:3, :3] @ r(np.radians(x), [1, 0, 0])[:3, :3]; pos = np.asarray(item['pos'] if pos is None else pos, float)
    if is_scan(item['model']):
        Q = P @ R.T; lo, hi = Q.reshape(-1, 3).min(0), Q.reshape(-1, 3).max(0); o = (lo + hi)/2; o[1] = lo[1]
        return (Q - o)*float(np.max(s))/(hi - lo).max() + pos, N @ R.T
    S = np.broadcast_to(np.asarray(s, float), 3); n = (N/S) @ R.T
    return (P*S) @ R.T + pos, n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)

def add_item(b, page, lib, item, edge, pos=None):
    P, T, N = piece(page, lib, item); P, N = arrange(item, P, N, pos)
    b.soup(P, T.copy(), N, np.full_like(P, float(item.get('glow', 0))), 0 if is_scan(item['model']) else item.get('max_edge', edge))

def add_ground(b, g):
    """Returns the height function when there is a landform."""
    if not g or g.get('kind', 'plain') == 'none': return
    if g.get('shape'): return add_terrain(b, g, rgb, picture(g['texture'], g['color']) if g.get('texture') else None)
    x0, z0, x1, z1 = g['bounds']; t = max(float(g.get('tile', 2)), .5); hill = float(g.get('hills', 0)); c = rgb(g['color'])
    line = lambda a, e: a + t*np.arange(int(np.ceil((e - a)/t - 1e-6)) + 1)
    if len(line(x0, x1))*len(line(z0, z1)) > 12000: raise SceneError('The ground has too many tiles: make it smaller or the tiles bigger.')
    img = {'checks': lambda: checks(c, rgb(g.get('color2') or g['color'])), 'slabs': lambda: tile(c, slabs=32)}.get(g.get('kind'), lambda: tile(c))()
    key = 'ground'
    if g.get('texture'): key, img = picture(g['texture'], g['color'])
    b.quad_grid(key, img, line(x0, x1), line(z0, z1), (lambda x, z: hill*(.7*np.sin(x*.21 + .6)*np.cos(z*.17) + .35*np.sin(x*.12 - z*.31))) if hill else None)

def add_scatter(b, page, lib, scene):
    """Many copies of a few models, placed by rule. Returns a warning list."""
    g = scene.get('ground'); warn = []
    if not scene.get('scatter') or not g or g.get('kind') == 'none': return warn
    h = height_function(g) if g.get('shape') else (lambda x, z: np.zeros(np.shape(x))); total = 0
    for n, rule in enumerate(scene['scatter']):
        models = rule.get('models') or [rule['model']]; spots = place_scatter(rule, g, h, n + 1)
        if len(spots) < rule.get('count', 100)*.8: warn.append('only room for %d of %d copies of %s' % (len(spots), rule.get('count', 100), lib.row(models[0])['title'] if models[0] in lib.rows else models[0]))
        for k, model in enumerate(models):
            item = dict(rule, model=model, pos=(0, 0, 0), turn=(0, 0, 0), scale=1); P, T, N = piece(page, lib, item); mine = spots[k::len(models)]
            if not len(mine): continue
            P0, N0 = arrange(item, P, N)
            R = np.stack([rot_y(a) for a in mine[:, 3]]); Q = np.einsum('kj,nij->nki', P0.reshape(-1, 3), R)*mine[:, 4, None, None] + mine[:, None, :3]
            M = np.einsum('kj,nij->nki', N0.reshape(-1, 3), R); total += Q.shape[0]*len(P0)
            if total > 700000: raise SceneError('Scattering makes more than 700,000 triangles. Lower the counts.')
            first = len(b.parts)
            b.soup(Q.reshape(-1, 3, 3), np.tile(T, (len(mine), 1, 1)), M.reshape(-1, 3, 3), np.full((len(mine)*len(P0), 3, 3), float(rule.get('glow', 0))))
            if rule.get('solid') is False: b.softparts += range(first, len(b.parts))
    return warn

def tidy(s):
    """Reject anything malformed before it reaches the file system or numpy."""
    if not isinstance(s, dict): raise SceneError('Not a scene file.')
    check_name(s.get('name')); num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) and abs(v) < 1e5
    vec = lambda v, n: isinstance(v, (list, tuple)) and len(v) == n and all(map(num, v))
    for i, t in enumerate(s.setdefault('items', [])):
        sc = t.get('scale', 1)
        if not (isinstance(t.get('model'), str) and vec(t.get('pos'), 3) and vec(t.get('turn', (0, 0, 0)), 3) and (num(sc) and sc > 0 or vec(sc, 3) and min(sc) > 0)
                and t.get('detail', 'high') in DETAIL and num(t.get('glow', 0)) and (t.get('repeat') is None or vec(t['repeat'], 3) and all(1 <= v <= 100 and v == int(v) for v in t['repeat']) and max(t['repeat'][0]*t['repeat'][1], t['repeat'][0]*t['repeat'][2], t['repeat'][1]*t['repeat'][2]) <= 2500)): raise SceneError('Object %d has a bad position, turn or size.' % (i + 1))
    for i, l in enumerate(s.setdefault('lights', [])):
        if not (vec(l.get('pos'), 3) and vec(l.get('color'), 3) and num(l.get('radius')) and l['radius'] > 0): raise SceneError('Light %d has a bad position, colour or reach.' % (i + 1))
    total = 0
    for i, r in enumerate(s.setdefault('scatter', [])):
        models = r.get('models') or [r.get('model')]; pair = lambda k: r.get(k) is None or vec(r[k], 2)
        if not (all(isinstance(m, str) for m in models) and models and num(r.get('count', 100)) and 0 <= r.get('count', 100) <= 4000 and pair('scale') and pair('height')
                and r.get('detail', 'high') in DETAIL and (r.get('area') is None or vec(r['area'], 3)) and all(num(r.get(k, 0)) for k in ('slope', 'spacing', 'sink', 'glow', 'seed'))):
            raise SceneError('Scatter rule %d is not right: up to 4,000 copies of listed models.' % (i + 1))
        total += r.get('count', 100)
    if total > 8000: raise SceneError('Too many scattered copies: keep it under 8,000.')
    fx = (s.get('look') or {}).get('effects') or {}
    if not isinstance(fx, dict) or not all(num(v) for v in fx.values()): raise SceneError('The effects are not right.')
    g = s.get('ground')
    if g and g.get('shape') and (g['shape'] not in LANDFORMS or not all(num(g.get(k, 1)) for k in ('height', 'feature', 'seed', 'high', 'steep', 'tile'))
            or not all(vec(p, 3) or vec(p, 4) for p in g.get('pads') or []) or not all(len(p.get('points', [])) > 1 and all(vec(q, 2) for q in p['points']) and num(p.get('width', 4)) for p in g.get('paths') or [])
            or not all(vec(c, 3) for c in (g.get('colors') or {}).values() if c) or not (g.get('water') is None or num(g['water']))): raise SceneError('The landform settings are not right.')
    if g and g.get('kind') != 'none' and not (vec(g.get('bounds'), 4) and g['bounds'][0] < g['bounds'][2] and g['bounds'][1] < g['bounds'][3] and vec(g.get('color'), 3)): raise SceneError('The ground has a bad size or colour.')
    return s

def build(scene, lib, out):
    """Write all files for a scene. Returns a report."""
    t0 = time.time(); s = tidy(scene); name = s['name']; b = Bake(128, PAGE, 256); warn = []; m = Bake(); m.page = b.page; edge = s.get('max_edge', 3); said = io.StringIO()
    mover = s.get('mover') or {}; base = os.path.join(out, 'psx_' + name); os.makedirs(out, exist_ok=True)
    with contextlib.redirect_stdout(said):
        try:
            def texels(i):                                     # largest textures first, or the page fragments
                it = s['items'][i]; mo = it['model']
                return 0 if mo.startswith('shape/') and not it.get('texture') else 128 if mo.startswith('shape/') else DETAIL[it.get('detail', 'high')][1] if is_scan(mo) else 128
            order = sorted(range(len(s['items'])), key=texels, reverse=True)
            for i in order:
                it = s['items'][i]; moving = mover.get('item') == i
                add_item(m if moving else b, b, lib, it, edge, (0, 0, 0) if moving else None)
            add_ground(b, s.get('ground'))
            warn = add_scatter(b, b, lib, s)
        except ValueError as e:
            if isinstance(e, SceneError): raise
            raise SceneError('The texture page is full. Use fewer different models, or set some scans to low detail.' if 'page is full' in str(e) else 'Could not read "%s": %s' % (s['items'][i]['model'], e))
        for i, l in enumerate(s['lights']):
            f = l.get('flicker', 0); f = .05 + .09*(i % 10) if f is True else float(f)
            b.light(l['pos'], np.array(l['color'], float)*l.get('strength', 1), l['radius'], f, l.get('core', .2))
        nothing = np.zeros((1, 3, 11)); nothing[..., 1] = -999; nothing[..., 6] = 1                                     # a speck far below, so no list is ever empty
        if not b.parts or len(b.parts) == len(b.groundparts): b.parts.append(nothing)
        if not m.parts: m.parts.append(nothing)
        w = dict(s.get('walk') or {}); g = s.get('ground') or {}; h = b.ground[2] if b.ground else None; bounds = w.get('bounds')
        if not bounds:
            if b.ground: bounds = [b.ground[0][0] + 1, b.ground[1][0] + 1, b.ground[0][-1] - 1, b.ground[1][-1] - 1]
            else:
                A = np.concatenate(b.parts)[..., :3].reshape(-1, 3); bounds = [A[:, 0].min() - 3, A[:, 2].min() - 3, A[:, 0].max() + 3, A[:, 2].max() + 3]
        wide, deep = bounds[2] - bounds[0], bounds[3] - bounds[1]
        if wide*deep > 1_100_000: raise SceneError('The scene is too large to walk in: keep it under about 1000 x 1000 units.')
        big = wide*deep > 40000; extra = {}
        if g.get('shape') and h is not None:                                    # mountains: solid things can be high up
            X, Z = np.meshgrid(b.ground[0], b.ground[1]); extra = dict(ceiling=float(h(X, Z).max()) + 14, step=float(max(1., max(wide, deep)/400)))
            if g.get('water') is not None: extra['wade'] = float(g['water']) - .7
        else:                                                                   # towers and stairs: solid all the way up
            solid = [q[..., 1].max() for i, q in enumerate(b.parts) if i not in b.groundparts and i not in b.softparts]; extra = dict(ceiling=max(7., min(max(solid, default=0) + 1, 90.)))
        if big: extra.update(cell=.4, spacing=.16, quick=True)
        spans = b.walkdata(base, [float(v) for v in bounds], w.get('spawn', [0, 0, 0]), w.get('params') or {}, **extra)
        tris = b.finish(base); tm = m.finish(base + '_mover'); b.save_page(base)
    far = (s.get('look') or {}).get('fog_range', [0, 0])[1]*1.15
    if far > 150:
        with open(base + '_walk.json') as f: walk = json.load(f)
        walk['far'] = round(far)
        with open(base + '_walk.json', 'w') as f: json.dump(walk, f, separators=(',', ':'))
    with open(base + '_scene.json', 'w') as f: json.dump(s, f, indent=1)
    used = sorted({m for m in [i['model'] for i in s['items']] + [m for r in s['scatter'] for m in (r.get('models') or [r.get('model')])] if not m.startswith('shape/')})
    with open(base + '_credits.txt', 'w', encoding='utf-8') as f:
        for u in used: r = lib.row(u); f.write('%s: %s\n' % (r['title'], ', '.join(v for v in (r.get('creator') or ('' if r['source'] == 'mine' else r['source']), r['license'], r['sourceUrl']) if v)))
    for u in used:
        if u.startswith('mine/'): warn.append('%s is your own model (%s): check that before sharing the built files' % (lib.row(u)['title'], lib.row(u)['license']))
    write_list(out)
    free = sum(f[2]**2 for f in b.page.free)
    return dict(name=name, triangles=tris + (tm if mover else 0), texture=round(100*(1 - free/PAGE**2)), solid=spans, seconds=round(time.time() - t0, 1),
                warnings=warn + [l[9:].replace(lib.root or CACHE, '') for l in said.getvalue().splitlines() if l.startswith('warning: ')])

def names(out): return sorted(os.path.basename(p)[4:-11] for p in glob.glob(os.path.join(out, 'psx_*_scene.json')))
def write_list(out):
    """Max's menu reads this: a script there can't look inside a folder by itself."""
    with open(os.path.join(out, 'psx_scene_list.json'), 'w') as f: json.dump([n for n in names(out) if os.path.isfile(os.path.join(out, 'psx_%s.jxf' % n))], f)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('scene', nargs='+'); p.add_argument('--library'); p.add_argument('--out', default=os.path.join(here, '..', 'max'))
    a = p.parse_args(); lib = Library(a.library)
    for f in a.scene:
        try: print(json.dumps(build(json.load(open(f)), lib, a.out)))
        except SceneError as e: raise SystemExit(f + ': ' + str(e))
