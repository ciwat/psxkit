"""Shorthand for the scripts that write scene templates."""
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

def scene(name, ground, look_, items, lights=(), mover=None, spawn=(0, 8, 0), bounds=None, orbit=(14, 5, 1.5), seconds=60, walk=None, scatter=(), max_edge=3, path=()):
    s = dict(version=1, name=name, max_edge=max_edge, ground=ground, items=items, lights=list(lights), scatter=list(scatter), look=look_,
             camera=dict(path=[list(p) for p in path], seconds=seconds, orbit=dict(center=[0, orbit[2], 0], radius=orbit[0], height=orbit[1])),
             walk=dict(spawn=list(spawn), params=dict(dict(eyeheight=1.65, movespeed=2.8, sprintmult=2.4, jumpheight=1.25, gravity=15), **(walk or {}))))
    if bounds: s['walk']['bounds'] = list(bounds)
    if mover: s['mover'] = mover
    with open(os.path.join(HERE, '..', 'editor', 'templates', name + '.json'), 'w') as f: json.dump(s, f, indent=1)
    print(name, len(items), 'objects')

def carried(items, item, motion='spin', speed=20, radius=0, bob=0, light=white, reach=0):
    items.append(item); return dict(item=len(items) - 1, motion=motion, speed=speed, radius=radius, bob=bob, light=dict(color=list(light), radius=reach))

# --- pictures, rooms and corridors ---
C = 'kaykit/city-builder-bits-'; one = (1., 1., 1.)
def pic(kind, x, y, z, size, texture, repeat=(1, 1, 1), color=one, turn=0, **more): return sh(kind, x, y, z, size, color, turn, texture=texture, repeat=[max(1, int(round(r))) for r in repeat], **more)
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

def lit(kind, x, y, z, size, color, turn=0, **more):
    """A shape whose glowing boxes, such as lamps, have no stone joints."""
    if kind == 'box' and more.get('glow', 0) > .3 and 'texture' not in more: more['texture'] = 'blank'
    return sh(kind, x, y, z, size, color, turn, **more)
