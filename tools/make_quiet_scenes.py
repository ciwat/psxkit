#!/usr/bin/env python3
"""Write the quiet, scientific and in-between scene templates: python tools/make_quiet_scenes.py
Open them in the scene editor under "Start from a copy"."""
import numpy as np
from scene_kit import *

C = 'kaykit/city-builder-bits-'; one = (1., 1., 1.)
def pic(kind, x, y, z, size, texture, repeat=(1, 1, 1), color=one, turn=0, **more): return sh(kind, x, y, z, size, color, turn, texture=texture, repeat=[max(1, int(round(r))) for r in repeat], **more)
_sh = sh
def sh(kind, x, y, z, size, color, turn=0, **more):
    if kind == 'box' and more.get('glow', 0) > .3 and 'texture' not in more: more['texture'] = 'blank'     # lamps and lit panels have no joints
    return _sh(kind, x, y, z, size, color, turn, **more)
def slab(x, y, z, w, h, d, texture, unit=2., color=one, **more):
    """A block whose picture repeats every `unit` along each side."""
    return pic('box', x, y, z, (w, h, d), texture, (w/unit, h/unit, d/unit), color, **more)
def room(w, d, h, wall, ceiling, unit=2., color=one, ceiling_unit=2., open_side=False, y=0.):
    """Four walls and a ceiling round the origin. open_side leaves out the wall at -z."""
    r = [slab(-w/2 - .2, y, 0, .4, h, d + .8, wall, unit, color), slab(w/2 + .2, y, 0, .4, h, d + .8, wall, unit, color), slab(0, y, d/2 + .2, w, h, .4, wall, unit, color)]
    if not open_side: r.append(slab(0, y, -d/2 - .2, w, h, .4, wall, unit, color))
    if ceiling: r.append(slab(0, y + h, 0, w, .3, d, ceiling, ceiling_unit))
    return r
def aisle(x, near, far, y, look_y, side=1):
    """Camera stops: down one side of a long space and back along the other."""
    z = np.linspace(near, far, 5); return [[x*side, y, a, -x*side*.4, look_y, a - 9] for a in z] + [[-x*side, y, a, x*side*.4, look_y, a - 9] for a in z[::-1]]

# 1 --- a drained indoor pool; light still ripples on the ceiling
I, L = room(30, 46, 9.4, 'pool-tile', 'caustics', 2.2, (.95, .95, .92), 5), []
top = 2.4
I += [slab(-11, 0, 0, 8, top, 46, 'pool-tile', 1.6), slab(11, 0, 0, 8, top, 46, 'pool-tile', 1.6), slab(0, 0, 19.5, 14, top, 7, 'pool-tile', 1.6), slab(0, 0, -19.5, 14, top, 7, 'pool-tile', 1.6)]
for i in range(7): I.append(slab(4.5, 0, 15.5 - i*.55, 5, top - (i + 1)*.3, .6, 'pool-tile', 1.6, (.8, .9, .9)))
for x in (-3.5, 0, 3.5): I.append(sh('box', x, .01, -2, (.35, .03, 26), (.1, .2, .28)))                                   # lane lines
for i in range(6):
    z = -18.5 + i*7.4
    for s in (-1, 1): I.append(sh('box', s*14.95, 6, z, (.2, 2.4, 4.6), (.62, .74, .72), glow=.5))                        # high windows
    if i % 2 == 0: L.append(lamp(-9, 7, z, (.66, .78, .76), 16)); L.append(lamp(9, 7, z, (.66, .78, .76), 16, i == 2))
for x in (-3.5, 0, 3.5): I += [sh('box', x, top, -16.7, (.9, .6, .9), (.7, .72, .7)), sh('box', x, top + .6, -16.5, (.8, .12, 1.1), (.24, .4, .44))]
I += [obj(F + 'chair-b', .6, 0, -3, 1.05, 25), pic('column', 0, 7.1, -22.9, (1.8, .12, 1.8), 'clock', turn=[90, 0, 0], glow=.35)]
scene('empty-pool', dict(floor(23, (.8, .9, .88)), texture='pool-tile', bounds=[-15, -23, 15, 23], tile=1.6), look((.3, .42, .41), (.1, .16, .17), (14, 62), (.3, .37, .36), (.06, .08, .08), flicker=.25), I, L,
      spawn=(-3, 9, -12), path=aisle(9, 17, -14, 5.2, 1.4), seconds=90, max_edge=2.5)

# 2 --- the last platform: a lit, empty train that is not going anywhere
I, L = [slab(0, 0, 0, 9, 1.2, 84, 'concrete', 3, (.95, .93, .88)), slab(-12.2, 0, 0, .4, 7, 84, 'subway-tile', 2.4, (.9, .92, .8)), slab(12.2, 0, 0, .4, 7, 84, 'subway-tile', 2.4, (.9, .92, .8)), slab(0, 7, 0, 25, .4, 84, 'concrete', 4, (.45, .46, .44))], []
for s in (-1, 1):
    I.append(sh('box', s*4.2, 1.2, 0, (.5, .04, 84), (.8, .66, .2)))
    for k in (-.8, .8): I.append(sh('box', s*8.2 + k, 0, 0, (.14, .16, 84), (.35, .28, .22)))
for i in range(12):
    z = 38 - i*7; I += [slab(-2.6, 1.2, z, .7, 5.8, .7, 'subway-tile', 2, (.5, .66, .6)), slab(2.6, 1.2, z, .7, 5.8, .7, 'subway-tile', 2, (.5, .66, .6))]
    lit = i not in (3, 4, 8, 10); I.append(sh('box', 0, 6.7, z - 3.5, (.4, .16, 3.4), (.95, .98, .85) if lit else (.2, .2, .2), glow=.9 if lit else 0))
    if lit: L.append(lamp(0, 5.6, z - 3.5, (.9, .95, .74), 14, i in (2, 7)))
    if i % 4 == 1: I += [pic('column', 0, 4.9, z, (1.3, .14, 1.3), 'clock', turn=[90, 0, 0], glow=.5), obj(C + 'bench', 0, 1.2, z - 3, 5.5, 90)]
for k in range(2):                                                                                                        # two carriages, doors open
    zc = 14 - 21*k; x = 6.7
    I += [sh('box', x + 1.5, .5, zc, (3, .7, 20), (.32, .36, .4)), slab(x + 1.5, 4.1, zc, 3, .3, 20, 'concrete', 4, (.7, .74, .76)), slab(x + 3, 1.2, zc, .15, 2.9, 20, 'night-windows', 2.9, (.6, .6, .6)), sh('box', x + 1.5, 4, zc, (.5, .1, 18), (1., .95, .8), glow=1)]
    for j in range(5): I.append(sh('box', x, 1.2, zc - 8 + j*4, (.12, 2.9, 2.2), (.52, .6, .62)))
    for j in range(4): I.append(sh('box', x + 2.4, 1.2, zc - 7.5 + j*5, (.8, .5, 3), (.62, .24, .18))); 
    L += [lamp(x + 1.4, 3.4, zc - 5, (1., .88, .66), 9), lamp(x + 1.4, 3.4, zc + 5, (1., .88, .66), 9)]
scene('last-platform', dict(floor(42, (.2, .19, .18), 'plain', 3), bounds=[-12, -42, 12, 42]), look((.05, .075, .065), (0, 0, 0), (12, 80), (.34, .36, .31), (.04, .05, .04), flicker=.7), I, L,
      spawn=(-1.4, 33, -14, 1.2), path=aisle(1.1, 32, -22, 3.3, 2.6, -1), seconds=100, max_edge=2.5)

# 3 --- cell culture: you, very small, on a living surface
rng = np.random.default_rng(6); I, L = [], []
for i in range(34):
    a = rng.uniform(0, 6.3); r = 9 + 40*rng.random()**.8; s = float(rng.uniform(2, 10)); x, z = r*np.sin(a), r*np.cos(a)
    if abs(x) < 5 and z > 12: continue
    I.append(pic('sphere', x, -.32*s, z, (s, s*.8, s), 'cells', (2, 1, 1), [(1, .9, .88), (.8, .92, 1), (1, .8, .95)][i % 3], float(rng.uniform(0, 360)), glow=.1))
for x, z, h in ((-13, -9, 17), (15, -17, 22), (6, -34, 26), (-37, 12, 18)): I.append(sh('helix', x, -.5, z, (h, h, h), (.85, .55, .62), float(x*9), glow=.12)); L.append(lamp(x, h*.35, z, (1., .55, .65), 17))
for i in range(12):
    a = i*2.4; r = 12 + i*2.2; I.append(sh('ring', r*np.sin(a), 3 + (i*1.7) % 8, r*np.cos(a), (2.2, 2.2, 2.2), (.75, .85, .6), [i*31 % 180, i*47 % 360, 0], glow=.25))
mv = carried(I, sh('knot', 0, 5, -8, (5, 5, 5), (.7, .82, .95), glow=.5), speed=9, bob=.8, light=(.6, .75, 1.), reach=20)
scene('cell-culture', dict(floor(56, one), texture='reaction-diffusion', hills=2.2, tile=5, color=[.92, .88, .95]), look((.42, .28, .37), (.16, .1, .2), (10, 62), (.46, .4, .48), (.42, .34, .36), 60, wobble=1.6), I, L, mv,
      spawn=(0, 26, 0), orbit=(27, 10, 3), seconds=120, walk=dict(jumpheight=3, gravity=5, movespeed=3))

# 4 --- waiting room, with a planet in the window
I, L = room(24, 18, 4, 'wallpaper', 'ceiling-tile', 2, (.92, .92, .86), 2, True), []
I += [sh('box', 0, 0, -9, (24, .8, .3), (.4, .34, .26)), sh('box', 0, 3.6, -9, (24, .4, .3), (.4, .34, .26))] + [sh('box', x, .8, -9, (.25, 2.8, .25), (.4, .34, .26)) for x in (-12, -4, 4, 12)]
for row in range(4):
    for k in range(9):
        if k == 4 or (row, k) in ((1, 6), (3, 1)): continue
        I.append(obj(F + 'chair-c', (k - 4)*1.35, 0, -3.6 + row*2.6, 1, 180))
I += [obj(F + 'cactus-medium-a', -10.8, 0, -7.6, 1.5), obj(F + 'table-low', 10, 0, 3, 1, 90), obj(F + 'lamp-standing', 10.8, 0, 7.8, 1), pic('column', 11.9, 2.6, 0, (1.1, .1, 1.1), 'clock', turn=[0, 0, 90], glow=.2),
      sh('box', -8.2, 0, 8.4, (3.4, 1.1, .9), (.45, .36, .26)), sh('box', -8.2, 1.1, 8.6, (3.4, 1.6, .1), (.72, .74, .7), glow=.1)]
for x, z in ((-7, -4), (0, -4), (7, -4), (-7, 4), (0, 4), (7, 4)):
    lit = (x, z) != (0, 4); I.append(sh('box', x, 3.94, z, (1.9, .08, 1.9), one if lit else (.3, .3, .3), glow=.8 if lit else 0))
    if lit: L.append(lamp(x, 3.3, z, (.95, .95, .78), 8.5, x == 7 and z == -4))
mv = carried(I, pic('sphere', 9, -14, -92, (66, 66, 66), 'gas-giant', (1, 1, 1), glow=.35), speed=2)
scene('waiting-room', dict(floor(12, one), texture='carpet', bounds=[-12, -9, 12, 9], tile=2, color=[1.1, 1., .92]), look((.02, .02, .035), (0, 0, .015), (40, 260), (.28, .28, .26), (.5, .42, .36), 25, 60, stars=1, flicker=.5), I, L, mv,
      spawn=(0, 7.4, 0), bounds=[-11.6, -8.7, 11.6, 8.7], path=[[8, 2.2, 7, -2, 1.6, -6], [0, 2.2, 7.6, 1, 2, -9], [-8, 2.4, 6, 2, 1.8, -9], [-9, 2.2, -2, 6, 2.2, -12], [0, 1.8, -7, 5, 2.6, -20], [9, 2.2, -4, -4, 1.6, 4]], seconds=80, max_edge=2.5)

# 5 --- cloud chamber: particle tracks curling up in the dark
rng = np.random.default_rng(15); I, L = [], []
for t in range(15):
    a, r0 = rng.uniform(0, 6.3), rng.uniform(1.5, 7); cx, cz = rng.uniform(-15, 15, 2); y = rng.uniform(.6, 7); rise = rng.uniform(-.02, .07); turn = rng.choice([-1, 1]); col = [(.35, .8, 1.), (1., .6, .28), (.6, .45, 1.)][t % 3]; n = 46
    for i in range(n):
        q = i/n; r = r0*(1 - q)**.8 + .1; b = a + turn*5.2*q/(1.05 - q)**.45; k = .15*(1 - .5*q); I.append(sh('box', cx + r*np.sin(b), max(y + i*rise, .1), cz + r*np.cos(b), (k, k, k), col, float(np.degrees(b)), glow=.75))
    if t % 2 == 0: L.append(lamp(float(cx), float(y + 1), float(cz), col, 7, strength=.35))
for i in range(6):
    b = rng.uniform(0, 3.1); p = rng.uniform(-8, 8, 2)                                                                    # fast ones go straight through
    I.append(sh('box', p[0], float(rng.uniform(1, 9)), p[1], (.06, .06, 56), (.6, .75, .85), float(np.degrees(b)), glow=.7))
for a in range(4): I.append(pic('box', 25*np.sin(a*np.pi/2), 0, 25*np.cos(a*np.pi/2), (16, 16, .4), ('interference', 'spectrogram', 'attractor', 'background-radiation')[a], turn=a*90, glow=.55))
mv = carried(I, pic('sphere', 0, 4, 0, (2.4, 2.4, 2.4), 'static', (3, 2, 1), glow=.4), speed=40, bob=.5, light=(.8, .9, 1.), reach=16)
scene('cloud-chamber', dict(floor(28, one), texture='graph-paper', tile=4), look((.01, .015, .03), (0, 0, 0), (14, 66), (.16, .18, .24), (.05, .05, .08), stars=0), I, L, mv, spawn=(0, 17, 0), orbit=(19, 7, 4), seconds=90, walk=dict(jumpheight=5, gravity=3.5))

# 6 --- mirror lake: you walk on the water, and everything stands on its own reflection
I, L = [], []
def twice(t, dim=.62):
    I.append(t); m = dict(t, pos=[t['pos'][0], -t['pos'][1], t['pos'][2]], turn=[180, t['turn'][1], 0]); m['color'] = [v*dim for v in t.get('color', one)]; m['glow'] = t.get('glow', 0)*.6; I.append(m)
for i in range(16):
    x, z = 7 + 9*np.sin(i*.24), 26 - i*7.5; yaw = float(np.degrees(np.arctan2(9*.24*np.cos(i*.24), -7.5)))
    for q in ((.22, 7.5, .22, 0), (2.6, .16, .16, 6.6), (1.9, .14, .14, 5.7)): twice(sh('box', x, q[3], z, q[:3], (.2, .18, .22), yaw))
for x, z, yaw, open_ in ((-4, 6, 20, 1), (-13, -8, -30, 0), (-3, -24, 60, 1), (-22, -34, 10, 0), (13, -48, -20, 1)):       # doors, some open on to light
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    for k in (-.65, .65): twice(sh('box', x + k*c, 0, z - k*s, (.16, 2.4, .2), (.75, .72, .7), yaw))
    twice(sh('box', x, 2.4, z, (1.46, .16, .2), (.75, .72, .7), yaw)); twice(sh('box', x, 0, z, (1.14, 2.38, .06), (1., .84, .6) if open_ else (.36, .3, .34), yaw, glow=.9 if open_ else 0))
    if open_: L.append(lamp(x + s, 1.4, z + c, (1., .75, .5), 6))
twice(sh('box', -30, 0, -14, (7, 3.4, 5), (.3, .27, .32), 25)); twice(sh('arch', 0, 0, -78, (16, 22, 16), (.4, .36, .42)))
twice(sh('box', -27.6, 1.2, -11.9, (1.2, 1.1, .1), (1., .8, .5), 25, glow=1.1))
twice(pic('sphere', -46, 12, -128, (40, 40, 40), 'moon', color=(1., .95, .95), glow=.45), .7)
scene('mirror-lake', dict(floor(90, (0, 0, 0)), kind='none'), look((.62, .56, .62), (.3, .34, .5), (18, 170), (.5, .47, .54), (.5, .4, .4), 14, -60, stars=.15, bits=5), I, L, spawn=(0, 22, 0), bounds=[-60, -90, 40, 45],
      path=[[2, 2.4, 26, 0, 2.6, 0], [-6, 2, 10, -4, 2, -12], [-8, 2.6, -13, -2, 2.4, -34], [-6, 3, -38, 2, 5, -78], [8, 2.6, -28, -20, 3, -60], [4, 2.2, -4, -14, 2.6, -30]], seconds=110, walk=dict(movespeed=2.4), max_edge=6)

# 7 --- the attractor washed up on a grey shore
rng = np.random.default_rng(22)
g = dict(floor(150, one, 'plain', 5), shape='island', height=9, feature=48, seed=17, water=.3, water_color=[.34, .38, .42], texture='contours', color=[.74, .75, .78], colors=dict(steep=[.4, .4, .43]), steep=.8, pads=[[0, 0, 26, 2.2]], paths=[])
I = [sh('attractor', 0, -3.5, -6, (46, 46, 46), (.24, .21, .24), 25), obj(C + 'bench', 1.5, 2.2, 21, 5.5, 180), obj(C + 'streetlight', -2.2, 2.2, 21.5, 4.6, 90)]
L = [lamp(-1.4, 6, 21.2, (1., .86, .6), 13, True)]
I += [sh('attractor', x, 1.4, z, (s, s, s), (.3, .27, .3), yaw) for x, z, s, yaw in ((-24, 14, 5, 80), (20, 12, 3.4, 200), (-16, -22, 7, 140))]
scene('attractor-shore', g, look((.6, .62, .65), (.42, .45, .5), (22, 130), (.52, .53, .56), (.3, .3, .3), 50, 30, dither=1.3), I, L, spawn=(4, 27, 0), orbit=(48, 15, 8), seconds=130, walk=dict(movespeed=3.4, maxslope=1.1),
      scatter=[dict(models=[H_ for H_ in ('kaykit/medieval-hexagon-pack-rock-single-a', 'kaykit/medieval-hexagon-pack-rock-single-b')], count=240, scale=[2, 9], slope=1.5)])

# 8 --- the office at four in the morning
I, L = room(52, 44, 3.2, 'concrete', 'ceiling-tile', 3, (.95, .95, .9), 2, True), []
I.append(pic('box', 0, -30, -64, (150, 90, 1), 'night-windows', (7, 4, 1), glow=.5))
I += [sh('box', 0, 0, -22, (52, .5, .3), (.3, .3, .32))] + [sh('box', x, .5, -22, (.18, 2.7, .3), (.3, .3, .32)) for x in range(-26, 27, 4)]
awake = {(1, 2), (4, 0), (5, 4)}
for i in range(7):
    for j in range(6):
        x, z = -21 + i*7, 17 - j*6.6
        I += [obj(F + 'table-medium-long', x, 0, z, (.85, .75, .7)), obj(F + 'chair-b', x + .2*np.sin(i*7 + j*3), 0, z + 1.1, .9, 180 + 25*np.sin(i*5 + j*11)), sh('box', x, .75, z - .3, (.8, .5, .07), (.14, .15, .17)), sh('box', x, 0, z - .9, (3, 1.25, .1), (.42, .45, .48))]
        if (i, j) in awake: I.append(pic('box', x, .78, z - .25, (.72, .43, .05), ('spectrogram', 'julia', 'static')[i % 3], glow=1.1)); L.append(lamp(x, 1.2, z + .6, (.5, .7, 1.), 5))
        lit = (i*3 + j*5) % 7 in (0, 3); I.append(sh('box', x, 3.13, z + .8, (1.9, .08, .9), one if lit else (.34, .35, .36), glow=.9 if lit else 0))
        if lit: L.append(lamp(x, 2.7, z + .8, (.8, .9, .78), 7.5, (i + j) % 5 == 0))
for x in (-17.5, -3.5, 17.5):
    for z in (13.7, 0.5, -12.7): I.append(slab(x, 0, z, .8, 3.2, .8, 'concrete', 1.6))
scene('office-4am', dict(floor(26, one), texture='carpet', bounds=[-26, -22, 26, 22], tile=2), look((.035, .045, .06), (0, 0, .01), (12, 100), (.2, .22, .25), (.05, .06, .09), stars=.3, flicker=.8), I, L, spawn=(3.5, 20, 0), path=aisle(10.5, 19, -16, 1.9, 1.3), seconds=110, max_edge=2.5)

# 9 --- an archive of signals, kept for no one
I, L = [], []
for i in range(9):
    z = 30 - i*8
    for s in (-1, 1):
        for k in range(3):
            x = s*(5 + k*7); I.append(pic('box', x, 0, z, (.7, 8, 5), ('spectrogram', 'rule-30', 'spectrogram', 'background-radiation', 'interference')[(i + k*2 + (s > 0)) % 5], (1, 2, 1), [(.75, .85, 1), (.7, .7, .8)][(i + k) % 2], glow=.14 + .2*((i + k) % 4 == 0)))
            I.append(sh('box', x, 8, z, (1.1, .4, 5.4), (.14, .16, .22)))
        if i % 2 == 0: L.append(lamp(s*2.2, 3, z + 4, (.4, .62, 1.), 11, i == 4))
I += [slab(0, 0, -46, 44, 15, .5, 'graph-paper', 5, glow=.1), sh('column', 0, 0, -36, (9, .4, 9), (.2, .22, .3))]
mv = carried(I, obj(N + 'voyager-probe-b', 0, 3, -36, 10, detail='max', glow=.12), speed=6, bob=.3, light=(1., .85, .6), reach=20)
scene('signal-archive', dict(floor(46, (.12, .14, .2), 'checks', 2, color2=(.17, .19, .27)), bounds=[-24, -45, 24, 40]), look((.015, .03, .07), (0, .01, .03), (14, 110), (.24, .27, .36), (.08, .1, .16), stars=.4), I, L, mv, spawn=(0, 37, 0), path=aisle(2.4, 34, -20, 2.6, 3.2), seconds=110, max_edge=2.5)

# 10 --- dead channel: televisions left on in the snow
rng = np.random.default_rng(31); I, L = [], []; put = []
for i in range(400):
    if len(put) >= 62: break
    x, z = rng.uniform(-34, 34, 2)
    if min([np.hypot(x - a, z - b) for a, b in put] + [np.hypot(x, z)*.7]) < 4 or (abs(x) < 2.4 and z > 0): continue
    put.append((x, z)); s = float(rng.uniform(.8, 1.7)); y = .75*(.7*np.sin(x*.21 + .6)*np.cos(z*.17) + .35*np.sin(x*.12 - z*.31)) - .12; yaw = float(rng.normal()*16); a = np.radians(yaw); f = .47*s; on = len(put) % 5 != 0
    I += [sh('box', x, y, z, (1.25*s, s, .9*s), (.24, .18, .15) if len(put) % 3 else (.3, .3, .32), yaw), pic('box', x + f*np.sin(a), y + .14*s, z + f*np.cos(a), (.95*s, .74*s, .06), 'eclipse' if len(put) == 7 else 'static', color=(.8, .92, 1.) if on else (.12, .13, .15), turn=yaw, glow=.75 if on else 0)]
    if on and len(L) < 22 and np.hypot(x, z) < 24: L.append(lamp(float(x + 1.6*np.sin(a)), float(y + 1.1), float(z + 1.6*np.cos(a)), (.55, .7, 1.), 5.5, True))
mv = carried(I, obj(F + 'chair-c', 0, -.1, 0, 1), speed=4)
scene('dead-channel', dict(floor(44, (.72, .76, .86), 'plain', 2.5), hills=.75), look((.16, .19, .28), (.03, .04, .09), (8, 52), (.3, .34, .46), (.14, .17, .26), 40, 200, stars=.6, flicker=1), I, L, mv, spawn=(0, 33, 0), path=[[0, 2.6, 36, 0, .8, 10], [6, 2, 24, -4, .7, 4], [3, 1.7, 13, -1, .6, 0], [-3, 1.8, 12, 6, .7, -8], [-12, 3, 20, 2, .5, 0], [-9, 4.5, 34, 4, .5, 6]], seconds=100)

# 11 --- parking level, after everyone has gone
I, L = [slab(0, 3.4, 0, 64, .5, 46, 'concrete', 4, (.8, .8, .76)), slab(32.2, 0, 0, .4, 3.4, 46, 'concrete', 3.4), slab(0, 0, 23.2, 64, 3.4, .4, 'concrete', 3.4)], []
I += [slab(0, 0, -23, 64, 1.1, .3, 'concrete', 3.4), slab(-32, 0, 0, .3, 1.1, 46, 'concrete', 3.4)]
for i in range(8):
    x = -28 + i*8
    for z in (-15, -5, 5, 15): I += [slab(x, 0, z, .8, 3.4, .8, 'concrete', 1.7, (.9, .9, .86)), sh('box', x, .2, z, (.84, .9, .84), (.72, .58, .2))]
    for z in (-19, 19):
        for k in (-2.7, 0, 2.7): I.append(sh('box', x + k, .01, z, (.12, .02, 5), (.75, .74, .66)))
    if i % 2 == 0:
        for z in (-10, 0, 10):
            lit = (i*3 + z) % 4 != 0 or z == 0; I.append(sh('box', x + 4, 3.28, z, (2.4, .1, .24), (1., .9, .6) if lit else (.3, .3, .28), glow=.9 if lit else 0))
            if lit: L.append(lamp(x + 4, 2.7, z, (1., .8, .45), 9.5, i == 4 and z == 0))
I += [obj(C + 'car-stationwagon', 9.5, .3, -18.5, 4.6, 180), sh('sphere', 8.9, .85, -20.9, (.3, .3, .3), (.9, .1, .06), glow=1), sh('sphere', 10.1, .85, -20.9, (.3, .3, .3), (.9, .1, .06), glow=1)]
L.append(lamp(9.5, 1, -21.4, (1., .16, .1), 6))
for i in range(7):
    a = -1.5 + i*.42; I.append(pic('box', 88*np.sin(a) - 26, -34, -88*np.cos(a), (19, 44 + 17*((i*5) % 3), 14), 'night-windows', (2, 5, 2), (.8, .82, .95), float(-np.degrees(a)), glow=.7))
scene('parking-level', dict(floor(32, one), texture='concrete', color=[.68, .67, .64], bounds=[-32, -23, 32, 23], tile=4), look((.1, .085, .1), (.02, .02, .05), (20, 190), (.33, .31, .31), (.08, .08, .12), stars=.3, flicker=.7, bits=5), I, L, spawn=(-6, 14, 0), bounds=[-31, -22, 31, 22],
      path=[[16, 1.9, 12, 2, 1.4, -10], [2, 1.7, 12, -8, 1.4, -14], [-20, 2, 10, -10, 1.6, -18], [-24, 1.8, -8, 0, 1.3, -14], [-2, 1.6, -10, 9, 1, -19], [16, 1.8, -9, 8, 1.2, -18]], seconds=100, max_edge=2.5)

# 12 --- a chapel with no volume and endless surface
I, L = [sh('sponge', 0, -13.56, 0, (40.5, 40.5, 40.5), (.6, .58, .64))], []
for a in range(4):
    s, c = np.sin(a*np.pi/2), np.cos(a*np.pi/2); col = [(1., .6, .85), (.6, .7, 1.), (.8, .6, 1.), (1., .75, .55)][a]
    if a: I.append(pic('box', 19.4*s, .1, 19.4*c, (13.4, 13.3, .3), 'stained-glass', (1, 1, 1), turn=a*90, glow=.45))
    for r in (15, 8): L.append(lamp(float(r*s), 5, float(r*c), col, 13))
for z in (4, 7, 10, 13):
    for x in (-3, 3): I.append(obj(C + 'bench', x, 0, z, 6.5, 180))
mv = carried(I, sh('mobius', 0, 2.4, -6, (5.4, 5.4, 5.4), (.95, .9, .8), glow=.45), speed=10, bob=.25, light=(1., .9, .75), reach=16)
scene('sponge-chapel', dict(floor(44, one), texture='interference', tile=9, color=[.5, .47, .55]), look((.13, .1, .18), (.03, .02, .06), (18, 95), (.27, .25, .33), (.3, .26, .3), 35, 20, stars=.6), I, L, mv, spawn=(0, 31, 0), path=[[0, 3, 34, 0, 5, 0], [2, 3, 16, 0, 4, -6], [5, 5, 4, 0, 4, -8], [0, 4, 1, -12, 5, -2], [-2, 5, 6, 0, 4, -10], [-2, 4, 22, 0, 5, 0]], seconds=100)

# 13 --- a stair out of the sea, up to a black sun
I, L = [], []
for i in range(5): I.append(sh('spiral', 0, i*6, 0, (9, 6, 9), (.62 - i*.05, .6 - i*.045, .66 - i*.03), 0)); L.append(lamp(float(4*np.sin(i*2.1)), i*6 + 4., float(4*np.cos(i*2.1)), (.7, .78, 1.), 10))
I += [sh('box', 0, 29.7, 7.2, (4, .3, 6), (.4, .38, .46)), obj(F + 'chair-c', 0, 30, 9, 1, 180)]
rng = np.random.default_rng(5)
for i in range(26):
    a, r = rng.uniform(0, 6.3), rng.uniform(14, 60); I.append(sh('column', r*np.sin(a), -2, r*np.cos(a), (1.6, float(rng.uniform(2.6, 12)), 1.6), (.4, .4, .48), [float(rng.uniform(-9, 9)), 0, float(rng.uniform(-9, 9))]))
I.append(pic('column', 0, 42, -118, (104, .5, 104), 'eclipse', turn=[90, 0, 0], glow=.9))
scene('eclipse-stair', dict(floor(75, one), texture='caustics', tile=5, color=[.42, .4, .55]), look((.035, .035, .07), (.01, .01, .03), (40, 420), (.24, .25, .34), (.3, .32, .42), 30, 180, stars=1), I, L, spawn=(1.5, 13, 0), orbit=(26, 17, 13), seconds=100)
