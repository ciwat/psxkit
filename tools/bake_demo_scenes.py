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
    for per in range(-1, 3):                                     # +30 .. -90
        z0 = -per*PERIOD
        far = per >= 2
        b.add(C('road-junction'), (0, 0, z0), 0, s, max_edge=0 if far else E)
        for sx in (-1, 1):
            for k in (1, 2, 3):
                b.add(C('road-straight'), (sx*6*k, 0, z0), 90, s, max_edge=0 if far else E)
            for k in (2, 3):
                for sz in (-1, 1):
                    b.add(C(side[(k + (sz > 0) + (sx > 0)) % 3] + '-withoutbase'), (sx*6*k, 0, z0 + sz*6), 0 if sz < 0 else 180, s, glow=windows(k*sx + sz))
        for i in range(1 if per >= 0 else 3, 5):
            z = z0 - 6*i
            b.add(C('road-straight-crossing' if i in (1, 4) else 'road-straight'), (0, 0, z), 0, s, max_edge=0 if far else E)
            b.add(C(L[i - 1]), (-6, 0, z), 90, s, max_edge=0 if far else E, glow=windows(i))
            b.add(C(R[i - 1]), (6, 0, z), -90, s, max_edge=0 if far else E, glow=windows(i + 9))
        for z, sx in ((-9, -1), (-15, 1), (-21, -1), (-27, 1)):
            b.add(C('streetlight'), (sx*3.35, .3, z0 + z), 0 if sx > 0 else 180, (s*1.5, s*1.35, s*1.5), glow=lamps)
            b.light((sx*2.35, 3.75, z0 + z), sodium, 9, core=.0)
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

only = sys.argv[2:]
for f in (dungeon, city, mars, hangar, fossils, reef):
    n = f.__name__
    if only and n not in only: continue
    w, m = f(); print(n, w.finish('psx_' + n), 'triangles, mover', m.finish('psx_' + n + '_mover')); w.save_page('psx_' + n)
