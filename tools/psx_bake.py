#!/usr/bin/env python3
"""Bake GLB models into Jitter geometry (.jxf, 12 planes) plus one small texture page (.png).

One model:   python psx_bake.py path/to/model.glb name [--scale 1] [--max-edge 0] [--texture 128]
Dense scan:  python psx_bake.py path/to/scan.glb name --tris 2000
Needs:       pip install -r requirements.txt

Planes: 0-2 position, 3-4 texcoord, 5-7 normal, 8-10 baked light / 2, 11 flicker phase.
"""
import argparse, json, struct
import numpy as np
from PIL import Image
import trimesh

def rot_y(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def outside(V, F, rays=48):
    """Which faces can be reached from outside the mesh in a straight line."""
    m = trimesh.Trimesh(V, F, process=False); size = np.ptp(V, 0).max(); C = V[F].mean(1); n = m.face_normals; seen = np.zeros(len(F), bool)
    i = np.arange(rays) + .5; z = 1 - 2*i/rays; a = i*2.39996; r = np.sqrt(1 - z*z)
    for d in np.stack([r*np.cos(a), r*np.sin(a), z], 1):
        k = np.where(~seen)[0]; o = C[k] + n[k]*np.sign((n[k]*d).sum(1))[:, None]*size*1e-4
        seen[k[~m.ray.intersects_any(o + d*size*1e-4, np.broadcast_to(d, o.shape))]] = True
    return seen

class Page:
    """A square texture page split into square slots."""
    def __init__(self, slot=128, size=256, block=None):
        block = block or slot
        self.img = Image.new('RGBA', (size, size), (0, 0, 0, 255)); self.slot = slot; self.size = size
        self.rects = {}; self.free = [(x, y, block) for y in range(0, size, block) for x in range(0, size, block)]
        self.swatches = []
    def add(self, key, img, size=None):
        if key in self.rects: return self.rects[key]
        size = size or self.slot
        c = sorted((f for f in self.free if f[2] >= size), key=lambda f: f[2])
        if not c: raise ValueError('texture page is full: use a smaller --texture size')
        x, y, s = c[0]; self.free.remove(c[0])
        while s > size:
            s //= 2; self.free += [(x + s, y, s), (x, y + s, s), (x + s, y + s, s)]
        self.img.paste(img.convert('RGBA').resize((size, size), Image.BOX), (x, y))
        self.rects[key] = (x, y, size); return self.rects[key]
    def swatch(self, rgb):
        """Flat material colours: up to 64 cells of 4 x 4 pixels, then the nearest existing one."""
        if 'swatch' not in self.rects: self.add('swatch', Image.new('RGBA', (32, 32)), 32)
        x, y, _ = self.rects['swatch']; rgb = tuple(int(v) for v in rgb)
        if rgb not in self.swatches and len(self.swatches) < 64:
            i = len(self.swatches); self.swatches.append(rgb); cx, cy = x + i % 8*4, y + i//8*4
            self.img.paste(rgb + (255,), (cx, cy, cx + 4, cy + 4))
        i = int(np.argmin([sum((a - b)**2 for a, b in zip(rgb, c)) for c in self.swatches]))
        return ((x + i % 8*4 + 2)/self.size, (y + i//8*4 + 2)/self.size)

class Bake:
    """Triangle soup: P positions, T texcoords (image space, v down), N normals, E emission, H flicker phase."""
    def __init__(self, slot=128, size=256, block=None):
        self.page = Page(slot, size, block); self.parts = []; self.cache = {}; self.lights = []; self.ground = None; self.groundparts = []; self.softparts = []
    def load(self, path):
        if path in self.cache: return self.cache[path]
        out = []
        sc = trimesh.load(path, process=False, force='scene')
        for node in sc.graph.nodes_geometry:
            M, gname = sc.graph[node]; g = sc.geometry[gname]
            if not isinstance(g, trimesh.Trimesh): continue
            f = g.faces; R = np.linalg.inv(M[:3, :3]).T
            P = (g.vertices @ M[:3, :3].T + M[:3, 3])[f]
            N = (g.vertex_normals @ R.T)[f]
            N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
            m = getattr(g.visual, 'material', None)
            tex = getattr(m, 'baseColorTexture', None); uv = getattr(g.visual, 'uv', None)
            fac = getattr(m, 'baseColorFactor', None)
            fac = np.array([255, 255, 255, 255]) if fac is None else np.asarray(fac)
            if tex is not None and uv is not None:
                u = np.c_[uv[:, 0], 1 - uv[:, 1]][f]          # trimesh flips v; back to image space
                u = u - np.floor(u.mean(1, keepdims=True))    # bring repeated UVs home
                x, y, s = self.page.add(hash((tex.tobytes(), tuple(fac[:3]))),
                    tex if (fac[:3] == 255).all() else Image.fromarray(
                        (np.asarray(tex.convert('RGB'))*(fac[:3]/255)).astype('u1')))
                raw = u.mean(1)
                T = (np.clip(u, .5/s, 1 - .5/s)*s + [x, y])/self.page.size
            else:
                raw = np.full((len(f), 2), -1.); T = np.broadcast_to(self.page.swatch(fac[:3]), (len(f), 3, 2)).copy()
            out.append((P, T, N, raw))
        r = tuple(np.concatenate([o[i] for o in out]) for i in range(4))
        self.cache[path] = r; return r
    def rebuild(self, path, tris=2000, slot=128, tint=None, shell=False):
        """Low-poly version of a dense scan: fewer triangles, each with its own few texels
        (coloured from the original), so any mesh gets PSX density whatever its UVs. shell=True first drops surfaces that
        cannot be seen from outside, such as the inside of a CT-scanned skull."""
        key = (path, tris, slot, tint, shell)
        if key in self.cache: return self.cache[key]
        import fast_simplification
        from scipy.spatial import cKDTree
        src = []; r = np.random.default_rng(0); sc = trimesh.load(path, process=False, force='scene'); VV = []; FF = []; off = 0
        meshes = []
        for node in sc.graph.nodes_geometry:
            M, g = sc.graph[node]; g = sc.geometry[g]
            if isinstance(g, trimesh.Trimesh): meshes.append((g, M))
        total = sum(np.linalg.norm(np.cross(*(np.diff((g.vertices @ M[:3, :3].T)[g.faces], axis=1).transpose(1, 0, 2))), axis=1).sum() for g, M in meshes)
        for g, M in meshes:
            V = g.vertices @ M[:3, :3].T + M[:3, 3]; f = g.faces
            if shell: f = f[outside(V, f)]
            A = V[f]
            c = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); area = np.linalg.norm(c, axis=1)
            if area.sum() <= 0: continue
            n = max(int(400000*area.sum()/total), 50); k = r.choice(len(f), n, p=area/area.sum())
            w = r.random((n, 2)); w = np.where(w.sum(1, keepdims=True) > 1, 1 - w, w); w = np.c_[1 - w.sum(1), w][..., None]
            m = getattr(g.visual, 'material', None); tex = getattr(m, 'baseColorTexture', None); uv = getattr(g.visual, 'uv', None)
            fac = getattr(m, 'baseColorFactor', None); fac = np.array([1., 1, 1]) if fac is None else np.asarray(fac)[:3]/255
            if tex is not None and uv is not None:
                im = np.asarray(tex.convert('RGB')); u = (uv[f[k]]*w).sum(1) % 1
                col = im[np.minimum(((1 - u[:, 1])*im.shape[0]).astype(int), im.shape[0] - 1), np.minimum((u[:, 0]*im.shape[1]).astype(int), im.shape[1] - 1)]*fac
            else:
                paint = g.visual.vertex_colors if getattr(g.visual, 'kind', None) == 'vertex' else getattr(g.visual, 'vertex_attributes', {}).get('color')
                if paint is not None and len(paint) == len(g.vertices):         # molecules are often coloured this way
                    paint = np.asarray(paint, float)[:, :3]; col = (paint[f[k]]*w).sum(1)*(1 if paint.max() > 1 else 255)
                else: col = np.broadcast_to(fac*255, (n, 3))
            src.append(np.c_[(A[k]*w).sum(1), col, (c/np.maximum(area[:, None], 1e-12))[k]])
            VV.append(V); FF.append(f + off); off += len(V)
        src = np.concatenate(src); V = np.concatenate(VV); F = np.concatenate(FF)
        _, a, b = np.unique(np.round(V/np.ptp(V, 0).max()*1e5), axis=0, return_index=True, return_inverse=True)
        V = V[a].astype('f4'); F = b.reshape(-1)[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        t = 4 if tris*8 > slot*slot//4 else 8; tris = min(tris, 2*(slot//t)**2)
        o, e = V.min(0), np.ptp(V, 0).max(); V = (V - o)/e              # unit size keeps the simplifier stable
        whole = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum()
        if len(F) > tris:
            best = None
            for agg in (1, 3, 5, 7):                                    # keep the attempt that loses least surface
                v, f = fast_simplification.simplify(V.astype('f4'), F.astype('i4'), target_count=tris, agg=agg)
                if len(f) > tris*1.02: f = f[np.argsort(-np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1))][:tris]
                kept = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum()/whole
                if best is None or abs(np.log(kept)) < abs(np.log(best[0])): best = (kept, v, f)
            kept, V, F = best
            if kept < .75: print('warning: lost %d%% of the surface of %s' % (100 - kept*100, path))
        V = V*e + o
        P = V[F[:2*(slot//t)**2]].astype(float); n = len(P); tree = cKDTree(src[:, :3])
        a, b = np.meshgrid(np.arange(t), np.arange(t)); img = np.zeros((slot, slot, 3)); T = np.zeros((n, 3, 2)); i = np.arange(n)
        ox, oy = (i//2 % (slot//t))*t, (i//2//(slot//t))*t; fill = np.zeros((slot, slot), bool)
        for up in (0, 1):
            q = i % 2 == up; mask = (a + b >= t) if up else (a + b <= t - 2); ta, tb = a[mask], b[mask]
            wa, wb = ((t - 1 - ta)/(t - 2), (t - 1 - tb)/(t - 2)) if up else (ta/(t - 2), tb/(t - 2))
            W = np.stack([1 - wa - wb, wa, wb], 1); X = np.einsum('tk,nkc->ntc', W, P[q])
            col = src[tree.query(X.reshape(-1, 3), k=5)[1], 3:6].mean(1).reshape(X.shape)
            img[(oy[q, None] + tb), (ox[q, None] + ta)] = col; fill[(oy[q, None] + tb), (ox[q, None] + ta)] = 1
            d = np.arange(t); img[(oy[q, None] + t - 1 - d), (ox[q, None] + d)] = col.mean(1)[:, None]    # guard diagonal
            fill[(oy[q, None] + t - 1 - d), (ox[q, None] + d)] = 1
            cs = np.array([(t - 1, t - 1), (1, t - 1), (t - 1, 1)] if up else [(0, 0), (t - 2, 0), (0, t - 2)])
            T[q] = np.stack([ox[q], oy[q]], 1)[:, None] + cs + .5
        img[~fill] = img[fill].mean(0) if fill.any() else 0
        if tint is not None: img = img*np.asarray(tint)
        x, y, _ = self.page.add(key, Image.fromarray(np.clip(img, 0, 255).astype('u1')), slot)
        N = src[tree.query((P*.8 + P.mean(1, keepdims=True)*.2).reshape(-1, 3))[1], 6:9].reshape(-1, 3, 3)
        G = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = np.where((N*G[:, None]).sum(-1, keepdims=True) < 0, -1, 1); N = N*s
        self.cache[key] = (P, (T + [x, y])/self.page.size, N, np.full((n, 2), -1.)); return self.cache[key]
    def place(self, path, pos=(0, 0, 0), size=1., turn=(0, 0, 0), tris=2000, slot=128, tint=None, max_edge=0, center=False, shell=False):
        """Rebuild a model, turn it (degrees about x, y, z, applied x, z, y; an optional
        fourth value yaws first), fit its longest side to
        `size` and stand it on `pos` (or centre it there)."""
        P, T, N, _ = self.rebuild(path, tris, slot, tint, shell); r = trimesh.transformations.rotation_matrix
        R = rot_y(turn[1]) @ r(np.radians(turn[2]), [0, 0, 1])[:3, :3] @ r(np.radians(turn[0]), [1, 0, 0])[:3, :3] @ rot_y(turn[3] if len(turn) > 3 else 0)
        Q = P @ R.T; lo, hi = Q.reshape(-1, 3).min(0), Q.reshape(-1, 3).max(0); o = (lo + hi)/2
        if not center: o[1] = lo[1]
        self.soup((Q - o)*size/(hi - lo).max() + pos, T.copy(), N @ R.T, None, max_edge)
    def add(self, path, pos=(0, 0, 0), ry=0, scale=1, tilt=None, max_edge=0, glow=None):
        """glow(raw_uv, centroids) -> (n,3) emission or None."""
        P, T, N, raw = self.load(path)
        S = np.broadcast_to(np.asarray(scale, float), 3); R = rot_y(ry)
        if tilt is not None: R = R @ trimesh.transformations.rotation_matrix(np.radians(tilt), [1, 0, 0])[:3, :3]
        P2 = (P*S) @ R.T + np.asarray(pos, float); N2 = (N/S) @ R.T
        N2 /= np.maximum(np.linalg.norm(N2, axis=-1, keepdims=True), 1e-9)
        E = np.zeros_like(P2)
        if glow is not None: E += glow(raw, P.mean(1))[:, None, :]
        self.soup(P2, T.copy(), N2, E, max_edge)
    def soup(self, P, T, N, E=None, max_edge=0):
        if E is None: E = np.zeros_like(P)
        A = np.concatenate([P, T, N, E], -1)
        while max_edge:                                        # bisect longest edges; no T-junctions
            L = np.linalg.norm(A[:, [1, 2, 0], :3] - A[:, :, :3], axis=-1); k = L.argmax(1)
            big = L.max(1) > max_edge
            if not big.any(): break
            B = A[big]; k = k[big]; i = np.arange(len(B))
            a, b, c = B[i, k], B[i, (k + 1) % 3], B[i, (k + 2) % 3]; m = (a + b)/2
            A = np.concatenate([A[~big], np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
        self.parts.append(A)
    def quad_grid(self, key, tile, xs, zs, height=None):
        """Horizontal ground; every quad shows the whole tile."""
        x, y, s = self.page.add(key, tile, tile.size[0]); h = height or (lambda x, z: 0*x)
        self.ground = (np.asarray(xs, float), np.asarray(zs, float), h); first = len(self.parts)
        X, Z = np.meshgrid(xs, zs); V = np.stack([X, h(X, Z), Z], -1).astype(float)
        e = .02; n = np.stack([h(X - e, Z) - h(X + e, Z), 2*e + 0*X, h(X, Z - e) - h(X, Z + e)], -1)
        n = n/np.linalg.norm(n, axis=-1, keepdims=True)
        a, b, c, d = [(slice(i, -1 if i == 0 else None), slice(j, -1 if j == 0 else None)) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
        lo, hi = .5/s, 1 - .5/s
        uv = {a: (lo, lo), b: (lo, hi), c: (hi, hi), d: (hi, lo)}
        tri = lambda q: (np.stack([V[k].reshape(-1, 3) for k in q], 1),
                         np.stack([np.broadcast_to((np.array(uv[k])*s + [x, y])/self.page.size, (V[k].size//3, 2)) for k in q], 1),
                         np.stack([n[k].reshape(-1, 3) for k in q], 1))
        for q in ((a, b, c), (a, c, d)): self.soup(*tri(q))
        self.groundparts += range(first, len(self.parts))
    def light(self, pos, color, radius, phase=0., core=0.):
        """Static light. phase in (0,1) flickers. Vertices within `core` glow fully."""
        self.lights.append((np.asarray(pos, float), np.asarray(color, float), radius, phase, core))
    def walkdata(self, name, bounds, spawn, params=None, loop=None, radius=None, cell=.25, ceiling=7., spacing=.08, step=.5, wade=None, quick=False):
        """Collision data for psx.walk.js: a ground height grid, and for each cell the solid spans
        above it, found by sampling every triangle. bounds = min x, min z, max x, max z;
        spawn = x, z, yaw (0 looks along -z)."""
        x0, z0, x1, z1 = bounds; x0 -= 1; z0 -= 1; x1 += 1; z1 += 1; nx, nz = int(np.ceil((x1 - x0)/cell)), int(np.ceil((z1 - z0)/cell))
        A = np.concatenate([p[:, :, :3] for i, p in enumerate(self.parts) if i not in self.groundparts and i not in self.softparts] or [np.zeros((0, 3, 3))])
        lo, hi = A.min(1), A.max(1); A = A[(hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 2] > z0) & (lo[:, 2] < z1) & (lo[:, 1] < ceiling)]
        L = np.linalg.norm(A[:, [1, 2, 0]] - A, axis=-1).max(1); pts = []
        for n in range(1, 400):                                 # points no more than .08 apart
            k = A[np.ceil(L/spacing).astype(int).clip(1, 399) == n]
            if not len(k): continue
            i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); m = i + j <= n; w = np.stack([n - i[m] - j[m], i[m], j[m]], 1)/n
            for part in np.array_split(k, max(1, len(k)*len(w)//2000000)):
                q = np.einsum('sk,nkc->nsc', w, part).reshape(-1, 3).astype('f4')
                if quick:                                       # large maps: drop repeats as we go, to save memory
                    q = np.unique(np.stack([np.floor((q[:, 0] - x0)/cell), np.round(q[:, 1]*50), np.floor((q[:, 2] - z0)/cell)], 1).astype('i4'), axis=0)
                    q = np.stack([(q[:, 0] + .5)*cell + x0, q[:, 1]/50, (q[:, 2] + .5)*cell + z0], 1).astype('f4')
                pts.append(q)
        P = np.concatenate(pts) if pts else np.zeros((0, 3), 'f4'); c = np.floor((P[:, 0] - x0)/cell).astype(int); r = np.floor((P[:, 2] - z0)/cell).astype(int)
        m = (c >= 0) & (c < nx) & (r >= 0) & (r < nz) & (P[:, 1] < ceiling); key = r[m]*nx + c[m]; y = P[m, 1]
        o = np.lexsort((y, key)); key, y = key[o], y[o]
        cut = np.r_[True, (np.diff(key) != 0) | (np.diff(y) > .3)][:len(y)]; s = np.where(cut)[0]; e = np.r_[s[1:], len(y)] - 1
        spans = np.stack([key[s], np.floor(y[s]*100), np.round(y[e]*100)], 1).astype(int)
        d = dict(x=x0, z=z0, cell=cell, nx=nx, nz=nz, bounds=list(bounds), spawn=list(spawn), params=params or {})
        if loop: d['loop'] = list(loop)
        if radius: d['radius'] = radius                         # round scenes, centred on 0, 0
        if self.ground:
            xs, zs, h = self.ground; X, Z = np.meshgrid(xs, zs); H = h(X, Z)
            if np.ptp(H) > 0:                                   # sample the triangles that are drawn, not the formula
                gx = np.arange(x0, x1 + step, step); gz = np.arange(z0, z1 + step, step); U, W = np.meshgrid(gx, gz)
                i = np.clip(np.searchsorted(xs, U, 'right') - 1, 0, len(xs) - 2); j = np.clip(np.searchsorted(zs, W, 'right') - 1, 0, len(zs) - 2)
                a = (U - xs[i])/(xs[i + 1] - xs[i]); b = (W - zs[j])/(zs[j + 1] - zs[j]); p, q, s_, t = H[j, i], H[j + 1, i], H[j + 1, i + 1], H[j, i + 1]
                Y = np.where(b >= a, p + b*(q - p) + a*(s_ - q), p + a*(t - p) + b*(s_ - t))
                if wade is not None: Y = np.maximum(Y, wade)             # deep water is waded across, not sunk into
                d['terrain'] = dict(x=x0, z=z0, step=step, nx=len(gx), nz=len(gz), heights=np.round(Y*100).astype(int).ravel().tolist())
        d['spans'] = spans.ravel().tolist()
        with open(name + '_walk.json', 'w') as f: json.dump(d, f, separators=(',', ':'))
        return len(spans)
    def finish(self, name, shadows=True):
        A = np.concatenate(self.parts); V = A.reshape(-1, 11).copy()
        P, N, E = V[:, :3], V[:, 5:8], V[:, 8:11].copy(); H = np.zeros(len(V)); best = np.zeros(len(V))
        ray = None
        if shadows and self.lights:
            ray = trimesh.Trimesh(A[:, :, :3].reshape(-1, 3), np.arange(len(V)).reshape(-1, 3), process=False).ray
        for pos, col, rad, phase, core in self.lights:
            d = pos - P; dist = np.linalg.norm(d, axis=1); i = np.where(dist < rad)[0]
            if not len(i): continue
            dn = d[i]/np.maximum(dist[i, None], 1e-6); ndl = (N[i]*dn).sum(1)
            w = (1 - dist[i]/rad)**2*(.2 + .8*np.maximum(ndl, 0))*2
            if ray is not None:
                t = np.where((ndl > 0) & (dist[i] > core + .35))[0]
                o = P[i[t]] + N[i[t]]*.03 + dn[t]*.03
                loc, ri, _ = ray.intersects_location(o, dn[t], multiple_hits=False)
                if len(ri):
                    hit = np.linalg.norm(loc - o[ri], axis=1) < dist[i[t]][ri] - core - .3
                    w[t[ri[hit]]] *= .25
            w = np.where(dist[i] < core, 1.6, w)
            E[i] += w[:, None]*col
            s = w*col.max() > best[i]; best[i[s]] = (w*col.max())[s]; H[i[s]] = phase
        out = np.empty((len(V), 12), '>f4')
        out[:, :3] = P; out[:, 3] = V[:, 3]; out[:, 4] = 1 - V[:, 4]; out[:, 5:8] = N
        out[:, 8:11] = np.clip(E/2, 0, 1); out[:, 11] = H
        write_jxf(name + '.jxf', out)
        return len(V)//3
    def save_page(self, name):
        im = self.page.img.convert('RGB')
        im.putpixel((0, 0), (255, 0, 255)); im.putpixel((0, self.page.size - 1), (0, 255, 0))   # which way up: read by psx.material
        im.save(name + '.png')

def write_jxf(path, a):
    """1-D float32 matrix, one cell per vertex. Everything is big-endian."""
    n, planes = a.shape; data = a.astype('>f4').tobytes()
    m = struct.pack('>4sii4siii', b'MTRX', 28 + len(data), 28, b'FL32', planes, 1, n)
    v = struct.pack('>4siI', b'FVER', 12, 0x3C93DC80)
    with open(path, 'wb') as f:
        f.write(struct.pack('>4si4s', b'FORM', 12 + len(v) + len(m) + len(data), b'JIT!') + v + m + data)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('model'); p.add_argument('name')
    p.add_argument('--scale', type=float, default=1); p.add_argument('--texture', type=int, default=128, choices=(32, 64, 128, 256))
    p.add_argument('--tris', type=int, help='rebuild a dense model at about this many triangles (needs fast-simplification)')
    p.add_argument('--shell', action='store_true', help='with --tris: drop hidden inner surfaces first (CT scans)')
    p.add_argument('--max-edge', type=float, default=0, help='split longer edges: finer lighting, less warp')
    a = p.parse_args(); b = Bake(a.texture)
    if a.tris: b.parts.append(np.concatenate([(m := b.rebuild(a.model, a.tris, a.texture, None, a.shell))[0]*a.scale, m[1], m[2], m[0]*0], -1))
    else: b.add(a.model, scale=a.scale, max_edge=a.max_edge)
    print(b.finish(a.name), 'triangles ->', a.name + '.jxf'); b.save_page(a.name)
