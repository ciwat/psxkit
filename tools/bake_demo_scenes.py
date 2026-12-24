#!/usr/bin/env python3
"""Rebuild the demo scenes from the open-models repo:
cd max && python ../tools/bake_demo_scenes.py path/to/open-models [scene ...]
Files are written to the current folder."""
import sys
import numpy as np
from PIL import Image
from psx_bake import Bake
ROOT = sys.argv[1].rstrip('/') + '/assets/kaykit/'
D = lambda n: ROOT + 'dungeon-remastered-' + n + '/model.glb'
K = lambda n: ROOT + 'character-pack-skeletons-skeleton-' + n + '/model.glb'
C = lambda n: ROOT + 'city-builder-bits-' + n + '/model.glb'
S = lambda n: ROOT + 'space-base-bits-' + n + '/model.glb'

def tile(rgb, n=64, seed=1, amount=.18, slabs=None):
    r = np.random.default_rng(seed)
    g = r.random((n, n))*.5 + np.kron(r.random((n//4, n//4)), np.ones((4, 4)))*.5
    v = 1 + (g - .5)*2*amount
    if slabs:                                                   # offset flagstones with dark joints
        for row in range(n//slabs):
            off = slabs//2*(row % 2)
            for col in range(n//slabs):
                x = (np.arange(slabs) + col*slabs + off) % n; y = np.arange(slabs) + row*slabs
                v[np.ix_(y, x)] *= .82 + .36*r.random()
                v[np.ix_(y[:2], x)] *= .45; v[np.ix_(y, x[:2])] *= .45; v[np.ix_(y[2:3], x[2:])] *= 1.25
    return Image.fromarray(np.clip(v[..., None]*np.array(rgb), 0, 255).astype('u1'))

# --- dungeon -----------------------------------------------------------------
def dungeon():
    b = Bake(); r = np.random.default_rng(3); fire = (1., .56, .2); E = 2.9
    b.quad_grid('flag', tile((112, 104, 100), slabs=32), np.arange(-4, 4.1, 2), np.arange(-42, .1, 2))
    left = 'wall-arched wall wall-pillar wall-shelves wall wall-gated wall wall-arched wall wall-pillar'.split()
    right = 'wall wall-gated wall wall-pillar wall-arched wall wall-shelves wall wall-arched wall'.split()
    for i in range(10):
        z = -2 - 4*i
        b.add(D(left[i]), (-4.5, 0, z), 90, max_edge=E); b.add(D(right[i]), (4.5, 0, z), -90, max_edge=E)
    for x in (-2, 2):
        b.add(D('wall-arched'), (x, 0, -40.5), 0, max_edge=E); b.add(D('wall-doorway'), (x, 0, .5), 180, max_edge=E)
    for x in (-4.1, 4.1):
        for z in (.1, -40.1): b.add(D('pillar'), (x, 0, z), 0, .95, max_edge=E)
    for z in (-8, -16, -24, -32): b.add(D('wall-open-scaffold'), (0, 0, z), 0, (2, 1.05, .8), max_edge=E)
    for i, z in enumerate((-4, -12, -20, -28, -36)):
        for s in (-1, 1):
            b.add(D('pillar'), (s*3.3, 0, z), 0, .95, max_edge=E)
            b.add(D('torch-lit'), (s*2.42, 2.1, z), -s*90, 1.1, tilt=16)
            b.light((s*2.24, 2.68, z), fire, 9.5, phase=.05 + .09*(i*2 + (s > 0)), core=.2)
    for n, x, z, a in (('banner-red', -4.45, -6, 90), ('banner-shield-red', 4.45, -14, -90), ('banner-red', -4.45, -22, 90),
                       ('banner-red', 4.45, -30, -90), ('banner-shield-red', -2, -40.45, 0), ('banner-shield-red', 2, -40.45, 0)):
        b.add(D(n), (x, 0, z), a, max_edge=E)
    for n, x, z, a, s in (('barrel-large', -3.2, -7.4, 20, .8), ('barrel-large', -3.1, -9.2, 70, .8), ('crates-stacked', 2.9, -8.6, 15, .8),
                       ('barrel-small-stack', 3, -17, 90, 1), ('table-long-decorated-a', -2.9, -16.4, 0, .8), ('chair', -1.7, -16, -80, 1),
                       ('box-stacked', 2.9, -24.6, 200, .6), ('keg-decorated', -3, -24.8, 80, .7), ('rubble-large', 3.2, -33.2, 80, .3),
                       ('coin-stack-large', -1.5, -37.2, 30, .9), ('coin-stack-large', 1.6, -37.6, 200, .8), ('chest-gold', 0, -37.8, 0, 1.25),
                       ('candle-triple', -3.2, -33, 0, 1), ('candle-triple', 1.2, -36.4, 0, .7)):
        b.add(D(n), (x, 0, z), a, s, max_edge=E)
    b.add(K('warrior'), (-2.7, 0, -36.9), 35); b.add(K('mage'), (2.8, 0, -36.9), -35); b.add(K('rogue'), (2.5, 0, -21), -70)
    b.add(K('minion'), (-2.5, 0, -29.5), 70)
    b.light((0, 2.2, -36.4), (1., .8, .35), 6, core=0)
    m = Bake(); m.page = b.page; m.add(D('sword-shield-gold'), scale=1)
    m.lights = []; return b, m

# --- city: repeats every 30 units so the drive can loop ------------------------
PERIOD = 30.
def city():
    b = Bake(); s = 3.; E = 4.
    sodium = (1., .62, .28)
    def windows(p, cols=((1., .78, .4), (.6, .8, 1.), (1., .6, .3))):
        def f(raw, c):
            g = (raw[:, 0] > 0) & (raw[:, 0] < .25) & (raw[:, 1] > .75)
            key = np.floor(c[:, 0]*3.2 + 50)*7 + np.floor(c[:, 1]*2.6 + 50)*131 + np.floor(c[:, 2]*1.6 + 50)*17
            h = np.modf(np.sin(key*12.9898 + p*78.233)*43758.5453)[0] % 1
            col = np.array(cols)[(h*97 % 1*3).astype(int)]
            return np.where((g & (h < .5))[:, None], col*2., 0.)
        return f
    def lamps(raw, c):                                          # yellow lamp cell
        g = (raw[:, 0] > .25) & (raw[:, 0] < .375) & (raw[:, 1] > .75)
        return np.where(g[:, None], np.array((1.9, 1.5, .9)), 0.)
    L = ['building-c', 'building-h', 'building-a', 'building-e']; R = ['building-g', 'building-d', 'building-f', 'building-b']
    side = ['building-d', 'building-a', 'building-f']
    for per in range(-2, 4):                                     # +60 .. -105, so you can look back
        z0 = -per*PERIOD
        far = per >= 2 or per == -2
        if per == -2: rows = (3, 4)
        elif per == 3: rows = (1, 2)
        else: rows = range(1, 5)
        ends = per != -2
        if ends: b.add(C('road-junction'), (0, 0, z0), 0, s, max_edge=0 if far else E)
        for sx in (-1, 1) if ends else ():
            for k in (1, 2, 3):
                b.add(C('road-straight'), (sx*6*k, 0, z0), 90, s, max_edge=0 if far else E)
            for k in (2, 3):
                for sz in (-1, 1):
                    b.add(C(side[(k + (sz > 0) + (sx > 0)) % 3] + '-withoutbase'), (sx*6*k, 0, z0 + sz*6), 0 if sz < 0 else 180, s, glow=windows(k*sx + sz))
        for i in rows:
            z = z0 - 6*i
            b.add(C('road-straight-crossing' if i in (1, 4) else 'road-straight'), (0, 0, z), 0, s, max_edge=0 if far else E)
            b.add(C(L[i - 1]), (-6, 0, z), 90, s, max_edge=0 if far else E, glow=windows(i))
            b.add(C(R[i - 1]), (6, 0, z), -90, s, max_edge=0 if far else E, glow=windows(i + 9))
        for z, sx in ((-9, -1), (-15, 1), (-21, -1), (-27, 1)):
            if round(-z/6 + .01) not in rows and per in (-2, 3): continue
            b.add(C('streetlight'), (sx*3.35, .3, z0 + z), 0 if sx > 0 else 180, (s*1.5, s*1.35, s*1.5), glow=lamps)
            b.light((sx*2.35, 3.75, z0 + z), sodium, 9, core=.0)
        if per in (-2, 3): continue
        b.add(C('trafficlight-c'), (3.4, .3, z0 - 3.6), 0, s*1.25, glow=lamps); b.add(C('trafficlight-c'), (-3.4, .3, z0 + 3.6), 180, s*1.25, glow=lamps)
        for n, x, z, a in (('car-hatchback', -2.25, -11, 0), ('car-stationwagon', -2.25, -19.5, 0), ('car-taxi', 2.25, -13, 180), ('car-sedan', 2.25, -24.5, 180)):
            b.add(C(n), (x, .3, z0 + z), a, s)
        for n, x, z, a in (('firehydrant', 3.4, -11.5, 0), ('bench', -3.5, -14.5, 90), ('dumpster', 3.7, -20.8, 90), ('trash-a', 3.6, -19.6, 20), ('bush', -3.45, -23, 0)):
            b.add(C(n), (x, .3, z0 + z), a, s)
        b.light((-3.4, 1.7, z0 - 18), (.35, .8, 1.), 5); b.light((3.4, 1.7, z0 - 18), (1., .35, .6), 5)
    m = Bake(); m.page = b.page
    def head(raw, c):
        v = np.zeros((len(c), 3)); v[(c[:, 2] > .43) & (np.abs(c[:, 0]) > .1) & (c[:, 1] > .06)] = (1.9, 1.8, 1.5)
        v[(c[:, 2] < -.44) & (np.abs(c[:, 0]) > .1) & (c[:, 1] > .06)] = (1.9, .1, .1); return v
    m.add(C('car-police'), scale=s, glow=head)
    return b, m

# --- mars ----------------------------------------------------------------------
def hills(x, z):
    d = np.hypot(x, z); a = np.clip((d - 17)/16, 0, 1)
    return a*a*(3 - 2*a)*(2.2 + 1.8*np.sin(x*.21 + 1)*np.cos(z*.17) + 1.2*np.sin(x*.4 - z*.33)) + .0*x
def mars():
    b = Bake(); s = 3.; r = np.random.default_rng(5); E = 3.
    b.quad_grid('sand', tile((196, 104, 58), seed=4, amount=.22), np.arange(-60, 61, 4.), np.arange(-60, 61, 4.), hills)
    def glow(raw, c):
        g = (raw[:, 0] > 0) & (raw[:, 0] < .25) & (raw[:, 1] > .75); y = (raw[:, 0] > .25) & (raw[:, 0] < .375) & (raw[:, 1] > .75)
        return np.where(g[:, None], np.array((1.2, 1.6, 1.9)), 0) + np.where(y[:, None], np.array((1.9, 1.5, .8)), 0)
    A = lambda n, x, z, a=0, k=1., y=0.: b.add(S(n), (x, y + float(hills(np.float64(x), np.float64(z))), z), a, s*k, max_edge=E, glow=glow)
    A('basemodule-e', 0, 0); A('tunnel-straight-a', 6, 0); A('basemodule-a', 12, 0); A('tunnel-straight-a', -6, 0)
    A('basemodule-garage', -12, 0, 20); A('tunnel-straight-a', 0, -6, 90); A('basemodule-b', 0, -12, 180)
    A('landingpad-large', 11, 11); A('lander-a', 11, 11, 30, .9, 1.35); A('cargodepot-c', -10, -11, 90); A('drill-structure', -13, 10, 0, .9)
    A('windturbine-tall', 8, -13, 30, 1.2); A('windturbine-tall', 14, -9, 10, 1.); A('windturbine-low', -4, 9, 200)
    for x, z in ((8.6, -5.8), (12, -5.6), (15.6, -5.2)): A('solarpanel', x, z, 10, 1.1)
    A('containers-a', 5, 5.5); A('containers-d', 7, 5, 30); A('cargo-a-stacked', -6, 5, 10); A('cargo-b-stacked', 4.5, -5, 40); A('structure-tall', -16, -5.5)
    for x, z in ((5, 14), (-7, 13), (16, 4), (-6, -6)):
        A('lights', x, z, 45, 1.3); b.light((x, 3.6, z), (.75, .9, 1.), 11)
    b.light((0, 1.6, 4.5), (.6, .9, 1.), 7); b.light((12, 1.6, 4), (1., .7, .3), 6); b.light((-12, 1.6, 4), (1., .7, .3), 6); b.light((11, 3, 11), (1., .45, .25), 7)
    for i in range(46):
        a = r.random()*2*np.pi; d = 32 + r.random()*24; x, z = d*np.cos(a), d*np.sin(a)
        A(['rocks-b', 'rock-a', 'rock-b', 'rocks-a'][i % 4], x, z, r.random()*360, 1 + r.random()*2.4, -.1)
    m = Bake(); m.page = b.page
    def head(raw, c):
        v = glow(raw, c); v[(raw[:, 0] < .25) & (raw[:, 1] > .75)] = 0; return v
    m.add(S('spacetruck-large'), scale=s*1.2, glow=head)
    return b, m

# --- Smithsonian scans, rebuilt at PSX density ----------------------------------
SI = lambda n: ROOT.replace('kaykit', 'smithsonian') + n + '/model.glb'

def strips(seed, n=128):
    """Colour strips for the scramble to land on."""
    r = np.random.default_rng(seed); a = np.zeros((n, n, 3)); k = n//8; t = np.linspace(0, 1, k*2)[:, None, None]
    hue = lambda h, v: (.5 + .5*np.cos(2*np.pi*(h + np.array([0, .33, .67]))))*v
    for y in range(4):
        for x in range(8):
            h = r.random(); a[y*k*2:y*k*2 + k*2, x*k:x*k + k] = hue(h, 1.)*(1 - t) + hue(h + .12, .45)*t
    return Image.fromarray(np.clip(a*255, 0, 255).astype('u1'))
def fill(b):
    i = 0
    while any(f[2] >= 128 for f in b.page.free): b.page.add('strips%d' % i, strips(40 + i), 128); i += 1
def box(b, key, tile_, x, z, w, h, d, y=0.):
    """Textured block; each side shows the whole tile."""
    px, py, s = b.page.add(key, tile_, tile_.size[0]); X, Y, Z = w/2, h, d/2; c = np.array([x, y, z])
    faces = [((-X, 0, Z), (X, 0, Z), (X, Y, Z), (-X, Y, Z)), ((X, 0, -Z), (-X, 0, -Z), (-X, Y, -Z), (X, Y, -Z)),
             ((X, 0, Z), (X, 0, -Z), (X, Y, -Z), (X, Y, Z)), ((-X, 0, -Z), (-X, 0, Z), (-X, Y, Z), (-X, Y, -Z)), ((-X, Y, Z), (X, Y, Z), (X, Y, -Z), (-X, Y, -Z))]
    uv = np.array([(.5, s - .5), (s - .5, s - .5), (s - .5, .5), (.5, .5)]); uv = (uv + [px, py])/b.page.size
    for f in faces:
        v = np.array(f, float) + c; n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n)
        for q in ((0, 1, 2), (0, 2, 3)): b.soup(v[list(q)][None], uv[list(q)][None], np.broadcast_to(n, (1, 3, 3)).copy(), None, 1.6)

def hangar():
    b = Bake(256, 512); g = np.asarray(tile((120, 126, 134), seed=9, amount=.1, slabs=64)).copy(); g[:, 30:34] = (200, 150, 30)
    b.quad_grid('floor', Image.fromarray(g), np.arange(-24, 25, 3), np.arange(-24, 25, 3))
    dark = tile((92, 98, 110), seed=2, amount=.12, slabs=32)
    b.place(SI('sshuttle-exterior-2019-cli-tif-model-12-150k-8ce88125'), (0, .9, -1), 13, (-90, 75, 0), 4500, 256)
    for x, z in ((-2, -3), (2, 1), (-2, 1), (2, -3)): box(b, 'dark', dark, x, z, .8, 1.1, .8)
    box(b, 'dark', dark, -9.5, 3, 5, .5, 5); b.place(SI('x3d-cm-exterior-shell-90k-uvs-150k-8ce88125'), (-9.5, .5, 3), 4.4, (0, 60, 0))
    box(b, 'dark', dark, 10, 2.5, 3.4, .5, 1.6); b.place(SI('p1-satin-108k-4096-d39a2e90'), (10, .5, 2.5), 3.1, (0, 70, 0), 4500, 256)
    box(b, 'dark', dark, 8, -7, 2, .4, 2); b.place(SI('2014-243-4-001-flightsuitcharlesfbolden-render-150k-2c69bb54'), (8, .4, -7), 3., (0, 120, 0))
    box(b, 'dark', dark, -8, -7, 2, .4, 2); b.place(SI('p0-part-01-79k-1024-44505bc1'), (-8, .4, -7), 3., (0, -130, 0))
    m = Bake(); m.page = b.page; m.place(SI('p0-part-01-100k-1024-f7f8d652'), size=8, tris=2000, center=True)
    for x, z, c, r in ((0, -1, (.8, .85, 1.), 12), (-9.5, 3, (1., .75, .45), 8), (10, 2.5, (1., .75, .45), 7), (8, -7, (.5, .7, 1.), 7), (-8, -7, (1., .8, .55), 7)):
        b.light((x + 1.2, 6.2, z + 1.6), c, r)
    fill(b); return b, m

def fossils():
    b = Bake(256, 512); r = np.random.default_rng(1)
    b.quad_grid('floor', tile((88, 70, 62), seed=12, amount=.14, slabs=32), np.arange(-20, 21, 2.5), np.arange(-20, 21, 2.5))
    st = tile((128, 120, 116), seed=6, amount=.12, slabs=32)
    box(b, 'stone', st, -4.6, -.6, 8.4, .5, 3.6); b.place(SI('triceratops-20m-150k-8ce88125'), (-4.6, .5, -.6), 7.8, (0, 8, 112), 5000, 256)
    box(b, 'stone', st, 4.6, -.6, 7.4, .5, 3.6); b.place(SI('woolly-mammoth-150k-56d31f12'), (4.6, .5, -.6), 7, (-90, -98, 0), 4000, 256, (.82, .68, .48))
    for n, x, z, s, t in (('merycoidodon-sp-150k-e3b0962b', -5, 6, 1.5, (-90, 60, 0)), ('allosaurus-fragilis-marsh-1877-150k-e339c92c', 5, 6, 1.5, (0, 30, 0)),
                          ('smilodon-fatalis-leidy-150k-e5c4a249', -7, -6.5, 1.5, (0, 200, 0)), ('hoplophoneus-primaevus-latidens-thorpe-150k-09bca356', 6.5, -6.5, 1.6, (0, 160, 0))):
        box(b, 'stone', st, x, z, 1.5, 1.2, 1.5); b.place(SI(n), (x, 1.2, z), s, t); b.light((x + .5, 4.4, z + .8), (1., .78, .5), 4.6)
    box(b, 'stone', st, 0, 5.5, 1.6, 1.2, 1.6)
    for a in range(12):
        t = a*np.pi/6 + .26; box(b, 'stone', st, 16*np.cos(t), 16*np.sin(t), 1.5, 7, 1.5)
        if a % 2: b.light((14.6*np.cos(t), 3.2, 14.6*np.sin(t)), (.9, .5, .25), 5)
    m = Bake(); m.page = b.page; m.place(ecphora(), size=2, center=True)
    for x, c in ((-6.5, (1., .82, .6)), (-2.6, (1., .7, .45)), (3, (.65, .8, 1.)), (6.6, (.8, .88, 1.))): b.light((x, 5.8, 2.6), np.array(c)*1.5, 10.5); b.light((x, 5.8, -4), np.array(c)*.9, 9)
    b.light((0, 5, 6.5), (1., .85, .6), 5); fill(b); return b, m
def ecphora():
    import glob
    return glob.glob(ROOT.replace('kaykit', 'smithsonian') + 'ecphora-gardnerae-gardnerae-wilson-150k-5f0a*/model.glb')[0]

def reef():
    import glob
    G = lambda n: sorted(glob.glob(ROOT.replace('kaykit', 'smithsonian') + n + '*/model.glb'))[0]
    b = Bake(256, 512); r = np.random.default_rng(11)
    bed = lambda x, z: .22*np.sin(x*.7 + 1)*np.cos(z*.6) + .012*np.maximum(np.hypot(x, z) - 14, 0)**2
    b.quad_grid('sand', tile((206, 188, 150), seed=7, amount=.13), np.arange(-30, 31, 2.5), np.arange(-30, 31, 2.5), bed)
    P = [('acropora-diomedeae-150k-bd85ec49', 0, 0, 5.2, (0, 20, 0), 4000, 256), ('spondylus-regius-150k-2cf25735', 2.4, 2.4, 1.8, (-20, 0, 0)),
         ('spondylus-americanus-150k-d292d990', -2.6, 2.2, 2, (0, 40, 0)), ('acropora-cervicornis-150k-5e796d9e', -7.5, -2, 4.4, (180, 0, 0)),
         ('madrepora-dianthus-150k-d7a0eb32', 7.6, -1.5, 3.6, (0, 0, 0)), ('corallium-konojoi-150k-35eb4cbc', 1.5, -7.6, 4.4, (0, 90, 0)),
         ('pocillopora-nobilis-150k-234a4faa', -3, -8, 2.8, (-70, 0, 0)), ('usnm-1444w-20m-150k-229eb703', 1.2, 7.8, 2.4, (-60, 0, 0)),
         ('limulus-polyphemus-150k-41daa987', -7, 5.6, 2.2, (-35, 30, 0)), ('usnm-1127933-150k-571f86e2', 6.8, 6, 2.2, (-80, 40, 0)), ('porites-andrewsi-150k-03e12b90', -1.2, -2.4, 2.4, (0, 0, 0))]
    for n, x, z, s, t, *q in P: b.place(G(n), (x, float(bed(x, z)) - .12, z), s, t, *q)
    for i in range(26):                                          # smaller repeats further out
        a = i*2.4; d = 15.5 + r.random()*9; x, z = d*np.cos(a), d*np.sin(a); n, _, _, s, t, *q = P[(6, 3, 4, 5, 6, 10)[i % 6]]
        b.place(G(n), (x, float(bed(x, z)) - .15, z), s*(.6 + .5*r.random()), (t[0], r.random()*360, t[2]))
    m = Bake(); m.page = b.page; m.place(G('blue-crab-150k'), size=2.2, turn=(-90, 0, 0), tint=(.42, .62, .85))
    b.light((0, 4.5, 3), (.7, .9, .8), 7); fill(b); return b, m

# --- sculpture and anatomy ------------------------------------------------------
MODELS = {
    'dancer': 'smithsonian/figure-of-a-dancer-150k-e35def04',
    'washington': 'smithsonian/george-washington-greenough-statue-1840-150k-a7b9d26f',
    'keller': 'smithsonian/hk-npg-75-16-final-render-model-no-color-150k-8ce88125',
    'garfield': 'smithsonian/james-garfield-bronze-sculpture-150k-ff177149',
    'macy': 'smithsonian/npg-75-15-as-render-model-no-color-150k-8ce88125',
    'hayes': 'smithsonian/rutherford-b-150k-031ef641',
    'waterston': 'smithsonian/saam-1983-95-181-waterson-polish-cleaned-150k-fbe88fb7',
    'skater': 'smithsonian/saam-2011-29-girl-skating-polish-150k-17f8cdcf',
    'arm': 'smithsonian/life-cast-of-left-forearm-and-hand-150k-a9b0ce16',
    'skull': 'khronos/scatteringskull',
    'vase': 'smithsonian/f1980-191-mesh-smooth-textured-150k-8ce88125',
    'beaker': 'smithsonian/f1980-193-smooth-textured-150k-8ce88125',
    'spine': 'smithsonian/branta-hylobadistes-olson-james-1991-150k-191f06c6',
    'gorilla': 'smithsonian/usnm154553-cranium-600-dec-150k-a75f3049',
    'orangutan': 'smithsonian/usnm142169-cranium-200-dec-150k-48663569',
    'chimpanzee': 'smithsonian/usnm084655-cranium-500-dec-150k-2002b54a',
    'mandrill': 'smithsonian/usnm283109-cranium-600-dec-150k-115976db',
    'baboon': 'smithsonian/usnm258502-cranium-600-dec-150k-cbd75895',
    'proboscis': 'smithsonian/usnm142217-cranium-600-dec-150k-0d0233ae',
    'siamang': 'smithsonian/usnm114497-cranium-600-dec-150k-885c06c9',
    'macaque': 'smithsonian/usnm114162-cranium-400-dec-150k-3703545d',
    'femur': 'smithsonian/usnm396934-femur-left-400-dec-150k-15532f31',
    'humerus': 'smithsonian/usnm396935-humerus-right-500-dec-150k-a14200e1',
    'radius': 'smithsonian/usnm143586-radius-left-500-150k-a38a34a9',
    'ulna': 'smithsonian/usnm143586-ulna-left-500-150k-265a0d30',
    'jaw': 'smithsonian/usnm154554-mandible-200-150k-5b642b6e',
    'lincoln': 'smithsonian/p0-part-100k-1024-89da3244',
    'fist': 'smithsonian/npg-71-6-right-hires-unwrapped-150k-8ce88125',
    'fish': 'khronos/barramundifish',
}
MOD = lambda n: ROOT.replace('kaykit/', '') + MODELS[n] + '/model.glb'

def surface(b, key, img, V, U, max_edge=0):
    """Quads V (n,4,3) with tile coordinates U (n,4,2) in 0..1; normals follow the winding."""
    x, y, s = b.page.add(key, img, img.size[0]); V = np.asarray(V, float); U = (np.clip(np.asarray(U, float)*s, .5, s - .5) + [x, y])/b.page.size
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    N = np.repeat(n[:, None], 3, 1)
    for q in ([0, 1, 2], [0, 2, 3]): b.soup(V[:, q], U[:, q], N.copy(), None, max_edge)
SQ = [(0, 1), (1, 1), (1, 0), (0, 0)]
def column(b, key, img, x, z, r, h, y=0., sides=8):
    a = np.arange(sides + 1)*2*np.pi/sides; c, s = x + r*np.sin(a), z + r*np.cos(a); k = max(int(round(h/2.2)), 1); V = []
    for i in range(sides):
        for j in range(k):
            lo, hi = y + h*j/k, y + h*(j + 1)/k; V.append([(c[i], lo, s[i]), (c[i + 1], lo, s[i + 1]), (c[i + 1], hi, s[i + 1]), (c[i], hi, s[i])])
    surface(b, key, img, V, [SQ]*len(V))
def tier(b, key, img, r0, r1, y0, y1, seg=28):
    """One step of a round theatre: riser at r0, tread from r0 to r1."""
    a = np.arange(seg + 1)*2*np.pi/seg; C, S = np.sin(a), np.cos(a); V = []
    for i in range(seg):
        j = i + 1; p = lambda r, y, m: (r*C[m], y, r*S[m])
        V += [[p(r0, y0, j), p(r0, y0, i), p(r0, y1, i), p(r0, y1, j)], [p(r0, y1, j), p(r0, y1, i), p(r1, y1, i), p(r1, y1, j)]]
    surface(b, key, img, V, [SQ]*len(V))
def checks(c0, c1, n=64, k=2, seed=1):
    a = np.asarray(tile((255, 255, 255), n, seed, .05), float)/255; m = np.add.outer(np.arange(n)//(n//k), np.arange(n)//(n//k)) % 2
    return Image.fromarray(np.clip(a*np.where(m[..., None], np.array(c1), np.array(c0)), 0, 255).astype('u1'))

def statues():
    b = Bake(128, 512); marble = (1., .95, .9); st = tile((214, 200, 196), seed=21, amount=.09, slabs=32); hedge = tile((52, 104, 62), seed=22, amount=.55)
    b.quad_grid('checks', checks((226, 206, 204), (86, 118, 140)), np.arange(-27, 28, 3), np.arange(-27, 28, 3))
    column(b, 'stone', st, 0, 0, 4.1, .4, sides=12); tier(b, 'stone', st, 0.01, 4.1, .39, .4, 12); box(b, 'stone', st, 0, 0, 4, .8, 4, .4)
    b.place(MOD('washington'), (0, 1.2, 0), 5.4, (0, 90, 0))
    ring = [('dancer', 4.2, (0, 0, 0), marble, 1.2), ('waterston', 2.6, (0, 0, 0), None, 2.0), ('garfield', 3.6, (0, 90, 90, 30), None, 1.2), ('keller', 3.8, (0, -30, 0), (.92, .84, .8), .6),
            ('hayes', 2.6, (0, 90, 90), None, 2.0), ('macy', 3.8, (0, -20, 0), (.84, .86, .95), .6)]
    for i, (n, size, t, tint, h) in enumerate(ring):
        a = i*np.pi/3 + .52; x, z = 10.6*np.sin(a), 10.6*np.cos(a); out = np.degrees(a) + 180
        box(b, 'stone', st, x, z, 1.9, h, 1.9); b.place(MOD(n), (x, h, z), size, (t[0], t[1] + out, *t[2:]), tint=tint)
        b.light((x*.72, h + 3.4, z*.72), (1., .72, .45), 6.5)
        a += np.pi/6; x, z = 11.2*np.sin(a), 11.2*np.cos(a); n, t = (('vase', (0, 0, 90, -27)), ('beaker', (-90, 0, 0)))[i % 2]
        box(b, 'stone', st, x, z, 1.3, .9, 1.3); b.place(MOD(n), (x, .9, z), 2.1, t)
    for i in range(14):
        a = i*2*np.pi/14; x, z = 16.5*np.sin(a), 16.5*np.cos(a); h = (7., 7., 3.1, 7., 7., 4.6, 7.)[i % 7]
        box(b, 'stone', st, x, z, 1.9, .4, 1.9); column(b, 'stone', st, x, z, .72, h, .4)
        if h == 7: box(b, 'stone', st, x, z, 1.9, .5, 1.9, 7.4)
        a += np.pi/14; box(b, 'hedge', hedge, 19.5*np.sin(a), 19.5*np.cos(a), 6.4, 2.4, 6.4)
    b.light((40, 22, 34), (.95, .5, .3), 260)
    m = Bake(); m.page = b.page; m.place(MOD('skater'), size=2.9); fill(b); return b, m

def anatomy():
    b = Bake(128, 512); tl = checks((150, 186, 178), (128, 166, 162), 64, 4, 3); a_ = np.asarray(tl).copy(); a_[::16] = a_[:, ::16] = (60, 84, 86); tl = Image.fromarray(a_)
    wood = tile((112, 74, 52), seed=31, amount=.25); b.quad_grid('tiles', tl, np.arange(-9, 9.1, 1.8), np.arange(-9, 9.1, 1.8))
    heads = [('gorilla', 2.3), ('orangutan', 2.1), ('chimpanzee', 1.9), ('mandrill', 2.2), ('baboon', 2.), ('proboscis', 1.6), ('siamang', 1.6), ('macaque', 1.5)]
    hues = [(.93, .84, .66), (.84, .72, .54), (.96, .9, .78), (.76, .62, .46)]; k = 0
    for i in range(3):
        r0, r1, y = 8.6 + 2.5*i, 11.1 + 2.5*i, 1.1*(i + 1); tier(b, 'wood', wood, r0, r1, y - 1.1, y)
        n = 12 + 3*i
        for j in range(n):
            a = (j + .5*(i % 2))*2*np.pi/n; x, z = (r0 + 1.1)*np.sin(a), (r0 + 1.1)*np.cos(a); h, s = heads[k*5 % 8]
            b.place(MOD(h), (x, y, z), s, (12, np.degrees(a) + 180, 180), 1400, 128, hues[(k*5 % 8) % 4], shell=True); k += 1
    tier(b, 'wood', wood, 16.1, 16.4, 3.3, 8.5)
    box(b, 'tiles', tl, 0, 0, 1.9, 1.3, 1.9); b.place(MOD('skull'), (0, 1.3, 0), 2.5, (0, 0, 0), 2000, 128, (.8, .72, .58))
    for i in range(4):
        a = i*np.pi/2 + .78; x, z = 6.6*np.sin(a), 6.6*np.cos(a); box(b, 'tiles', tl, x, z, 1.3, 1., 1.3)
        b.place(MOD('jaw'), (x, 1., z), 1.6, (180, np.degrees(a), 0), 1000, 128, (.9, .8, .62))
    m = Bake(); m.page = b.page                                       # double helix of limb bones
    for i in range(22):
        a = i*.42; y = .5 + i*.4; n = ('femur', 'humerus', 'radius', 'ulna')[i % 4]
        for s in (0, np.pi): m.place(MOD(n), (3.1*np.sin(a + s), y, 3.1*np.cos(a + s)), 2.5, (-18, np.degrees(a + s) + 90, 0), 300, 64, hues[i % 4], center=True, shell=True)
    b.light((0, 8.5, 0), (.95, 1., .92), 15)
    for i in range(6): b.light((12*np.sin(i*1.047), 6.2, 12*np.cos(i*1.047)), (1., 1.1, 1.), 9.5)
    fill(b); return b, m

def colossus():
    b = Bake(128, 512); d = lambda x, z: .7*np.sin(x*.21 + .6)*np.cos(z*.17) + .35*np.sin(x*.12 - z*.31) + .006*np.maximum(np.hypot(x, z) - 22, 0)**2
    g = np.concatenate([np.arange(-60, -20, 5), np.arange(-20, 20, 1.25), np.arange(20, 61, 5)]); sand = tile((232, 178, 140), seed=41, amount=.12)
    b.quad_grid('sand', sand, g, g, d); at = lambda x, z, y=0.: (x, float(d(x, z)) + y, z)
    b.place(MOD('arm'), at(-6.5, -2, -1.6), 10.5, (0, 40, 90, 27), 2000, 128, (1.25, 1.05, .85)); b.place(MOD('fist'), at(16, -14, -1.4), 7.5, (0, 60, 80), 2000, 128)
    b.place(MOD('skull'), at(5.4, 1.5, -1.9), 7.4, (-14, -25, 8), 2000, 128, (.88, .78, .64))
    b.place(MOD('waterston'), at(-1.5, -11, -2.2), 10.5, (6, 12, -13)); b.place(MOD('dancer'), at(-15, 9, -3), 11, (0, 120, 12), tint=(1., .9, .86))
    b.place(MOD('lincoln'), at(1.2, 9.4, -.9), 5.2, (62, -12, 9), 2000, 128); b.place(MOD('beaker'), at(9, -5.5, -1.3), 5.6, (-74, 0, 18)); b.place(MOD('vase'), at(-10.5, -11, -1.2), 5., (0, 0, 62, -27))
    b.place(MOD('spine'), at(-10, 2.5, -.3), 6., (75, 30, 0))
    for i in range(14):                                               # avenue of femurs
        s = 1 if i % 2 else -1; z = -18 - 4.4*(i//2); x = s*5.5; b.place(MOD('femur'), at(x, z, -1), 6.4, (-90, 90*s, 0), 700, 128, (.9, .78, .62), shell=True)
    for i in range(9):
        a = i*2.1 + .4; r = 17 + 2.3*i; x, z = r*np.sin(a), r*np.cos(a); b.place(MOD('gorilla' if i % 2 else 'mandrill'), at(x, z, -.6), 4., (-15, i*70, 172), 1400, 128, (.95, .85, .7), shell=True)
    b.light((85, 34, 50), (1.12, .76, .48), 420)
    m = Bake(); m.page = b.page; m.place(MOD('fish'), size=3.4, center=True); fill(b); return b, m

# Where you can walk in each scene: bounds, start (x, z, yaw), and how the body moves.
WALK = {
    'dungeon': dict(bounds=(-3.95, -39.9, 3.95, -.05), spawn=(0, -2.6, 0), params=dict(eyeheight=1.65, movespeed=2.8, sprintmult=2.4)),
    'city': dict(bounds=(-9, -60, 9, 20), spawn=(-1, -14, 0), loop=(-42, -12),      # small buildings, so a small body
                 params=dict(eyeheight=1.05, movespeed=2.2, sprintmult=2.8, jumpheight=.95, stepheight=.35, bodyradius=.22, stride=.6, striderun=1.1)),
    'mars': dict(radius=28, bounds=(-28, -28, 28, 28), spawn=(0, 19, 0), params=dict(eyeheight=1.65, movespeed=3.2, sprintmult=2.4, jumpheight=2.4, gravity=5.5)),
    'hangar': dict(radius=19, bounds=(-19, -19, 19, 19), spawn=(0, 15, 0), params=dict(eyeheight=1.65, movespeed=3., sprintmult=2.5)),
    'fossils': dict(radius=15, bounds=(-15, -15, 15, 15), spawn=(0, 12.5, 0), params=dict(eyeheight=1.65, movespeed=2.8, sprintmult=2.4)),
    'reef': dict(radius=17, bounds=(-17, -17, 17, 17), spawn=(0, 12, 0),                        # under water: slow and floaty
                 params=dict(eyeheight=1.65, movespeed=2.2, sprintmult=1.8, jumpheight=2.6, gravity=3.2, bobwalk=.05, stride=1.1, striderun=1.6)),
    'statues': dict(radius=16, bounds=(-17, -17, 17, 17), spawn=(0, 9, 0), params=dict(eyeheight=1.65, movespeed=2.8, sprintmult=2.5)),
    'anatomy': dict(radius=15.9, bounds=(-15.8, -15.8, 15.8, 15.8), spawn=(0, 6.2, 0), params=dict(eyeheight=1.65, movespeed=2.6, sprintmult=2.4)),
    'colossus': dict(radius=30, bounds=(-30, -30, 30, 30), spawn=(-1, 19, 0), params=dict(eyeheight=1.65, movespeed=3.4, sprintmult=2.6)),
}

only = sys.argv[2:]
for f in (dungeon, city, mars, hangar, fossils, reef, statues, anatomy, colossus):
    n = f.__name__
    if only and n not in only: continue
    w, m = f(); k = w.walkdata('psx_' + n, **WALK[n]); print(k, 'solid spans,', end=' '); print(n, w.finish('psx_' + n), 'triangles, mover', m.finish('psx_' + n + '_mover')); w.save_page('psx_' + n)
