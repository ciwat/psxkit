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
