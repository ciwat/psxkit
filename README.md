# psxkit

A PlayStation 1 look for real-time 3D in Max 9 / Jitter: a reusable material, a converter that turns GLB models into PSX-style geometry, and nine demo scenes.

![Dungeon, city and Mars scenes](docs/kaykit-scenes.png)

## Try it

1. Download the repository and keep everything in `max/` together.
2. Open `max/psx_scenes.maxpat` in Max 9, using the default `glcore` graphics engine.
3. Click the toggle, then pick a scene: `dungeon`, `city`, `mars`, `hangar`, `fossils`, `reef`, `statues`, `anatomy` or `colossus`.

The scenes render at 320 x 180 and scale up 4x to a 1280 x 720 window.

![Sculpture garden, anatomy theatre and desert](docs/sculpture-anatomy.png)

## Make your own scenes

```sh
pip install -r tools/requirements.txt
python tools/scene_editor.py --library path/to/open-models
```

![The scene editor](docs/editor.png)

The editor opens in your browser and runs only on your computer. Without `--library` it looks for an `open-models` folder next to this one, then falls back to downloading each model as you use it.

1. Pick a model on the left and click in the view to place it. It stands on whatever is under the pointer.
2. Add lights, and set the look, ground and camera on the right.
3. **Play camera** and **Walk around** build the scene and test it with the same scripts and shaders Max uses.
4. **Build for Max** writes the files into `max/`. In the patch, click `scenes`, then pick yours from the menu.

After changing a scene, build it and pick it again in Max. To start from something finished, open `crystal-room` or `dungeon` under **Start from a copy**.

Scenes are plain JSON files: see [docs/scene-file.md](docs/scene-file.md). `python tools/build_scene.py max/psx_<name>_scene.json` builds one without the editor. Each build also writes `psx_<name>_credits.txt`. Most models are CC0; NASA's follow its media guidelines.

There are 37 smaller themed templates too, from `treasure-vault` to `empty-pool` and `mirror-lake`. They are written by
`tools/make_scenes.py`, `tools/make_quiet_scenes.py` and `tools/make_strange_scenes.py`, and their pictures by `tools/make_textures.py`.

**Your own models:** drop a `.glb`, `.stl`, `.obj` or `.ply` file on the editor's window, or put it in `models/` and press **Refresh**.
It appears under **My models** and is converted like the scans. Git ignores that folder. See [models/README.md](models/README.md), and
[docs/models-to-download.md](docs/models-to-download.md) for some worth fetching.

For large maps (400 x 400 and up), open one of the templates such as `alpine-pass` or `lighthouse-isle` with **Open…**,
or choose a **Landform** in the Ground tab. These scenes are much heavier than the small ones: up to about 400,000
triangles, and a 15 to 60 MB mesh file after **Build for Max**.

## Walk around

Turn on `walk` in the patch, then click the render window.

![Walking views in six scenes](docs/walking.png)

| Key | Action |
|---|---|
| WASD or arrows | Move |
| Drag the mouse | Look |
| Space | Jump: hold for full height, tap for about half |
| Shift | Run |
| F | Back to the start |
| Mouse wheel, `-` and `=` | Walking speed |
| Tab | Walk, fly, orbit |

You can stand on what you can reach: crates, plinths, the steps of the anatomy theatre. Mars and the reef have low gravity, and the city street goes on for ever in both directions. Moving objects, such as the police car, are not solid.

`max/psx.walk.js` is the camera from [camrig](https://github.com/ciwat/camrig) with jumping, collision and head bob added. All of camrig's messages and hooks still work. Useful settings, sent to `v8 psx.walk.js`: `movespeed`, `sprintmult`, `jumpheight`, `gravity`, `eyeheight`, `bob` (0 = off), `respawn`. Its second outlet reports `step walk`, `step run`, `jump` and `land <speed>`, ready to trigger sounds.

What is solid comes from the geometry itself: the scene builder writes `psx_<scene>_walk.json`. Starting points, walking speeds and limits are in the `WALK` table of `tools/bake_demo_scenes.py`.

While walking, the texture warp is lowered to 0.7 so floors don't swim underfoot, and fog follows true distance (`fog_radial`) so it holds still while you look around. `set affine 1.` brings the full warp back.

## What the material does

`max/psx.material.jxs` works on any geometry drawn inside a low-resolution `jit.gl.node`.

| Effect | Parameters |
|---|---|
| Vertex wobble | `snap` (grid in pixels, `0 0` = off) |
| Affine texture warp | `affine` |
| 15-bit colour with the PlayStation dither pattern | `bits`, `dither` |
| Vertex lighting: ambient, sun, four point lights, baked light with flicker | `ambient`, `sun_dir`, `sun_color`, `l0_pos` ... `l3_color`, `baked`, `flicker` |
| Vertex fog | `fog_color`, `fog_range`, `fog_amount`, `fog_radial` |
| Silhouette: black shapes against the fog | `silhouette` |
| Texture scramble: swaps parts of the texture page around | `scramble`, `scramble_seed`, `scramble_cells`, `scramble_shift` |

In the demo patch, send `set <parameter> <values>` to `js psx.scenes.js` to override any of these, `step` for a new scramble, `tempo 120` to scramble on every beat, and `clear` to reset.

![Scenes with and without texture scramble](docs/scramble.png)

## Convert your own models

`tools/psx_bake.py` turns a GLB into a `.jxf` geometry file and one small `.png` texture page.

```sh
pip install -r tools/requirements.txt
python tools/psx_bake.py model.glb mymodel                # already low-poly
python tools/psx_bake.py scan.glb myscan --tris 2000      # dense scan: rebuild it first
```

`--tris` reduces the mesh and gives every triangle its own few texels, coloured from the original. Thin parts can suffer; the tool warns when more than a quarter of the surface is lost. Other options: `--scale`, `--texture` and `--max-edge`. For CT scans, such as skulls, add `--shell` to drop the hidden inner surfaces first.

To show the result, with a `jit.gl.shader psxnode @name psxmat @file psx.material.jxs` in the patch:

- Send `read mymodel.jxf`, then a bang, to a `jit.matrix`. Connect it to `jit.gl.mesh psxnode @draw_mode triangles @shader psxmat @texture mypage`.
- Send `read mymodel.png` to `jit.gl.texture psxnode @name mypage @rectangle 0 @filter nearest`.

`psxnode` is the name of the low-resolution `jit.gl.node`; copy that part from the demo patch.

## Rebuild the demo scenes

The scenes come from [open-models](https://github.com/ciwat/open-models). Clone it, then:

```sh
cd max
python ../tools/bake_demo_scenes.py path/to/open-models          # all nine
python ../tools/bake_demo_scenes.py path/to/open-models reef     # just one
```

Layouts and baked lights are in `tools/bake_demo_scenes.py`. Camera paths, moving lights and fog are in the `SCENES` table of `max/psx.scenes.js`.

## If something looks wrong

- **Plain grey surfaces:** the texture did not load. Check the Max console.
- **Scrambled or black surfaces with your own texture:** it may be upside down. Send `param flipv 1.` to the shader. Pages made by `psx_bake.py` are detected automatically.
- **Too bright with your own model:** it may have ordinary vertex colours. Send `param baked 0.` to the shader.

## Credits

Models by Kay Lousberg (KayKit) and the Smithsonian Institution, all CC0. See [CREDITS.md](CREDITS.md) for every source.
