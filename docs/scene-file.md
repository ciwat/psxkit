# Scene file

A scene is one JSON file, `max/psx_<name>_scene.json`. The editor writes it, `tools/build_scene.py` turns it into geometry, and `psx.scenes.js` reads the look, camera and motion from it in Max. Units are roughly metres, y is up, angles are degrees and colours run from 0 to 1.

| Key | Contents |
|---|---|
| `name` | lower-case letters, numbers, `-` and `_` |
| `max_edge` | longer polygon edges are split, for finer light and less texture warp; 0 = never |
| `ground` | `kind` (`slabs`, `plain`, `checks`, `none`), `color`, `color2`, `bounds` [min x, min z, max x, max z], `tile`, `hills` |
| `items` | list of objects, see below |
| `lights` | list of `pos`, `color`, `strength`, `radius`, `flicker` (true, or a phase between 0 and 1), `core` (surfaces this close glow fully) |
| `look` | `fog_color`, `fog_range`, `ambient`, `sun_color`, `sun_height`, `sun_angle` (0 = +z, 90 = +x), `flicker`, `zenith`, `stars` |
| `mover` | `item` (index of the one moving object), `motion` (`spin`, `orbit`), `speed` in degrees per second, `radius`, `bob`, `light` |
| `camera` | `path`: stops of eye x y z, target x y z; `seconds` per lap; `orbit` is used when there are no stops |
| `walk` | `spawn` [x, z, yaw], `params` for `psx.walk.js`, optional `bounds` |

Each item has:

- `model`: `source/id` from open-models, or `shape/box`, `shape/column`, `shape/steps`, `shape/crystal`, `shape/cluster`
- `pos`, and `turn` about x, y, z
- `scale`: a number, or [x, y, z]. Kits and shapes keep their own size at 1. Scans use it as the length of their longest side and stand on `pos`
- `glow`: 0 to 2, light of its own
- Scans: `detail` (`low` 500, `high` 2,000, `max` 4,500 triangles), `shell` (drop the hidden insides of CT scans), `tint`
- Shapes: `color`

## Large maps

Add `shape` to the ground to make a landform: `flat`, `hills`, `mountains`, `valley`, `canyon`, `craters`, `island`, `dunes` or `marsh`.

| Key | Meaning |
| --- | --- |
| `height`, `feature` | how tall the land is, and how wide its hills or valleys are |
| `seed` | another number gives another map of the same kind |
| `water`, `water_color` | a flat water level; deep water is waded |
| `color`, `colors` | base colour, plus optional `steep`, `high`, `shore` and `path` colours |
| `steep`, `high` | the slope and the height where those colours start |
| `pads` | `[x, z, radius, height?]`: level ground for buildings |
| `paths` | `{"points": [[x, z], ...], "width": 5}`: a smoothed track |

`scatter`, at the top level of the scene, is a list of rules that cover the land with copies of a model:

```json
{"models": ["kaykit/medieval-hexagon-pack-tree-single-a"], "count": 800, "scale": [4, 8],
 "slope": 0.8, "height": [2, 14], "spacing": 3, "seed": 1, "solid": true}
```

`area: [x, z, radius]` limits a rule to one place. Up to 4,000 copies per rule, 8,000 in all and 700,000 triangles.

The `maxslope` walking setting stops the walker climbing ground steeper than that (0 means no limit).

The six large templates in `editor/templates/` are written by `python tools/make_worlds.py`.
Run `python tools/make_worlds.py 5` for a different set of maps; things placed by hand move with the land's height,
but it is worth walking the result to check nothing landed somewhere awkward.

## Effects and new shapes

`look.effects` sets per-scene effects, all optional: `silhouette` (0 to 1, surfaces go black), `scramble` (0 to 1) with
`scramble_cells` and `drift` (how fast the scrambled texture slides), `wobble` (above 1 gives a coarser vertex grid),
`bits` (colour bits per channel), `dither`, and `warp` (0 turns texture warp off).

Shapes: `box`, `column`, `steps`, `crystal`, `cluster`, `arch`, `dome` (with a doorway), `sphere`, `ring`, `ramp`, `tube`.

## Pictures and mathematical shapes

`textures/` holds square pictures made by `python tools/make_textures.py`: simulations (`reaction-diffusion`, `cells`, `rule-30`),
fractals and attractors, sky and planet maps, and plain interior materials. Put your own `.png` or `.jpg` there, named with small letters,
digits, `-` or `_`, and restart the editor. Pictures are cropped square and reduced to 128 pixels at most.

- On a shape: `"texture": "moon"`, and `"repeat": [across, up, deep]` for box, column, sphere, dome, ring and tube. `color` multiplies the picture.
- On the ground: `"texture"` replaces the pattern, once per tile.

More shapes: `knot`, `mobius`, `helix`, `attractor` (Lorenz), `sponge` (Menger) `spiral` (a climbable stair), `lattice` (a hollow cage), `buckyball`, `dendrite` (a branching cell or bare tree) and `gyroid` (one repeat; place copies side by side at the same size and they join).
`walk.spawn` takes an optional fourth number, the height to start at: `[x, z, turn, height]`.

## Your own models

Files in `models/` are named `mine/<file name>` in a scene, in small letters with `-` for anything else: `My Lung (scan).stl` is `mine/my-lung-scan`.
They take the same settings as scans: `detail`, `tint`, `shell` and `glow`. A scene that uses one only builds where that file is present.
