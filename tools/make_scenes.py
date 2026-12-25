#!/usr/bin/env python3
"""Write the themed scene templates: python tools/make_scenes.py
Open them in the scene editor under "Start from a copy"."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = 'kaykit/dungeon-remastered-'; F = 'kaykit/furniture-bits-'; S = 'kaykit/space-base-bits-'; SI = 'smithsonian/'; N = 'nasa/'
warm = (1., .68, .35); white = (.85, .9, 1.); teal = (.3, .9, .85); violet = (.65, .45, 1.)

def obj(model, x, y, z, scale=1., turn=0, **more):
    return dict(model=model, pos=[round(float(x), 2), round(float(y), 2), round(float(z), 2)], turn=turn if isinstance(turn, list) else [0, turn, 0], scale=scale, **more)
def sh(kind, x, y, z, size, color, turn=0, **more): return obj('shape/' + kind, x, y, z, list(size), turn, color=list(color), **more)
def lamp(x, y, z, color=warm, radius=10, flicker=False, strength=1.): return dict(pos=[x, y, z], color=list(color), radius=radius, strength=strength, flicker=flicker)
def floor(half, color, kind='slabs', tile=2, **more): return dict(dict(kind=kind, color=list(color), color2=list(more.pop('color2', color)), bounds=[-half, -half, half, half], tile=tile, hills=0), **more)
def look(fog, zenith, far, ambient, sun=(.4, .36, .34), height=45, angle=35, stars=0, flicker=.4, **effects):
    return dict(fog_color=list(fog), fog_range=list(far), ambient=list(ambient), sun_color=list(sun), sun_height=height, sun_angle=angle, flicker=flicker, zenith=list(zenith), stars=stars, effects=effects)

def scene(name, ground, look_, items, lights=(), mover=None, spawn=(0, 8, 0), bounds=None, orbit=(14, 5, 1.5), seconds=60, walk=None, scatter=(), max_edge=3):
    s = dict(version=1, name=name, max_edge=max_edge, ground=ground, items=items, lights=list(lights), scatter=list(scatter), look=look_,
             camera=dict(path=[], seconds=seconds, orbit=dict(center=[0, orbit[2], 0], radius=orbit[0], height=orbit[1])),
             walk=dict(spawn=list(spawn), params=dict(dict(eyeheight=1.65, movespeed=2.8, sprintmult=2.4, jumpheight=1.25, gravity=15), **(walk or {}))))
    if bounds: s['walk']['bounds'] = list(bounds)
    if mover: s['mover'] = mover
    with open(os.path.join(HERE, '..', 'editor', 'templates', name + '.json'), 'w') as f: json.dump(s, f, indent=1)
    print(name, len(items), 'objects')

def carried(items, item, motion='spin', speed=20, radius=0, bob=0, light=white, reach=0):
    items.append(item); return dict(item=len(items) - 1, motion=motion, speed=speed, radius=radius, bob=bob, light=dict(color=list(light), radius=reach))

# 1 --- asteroid hopping: stepping stones up to real asteroids, low gravity
I, L = [], []
a = 0.
for i in range(14):
    r = 7 + i*1.9; a += 6/r if i else 0; x, z, y = r*np.sin(a), r*np.cos(a), -.2 + i*.85
    I.append(sh('column', x, y, z, (3.6 - i*.1, .5, 3.6 - i*.1), (.34, .32, .38)))
    if i % 3 == 0: I.append(sh('crystal', x + .9, y + .5, z, (.8, 1.1, .8), violet, glow=.9)); L.append(lamp(x, y + 2, z, violet, 9))
for m, x, y, z, s, yaw in (('asteroid-433-eros', 24, 9, -20, 26, 40), ('asteroid-101955-bennu', -26, 14, -8, 18, 0), ('asteroid-25143-itokawa', -6, 20, 30, 22, 100), ('asteroid-4-vesta-b', 50, -6, 34, 30, 0)):
    I.append(obj(N + m, x, y, z, s, yaw, detail='high'))
mv = carried(I, obj(N + 'asteroid-216-kleopatra', 0, 24, 0, 10, detail='high'), speed=14, bob=.6)
scene('asteroid-hop', dict(floor(60, (0, 0, 0)), kind='none'), look((.01, .01, .03), (0, 0, .02), (60, 220), (.24, .22, .34), (1., .86, .7), 22, 120, stars=1, bits=5), I, L, mv,
      spawn=(0, 2, 180), bounds=[-60, -60, 60, 60], orbit=(52, 22, 9), seconds=90, walk=dict(jumpheight=3.2, gravity=4.5, movespeed=4.5))

# 2 --- apartment: the same room sixteen times, one thing wrong in each
I, L = [], []; wall = (.62, .56, .42)
for i in range(5):
    for j in range(4):
        x, z = -18 + 9*j, -18 + 9*i
        for off in (-3, 3):                                             # walls with a doorway in the middle
            I.append(sh('box', -22.5 + 9*i, 0, z + off, (.3, 2.8, 3), wall)) if j == 0 else None
            I.append(sh('box', x + off, 0, -22.5 + 9*i, (3, 2.8, .3), wall))
for i in range(4):                                                      # north-south walls between rooms
    for j in range(1, 5):
        for off in (-3, 3): I.append(sh('box', -22.5 + 9*j, 0, -18 + 9*i + off, (.3, 2.8, 3), wall))
I = [t for t in I if t['pos'][2] < 14]
odd = [lambda x, z: [obj(F + 'chair-a', x, 2.1, z + 1, 1, [180, 0, 0])], lambda x, z: [sh('sphere', x, 1.2, z, (.8, .8, .8), teal, glow=.9)],
       lambda x, z: [obj(F + 'armchair', x + 1.6, 0, z + 1.6, 2.6, 225)], lambda x, z: [sh('crystal', x, 0, z, (1.4, 2.4, 1.4), violet, glow=.6)],
       lambda x, z: [obj(SI + 'usnm-1127933-150k-571f86e2', x, .9, z, 1.6, 30, detail='high')], lambda x, z: [obj(F + 'lamp-standing', x + i*.3, 0, z - 2 + i*.5, 1) for i in range(9)],
       lambda x, z: [sh('arch', x, 0, z, (1.4, 1.9, 1.4), (.1, .1, .12))], lambda x, z: [obj(F + 'table-medium', x, 2.7, z, 1, [180, 20, 0])]]
for i in range(4):
    for j in range(4):
        x, z = -18 + 9*j, -18 + 9*i; k = i*4 + j
        I += [obj(F + 'rug-rectangle-stripes-a', x, .01, z, 1.3), obj(F + 'couch-pillows', x - 2.6, 0, z, 1, 90), obj(F + 'table-low', x, 0, z, 1), obj(F + 'lamp-standing', x - 3, 0, z - 3, 1),
              obj(F + 'cabinet-medium-decorated', x + 3.4, 0, z - 1.5, 1, -90), obj(F + 'chair-a', x + 1.8, 0, z + 1.2, 1, -60)]
        if k % 2 == 0: I += odd[k//2](x, z)
        L.append(lamp(x - 2.6, 2.2, z - 2.6, (1., .8, .5) if k != 10 else (.5, .7, 1.), 8, k % 5 == 3))
scene('wrong-apartment', floor(23, (.5, .36, .24), tile=1.5), look((.04, .03, .02), (0, 0, 0), (11, 46), (.42, .37, .3), (.2, .17, .13), wobble=1.5), I, L, spawn=(-16, -20.5, 190), orbit=(20, 13, 0), seconds=80)

# 3 --- sundial desert: a ring of stones and a small sun that goes round
I, L = [], []; stone = (.82, .66, .46)
for i in range(12):
    a = i*np.pi/6; x, z = 24*np.sin(a), 24*np.cos(a); h = 9 if i % 3 == 0 else 5.5
    I.append(sh('box', x, -.4, z, (2.2, h, 1.2), stone, np.degrees(a)))
    if i % 3 == 0: I.append(sh('sphere', x, h - .4, z, (1.4, 1.4, 1.4), (1., .8, .4), glow=.8))
I += [sh('column', 0, 0, 0, (20, .4, 20), (.7, .55, .4)), sh('column', 0, .4, 0, (12, .4, 12), (.62, .48, .36)), sh('ramp', 0, .8, -1, (1.4, 8, 7), (.9, .76, .5)),
      sh('ring', 0, 5, -12, (13, 13, 13), (.8, .62, .3))]
mv = carried(I, sh('sphere', 0, 11, 0, (2, 2, 2), (1., .85, .45), glow=1.6), 'orbit', 9, 20, 0, (1., .75, .4), 30)
scene('sundial-desert', dict(floor(110, (.86, .62, .38), 'plain', 3), shape='dunes', height=9, feature=40, seed=5, pads=[[0, 0, 36, 0]], paths=[]),
      look((.86, .5, .36), (.16, .14, .38), (40, 210), (.34, .26, .32), (.9, .5, .3), 16, 70, stars=.35), I, L, mv, spawn=(6.5, 34, 11), orbit=(46, 16, 3), seconds=70, walk=dict(movespeed=4.5, maxslope=1.1))

# 4 --- monoliths: everything black against the fog
rng = np.random.default_rng(12); I = []
for i in range(150):
    x, z = rng.uniform(-95, 95, 2)
    if abs(x) < 6 and abs(z) < 40: continue
    I.append(sh('box', x, -.3, z, (rng.uniform(1.5, 5), rng.uniform(5, 30), rng.uniform(.6, 1.6)), (.3, .3, .34), float(rng.uniform(0, 180))))
I += [sh('arch', 0, -.2, -22, (13, 17, 9), (.3, .3, .3)), sh('ring', 0, 6, -55, (30, 30, 30), (.3, .3, .3))]
mv = carried(I, sh('box', 0, 9, -10, (4, 4, 4), (.3, .3, .3), [45, 0, 45]), speed=25, bob=1.2)
scene('monolith-field', floor(100, (.3, .3, .34), 'plain', 4), look((.78, .74, .68), (.34, .42, .56), (12, 130), (.4, .4, .4), silhouette=.93, dither=1.6, bits=4), I, [], mv,
      spawn=(0, 34, 0), orbit=(44, 9, 7), seconds=100, walk=dict(movespeed=4.5), max_edge=4)

# 5 --- floating stairs: jump from step to step over nothing
I, L = [], []; hues = [(.92, .42, .42), (.95, .72, .34), (.42, .8, .5), (.34, .66, .92), (.66, .46, .9)]
x = z = 0.; y = .3; heading = 0.
for i in range(46):
    heading += .34 if i % 12 < 8 else -.5; step = 2.5 if i % 6 == 5 else 1.7; x += step*np.sin(heading); z += step*np.cos(heading); y += .45
    w = 2.8 if i % 10 == 9 else 1.6; c = hues[(i//3) % 5]
    I.append(sh('box', x, y, z, (w, .35, w), c, np.degrees(heading)))
    if i % 10 == 9: I += [sh('ring', x, y + .35, z, (2.6, 2.6, 2.6), c, np.degrees(heading), glow=.7)]; L.append(lamp(float(x), float(y + 3), float(z), c, 12))
for i in range(40):
    a, r, h = rng.uniform(0, 6.3), rng.uniform(16, 45), rng.uniform(-5, 28)
    I.append(sh(('sphere', 'box', 'ring', 'crystal')[i % 4], r*np.sin(a), h, r*np.cos(a), [float(rng.uniform(1, 3.5))]*3, hues[i % 5], [float(v) for v in rng.uniform(0, 90, 3)], glow=.25))
mv = carried(I, sh('arch', float(x), float(y + .35), float(z), (3.4, 3.4, 3.4), (1., .95, .8), glow=1.), speed=30, reach=12)
scene('floating-stairs', dict(floor(50, (0, 0, 0)), kind='none'), look((.5, .34, .62), (.05, .04, .2), (25, 110), (.55, .5, .62), stars=.8, affine=1), I, L, mv,
      spawn=(0, -4, 180), bounds=[-50, -50, 50, 50], orbit=(40, 24, 11), walk=dict(jumpheight=1.6, gravity=10, movespeed=3.4))

# 6 --- apollo site: crisp, hard sunlight, a line of small lights to the lander
I, L = [obj(N + 'apollo-lunar-module', 0, 0, -18, 12, 25, detail='max'), obj(N + 'astronaut', 4, 0, -9, 2.2, -20, detail='max'), obj(S + 'spacetruck', -10, 0, -8, 3, 50)], []
for i in range(14):
    x, z = 1.4*np.sin(i*.6), 20 - i*2.4
    for side in (-2, 2): I.append(sh('column', x + side, 0, z, (.16, .5, .16), (.9, .9, 1.))); I.append(sh('sphere', x + side, .5, z, (.24, .24, .24), (.6, .85, 1.), glow=1.8))
    if i % 4 == 0: L.append(lamp(float(x), 1.6, float(z), (.55, .75, 1.), 9))
I += [sh('dome', 26, 0, -30, (16, 16, 16), (.55, .55, .6), -40), obj(S + 'solarpanel', 13, 0, -22, 4, -30), obj(S + 'solarpanel', 17, 0, -18, 4, -30), obj(S + 'structure-tall', -20, 0, -26, 5)]
L += [lamp(26, 5, -26, warm, 16, True), lamp(0, 4, -12, white, 14)]
scene('apollo-site', dict(floor(90, (.5, .5, .52), 'plain', 2.5), shape='craters', height=6, feature=40, seed=8, pads=[[0, -6, 34, 0]], paths=[]),
      look((0, 0, 0), (0, 0, 0), (60, 190), (.14, .15, .2), (1.05, 1., .92), 28, -70, stars=1, bits=8, dither=0, warp=0), I, L,
      spawn=(0, 24, 0), orbit=(36, 9, 3), walk=dict(jumpheight=3.5, gravity=3.2), scatter=[dict(models=[S + 'rock-a', S + 'rock-b'], count=260, scale=[1, 4], slope=1.5, area=[0, 0, 88])])

# 7 --- whale dig: the excavation in a pit, with tents and a lamp line
I, L = [], []
for m, x, z, s, yaw in (('fossil-whale-mpc-675-150k-d587239d', 0, 0, 15, 20), ('p0-part-100k-1024-a753edd6', -14, 9, 9, 100), ('p0-part-100k-1024-d6a9c208', 13, -10, 9, -40), ('simocetus-rayi-fordyce-2002-150k-2aee483f', 9, 10, 4, 0)):
    I.append(obj(SI + m, x, .1, z, s, yaw, detail='max' if s > 10 else 'high'))
for x, z, yaw in ((-24, -14, 30), (-27, 2, 80), (23, 16, 210)):
    I += [sh('ramp', x, 0, z, (5, 3, 3), (.86, .82, .7), yaw), sh('ramp', x - 3*np.sin(np.radians(yaw)), 0, z - 3*np.cos(np.radians(yaw)), (5, 3, 3), (.76, .72, .62), yaw + 180)]
for i in range(16):
    a = i*np.pi/8; x, z = 19*np.sin(a), 19*np.cos(a); I.append(sh('column', x, 0, z, (.25, 1.3, .25), (.9, .3, .2)))
    if i % 4 == 1: I.append(sh('sphere', x, 1.3, z, (.5, .5, .5), (1., .85, .5), glow=1.4)); L.append(lamp(float(x), 2.5, float(z), warm, 13, True))
I += [obj('kaykit/restaurant-bits-crate', -16, 0, -8, 1.4, 20), obj(D + 'barrel-large', 16, 0, 5, 1), obj(D + 'crates-stacked', 18, 0, 1, 1.2)]
scene('whale-dig', dict(floor(75, (.74, .56, .36), 'plain', 2.5), shape='canyon', height=16, feature=55, seed=33, colors=dict(steep=[.62, .4, .26]), steep=.7, pads=[[0, 0, 34, 0]], paths=[]),
      look((.78, .6, .48), (.22, .3, .55), (28, 150), (.42, .38, .4), (.95, .68, .42), 24, -110), I, L, spawn=(0, 26, 0), orbit=(34, 15, 0), walk=dict(movespeed=3.6, maxslope=1.1))

# 8 --- coral sea: short teal fog, drifting patterns, a whale skull passing overhead
rng = np.random.default_rng(4); I, L = [], []
corals = ['corallium-gotoense-150k-6cc6ac46', 'corallium-konojoi-150k-35eb4cbc', 'corallium-secundum-150k-6175dc87', 'acropora-cervicornis-150k-5e796d9e', 'usnm-1128565-150k-69cfb22c', 'dendrophyllia-scabrosa-150k-05112ba7']
tints = [(.95, .35, .3), (.95, .55, .4), (.9, .4, .55), (.85, .75, .5), (.6, .45, .8), (.95, .7, .25)]
for i in range(34):
    a, r = rng.uniform(0, 6.3), 5 + 18*rng.random()**.8; k = i % 6
    if abs(r*np.sin(a)) < 7 and r*np.cos(a) > 8: a += 1.6                 # keep the way in clear
    I.append(obj(SI + corals[k], r*np.sin(a), -.2, r*np.cos(a), float(rng.uniform(3, 9)), float(rng.uniform(0, 360)), detail='low', tint=[v*2.6 for v in tints[k]], glow=.55))
for i in range(9):
    a = i*.7; I.append(sh('crystal', 13*np.sin(a), 0, 13*np.cos(a), (1, 2.5, 1), teal, glow=.8))
    if i % 2 == 0: L.append(lamp(float(13*np.sin(a)), 3.5, float(13*np.cos(a)), teal, 12, True))
mv = carried(I, obj(SI + 'simocetus-rayi-fordyce-2002-150k-3608f399', 0, 11, 0, 9, detail='max'), 'orbit', 7, 16, 1.2, (.7, .9, 1.), 16)
scene('coral-sea', dict(floor(40, (.72, .66, .46), 'plain', 2), hills=1.6), look((.02, .22, .3), (.0, .06, .14), (8, 52), (.4, .5, .55), (.45, .6, .6), 70, stars=.25, scramble=.05, scramble_cells=32, drift=.015),
      I, L, mv, spawn=(0, 22, 0), orbit=(24, 8, 3), walk=dict(jumpheight=4, gravity=3, movespeed=2.4))

# 9 --- observatory: a supernova remnant turning inside a dome
I, L = [sh('dome', 0, 0, 0, (54, 46, 54), (.24, .24, .4))], []
for i in range(3): I.append(sh('ring', 0, 2 + i*1.5, 0, (22 - i*3, 22 - i*3, 8), (.8, .65, .3), [0, i*60, 0]))
I += [sh('column', 0, 0, 0, (12, .5, 12), (.3, .3, .42)), sh('column', 0, .5, 0, (7, .5, 7), (.36, .36, .5))]
for i in range(10):
    a = i*np.pi/5 + .3; x, z = 19*np.sin(a), 19*np.cos(a)
    I += [sh('column', x, 0, z, (1.4, 3, 1.4), (.45, .42, .55)), sh('sphere', x, 3, z, (1, 1, 1), violet if i % 2 else teal, glow=1.2)]
    if i % 2: L.append(lamp(float(x), 5, float(z), violet if i % 4 == 1 else teal, 16))
mv = carried(I, obj(N + 'cassiopeia-a-supernova-b-2023', 0, 5, 0, 13, detail='max', tint=[1., .62, .55], glow=.15), speed=12, bob=.4, light=(.7, .7, 1.), reach=22)
scene('nebula-dome', floor(28, (.2, .2, .3), 'checks', 2, color2=(.34, .32, .46)), look((.02, .02, .06), (0, 0, .03), (30, 90), (.2, .2, .32), (.25, .2, .35), stars=1), I, L, mv,
      spawn=(0, 22, 0), bounds=[-25, -25, 25, 25], orbit=(20, 7, 8), seconds=55, max_edge=4)

# 10 --- memory palace: nine arches, each framing something from somewhere else, pattern half lost
I, L = [], []
things = [(SI + 'usnm-1127933-150k-571f86e2', 2.4), (N + 'asteroid-101955-bennu', 2.2), (D + 'chest-gold', 1.6), (F + 'armchair', 1.4), (SI + 'morse-telegraph-key-150k-8e1b64ef', 2.2),
          ('kaykit/medieval-hexagon-pack-building-tower-a-red', 2.), (N + 'astronaut', 2.4), (SI + 'corallium-konojoi-150k-35eb4cbc', 2.6), ('shape/cluster', 2.4)]
for i, (m, s) in enumerate(things):
    a = i*2*np.pi/9; x, z = 17*np.sin(a), 17*np.cos(a); yaw = float(np.degrees(a))
    I += [sh('arch', x, 0, z, (5, 5.5, 4), (.86, .8, .72), yaw), sh('column', x*1.16, 0, z*1.16, (2.2, 1, 2.2), (.6, .55, .6))]
    I.append(obj(m, x*1.16, 1, z*1.16, s, yaw + 180, **(dict(color=list(violet), glow=.7) if m.startswith('shape/') else dict(detail='high') if m.startswith((SI, N)) else {})))
    L.append(lamp(float(x*1.08), 4, float(z*1.08), [warm, teal, violet][i % 3], 9, i % 4 == 2))
I += [sh('column', 0, 0, 0, (9, .3, 9), (.5, .46, .6)), sh('ring', 0, .3, 0, (4, 4, 4), (.9, .8, .5), glow=.4)]
mv = carried(I, sh('sphere', 0, 5, 0, (1.2, 1.2, 1.2), white, glow=1.4), 'orbit', 25, 9, .8, white, 12)
scene('memory-palace', floor(26, (.55, .5, .56), 'checks', 2, color2=(.34, .3, .42)), look((.36, .26, .42), (.08, .05, .18), (16, 52), (.4, .36, .46), stars=.5, scramble=.3, scramble_cells=8, drift=.008), I, L, mv,
      spawn=(0, 10, 0), orbit=(14, 7, 2), seconds=70)

# 11 --- treasure vault: small, close and warm
rng = np.random.default_rng(9); I, L = [], []
for i in range(-3, 4):
    for side, yaw in ((-1, 90), (1, -90)): I.append(obj(D + 'wall-arched' if i % 2 else D + 'wall', side*12, 0, i*4, 1, yaw))
    I += [obj(D + 'wall', i*4, 0, -14, 1), obj(D + 'wall-doorway' if i == 0 else D + 'wall', i*4, 0, 14, 1, 180)]
for x in (-7, 7):
    for z in (-8, 0, 8): I += [obj(D + 'pillar', x, 0, z, 1), obj(D + 'torch-mounted', x, 2, z + .8, 1)]; L.append(lamp(x*.86, 3, z + 1, warm, 9, True))
for i in range(55):
    x, z = rng.normal(0, 3.2), rng.normal(-8.5, 2.2)
    I.append(obj(D + ('coin-stack-large', 'coin-stack-medium', 'coin-stack-small')[i % 3], np.clip(x, -9, 9), 0, np.clip(z, -12.5, -3), float(rng.uniform(1, 2.2)), float(rng.uniform(0, 360))))
I += [obj(D + 'chest-gold', -4, 0, -5, 1.3, 30), obj(D + 'chest', 4.5, 0, -6, 1.3, -40), obj(D + 'chest-gold', 6, 0, -11, 1.6, -15), sh('column', 0, 0, -11, (2.6, 1.6, 2.6), (.45, .1, .14))]
mv = carried(I, obj(SI + 'usnm-1127933-150k-571f86e2', 0, 2.2, -11, 2.2, detail='high', tint=[1., .78, .3], glow=.45), speed=28, bob=.12, light=(1., .8, .35), reach=10)
scene('treasure-vault', floor(14, (.34, .28, .3)), look((.03, .015, .02), (0, 0, 0), (8, 34), (.2, .16, .18), (.1, .08, .08), flicker=.6), I, L, mv,
      spawn=(0, 11, 0), bounds=[-11, -13, 11, 13], orbit=(9, 4.5, 1.5), seconds=45)

# 12 --- reactor: tubes you can walk through around a wobbling core
I, L = [], []; metal = (.46, .52, .56); rust = (.62, .36, .22)
for i in range(8):
    a = i*np.pi/4; yaw = float(np.degrees(a)) + 90
    for k, r in enumerate((10, 16, 22)): I.append(sh('tube', r*np.sin(a), -.25, r*np.cos(a), (5.6, 3.6, 3.6), metal if (i + k) % 3 else rust, yaw))
    I.append(sh('ring', 27*np.sin(a), 0, 27*np.cos(a), (7, 7, 7), rust, float(np.degrees(a))))
    if i % 2 == 0: L.append(lamp(float(14*np.sin(a)), 2.4, float(14*np.cos(a)), (1., .45, .2), 9, True))
for h, s in ((1, 11), (3.5, 9), (6, 7)): I.append(sh('ring', 0, h, -s/2, (s, s, s), (.75, .7, .5), [90, 0, 0]))     # laid flat, a ring swings out by half its size
I += [sh('column', 0, 0, 0, (7, .8, 7), metal), sh('tube', 0, 10, 0, (44, 1.2, 1.2), metal, 22), sh('tube', 0, 12, 0, (44, 1.6, 1.6), rust, 112)]
mv = carried(I, sh('sphere', 0, 3, 0, (3.4, 3.4, 3.4), (.45, 1., .7), glow=1.5), speed=70, bob=.5, light=(.4, 1., .65), reach=26)
scene('pipe-reactor', floor(32, (.24, .26, .28), 'checks', 2, color2=(.38, .36, .2)), look((.02, .07, .06), (0, .02, .02), (10, 58), (.2, .26, .28), (.2, .25, .25), flicker=.7, wobble=2.5, bits=4, dither=1.4), I, L, mv,
      spawn=(10, 24, 22), orbit=(24, 10, 3), seconds=50)
