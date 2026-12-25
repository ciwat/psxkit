"""Simple shapes and painted tiles, added to a psx_bake.Bake."""
import functools
import numpy as np
from PIL import Image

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

def box(b, key, tile_, x, z, w, h, d, y=0.):
    """Textured block; each side shows the whole tile."""
    px, py, s = b.page.add(key, tile_, tile_.size[0]); X, Y, Z = w/2, h, d/2; c = np.array([x, y, z])
    faces = [((-X, 0, Z), (X, 0, Z), (X, Y, Z), (-X, Y, Z)), ((X, 0, -Z), (-X, 0, -Z), (-X, Y, -Z), (X, Y, -Z)),
             ((X, 0, Z), (X, 0, -Z), (X, Y, -Z), (X, Y, Z)), ((-X, 0, -Z), (-X, 0, Z), (-X, Y, Z), (-X, Y, -Z)), ((-X, Y, Z), (X, Y, Z), (X, Y, -Z), (-X, Y, -Z))]
    uv = np.array([(.5, s - .5), (s - .5, s - .5), (s - .5, .5), (.5, .5)]); uv = (uv + [px, py])/b.page.size
    for f in faces:
        v = np.array(f, float) + c; n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n)
        for q in ((0, 1, 2), (0, 2, 3)): b.soup(v[list(q)][None], uv[list(q)][None], np.broadcast_to(n, (1, 3, 3)).copy(), None, 1.6)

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

def grid(f, nu, nv, flip=False):
    """Quads of the surface f(u, v), u and v running 0..1. flip turns the faces over."""
    V = []
    for i in range(nu):
        for j in range(nv):
            q = [f(i/nu, j/nv), f((i + 1)/nu, j/nv), f((i + 1)/nu, (j + 1)/nv), f(i/nu, (j + 1)/nv)]
            V.append(q[::-1] if flip else q)
    return V

def solid_quads(kind):
    """arch, dome, sphere, ramp, ring or tube: about one unit big, standing on the floor."""
    T = 2*np.pi; c, s = np.cos, np.sin
    if kind == 'sphere': return grid(lambda u, v: (.5*s(v*np.pi)*s(u*T), .5 - .5*c(v*np.pi), .5*s(v*np.pi)*c(u*T)), 14, 9)
    if kind == 'dome':
        q = grid(lambda u, v: (.5*c(v*np.pi/2)*s(u*T), .5*s(v*np.pi/2), .5*c(v*np.pi/2)*c(u*T)), 24, 8)
        return [f for i, f in enumerate(q) if not (i//8 in (0, 23) and i % 8 < 3)]          # a doorway facing +z
    if kind == 'ring': return grid(lambda u, v: ((.4 + .1*c(v*T))*c(u*T), .5 + (.4 + .1*c(v*T))*s(u*T), .1*s(v*T)), 24, 8)
    if kind == 'tube': return grid(lambda u, v: (u - .5, .5 + .5*c(v*T), -.5*s(v*T)), 3, 12, True)
    if kind == 'ramp':
        a, b, d, e, f, g = (-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (.5, 1, -.5), (-.5, 1, -.5)
        return [[a, b, f, g], [d, e, g, f], [b, d, f, f], [e, a, g, g]]
    if kind == 'arch':
        ri, ro, y0, z = .34, .5, .5, .12; out = []
        def side(pts):                                  # an outline in x, y, pushed through the depth
            for (x0, h0), (x1, h1) in zip(pts, pts[1:] + pts[:1]): out.append([(x0, h0, z), (x0, h0, -z), (x1, h1, -z), (x1, h1, z)])
        def face(q): out.append([(x, h, z) for x, h in q]); out.append([(x, h, -z) for x, h in q[::-1]])
        for sign in (-1, 1):
            q = [(sign*ri, 0), (sign*ro, 0), (sign*ro, y0), (sign*ri, y0)]; q = q if sign > 0 else q[::-1]; face(q); side(q)
        for i in range(10):
            a, b = i*np.pi/10, (i + 1)*np.pi/10
            P = lambda r, t: (r*c(t), y0 + r*s(t)); face([P(ri, a), P(ro, a), P(ro, b), P(ri, b)])
            out.append([(*P(ro, a), z), (*P(ro, a), -z), (*P(ro, b), -z), (*P(ro, b), z)]); out.append([(*P(ri, b), z), (*P(ri, b), -z), (*P(ri, a), -z), (*P(ri, a), z)])
        return out
    raise ValueError(kind)

def around(path, r, sides=6, closed=True):
    """Quads of a tube of radius r along a list of points."""
    P = np.asarray(path, float); n = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    if not closed: T[0], T[-1] = P[1] - P[0], P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); A = np.zeros_like(P)
    for i in range(n): up = up - T[i]*(up @ T[i]); up /= np.linalg.norm(up); A[i] = up                    # carried along, so the tube does not twist suddenly
    B = np.cross(T, A); a = np.arange(sides)*2*np.pi/sides; R = P[:, None] + r*(np.cos(a)[None, :, None]*A[:, None] + np.sin(a)[None, :, None]*B[:, None])
    twist = 0
    if closed: twist = int(np.argmin([np.linalg.norm(R[-1] - np.roll(R[0], -k, 0)) for k in range(sides)]))
    V = []
    for i in range(n if closed else n - 1):
        j, k = (i + 1) % n, twist if closed and i == n - 1 else 0
        V += [[R[i, m], R[i, (m + 1) % sides], R[j, (m + 1 + k) % sides], R[j, (m + k) % sides]] for m in range(sides)]
    return V

def fit(V):
    """Scale to one unit at the longest side, standing on the floor, centred."""
    V = np.asarray(V, float); lo, hi = V.reshape(-1, 3).min(0), V.reshape(-1, 3).max(0); c = (lo + hi)/2; c[1] = lo[1]; return (V - c)/(hi - lo).max()

@functools.lru_cache(None)
def maths_quads(kind):
    """knot, mobius, helix, attractor, sponge or spiral."""
    t = np.linspace(0, 2*np.pi, 90, endpoint=False); c, s = np.cos, np.sin
    if kind == 'knot': return fit(around(np.stack([s(t) + 2*s(2*t), c(t) - 2*c(2*t), -s(3*t)], 1), .42, 7))
    if kind == 'mobius':
        f = lambda u, v: ((1 + v*c(u/2))*c(u), (1 + v*c(u/2))*s(u), v*s(u/2)); V = []
        for i in range(48):
            a, b = i*2*np.pi/48, (i + 1)*2*np.pi/48
            for v0, v1 in ((-.36, 0), (0, .36)): q = [f(a, v0), f(b, v0), f(b, v1), f(a, v1)]; V += [q, q[::-1]]
        return fit(V)
    if kind == 'helix':                                         # two strands joined by rungs
        h = np.linspace(0, 1, 44); V = []; side = [np.stack([.17*c(h*13 + o), h, .17*s(h*13 + o)], 1) for o in (0, 2.5)]
        for p in side: V += around(p, .028, 5, False)
        for i in range(1, 43, 2): V += around([side[0][i], side[1][i]], .013, 4, False)
        return fit(V)
    if kind == 'attractor':                                     # the Lorenz system
        p = np.array([1., 1., 20.]); P = []
        for i in range(9200):
            p = p + .004*np.array([10*(p[1] - p[0]), p[0]*(28 - p[2]) - p[1], p[0]*p[1] - 8/3*p[2]])
            if i > 1000 and i % 13 == 0: P.append((p[0], p[2], p[1]))
        return fit(around(P, .42, 4, False))
    if kind == 'sponge':                                        # Menger sponge, two levels
        n = 9; F = np.ones((n, n, n), bool)
        for i in np.ndindex(n, n, n):
            for d in (1, 3):
                if sum((k//d) % 3 == 1 for k in i) > 1: F[i] = False
        G = np.pad(F, 1); V = []
        for ax, d, q in ((0, 1, [(1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)]), (0, -1, [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]), (1, 1, [(0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)]),
                         (1, -1, [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]), (2, 1, [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), (2, -1, [(1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)])):
            for i in np.argwhere(F & ~np.roll(G, -d, ax)[1:-1, 1:-1, 1:-1]): V.append([i + np.array(k) for k in q])
        return fit(V)
    if kind == 'spiral':                                        # a stair winding once round, rising one unit
        V = []; n = 20
        for i in range(n):
            a, b = i*2*np.pi/n, (i + 1.15)*2*np.pi/n; y1 = (i + 1)/n; y0 = y1 - 1.6/n; p = lambda r, w, y: (r*s(w), y, r*c(w))
            for r0, r1 in ((.1, .3), (.3, .5)): V += [[p(r0, a, y1), p(r1, a, y1), p(r1, b, y1), p(r0, b, y1)], [p(r0, b, y0), p(r1, b, y0), p(r1, a, y0), p(r0, a, y0)], [p(r1, a, y0), p(r0, a, y0), p(r0, a, y1), p(r1, a, y1)][::-1], [p(r0, b, y0), p(r1, b, y0), p(r1, b, y1), p(r0, b, y1)][::-1]]
            V.append([p(.5, a, y0), p(.5, b, y0), p(.5, b, y1), p(.5, a, y1)])
        for i in range(8): V.append([p(.1, i*np.pi/4, 0), p(.1, (i + 1)*np.pi/4, 0), p(.1, (i + 1)*np.pi/4, 1.), p(.1, i*np.pi/4, 1.)])
        return V
    if kind == 'lattice':                                       # a hollow cage of struts, like the skeleton of a radiolarian
        import trimesh
        m = trimesh.creation.icosphere(1, 1.); C = m.triangles.mean(1); C /= np.linalg.norm(C, axis=1, keepdims=True); V = []
        for a, b in m.face_adjacency: V += around([C[a]*1.02, C[b]*1.02], .05, 5, False)
        for p in C: V += [[p*1.02 + .075*np.array(q) for q in f] for f in ([(1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 1)], [(0, 1, 0), (-1, 0, 0), (0, 0, 1), (0, 0, 1)], [(-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, 1)], [(0, -1, 0), (1, 0, 0), (0, 0, 1), (0, 0, 1)],
                                                              [(0, 1, 0), (1, 0, 0), (0, 0, -1), (0, 0, -1)], [(-1, 0, 0), (0, 1, 0), (0, 0, -1), (0, 0, -1)], [(0, -1, 0), (-1, 0, 0), (0, 0, -1), (0, 0, -1)], [(1, 0, 0), (0, -1, 0), (0, 0, -1), (0, 0, -1)])]
        return fit(V)
    if kind == 'buckyball':                                     # sixty atoms and their bonds
        g = (1 + 5**.5)/2; A = []
        for q in ((0, 1, 3*g), (1, 2 + g, 2*g), (g, 2, 2*g + 1)):
            for sg in np.ndindex(2, 2, 2):
                p = np.array(q)*(1 - 2*np.array(sg)); A += [p, np.roll(p, 1), np.roll(p, 2)]
        A = np.unique(np.round(A, 6), axis=0); D = np.linalg.norm(A[:, None] - A[None], axis=-1); V = []
        for i, j in np.argwhere((D > 1.9) & (D < 2.1)):
            if i < j: V += around([A[i], A[j]], .14, 4, False)
        ball = np.array(grid(lambda u, v: (.5*s(v*np.pi)*s(u*2*np.pi), -.5*c(v*np.pi), .5*s(v*np.pi)*c(u*2*np.pi)), 6, 4))
        for p in A: V += list(ball + p)
        return fit(V)
    if kind == 'dendrite':                                      # a bare branching thing: nerve cell, lung or winter tree
        r = np.random.default_rng(8); V = []
        def grow(p, d, length, thick, depth):
            side = r.normal(size=3); mid = p + d*length*.5 + side*length*.05; q = p + d*length + r.normal(size=3)*length*.05; V.extend(around([p, mid, q], thick, 5 if depth > 3 else 4 if depth > 1 else 3, False))
            if depth == 0: return
            n = 3 if depth > 4 or r.random() < .25 else 2; a0 = r.uniform(0, 6.3); u = np.cross(d, (0, 1, .01) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
            for i in range(n):
                a = a0 + i*2*np.pi/n + r.normal()*.25; k = r.uniform(.42, .8); e = d*c(k) + (u*c(a) + w*s(a))*s(k); e[1] += .12; e /= np.linalg.norm(e); grow(q, e, length*r.uniform(.66, .84), thick*.64, depth - 1)
        grow(np.zeros(3), np.array([0, 1., 0]), 1.5, .16, 5); return fit(V)
    if kind == 'gyroid':                                        # one repeat of the minimal surface, seen from both sides; copies join up
        n = 11; x = np.arange(n + 1)/n; X, Y, Z = np.meshgrid(x, x, x, indexing='ij'); T = 2*np.pi; G = s(X*T)*c(Y*T) + s(Y*T)*c(Z*T) + s(Z*T)*c(X*T); F = G + 1e-4; P = np.stack([X, Y, Z], -1); V = []
        tets = ((0, 5, 1, 6), (0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6)); off = ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))
        for i in np.ndindex(n, n, n):
            k = [tuple(np.add(i, o)) for o in off]; f = [F[q] for q in k]
            if min(f) > 0 or max(f) <= 0: continue
            for t in tets:
                ins = [k[q] for q in t if f[q] <= 0]; out = [k[q] for q in t if f[q] > 0]
                if not ins or not out: continue
                cut = lambda a, b: P[a] + (P[b] - P[a])*(F[a]/(F[a] - F[b]))
                if len(ins) == 1: q = [cut(ins[0], b) for b in out]; q.append(q[-1])
                elif len(out) == 1: q = [cut(a, out[0]) for a in ins]; q.append(q[-1])
                else: q = [cut(ins[0], out[0]), cut(ins[0], out[1]), cut(ins[1], out[1]), cut(ins[1], out[0])]
                V.append(q)
        V = np.array(V); a, b, d = np.moveaxis(V*T, -1, 0); up = np.stack([c(a)*c(b) - s(d)*s(a), c(b)*c(d) - s(a)*s(b), c(d)*c(a) - s(b)*s(d)], -1); up /= np.maximum(np.linalg.norm(up, axis=-1, keepdims=True), 1e-9)
        n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); flip = (n*up.mean(1)).sum(-1) < 0; V[flip] = V[flip][:, ::-1]; up[flip] = up[flip][:, ::-1]
        V = np.concatenate([V + up*.014, (V - up*.014)[:, ::-1]])                 # two skins a little apart, or they would flicker
        return np.array(V) - [.5, 0, .5]
    raise ValueError(kind)

def picture_quads(kind, rep):
    """Quads and tile coordinates that show a picture rep times across each face, or wrapped round a curved shape."""
    rx, ry, rz = rep; V, U = [], []
    if kind == 'box':
        for o, a, b, na, nb in (((-.5, 0, .5), (1, 0, 0), (0, 1, 0), rx, ry), ((.5, 0, -.5), (-1, 0, 0), (0, 1, 0), rx, ry), ((.5, 0, .5), (0, 0, -1), (0, 1, 0), rz, ry),
                                ((-.5, 0, -.5), (0, 0, 1), (0, 1, 0), rz, ry), ((-.5, 1, .5), (1, 0, 0), (0, 0, -1), rx, rz), ((-.5, 0, -.5), (1, 0, 0), (0, 0, 1), rx, rz)):
            o, a, b = map(np.array, (o, a, b))
            for i in range(na):
                for j in range(nb): V.append([o + a*(i + p)/na + b*(j + q)/nb for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]); U.append(SQ)
        return V, U
    nu, nv = {'sphere': (16, 10), 'dome': (24, 8), 'ring': (24, 8), 'tube': (4, 12), 'column': (12, 1)}[kind]
    nu, nv = -(-nu//rx)*rx, -(-nv//ry)*ry; T = 2*np.pi; c, s = np.cos, np.sin
    f = {'sphere': lambda u, v: (.5*s(v*np.pi)*s(u*T), .5 - .5*c(v*np.pi), .5*s(v*np.pi)*c(u*T)), 'dome': lambda u, v: (.5*c(v*np.pi/2)*s(u*T), .5*s(v*np.pi/2), .5*c(v*np.pi/2)*c(u*T)),
         'ring': lambda u, v: ((.4 + .1*c(v*T))*c(u*T), .5 + (.4 + .1*c(v*T))*s(u*T), .1*s(v*T)), 'tube': lambda u, v: (u - .5, .5 + .5*c(v*T), -.5*s(v*T)), 'column': lambda u, v: (.5*s(u*T), v, .5*c(u*T))}[kind]
    q = grid(f, nu, nv, kind == 'tube')
    for k, face in enumerate(q):
        i, j = divmod(k, nv)
        if kind == 'dome' and i in (0, nu - 1) and j < nv*3/8: continue
        a, b = (i % (nu//rx))/(nu//rx), (j % (nv//ry))/(nv//ry); da, db = rx/nu, ry/nv; w = [(a, 1 - b), (a + da, 1 - b), (a + da, 1 - b - db), (a, 1 - b - db)]
        V.append(face); U.append(w[::-1] if kind == 'tube' else w)
    if kind == 'column':
        for i in range(nu): a, b = i*T/nu, (i + 1)*T/nu; V.append([(0, 1, 0), (.5*s(a), 1, .5*c(a)), (.5*s(b), 1, .5*c(b)), (0, 1, 0)]); U.append([(.5, .5), (.5 + .5*s(a), .5 + .5*c(a)), (.5 + .5*s(b), .5 + .5*c(b)), (.5, .5)])
    return V, U
