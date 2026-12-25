#!/usr/bin/env python3
"""Write the third set of themed templates, from library scans and computed shapes: python tools/make_strange_scenes.py"""
import numpy as np
from scene_kit import *
from scene_kit import lit as sh

M = 'kaykit/medieval-hexagon-pack-'; MONITOR = SI + 'heartmonitor-wrapcombinestitch-mshlabdecimate-rzunwrap-blenderbake-150k-873ea1f1'
MASK = SI + 'abraham-lincoln-mills-life-mask-150k-8bbf4b31'; MAMMOTH = SI + 'woolly-mammoth-150k-56d31f12'; TRICERATOPS = SI + 'triceratops-20m-150k-8ce88125'
polar = lambda a, r: (float(r*np.sin(a)), float(r*np.cos(a)))

# 1 --- glass skeletons of plankton sinking through the deep
rng = np.random.default_rng(3); I, L = [sh('lattice', 0, -7, -6, (30, 30, 30), (.72, .86, .88), 12, glow=.12)], []
for i in range(17):
    x, z = polar(rng.uniform(0, 6.3), rng.uniform(17, 44)); s = float(rng.uniform(2, 9)); y = -.3*s if i % 3 == 0 else float(rng.uniform(2, 20))
    if abs(x) < 5 and z > 12: x += 12
    if abs(np.hypot(x, z) - 27) < s/2 + 1 and y < 10: x, z = x*1.45, z*1.45                                              # clear of the camera's circle
    I.append(sh('lattice', x, y, z, (s, s*float(rng.uniform(.8, 1.25)), s), [(.7, .85, .85), (.85, .8, .72), (.75, .74, .9)][i % 3], [float(rng.uniform(0, 90)), float(rng.uniform(0, 180)), 0], glow=.12))
for i in range(210):
    x, z = polar(rng.uniform(0, 6.3), 42*rng.random()**.6); k = float(rng.uniform(.05, .13)); I.append(sh('box', x, float(rng.uniform(.4, 19)), z, (k, k, k), (.7, .85, .85), glow=.6))
L += [lamp(0, 4, -6, (.55, .9, .95), 17), lamp(-16, 5, -18, (.5, .7, 1.), 15), lamp(19, 4, -9, (.8, .75, 1.), 14)]
mv = carried(I, sh('lattice', 0, 9, -6, (5, 5, 5), (.9, .95, .9), glow=.4), 'orbit', 5, 11, 1.4, (.6, 1., .95), 16)
scene('radiolaria', dict(floor(52, one), texture='contours', hills=1.8, tile=6, color=[.3, .4, .44]), look((.015, .075, .1), (0, .015, .035), (8, 58), (.19, .28, .32), (.16, .26, .3), 80, flicker=.3), I, L, mv, spawn=(0, 24, 0), orbit=(27, 9, 5), seconds=130, walk=dict(jumpheight=4.5, gravity=2.6, movespeed=2.4))

def through(s, y0, start, goal):
    """Camera stops along the middle of one of a gyroid's channels, there and back."""
    import heapq
    T = 2*np.pi; G = lambda p: (lambda a, b, d: np.sin(a)*np.cos(b) + np.sin(b)*np.cos(d) + np.sin(d)*np.cos(a))((p[0]/s + .5)*T, (p[1] - y0)/s*T, (p[2]/s + .5)*T)
    side = np.sign(G(start)); best = {start: 0}; back = {}; Q = [(0, start)]; end = None
    while Q:
        d, p = heapq.heappop(Q)
        if p[2] <= goal: end = p; break
        if d > best[p]: continue
        for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = tuple(np.add(p, v).tolist()); g = G(q)*side
            if not (1.6 <= q[1] <= 12 and abs(q[0]) < 21 and q[2] < 22) or g < .45: continue
            e = d + 1/g**3
            if e < best.get(q, 1e9): best[q] = e; back[q] = p; heapq.heappush(Q, (e, q))
    way = [end]
    while way[-1] in back: way.append(back[way[-1]])
    way = np.array(way[::-1], float)
    for _ in range(3): way[1:-1] = (way[:-2] + 2*way[1:-1] + way[2:])/4
    k = np.linspace(0, len(way) - 1, 13).round().astype(int); n = len(way) - 1
    return [[*map(float, way[i]), *map(float, way[min(i + 5, n)] + np.array((0, 0, -2.*(i + 5 > n))))] for i in k] + [[*map(float, way[i]), *map(float, way[max(i - 5, 0)] + np.array((0, 0, 2.*(i < 5))))] for i in k[-2:0:-1]]

# 2 --- a bath house that is one continuous surface
I, L = [], []; s = 17
for i in range(-1, 2):
    for j in range(-2, 2): I.append(pic('gyroid', i*s, -s*.27, j*s, (s, s, s), 'pool-tile', color=(1., .84, .82)))
for i in range(-1, 2):
    for j in range(-2, 2): L.append(lamp(i*s + 2, 5.5, j*s + 3, [(1., .78, .7), (.75, .9, 1.)][(i + j) % 2], 14))
scene('gyroid-bath', dict(floor(25, one), texture='caustics', bounds=[-25, -42, 25, 25], tile=5, color=[.7, .85, .85]), look((.74, .6, .6), (.62, .5, .56), (9, 44), (.42, .37, .39), (.3, .26, .26), 70, flicker=.2), I, L, spawn=(-2, 15, 0), bounds=[-23, -40, 23, 23], path=through(s, -s*.27, (-2, 3, 14), -34), seconds=120)

# 3 --- a winter wood of nerve cells, one thought still moving through it
I, L = [], []
for x, z in ((-9, -4), (12, 6), (-17, -22), (7, -26)): I.append(sh('sphere', x, 4.4, z, (.8, .8, .8), (1., .75, .5), glow=1.1)); L.append(lamp(x, 4.6, z, (1., .66, .42), 11, True))
mv = carried(I, sh('sphere', 0, 6.5, -6, (.9, .9, .9), (.65, .85, 1.), glow=1.5), 'orbit', 16, 17, .8, (.5, .75, 1.), 22)
scene('neural-winter', dict(floor(75, (.8, .82, .9), 'plain', 3), shape='hills', height=5, feature=40, seed=12, pads=[[0, 24, 4]], paths=[]), look((.55, .55, .66), (.3, .32, .46), (10, 74), (.44, .44, .52), (.24, .24, .3), 30, 140, flicker=.8), I, L, mv, spawn=(0, 24, 0), orbit=(30, 17, 5), seconds=120,
      scatter=[dict(model='shape/dendrite', count=66, scale=[7, 15], slope=2, spacing=6.5, color=[.27, .2, .26], sink=.02), dict(model='shape/dendrite', count=26, scale=[2, 4], slope=2, spacing=4, color=[.36, .28, .33], seed=4)])

# 4 --- an orchard where someone planted bones
rng = np.random.default_rng(14); I, L = [], []; FEMUR = [SI + 'bison-bison-linnaeus-150k-ee430499', SI + 'bos-taurus-150k-f84f9734']
for i in range(7):
    for j in range(10):
        x, z = (i - 3)*6.2, 24 - j*6.2
        if (i, j) in ((2, 3), (5, 6), (1, 8), (3, 0)): I.append(sh('column', x, 0, z, (1.7, .05, 1.7), (.1, .08, .08))); continue
        s = float(rng.uniform(3.4, 5.2)); I.append(obj(FEMUR[(i + j) % 2], x + rng.normal()*.2, -.16*s, z + rng.normal()*.2, s, [float(rng.normal()*5), float(rng.uniform(0, 360)), float(rng.normal()*5)], detail='low'))
I += [obj(FEMUR[0], 0, -.1, 21.4, .8, detail='high'), obj(C + 'streetlight', -1.5, 0, 21.3, 3.4, 90), obj(D + 'barrel-small', 3.3, 0, 26, 1), obj(F + 'chair-stool', 1.7, 0, 22.4, .9, 20), pic('sphere', 30, 8, -120, (34, 34, 34), 'moon', color=(1., .96, .86), glow=.5)]
L += [lamp(-.6, 3, 21.4, (1., .78, .5), 8), lamp(-12, 5, -8, (.4, .5, .75), 16), lamp(12, 5, -22, (.4, .5, .75), 16)]
scene('bone-orchard', dict(floor(46, (.27, .24, .2), 'plain', 2.5), hills=.5), look((.15, .18, .25), (.03, .04, .1), (12, 170), (.22, .25, .33), (.38, .44, .56), 24, -14, stars=.8), I, L, spawn=(2.4, 29, 14), path=[[4, 2.4, 30.5, 0, 1, 18], [9.3, 2.2, 25, 4, 1.6, 12], [9.3, 2.2, 13, 6, 2, -10], [9.3, 3, -14, -4, 2, -30], [-3.1, 5, -26, 0, 2, 0], [-9.3, 2.4, -4, 0, 1.6, 16], [-9.3, 3.4, 22, 4, 2, 0]], seconds=110)

# 5 --- the sleeper: a face the size of a hill, and one house that has always been there
g = dict(floor(130, (.35, .4, .26), 'plain', 3.2), shape='hills', height=13, feature=60, seed=31, colors=dict(path=[.44, .38, .28]), pads=[[0, 0, 30, 3], [34, 25, 7, 4]], paths=[dict(points=[[58, 96], [44, 58], [35, 27]], width=3)])
I = [obj(MASK, 0, -6, 0, 54, [90, 130, 0], detail='max', tint=[.92, .9, .84]), obj(M + 'building-home-a-blue', 34, 4, 23, 5.5, 215), obj(C + 'streetlight', 38.5, 4, 27, 4.4, 180), obj(C + 'bench', 30, 4, 28, 5, 40)]
L = [lamp(37, 7.5, 27, (1., .78, .5), 11), lamp(33.4, 6, 27, (1., .7, .4), 9, True), lamp(-14, 12, 22, (.6, .68, .9), 24, strength=.5)]
scene('the-sleeper', g, look((.6, .62, .66), (.36, .42, .54), (26, 150), (.42, .43, .47), (.46, .4, .34), 16, 60, stars=.1, dither=1.2), I, L, spawn=(41, 44, 38), orbit=(66, 24, 9), seconds=140, walk=dict(movespeed=3.6, maxslope=1.3),
      scatter=[dict(models=[M + 'tree-single-a', M + 'tree-single-b'], count=190, scale=[2.2, 4], slope=.8, spacing=4)])

# 6 --- the operating theatre has flooded; the monitor is still on
I, L = [], []
for k in range(5):
    r, h = 9 + k*2.3, .7 + k*.75; n = 20 + k*4
    for i in range(n):
        a = (i + .5)*2*np.pi/n
        if abs(((a + np.pi) % (2*np.pi)) - np.pi) < .2: continue                                                         # the way in
        x, z = polar(a, r); w = 2*r*np.tan(np.pi/n) + .05; yaw = float(np.degrees(a)); I.append(slab(x, 0, z, w, h, 2.3, 'concrete', 2.2, (.75, .72, .66), turn=yaw)); x, z = polar(a, r - 1.08); I.append(sh('box', x, h, z, (w, .9, .1), (.33, .2, .13), yaw))
for i in range(20):
    a = (i + .5)*np.pi/10; x, z = polar(a, 20.6); yaw = float(np.degrees(a))
    if i not in (0, 19): I.append(slab(x, 0, z, 6.6, 13, .5, 'subway-tile', 2.6, (.72, .78, .74), turn=yaw))
    if i % 2 and i != 19: x, z = polar(a, 20.2); I.append(sh('box', x, 7, z, (2, 4, .2), (.55, .68, .72), yaw, glow=.6))
I += [pic('column', 0, 13, 0, (43, .4, 43), 'caustics', color=(.5, .6, .62)), sh('box', 0, 0, 0, (.5, .95, .5), (.5, .54, .56)), sh('box', 0, .95, 0, (1.1, .14, 2.6), (.68, .72, .72)), obj(MONITOR, 1.9, .03, -.6, 2.1, [0, -25, 0], detail='max'),
      sh('box', 1.95, 0, -.75, (.9, 1.2, .3), (.4, .43, .44), -25), pic('column', 0, 4.6, 0, (2.4, .35, 2.4), 'blank', color=(.8, .84, .74), glow=.4), sh('box', 0, 4.9, 0, (.12, 8, .12), (.3, .32, .33)), obj(F + 'chair-stool', -1.7, 0, .7, 1, 30)]
mv = carried(I, pic('box', 0, 5.2, -18, (9, 5, .2), 'spectrogram', (2, 1, 1), color=(.6, 1., .75), glow=.8), speed=0, bob=.35, light=(.4, 1., .65), reach=13)
L += [lamp(0, 4, 0, (.95, 1., .86), 13), lamp(-10, 8, -8, (.45, .62, .66), 17), lamp(11, 8, 4, (.45, .62, .66), 17)]
scene('tide-theatre', dict(floor(21, one), texture='caustics', tile=4.2, color=[.6, .72, .7]), look((.05, .085, .085), (.01, .02, .02), (14, 70), (.42, .46, .44), (.08, .09, .09), flicker=.4), I, L, mv, spawn=(0, 18, 0), bounds=[-19.6, -19.6, 19.6, 19.6], orbit=(7, 5.6, 2), seconds=90)

# 7 --- an audience seated by the golden angle, waiting for a light bulb to speak
I = []; turn = np.pi*(3 - 5**.5)
for i in range(7, 172):
    a, r = i*turn, 1.32*i**.5
    if i in (61, 118): continue
    x, z = polar(a, r)
    if abs(x) < 1.1 and z > 3: continue
    I.append(obj(F + 'chair-stool' if i % 5 else F + 'chair-b', x, 0, z, 1, float(np.degrees(a)) + 180))
I += [sh('column', 0, 0, 0, (2.2, .3, 2.2), (.3, .27, .27)), sh('box', 0, 4.1, 0, (.04, 20, .04), (.3, .3, .3))]
mv = carried(I, sh('sphere', 0, 3.2, 0, (.8, .9, .8), (1., .88, .62), glow=1.5), speed=0, bob=.12, light=(1., .8, .52), reach=17)
scene('golden-angle', dict(floor(28, (.24, .21, .21), 'plain', 2)), look((.012, .01, .014), (0, 0, 0), (12, 44), (.24, .22, .25), (.05, .05, .06), dither=1.3), I, [lamp(0, 3.4, 0, (1., .8, .55), 25)], mv, spawn=(0, 20.5, 0), orbit=(13, 8, 1), seconds=80)

# 8 --- a child's room in a very large dark, molecules hung above the bed
I, L = [obj(F + 'bed-single-a', 0, 0, 0, 1.2, 0), obj(F + 'rug-oval-a', 0, .01, 2.2, 1.6), obj(F + 'cabinet-small', 2.1, 0, -1.2, 1.2), obj(F + 'lamp-table', 2.1, .62, -1.2, .9), obj(F + 'chair-a-wood', -3, 0, 1.4, 1, 60)], [lamp(2.1, 1.9, -1, (1., .72, .42), 8), lamp(-2.5, 4, -12.5, (.5, .62, .95), 9)]
for i, (x, y, z, s) in enumerate(((-3.6, 5.2, -2.6, 2.4), (3.7, 6.6, -.6, 3.2), (-6.6, 7.6, 3.4, 3), (6.4, 4.6, 4.8, 1.8), (-1.5, 9, -7.5, 4.4), (9.2, 9.2, -6.4, 5), (-10.5, 6, -5.5, 2.6))):
    I += [sh('buckyball', x, y, z, (s, s, s), [(.62, .72, .95), (.95, .72, .62), (.75, .9, .7)][i % 3], i*37, glow=.14), sh('box', x, y + s, z, (.035, 24, .035), (.4, .4, .48))]
    if i in (1, 4, 5): L.append(lamp(x, y - 1.2, z, (.45, .55, .95), 9))
I += [slab(0, 0, -15, 15, 7, .3, 'wallpaper', 2.4, (.62, .66, .86)), pic('box', -3.4, 2.3, -14.8, (3.4, 3.4, .1), 'moon', glow=.55, color=(.9, .95, 1.)), sh('box', -3.4, 2.3, -14.7, (.12, 3.4, .1), (.72, .72, .78)), sh('box', -3.4, 3.94, -14.7, (3.4, .12, .1), (.72, .72, .78))]
mv = carried(I, sh('buckyball', 0, 3.7, .2, (1.7, 1.7, 1.7), (.98, .92, .75), glow=.4), speed=14, bob=.1, light=(1., .86, .6), reach=8)
scene('night-molecules', floor(26, (.2, .17, .22), 'checks', 2, color2=(.16, .14, .19)), look((.02, .02, .045), (0, 0, .01), (14, 60), (.27, .27, .37), (.08, .09, .15), stars=.5), I, L, mv, spawn=(3.4, 13, 14), orbit=(11, 5, 3), seconds=90)

# 9 --- nine gardens, each kept apart from the others
I, L = [], []; plants = [(M + 'tree-single-a', 3), (F + 'cactus-medium-a', 1.8), ('shape/dendrite', 4.5), (F + 'cactus-medium-b', 1.8), (M + 'tree-single-b', 3.4), (F + 'cactus-small-a', 2.4), ('shape/dendrite', 3), (M + 'waterplant-a', 4), None]
for i in range(9):
    x, z = (i % 3 - 1)*17., (i//3 - 1)*17. - 2; p = plants[i]; warmth = [(1., .8, .55), (.7, 1., .7), (.75, .85, 1.)][i % 3]
    I += [sh('lattice', x, -5.4, z, (12.5, 12.5, 12.5), (.78, .8, .84), i*40), sh('column', x, 0, z, (4.2, .3, 4.2), (.24, .19, .14))]
    if p: I.append(obj(p[0], x, .3, z, p[1], i*70, **(dict(color=[.36, .5, .28]) if p[0].startswith('shape') else {}))); L.append(lamp(x, 4.4, z, warmth, 10))
    if p: I.append(sh('sphere', x, 5.1, z, (.5, .5, .5), warmth, glow=1.2))
I.append(pic('sphere', -58, 14, -112, (58, 58, 58), 'gas-giant', color=(.8, .72, .78), glow=.3))
scene('quarantine-garden', dict(floor(48, one), texture='moon', tile=8, color=[.75, .74, .78], hills=0), look((.05, .05, .08), (.005, .005, .02), (24, 230), (.3, .31, .38), (.5, .48, .5), 24, -40, stars=1), I, L, spawn=(8.5, 34, 6), orbit=(38, 15, 2), seconds=110, walk=dict(jumpheight=2.6, gravity=6))

# 10 --- an orrery that has nearly stopped, in an empty ballroom
I, L = room(44, 34, 17, 'wallpaper', 'concrete', 4, (.62, .56, .52), 5), []; brass = (.74, .56, .26)
for i in range(6):
    x = -18.3 + i*7.3; I += [sh('box', x, 2, -16.9, (2.7, 11, .2), (.52, .6, .78), glow=.65), sh('box', x, 2, -16.75, (.14, 11, .1), (.3, .26, .24)), sh('box', x, 7.5, -16.75, (2.7, .16, .1), (.3, .26, .24))]
    if i % 2 == 0: L.append(lamp(x, 6, -12.5, (.5, .6, .9), 17))
I += [sh('column', 0, 0, 0, (5, .6, 5), (.32, .24, .2)), sh('column', 0, .6, 0, (.7, 7, .7), brass), pic('sphere', 0, 6.6, 0, (3.4, 3.4, 3.4), 'blank', color=(1., .82, .5), glow=.7)]
for r, turn_, tx, size, y in ((5.2, 40, 'moon', 1.3, 7.6), (8, 165, 'background-radiation', 2, 7.2), (11.3, 285, 'gas-giant', 3.6, 6.4), (14.2, 215, 'cells', 1.7, 7.5)):
    x, z = polar(np.radians(turn_), r); I += [sh('box', x/2, 7.9 + r*.05, z/2, (.16, .16, r), brass, turn_), pic('sphere', x, y - size/2 + .7, z, (size,)*3, tx, glow=.12)]
I += [obj(F + 'chair-b', -20.4, 0, -10 + k*1.15, 1, 90) for k in range(18)] + [obj(F + 'chair-b', 20.4, 0, -10 + k*1.15, 1, -90) for k in range(18) if k != 11] + [obj(F + 'chair-b', 7, 0, 9, 1, 215)]
mv = carried(I, pic('sphere', 0, 5, 0, (1, 1, 1), 'moon', glow=.3), 'orbit', 3, 7, 0, (.8, .85, 1.), 8); L += [lamp(0, 8, 2.6, (1., .78, .46), 17), lamp(0, 3, 6, (1., .74, .46), 9, strength=.6)]
scene('slow-orrery', floor(22, (.36, .27, .22), 'checks', 2, color2=(.2, .15, .14)) | dict(bounds=[-22, -17, 22, 17]), look((.09, .085, .12), (.02, .02, .04), (18, 80), (.25, .23, .26), (.06, .06, .08), flicker=.2), I, L, mv, spawn=(8, 14, 24), path=[[14, 3, 12, 0, 6, 0], [-2, 2.2, 13, 0, 7, -4], [-16, 4, 9, 2, 6, 0], [-15, 6, -9, 4, 5, 4], [0, 3, -12, 0, 6, 6], [15, 5, -8, 0, 5, 2]], seconds=110)

# 11 --- the last bus is late, and they have been waiting a long time
I = [sh('box', 0, 0, -4, (150, .06, 8), (.17, .17, .19)), sh('box', 0, 0, 2.2, (150, .22, 4.4), (.42, .41, .4))] + [sh('box', x, .07, -4, (2.4, .02, .22), (.7, .68, .58)) for x in range(-68, 70, 6)]
I += [sh('box', -4, .22, 4, (9, 2.9, .12), (.35, .42, .45)), sh('box', -4, 3.1, 2.8, (9.4, .16, 2.9), (.28, .32, .35)), sh('box', -8.4, .22, 2.9, (.12, 2.9, 2.3), (.35, .42, .45)), sh('box', .4, .22, 1.6, (.14, 2.9, .14), (.28, .32, .35)), pic('box', -8.3, 1, 2.8, (.12, 1.6, 1.2), 'rule-30', glow=.45), sh('box', -4, 2.98, 2.8, (6, .1, .3), (.95, 1., .9), glow=1),
      obj(C + 'bench', -4, .22, 3.2, 7, 180), sh('box', 3.4, .22, 1, (.12, 3.2, .12), (.5, .52, .54)), pic('column', 3.4, 3.2, 1, (1, .1, 1), 'clock', turn=[90, 0, 0], glow=.3), obj(C + 'streetlight', 22, .2, 3.6, 7, 180), obj(C + 'streetlight', -26, .2, 3.6, 7, 180),
      obj(MAMMOTH, 9.5, .15, 2.8, 6.8, [-90, 90, 0], detail='max'), obj(TRICERATOPS, 17.5, .2, 2.8, 8.5, [0, 180, 90], detail='max')]
I += [sh('sphere', -62, 1, -5 + k, (.5, .5, .5), (1., .95, .75), glow=2) for k in (-.9, 1.1)]
L = [lamp(-4, 2.6, 2.4, (.8, .95, .85), 9, True), lamp(21, 6, 1, (1., .76, .45), 13), lamp(-25, 6, 1, (1., .76, .45), 13), lamp(9, 4.4, -1.5, (.7, .8, .95), 10, strength=.6), lamp(-58, 1.4, -4.6, (1., .95, .8), 15)]
scene('last-bus', dict(floor(75, (.24, .27, .24), 'plain', 3), bounds=[-75, -40, 75, 40]), look((.2, .23, .28), (.06, .07, .12), (10, 76), (.27, .29, .33), (.12, .13, .17), flicker=.8), I, L, spawn=(-2, -10, 175), path=[[-14, 2, -7, 0, 1.6, 3], [-2, 1.7, -8, 4, 2, 3], [12, 2.6, -9, 12, 2.6, 3], [26, 3, -8, 16, 2, 3], [18, 1.8, -5, -10, 1.4, -2], [-4, 2.6, -11, -30, 1.4, -4]], seconds=100)

# 12 --- every dish turned to the same chair
I, L = [], []; g = dict(floor(170, (.5, .4, .34), 'plain', 3.6), shape='dunes', height=8, feature=70, seed=9, pads=[[0, 0, 24, 1]], paths=[])
for i in range(7):
    a = i*2*np.pi/7 + .45; x, z = polar(a, 52); g['pads'].append([x, z, 12, 2]); I.append(obj(N + '70-meter-dish', x, 2, z, 30, [52, float(np.degrees(a)) + 180, 0], detail='max' if i == 3 else 'high')); L.append(lamp(x*.86, 5, z*.86, (1., .3, .22), 13, True))
I += [obj(F + 'chair-c', 0, 1, 0, 1), obj(F + 'table-small', 1.5, 1, .2, 1), obj(F + 'lamp-table', 1.5, 1.7, .2, .8), obj(F + 'rug-rectangle-a', .4, 1.02, .4, 1.4)]
L.append(lamp(1.5, 3, .4, (1., .78, .48), 11))
scene('listening-ground', g, look((.52, .38, .42), (.1, .11, .26), (45, 230), (.32, .29, .36), (.6, .38, .3), 9, -100, stars=.8), I, L, spawn=(1, 15, 0), orbit=(33, 9, 7), seconds=130, walk=dict(movespeed=4.2, maxslope=1.2))
