"""Landforms, ground colouring, water and scattered models for large scenes."""
import numpy as np
from psx_shapes import checks, tile

SHAPES = {'flat': 'Flat', 'hills': 'Rolling hills', 'mountains': 'Mountains', 'valley': 'Mountain valley', 'canyon': 'Canyon and mesas',
          'craters': 'Craters', 'island': 'Island', 'dunes': 'Dunes', 'marsh': 'Marsh'}

def smooth(t):
    t = np.clip(t, 0, 1); return t*t*(3 - 2*t)

def noise(x, z, seed):
    """Value noise in -1..1, the same on every machine."""
    xi, zi = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64); fx, fz = smooth(x - xi), smooth(z - zi)
    def h(i, j):
        v = (i*374761393 + j*668265263 + seed*1442695041) & 0xffffffff; v = ((v ^ (v >> 13))*1274126177) & 0xffffffff
        return ((v ^ (v >> 16)) & 0xffff)/32767.5 - 1
    a, b, c, d = h(xi, zi), h(xi + 1, zi), h(xi, zi + 1), h(xi + 1, zi + 1)
    return (a + (b - a)*fx) + ((c + (d - c)*fx) - (a + (b - a)*fx))*fz

def fbm(x, z, seed, octaves=4):
    return sum(noise(x*2**i + 19.7*i, z*2**i - 7.3*i, seed + i)*.5**i for i in range(octaves))/(2 - .5**(octaves - 1))

def along(x, z, path):
    """Distance to a polyline, and how far along it (segment number + fraction) the nearest point is."""
    best = np.full(np.shape(x), np.inf); at = np.zeros(np.shape(x))
    for i, ((ax, az), (bx, bz)) in enumerate(zip(path[:-1], path[1:])):
        dx, dz = bx - ax, bz - az; t = np.clip(((x - ax)*dx + (z - az)*dz)/max(dx*dx + dz*dz, 1e-9), 0, 1); d = np.hypot(x - ax - t*dx, z - az - t*dz)
        m = d < best; best = np.where(m, d, best); at = np.where(m, i + t, at)
    return best, at

def height_function(g):
    """g is the ground of a scene. Returns h(x, z) for numpy arrays."""
    shape = g.get('shape'); A = float(g.get('height', 10)); F = max(float(g.get('feature', 60)), 4.); seed = int(g.get('seed', 1))
    x0, z0, x1, z1 = g['bounds']; cx, cz = (x0 + x1)/2, (z0 + z1)/2; R = min(x1 - x0, z1 - z0)/2
    def raw(x, z):
        u, v = x/F, z/F
        if shape == 'hills': return A*(.5 + .5*fbm(u, v, seed))
        if shape == 'mountains':
            r = 1 - np.abs(fbm(u, v, seed, 5)); return A*np.clip(r, 0, 1)**3*(.7 + .5*noise(u*.5, v*.5, seed + 9)) + A*.06*fbm(u*5, v*5, seed + 3, 3)
        if shape == 'valley':
            mid = cx + R*.22*np.sin((z - cz)/R*2.6 + seed); side = smooth((np.abs(x - mid) - R*.1)/(R*.55))
            r = 1 - np.abs(fbm(u, v, seed, 5)); return A*side*(.25 + .75*r*r) + A*.04*fbm(u*3, v*3, seed + 4, 3) + .08*A*(cz - z)/R
        if shape == 'canyon':
            mid = cx + R*.3*np.sin((z - cz)/R*3.1 + seed) + R*.08*noise(u*2, v*2, seed + 2); side = smooth((np.abs(x - mid) - R*.09 - R*.05*noise(u*3, v*3, seed))/(R*.07))
            n = .5 + .5*fbm(u, v, seed, 4); steps = np.floor(n*4) + smooth((n*4 % 1 - .7)/.3); return A*side*np.clip(.55 + .45*(steps/3 - .3), 0, 1) + A*.03*fbm(u*4, v*4, seed + 5, 3)
        if shape == 'craters':
            h = A*.15*fbm(u, v, seed); rng = np.random.default_rng(seed)
            for i in range(int((x1 - x0)*(z1 - z0)/2400)):
                px, pz = rng.uniform(x0, x1), rng.uniform(z0, z1); r = 4 + (F*.6)*rng.random()**3; d = np.hypot(x - px, z - pz)/r; k = A*.5*np.sqrt(r/(F*.6))
                h = h + np.where(d < 1, k*(d*d - 1)*.8 + k*.35*d**4, k*.35*np.exp(-((d - 1)*3.5)**2))
            return h
        if shape == 'island':
            d = np.hypot(x - cx, z - cz)/R + .22*fbm(u*1.6, v*1.6, seed + 1); land = smooth((.9 - d)/.55)
            return -5 + 6.5*land + A*land**2*np.clip(.6 + .7*fbm(u, v, seed, 5), 0, 2)*smooth((.75 - d)/.6)
        if shape == 'dunes':
            w = v + .6*fbm(u*.7, v*.7, seed) + .25*u; s = np.abs(np.sin(w*np.pi)); return A*(1 - s)**1.6*(.55 + .45*noise(u, v, seed + 2)) + A*.12*fbm(u*.5, v*.5, seed + 7)
        if shape == 'marsh': return A*fbm(u, v, seed, 4) + .25*fbm(u*6, v*6, seed + 8, 3)
        return np.zeros(np.shape(x))
    pads = [(float(p[0]), float(p[1]), float(p[2]), float(p[3]) if len(p) > 3 else float(raw(np.float64(p[0]), np.float64(p[1])))) for p in g.get('pads') or []]
    def padded(x, z):
        x = np.asarray(x, float); z = np.asarray(z, float); y = raw(x, z)
        for px, pz, r, py in pads:
            k = smooth((r*1.8 - np.hypot(x - px, z - pz))/(r*.8)); y = y + (py - y)*k
        return y
    paths = []
    for p in g.get('paths') or []:
        pts = np.asarray(p['points'], float); n = [max(int(np.hypot(*(b - a))/8), 1) for a, b in zip(pts[:-1], pts[1:])]
        dense = np.concatenate([a + (b - a)*(np.arange(k)/k)[:, None] for a, b, k in zip(pts[:-1], pts[1:], n)] + [pts[-1:]])
        y = padded(dense[:, 0], dense[:, 1])
        for _ in range(6): y = np.r_[y[0], (y[:-2] + 2*y[1:-1] + y[2:])/4, y[-1]]
        paths.append((dense.tolist(), y, float(p.get('width', 4))))
    def h(x, z):
        x = np.asarray(x, float); z = np.asarray(z, float); y = padded(x, z)
        for pts, py, w in paths:
            d, at = along(x, z, pts); k = smooth((w*2.2 - d)/(w*1.7)); y = y + (np.interp(at, np.arange(len(py)), py) - y)*k
        return y
    h.paths = paths; h.pads = pads
    return h

def pattern(kind, color, color2, seed):
    if kind == 'checks': return checks(color, color2)
    return tile(color, seed=seed, slabs=32 if kind == 'slabs' else None, amount=.16)

def add_terrain(b, g, rgb, picture=None):
    """Ground mesh coloured by height and steepness, with optional paths and water."""
    x0, z0, x1, z1 = g['bounds']; t = max(float(g.get('tile', 3)), .5); h = height_function(g)
    line = lambda a, e: a + t*np.arange(int(np.ceil((e - a)/t - 1e-6)) + 1)
    xs, zs = line(x0, x1), line(z0, z1)
    if len(xs)*len(zs) > 70000: raise ValueError('The ground has too many tiles: make the tiles bigger.')
    X, Z = np.meshgrid(xs, zs); Y = h(X, Z); V = np.stack([X, Y, Z], -1)
    e = t*.5; n = np.stack([h(X - e, Z) - h(X + e, Z), 2*e + 0*X, h(X, Z - e) - h(X, Z + e)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    corner = [(0, 0), (1, 0), (1, 1), (0, 1)]                  # (row, column) offsets of a quad
    Q = lambda A: np.stack([A[i:len(zs) - 1 + i, j:len(xs) - 1 + j].reshape(-1, *A.shape[2:]) for i, j in corner], 1)
    P, N = Q(V), Q(n); C = P.mean(1); rise = (P[..., 1].max(1) - P[..., 1].min(1))/t; water = g.get('water')
    c = g.get('colors') or {}; kind = g.get('kind', 'plain'); base = g['color']
    layers = [('base', base, np.ones(len(P), bool))]
    if c.get('shore') and water is not None: layers.append(('shore', c['shore'], C[:, 1] < water + 1.2))
    if c.get('high'): layers.append(('high', c['high'], C[:, 1] + 4*noise(C[:, 0]/13, C[:, 2]/13, 5) > float(g.get('high', 12))))
    if c.get('steep'): layers.append(('steep', c['steep'], rise > float(g.get('steep', .75))))
    for pts, _, w in h.paths:
        if c.get('path'): layers.append(('path', c['path'], along(C[:, 0], C[:, 2], pts)[0] < w*.5 + 1.2*noise(C[:, 0]/3, C[:, 2]/3, 11)))
    which = np.zeros(len(P), int); imgs = []
    for i, (name, col, mask) in enumerate(layers):
        which[mask] = i
        if picture and name == 'base': imgs.append(picture); continue
        imgs.append(('ground-' + name, pattern(kind if name == 'base' else 'plain', rgb(col), rgb(g.get('color2') or base), 3 + i)))
    first = len(b.parts)
    def quads(key, img, P, N, turn):
        x, y, s = b.page.add(key, img, img.size[0]); uv = np.array([(.5, .5), (.5, s - .5), (s - .5, s - .5), (s - .5, .5)])
        U = (uv[(np.arange(4)[None] + turn[:, None]) % 4] + [x, y])/b.page.size
        for q in ([0, 1, 2], [0, 2, 3]): b.soup(P[:, q], U[:, q], N[:, q])
    turn = (np.abs(noise(C[:, 0]*7.3, C[:, 2]*7.3, 21))*97).astype(int) % 4
    for i, (key, img) in enumerate(imgs):
        m = which == i
        if key[0] == 'picture': quads(key, img, P[m], N[m], 0*turn[m]); continue                    # kept straight, so it joins up
        if m.any(): quads(key, img, P[m], N[m], turn[m])
    if water is not None:
        m = P[..., 1].min(1) < water
        if m.any():
            W = P[m].copy(); W[..., 1] = water; up = np.zeros_like(W); up[..., 1] = 1
            quads('water', tile(rgb(g.get('water_color') or (.12, .3, .42)), seed=17, amount=.1), W, up, turn[m])
    b.groundparts += range(first, len(b.parts)); b.ground = (xs, zs, h)
    return h

def place_scatter(rule, g, h, seed):
    """Where the copies of one scatter rule go: rows of x, y, z, turn, size."""
    r = np.random.default_rng([int(rule.get('seed', 0)), seed]); want = int(rule.get('count', 100))
    x0, z0, x1, z1 = g['bounds']; area = rule.get('area'); m = 3
    if area: x0, z0, x1, z1 = max(x0, area[0] - area[2]), max(z0, area[1] - area[2]), min(x1, area[0] + area[2]), min(z1, area[1] + area[2])
    if x1 - x0 <= 2*m or z1 - z0 <= 2*m: return np.zeros((0, 5))
    n = want*8; x = r.uniform(x0 + m, x1 - m, n); z = r.uniform(z0 + m, z1 - m, n); y = h(x, z)
    slope = np.hypot(h(x + 1, z) - h(x - 1, z), h(x, z + 1) - h(x, z - 1))/2
    lo, hi = rule.get('height') or (-1e9, 1e9); ok = (y >= lo) & (y <= hi) & (slope <= float(rule.get('slope', 1.)))
    if g.get('water') is not None and not rule.get('height'): ok &= y > g['water'] + .2
    if area: ok &= np.hypot(x - area[0], z - area[1]) <= area[2]
    for pts, _, w in getattr(h, 'paths', []): ok &= along(x, z, pts)[0] > w*.5 + 1 + .45*(rule.get('scale') or (1, 1))[1]
    for px, pz, pr, _ in getattr(h, 'pads', []): ok &= np.hypot(x - px, z - pz) > pr
    gap = float(rule.get('spacing', 0)); taken = {}; out = []
    for i in np.flatnonzero(ok):
        if len(out) >= want: break
        if gap > 0:
            k = (int(x[i]//gap), int(z[i]//gap))
            if any((x[i] - a)**2 + (z[i] - c)**2 < gap*gap for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, c in taken.get((k[0] + di, k[1] + dj), ())): continue
            taken.setdefault(k, []).append((x[i], z[i]))
        out.append(i)
    lo, hi = (rule.get('scale') or (1, 1)); size = r.uniform(lo, hi, len(out))
    return np.stack([x[out], y[out] - float(rule.get('sink', .05))*size, z[out], r.uniform(0, 360, len(out)), size], 1)
