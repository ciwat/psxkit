#!/usr/bin/env python3
"""Write the large-map templates: python tools/make_worlds.py [seed offset]
Open them in the scene editor under "Start from a copy"."""
import json, os, sys
import numpy as np
from psx_terrain import height_function

HERE = os.path.dirname(os.path.abspath(__file__))
H = 'kaykit/medieval-hexagon-pack-'; S = 'kaykit/space-base-bits-'; D = 'kaykit/dungeon-remastered-'; F = 'kaykit/furniture-bits-'; SI = 'smithsonian/'
OFF = int(sys.argv[1]) if len(sys.argv) > 1 else 0

def world(name, ground, look, scatter, things, lights=(), mover=None, spawn=(0, 0, 0), ring=(130, 12), speed=5., jump=1.6, gravity=15.):
    ground = dict(dict(kind='plain', bounds=[-200, -200, 200, 200], tile=3.2, feature=90, seed=1, pads=[], paths=[]), **ground); ground['seed'] += OFF
    h = height_function(ground); y = lambda x, z: round(float(h(np.float64(x), np.float64(z))), 2)
    top = lambda x, z: max(y(x, z), ground.get('water', -1e9))
    items = []
    for model, x, z, yaw, size, *more in things:
        extra = dict(more[0]) if more else {}; lift = extra.pop('lift', 0); turn = extra.pop('turn', [0, yaw, 0])
        items.append(dict(model=model, pos=[x, round(y(x, z) + lift, 2), z], turn=turn, scale=size, **extra))
    L = [dict(pos=[x, round(top(x, z) + up, 2), z], color=list(c), radius=r, strength=1, flicker=f) for x, up, z, c, r, f in lights]
    # the guided camera circles the map, always well above what is under it
    r, clear = ring; a = np.arange(16)*np.pi/8; P = np.stack([r*np.sin(a), r*np.cos(a)], 1)
    ys = []
    for i in range(16):
        s = np.linspace(-1, 1, 25)[:, None]; q = P[i] + np.where(s < 0, (P[i] - P[i - 1])*s, (P[(i + 1) % 16] - P[i])*s); ys.append(float(np.max(h(q[:, 0], q[:, 1]))) + clear)
    path = [[round(float(P[i][0]), 1), round(ys[i], 1), round(float(P[i][1]), 1), round(float(P[(i + 2) % 16][0]*.45), 1), round(ys[i]*.45, 1), round(float(P[(i + 2) % 16][1]*.45), 1)] for i in range(16)]
    scene = dict(version=1, name=name, max_edge=3, ground=ground, items=items, lights=L, scatter=scatter, look=look,
                 camera=dict(path=path, seconds=150, orbit=dict(center=[0, 4, 0], radius=r, height=clear + 10)),
                 walk=dict(spawn=list(spawn), params=dict(eyeheight=1.65, movespeed=speed, sprintmult=3.5, jumpheight=jump, gravity=gravity, maxslope=1.1)))
    if mover: scene['mover'] = mover
    with open(os.path.join(HERE, '..', 'editor', 'templates', name + '.json'), 'w') as f: json.dump(scene, f, indent=1)
    print(name, len(items), 'objects', sum(s['count'] for s in scatter), 'scattered')

def look(fog, zenith, ambient, sun, height, angle, far=(60, 330), stars=0):
    return dict(fog_color=list(fog), fog_range=list(far), ambient=list(ambient), sun_color=list(sun), sun_height=height, sun_angle=angle, flicker=.4, zenith=list(zenith), stars=stars)
def sc(models, count, scale, **kw): return dict(models=models if isinstance(models, list) else [models], count=count, scale=list(scale), **kw)
warm = (1., .68, .35); TREES = [H + 'tree-single-a', H + 'tree-single-b']; ROCKS = [H + 'rock-single-a', H + 'rock-single-b']

def winding(seed, swing, rate):
    """Where the floor of a valley or canyon lies at z, as in psx_terrain."""
    return lambda z: round(float(200*swing*np.sin(z/200*rate + seed + OFF)), 1)

# --- mountain pass ----------------------------------------------------------
V = winding(4, .22, 2.6); road = [[V(z), z] for z in range(185, -186, -37)]
world('alpine-pass', dict(shape='valley', height=46, feature=75, seed=4, color=[.3, .44, .2], colors=dict(steep=[.42, .38, .36], high=[.9, .92, .97], path=[.5, .38, .25]), high=24, steep=.8,
                          paths=[dict(points=road, width=6)], pads=[[V(-20) - 30, -20, 16], [V(60) + 28, 60, 11]]),
      look((.66, .74, .86), (.2, .38, .72), (.42, .46, .58), (.75, .66, .5), 38, 55, (70, 360)),
      [sc(TREES, 2200, (4.5, 8), height=[-20, 19], slope=.85, spacing=3), sc(ROCKS, 500, (6, 18), slope=1.6)],
      [(H + 'building-castle-blue', V(-20) - 30, -20, 60, 11), (H + 'building-tower-a-red', V(60) + 28, 60, -40, 8), (H + 'building-home-a-blue', V(112) - 13, 112, 80, 6),
       (H + 'building-windmill-red', V(10) + 16, 10, -70, 7), (H + 'building-well-blue', V(-2) - 9, -2, 0, 6), (H + 'flag-red', V(44) + 6, 44, 0, 6)],
      [(V(-8) - 24, 5, -8, warm, 16, True), (V(106) - 12, 4, 106, warm, 12, False), (V(52) + 24, 6, 52, warm, 14, True)], spawn=(V(150), 150, 0), ring=(105, 16))

# --- island -----------------------------------------------------------------
world('lighthouse-isle', dict(shape='island', height=26, feature=70, seed=11, water=0, water_color=[.08, .36, .48], color=[.34, .5, .22],
                              colors=dict(shore=[.83, .73, .5], steep=[.45, .4, .36], path=[.62, .5, .32]), steep=.75, pads=[[0, 0, 22], [58, 62, 12, 2.2], [-70, 40, 10]],
                              paths=[dict(points=[[58, 62], [34, 40], [12, 22], [0, 6]], width=4)]),
      look((.62, .8, .88), (.16, .42, .8), (.45, .5, .6), (.8, .68, .48), 45, -35, (80, 370)),
      [sc(TREES, 1100, (4, 7.5), height=[2.4, 14], slope=.75, spacing=3), sc(ROCKS, 420, (5, 16), height=[-1, 30], slope=1.8)],
      [(H + 'building-tower-b-red', 0, 0, 0, 13), (H + 'building-home-a-blue', 62, 68, 200, 6), (H + 'building-home-b-blue', 47, 66, 140, 6), (H + 'building-tavern-green', -70, 40, 70, 7),
       (H + 'building-well-green', 12, -8, 0, 5), ('shape/cluster', -8, 9, 0, 4, dict(color=[.35, .85, .8], glow=.6)), (SI + 'usnm-1444w-20m-150k-229eb703', 30, -70, 40, 7, dict(detail='high'))],
      [(0, 14, 4, warm, 26, False), (55, 4, 62, warm, 13, True), (-8, 4, 9, (.3, .9, .8), 14, False), (-68, 4, 46, warm, 12, True)],
      spawn=(52, 56, 45), ring=(150, 16))

# --- desert canyon ----------------------------------------------------------
C = winding(7, .3, 3.1)
world('red-canyon', dict(shape='canyon', height=34, feature=80, seed=7, color=[.78, .55, .32], colors=dict(steep=[.66, .3, .18], high=[.72, .42, .24]), high=22, steep=.6, pads=[[C(0), 0, 15], [C(-95), -95, 9]]),
      look((.93, .66, .46), (.32, .46, .72), (.46, .36, .38), (.85, .62, .4), 42, 80, (60, 340)),
      [sc([F + 'cactus-medium-a', F + 'cactus-medium-b', F + 'cactus-small-a'], 700, (4, 8), slope=.45, spacing=4, sink=.36), sc(ROCKS, 900, (5, 22), slope=1.4)],
      [(SI + 'triceratops-20m-150k-8ce88125', C(0), 0, 30, 16, dict(turn=[0, 8, 112], detail='high')), (SI + 'allosaurus-fragilis-marsh-1877-150k-e339c92c', C(-95), -95, 20, 8),
       ('shape/column', C(12) + 11, 12, 0, [2, 9, 2], dict(color=[.75, .52, .34])), ('shape/column', C(-14) - 11, -14, 0, [2, 5, 2], dict(color=[.75, .52, .34]))],
      [(C(8), 9, 8, warm, 22, False), (C(-91), 5, -91, warm, 12, False)], spawn=(C(45), 45, 0), ring=(140, 18), jump=2.)

# --- snow village -----------------------------------------------------------
village = [(H + 'building-church-blue', 0, -26, 0, 9), (H + 'building-windmill-blue', 46, -30, -50, 8), (H + 'building-tavern-blue', -24, -4, 80, 7), (H + 'building-market-blue', 3, 18, 0, 6),
           (H + 'building-blacksmith-blue', 25, 0, -90, 7), (H + 'building-well-blue', -5, -4, 0, 5), (SI + 'woolly-mammoth-150k-56d31f12', -62, 48, 40, 9, dict(turn=[-90, 40, 0], detail='high'))]
lamps = [(0, 4, -12, warm, 14, True), (-17, 3.5, -2, warm, 11, True), (18, 3.5, 1, warm, 11, True), (2, 3.5, 12, warm, 10, False), (-62, 6, 52, (.45, .65, 1.), 14, False)]
for i, (x, z, a) in enumerate(((-22, 20, 100), (-4, 30, 180), (16, 24, 210), (30, 17, 250), (-30, -24, 60), (20, -26, -60), (-16, 42, 150), (26, 44, -140))):
    village.append((H + 'building-home-%s-blue' % 'ab'[i % 2], x, z, a, 6)); lamps.append((x*.9, 3, z*.9, warm, 8, i % 3 == 0))
world('winter-village', dict(shape='hills', height=20, feature=85, seed=21, color=[.86, .89, .97], colors=dict(steep=[.5, .48, .52], path=[.55, .5, .48]), steep=.8,
                             pads=[[0, 0, 56]], paths=[dict(points=[[-185, 60], [-90, 30], [-30, 10], [0, 8], [40, 14], [110, -20], [185, -15]], width=5)]),
      look((.22, .25, .42), (.03, .05, .16), (.34, .38, .58), (.18, .22, .38), 35, 210, (45, 300), stars=1),
      [sc(TREES, 1900, (4, 8), slope=.9, spacing=3.2), sc(ROCKS, 250, (5, 14))], village, lamps, spawn=(8, 46, 10), ring=(120, 14), speed=4.5)

# --- moon base --------------------------------------------------------------
base = [(S + 'basemodule-e', 0, 0, 0, 5), (S + 'tunnel-straight-a', 10, 0, 0, 5), (S + 'basemodule-a', 20, 0, 0, 5), (S + 'tunnel-straight-a', -10, 0, 0, 5), (S + 'basemodule-garage', -20, 0, 20, 5),
        (S + 'basemodule-b', 0, -20, 180, 5), (S + 'tunnel-straight-a', 0, -10, 90, 5), (S + 'landingpad-large', 34, 30, 0, 5), (S + 'lander-a', 34, 30, 30, 4.5, dict(lift=2.2)),
        (S + 'cargodepot-c', -18, -20, 90, 5), (S + 'drill-structure', -60, 45, 0, 5), (S + 'windturbine-tall', 16, -30, 30, 6), (S + 'windturbine-tall', 27, -22, 10, 5), (S + 'structure-tall', -32, -8, 0, 5),
        (SI + 'x3d-cm-exterior-shell-90k-uvs-150k-8ce88125', 58, -52, 40, 7, dict(detail='high'))]
base += [(S + 'solarpanel', 14 + 7*i, -10, 10, 5.5) for i in range(5)]
world('crater-base', dict(shape='craters', height=16, feature=70, seed=3, color=[.46, .46, .5], colors=dict(steep=[.3, .3, .35], high=[.66, .66, .7]), high=4, steep=.55, pads=[[0, 0, 48, 0], [-60, 45, 12], [58, -52, 9]]),
      look((.02, .02, .05), (0, 0, .015), (.2, .22, .34), (.95, .9, .8), 24, 120, (110, 390), stars=1),
      [sc([S + 'rock-a', S + 'rock-b'], 650, (3, 12), slope=1.6), sc([S + 'rocks-a', S + 'rocks-b'], 220, (2.5, 6))], base,
      [(0, 8, 8, (.75, .85, 1.), 20, False), (34, 9, 38, (1., .5, .3), 20, False), (-22, 6, 10, (.6, .9, 1.), 16, False), (20, 6, -16, (1., .75, .4), 14, False), (-60, 8, 50, (1., .7, .3), 16, True), (58, 6, -46, (.6, .7, 1.), 14, False)],
      mover=None, spawn=(6, 58, 5), ring=(120, 15), jump=4.5, gravity=5.)

# --- swamp ruins ------------------------------------------------------------
ruin = []
for i in range(6):
    z = 40 - 14*i; ruin += [(D + 'pillar', -9, z, 0, 1.6 if i % 3 else 1.2), (D + 'pillar', 9, z, 0, 1.6 if (i + 1) % 3 else 1.)]
ruin += [(D + 'wall-arched', 0, -44, 0, 2.2), (D + 'wall-broken', -9, -44, 0, 2.2), (D + 'wall-doorway', 9, -44, 0, 2.2), (D + 'wall-cracked', -18, -34, 90, 2.), (D + 'wall-broken', 18, -30, -90, 2.),
         (D + 'stairs-wide', 0, -34, 0, 1.6), (D + 'rubble-large', 14, 18, 60, 1.2), (D + 'rubble-half', -16, 6, 20, 1.5),
         ('shape/cluster', 0, -40, 0, 5, dict(color=[.4, .95, .55], glow=.7))]
world('sunken-ruins', dict(shape='marsh', height=4.5, feature=34, seed=9, water=-.4, water_color=[.13, .24, .17], color=[.27, .34, .17], colors=dict(shore=[.3, .25, .16], steep=[.3, .27, .2], path=[.45, .42, .36]),
                           pads=[[0, -6, 24, .5], [0, -38, 16, .9]], paths=[dict(points=[[0, 120], [6, 70], [0, 40], [0, -30]], width=5)]),
      look((.24, .36, .28), (.05, .12, .16), (.34, .44, .36), (.3, .36, .22), 28, -100, (25, 210), stars=.3),
      [sc(TREES, 1500, (5, 10), height=[.3, 9], spacing=3.5), sc([H + 'waterplant-a', H + 'waterplant-b', H + 'waterplant-c'], 700, (4, 7), height=[-1.4, -.2], solid=False), sc(ROCKS, 300, (5, 13))],
      ruin, [(0, 6, -36, (.4, 1., .55), 24, False), (-9, 7, 12, (.35, .9, .7), 14, True), (9, 7, -16, (.35, .9, .7), 14, True), (4, 4, 66, warm, 12, True)],
      spawn=(3, 58, 0), ring=(110, 14), speed=4.)
