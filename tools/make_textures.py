#!/usr/bin/env python3
"""Compute the pictures in textures/: python tools/make_textures.py
Everything here is generated, from simulations, fractals and noise. Add your own .png or .jpg files to that folder
and they show up in the scene editor too."""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')
def save(name, a):
    a = np.asarray(a, float); a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a
    Image.fromarray((np.clip(a, 0, 1)*255).round().astype('u1')).save(os.path.join(OUT, name + '.png'))
def unit(a): return (a - a.min())/max(np.ptp(a), 1e-9)
def ramp(a, *stops):
    """Colour a 0..1 picture along evenly spaced colours."""
    a = np.clip(a, 0, 1); x = np.linspace(0, 1, len(stops)); return np.stack([np.interp(a, x, [s[i] for s in stops]) for i in range(3)], -1)
def cloud(n, beta, seed, ny=None):
    """Noise that repeats without a seam; a larger beta is smoother."""
    ny = ny or n; r = np.random.default_rng(seed); fy, fx = np.meshgrid(np.fft.fftfreq(ny)*ny, np.fft.fftfreq(n)*n, indexing='ij'); f = np.hypot(fx, fy); f[0, 0] = 1
    s = np.fft.fft2(r.normal(size=(ny, n)))*f**-beta; s[0, 0] = 0; return unit(np.fft.ifft2(s).real)
def near(n, count, seed):
    """Distances to the closest and second closest of some points, and which is closest, wrapping round the edges."""
    r = np.random.default_rng(seed); p = r.random((count, 2))*n; y, x = np.mgrid[:n, :n] + .5
    d = np.stack([np.hypot((x - a + n/2) % n - n/2, (y - b + n/2) % n - n/2) for a, b in p]); o = np.sort(d, 0); return o[0], o[1], d.argmin(0)
def tiles(n, k, base, joint, seed, vary=.07, offset=False, tall=None):
    r = np.random.default_rng(seed); a = np.zeros((n, n)); h = tall or k
    for i in range(n//h):
        o = k//2 if offset and i % 2 else 0
        for j in range(n//k):
            x = (np.arange(k) + j*k + o) % n; y = np.arange(h) + i*h; v = 1 + r.normal()*vary
            a[np.ix_(y, x)] = v; a[np.ix_(y[:1], x)] = -1; a[np.ix_(y, x[:1])] = -1; a[np.ix_(y[1:2], x[1:])] = v*1.1
    a = a*(1 - .12*cloud(n, 1.2, seed + 1)) ; return np.where(a[..., None] < 0, np.array(joint), np.array(base)*np.abs(a[..., None]))

def interiors():
    save('blank', np.ones((32, 32)))
    save('pool-tile', tiles(64, 16, (.78, .87, .86), (.42, .52, .53), 1)); save('subway-tile', tiles(64, 32, (.84, .83, .74), (.4, .38, .33), 2, offset=True, tall=16))
    c = .5 + .5*cloud(64, .7, 3); save('concrete', c[..., None]*np.array([.62, .61, .58]))
    g = cloud(64, .3, 4); y, x = np.mgrid[:64, :64]; save('carpet', ramp(.35*g + .3*((x//2 + y//2) % 2) + .25*((x % 32 < 2) | (y % 32 < 2)), (.2, .22, .26), (.42, .42, .44)))
    a = np.full((64, 64), .82) + .06*cloud(64, .2, 5); a[(np.random.default_rng(6).random((64, 64)) < .07)] = .56; a[:2] = a[:, :2] = .5; a[2] = .92; save('ceiling-tile', a[..., None]*np.array([1, .99, .93]))
    s = .5 + .5*np.cos(x*2*np.pi/16); m = (((x % 32 - 16)/7)**2 + ((y % 32 - 16)/11)**2); save('wallpaper', ramp(.35 + .2*s*.5 + .3*(np.abs(m - .8) < .28) + .1*cloud(64, 1.3, 7), (.32, .28, .2), (.62, .57, .4), (.74, .68, .5)))
    w = np.zeros((64, 64)); r = np.random.default_rng(8)
    for i in range(8):
        for j in range(8): w[i*8 + 2:i*8 + 7, j*8 + 2:j*8 + 6] = r.choice([.06, .1, .14, .95], p=[.4, .3, .2, .1])
    save('night-windows', ramp(w, (.07, .08, .11), (.2, .24, .32), (1, .82, .5)))
    q = np.sin(x*2*np.pi/64 + 2*np.sin(y*4*np.pi/64)) + np.sin(y*2*np.pi/64*2 + 1.7*np.sin(x*4*np.pi/64)); save('caustics', ramp(np.exp(-np.abs(q)*3.2), (.05, .2, .27), (.12, .42, .48), (.75, .95, .9)))
    k = np.full((64, 64), .93); X, Y = x - 31.5, y - 31.5; R = np.hypot(X, Y); an = np.degrees(np.arctan2(X, -Y)) % 360
    k[R > 30.5] = .1; k[(np.abs((an + 4) % 30 - 4) < 3.5) & (R > 24) & (R < 29)] = .1; 
    for ang, length, w in ((-52, 14, 2), (128, 3, 2), (132, 22, 1.3), (-48, 4, 1.3)):
        t = np.radians(ang); u, v = X*np.sin(t) - Y*np.cos(t), X*np.cos(t) + Y*np.sin(t); k[(u > 0) & (u < length) & (np.abs(v) < w)] = .1
    save('clock', k)

def science():
    n = 128; r = np.random.default_rng(3); u = np.ones((n, n)); v = np.zeros((n, n))
    for a, b in r.integers(0, n, (26, 2)): v[np.ix_((np.arange(7) + a) % n, (np.arange(7) + b) % n)] = .5; u[np.ix_((np.arange(7) + a) % n, (np.arange(7) + b) % n)] = .5
    lap = lambda z: .2*sum(np.roll(z, s, ax) for s in (1, -1) for ax in (0, 1)) + .05*sum(np.roll(np.roll(z, s, 0), t, 1) for s in (1, -1) for t in (1, -1)) - z
    for _ in range(9000): w = u*v*v; u, v = u + 1.0*lap(u) - w + .037*(1 - u), v + .5*lap(v) + w - (.037 + .06)*v       # Gray-Scott, labyrinth regime
    save('reaction-diffusion', ramp(unit(v), (.1, .12, .2), (.45, .3, .4), (.95, .8, .68)))
    d, e, i = near(n, 34, 5); c = np.random.default_rng(6).random(34)[i]; wall = np.clip((e - d)/3.5, 0, 1); nuc = np.clip((4.2 - d)/2, 0, 1); save('cells', ramp(wall*(.45 + .25*c + .15*cloud(n, .8, 7)) - .35*nuc*wall, (.18, .1, .2), (.5, .28, .42), (.9, .72, .68), (.98, .92, .84)))
    row = np.zeros(n, int); row[n//2] = 1; A = []
    for _ in range(n): A.append(row); row = np.roll(row, 1) ^ (row | np.roll(row, -1))
    save('rule-30', ramp(np.array(A, float), (.07, .07, .1), (.78, .8, .74)))
    h = cloud(n, 2.7, 11)*12; g = np.hypot(np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1))/2; line = np.abs((h + .5) % 1 - .5)/np.maximum(g, .02); save('contours', ramp(np.clip(line - .3, 0, 1), (.58, .53, .47), (.86, .83, .74)))
    y, x = np.mgrid[:n, :n]/n; z = (x - .5)*2.6 + 1j*(y - .5)*2.6; k = np.zeros((n, n)); c = -.7269 + .1889j
    for _ in range(140): m = np.abs(z) < 6; k[m] += 1; z[m] = z[m]**2 + c
    save('julia', ramp(np.sqrt(k/140), (.02, .02, .07), (.1, .16, .36), (.5, .45, .65), (.98, .88, .75)))
    t = np.linspace(0, 1, n); S = np.zeros((n, n)); f = np.arange(n)[:, None]
    for a, b, w, am in ((20, 18, 2, .9), (40, 30, 2, .6), (62, 25, 3, .5), (88, 9, 2, .35)): S += am*np.exp(-((f - a - b*np.sin(t*9 + a) - 14*(t - .5)**3*8)/w)**2)*(.4 + .6*(np.sin(t*37 + a) > -.4))
    save('spectrogram', ramp((S + .3*r.random((n, n))*np.linspace(1, .3, n)[:, None])[::-1], (.01, .02, .06), (.1, .2, .4), (.25, .7, .65), (.95, .95, .7)))
    a, b, c, d = -1.7, 1.8, -.9, -.4; P = r.random((2, 60000)); H = np.zeros((n, n))                                     # Clifford attractor
    for j in range(90):
        P = np.array([np.sin(a*P[1]) + c*np.cos(a*P[0]), np.sin(b*P[0]) + d*np.cos(b*P[1])])
        if j > 10: H += np.histogram2d(P[1], P[0], n, [[-1.6, 1.6], [-2, 2]])[0]
    save('attractor', ramp((np.log1p(H)/np.log1p(H).max())**1.6, (.02, .02, .03), (.35, .3, .45), (.95, .9, .85)))
    I = sum(np.cos(np.hypot(x - p, y - q)*2*np.pi*13) for p, q in ((.3, .5), (.7, .5))); save('interference', ramp(unit(I*I), (.05, .05, .07), (.8, .78, .72)))
    G = near(n, 26, 9); hue = np.random.default_rng(10).random((26, 3))*.6 + .2; hue[:, 1] *= .7; col = hue[G[2]]*(.7 + .5*cloud(n, 1, 12))[..., None]; save('stained-glass', np.where(((G[1] - G[0]) < 2.2)[..., None], .04, col))
    save('background-radiation', ramp(cloud(n, .9, 21)*1.5 - .25, (.05, .1, .3), (.3, .5, .6), (.86, .8, .55), (.7, .25, .15)))
    q = np.zeros((64, 64)); q[::8] = q[:, ::8] = .5; q[::32] = q[:, ::32] = 1; save('graph-paper', ramp(q, (.05, .08, .1), (.16, .3, .32), (.4, .62, .6)))
    save('static', r.random((64, 64))**1.4*.9)

def sky():
    n = 128; b = cloud(n, 1.5, 31)*.45 + .5; y, x = np.mgrid[:n, :n] + .5; r = np.random.default_rng(32); b -= .22*(cloud(n, 2.1, 33) > .58)
    for _ in range(120):                                                                                               # craters, widened towards the poles so they look round on a sphere
        px, py = r.random()*n, np.degrees(np.arccos(r.uniform(-.93, .93)))/180*n; R = 1.6 + 10*r.random()**5; w = np.sin(py/n*np.pi)
        d = np.hypot(((x - px + n/2) % n - n/2)*w*2, y - py)/R; b += np.where(d < 1, .2*(d**4) - .12, .16*np.exp(-((d - 1)*3)**2))
    save('moon', ramp(b, (.16, .16, .18), (.5, .49, .48), (.86, .85, .82)))
    lat = np.linspace(0, 1, n)[:, None]; turb = (cloud(n, 1.4, 41) - .5)*.1; band = np.sin((lat + turb)*47) + .6*np.sin((lat + turb)*21 + 1) + .4*np.sin((lat + turb*2)*90); spot = np.exp(-(((x/n - .6)/.09)**2 + ((y/n - .64)/.045)**2)); save('gas-giant', ramp(unit(band)*(1 - .8*spot) + .1*cloud(n, .8, 42), (.4, .27, .24), (.72, .55, .44), (.9, .84, .74), (.72, .74, .76)))
    q = np.hypot(x - 64, y - 64); z = .9*np.exp(-np.abs(q - 34)/7)*(q > 33) + .3*np.exp(-np.abs(q - 34)/22)*(q > 33)*(1 + np.cos(np.arctan2(y - 64, x - 64)*2)); z *= np.clip((63 - q)/22, 0, 1); z[q < 33] = 0; save('eclipse', ramp(z, (.01, .01, .025), (.5, .55, .7), (1, 1, .95)))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); interiors(); science(); sky(); print(len(os.listdir(OUT)), 'textures in', os.path.normpath(OUT))
