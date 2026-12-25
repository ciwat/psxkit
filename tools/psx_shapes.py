"""Simple shapes and painted tiles, added to a psx_bake.Bake."""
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
