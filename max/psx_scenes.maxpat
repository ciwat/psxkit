{
 "patcher": {
  "fileversion": 1,
  "appversion": {
   "major": 9,
   "minor": 0,
   "revision": 0,
   "architecture": "x64",
   "modernui": 1
  },
  "classnamespace": "box",
  "rect": [
   40.0,
   60.0,
   1320.0,
   1025.0
  ],
  "boxes": [
   {
    "box": {
     "id": "c0",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      20.0,
      12.0,
      800.0,
      22.0
     ],
     "text": "PSX material demo. Models: KayKit by Kay Lousberg (CC0), from the open-models library."
    }
   },
   {
    "box": {
     "id": "tog",
     "maxclass": "toggle",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      "int"
     ],
     "patching_rect": [
      20.0,
      40.0,
      24.0,
      24.0
     ]
    }
   },
   {
    "box": {
     "id": "c1",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      50.0,
      41.0,
      90.0,
      22.0
     ],
     "text": "start / stop"
    }
   },
   {
    "box": {
     "id": "en",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      20.0,
      75.0,
      90.0,
      22.0
     ],
     "text": "prepend enable"
    }
   },
   {
    "box": {
     "id": "w",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "",
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      110.0,
      330.0,
      22.0
     ],
     "text": "jit.world psx @fps 60 @size 1280 720"
    }
   },
   {
    "box": {
     "id": "lb",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      380.0,
      40.0,
      60.0,
      22.0
     ],
     "text": "loadbang"
    }
   },
   {
    "box": {
     "id": "js",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 10,
     "outlettype": [
      "",
      "",
      "",
      "",
      "",
      "",
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      350.0,
      960.0,
      22.0
     ],
     "text": "js psx.scenes.js"
    }
   },
   {
    "box": {
     "id": "c2",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      380.0,
      75.0,
      48.0,
      22.0
     ],
     "text": "Scene"
    }
   },
   {
    "box": {
     "id": "s1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      430.0,
      75.0,
      100.0,
      22.0
     ],
     "text": "scene dungeon"
    }
   },
   {
    "box": {
     "id": "s2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      540.0,
      75.0,
      80.0,
      22.0
     ],
     "text": "scene city"
    }
   },
   {
    "box": {
     "id": "s3",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      630.0,
      75.0,
      85.0,
      22.0
     ],
     "text": "scene mars"
    }
   },
   {
    "box": {
     "id": "sp",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      725.0,
      75.0,
      60.0,
      22.0
     ],
     "text": "speed 0."
    }
   },
   {
    "box": {
     "id": "sq",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      795.0,
      75.0,
      60.0,
      22.0
     ],
     "text": "speed 1."
    }
   },
   {
    "box": {
     "id": "c3",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      380.0,
      140.0,
      48.0,
      22.0
     ],
     "text": "Effects"
    }
   },
   {
    "box": {
     "id": "e0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      430.0,
      140.0,
      165.0,
      22.0
     ],
     "text": "set bits 8., set dither 0."
    }
   },
   {
    "box": {
     "id": "e1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      605.0,
      140.0,
      80.0,
      22.0
     ],
     "text": "set bits 4."
    }
   },
   {
    "box": {
     "id": "e2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      695.0,
      140.0,
      95.0,
      22.0
     ],
     "text": "set affine 0."
    }
   },
   {
    "box": {
     "id": "e3",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      800.0,
      140.0,
      120.0,
      22.0
     ],
     "text": "set fog_amount 0."
    }
   },
   {
    "box": {
     "id": "e4",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      430.0,
      170.0,
      85.0,
      22.0
     ],
     "text": "set snap 0 0"
    }
   },
   {
    "box": {
     "id": "e5",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      525.0,
      170.0,
      100.0,
      22.0
     ],
     "text": "set snap 80 45"
    }
   },
   {
    "box": {
     "id": "e6",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      635.0,
      170.0,
      85.0,
      22.0
     ],
     "text": "set baked 0."
    }
   },
   {
    "box": {
     "id": "e7",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      730.0,
      170.0,
      150.0,
      22.0
     ],
     "text": "set fog_range 2. 15."
    }
   },
   {
    "box": {
     "id": "e8",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      890.0,
      170.0,
      60.0,
      22.0
     ],
     "text": "clear"
    }
   },
   {
    "box": {
     "id": "c4",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      430.0,
      195.0,
      520.0,
      22.0
     ],
     "text": "no 15-bit/dither | 12-bit | no warp | no fog || no snap | heavy wobble | no baked light | thick fog | back to normal"
    }
   },
   {
    "box": {
     "id": "mat",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      400.0,
      330.0,
      22.0
     ],
     "text": "jit.gl.shader psxnode @name psxmat @file psx.material.jxs"
    }
   },
   {
    "box": {
     "id": "skm",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      360.0,
      400.0,
      300.0,
      22.0
     ],
     "text": "jit.gl.shader psxnode @name psxsky @file psx.sky.jxs"
    }
   },
   {
    "box": {
     "id": "cam",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "",
      "",
      ""
     ],
     "patching_rect": [
      670.0,
      400.0,
      310.0,
      22.0
     ],
     "text": "jit.gl.camera psxnode @tripod 0 @locklook 1 @lens_angle 50"
    }
   },
   {
    "box": {
     "id": "g1",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      445.0,
      120.0,
      22.0
     ],
     "text": "jit.matrix @adapt 1"
    }
   },
   {
    "box": {
     "id": "m1",
     "maxclass": "newobj",
     "numinlets": 9,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      475.0,
      640.0,
      22.0
     ],
     "text": "jit.gl.mesh psxnode @draw_mode triangles @shader psxmat @texture psxpage @depth_enable 1 @blend_enable 0 @cull_face 0"
    }
   },
   {
    "box": {
     "id": "g2",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      515.0,
      120.0,
      22.0
     ],
     "text": "jit.matrix @adapt 1"
    }
   },
   {
    "box": {
     "id": "m2",
     "maxclass": "newobj",
     "numinlets": 9,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      545.0,
      640.0,
      22.0
     ],
     "text": "jit.gl.mesh psxnode @draw_mode triangles @shader psxmat @texture psxpage @depth_enable 1 @blend_enable 0 @cull_face 0"
    }
   },
   {
    "box": {
     "id": "tx",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      670.0,
      475.0,
      370.0,
      22.0
     ],
     "text": "jit.gl.texture psxnode @name psxpage @rectangle 0 @filter nearest"
    }
   },
   {
    "box": {
     "id": "m3",
     "maxclass": "newobj",
     "numinlets": 9,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      585.0,
      640.0,
      22.0
     ],
     "text": "jit.gl.mesh psxnode @draw_mode triangles @shader psxsky @depth_enable 1 @blend_enable 0 @cull_face 0"
    }
   },
   {
    "box": {
     "id": "c5",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      20.0,
      630.0,
      440.0,
      22.0
     ],
     "text": "Low-res target, then nearest-neighbour upscale to the window"
    }
   },
   {
    "box": {
     "id": "node",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "",
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      655.0,
      430.0,
      22.0
     ],
     "text": "jit.gl.node psx @name psxnode @capture 1 @adapt 0 @dim 320 180"
    }
   },
   {
    "box": {
     "id": "low",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      690.0,
      330.0,
      22.0
     ],
     "text": "jit.gl.texture psx @name psxlow @filter nearest"
    }
   },
   {
    "box": {
     "id": "lay",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      725.0,
      130.0,
      22.0
     ],
     "text": "jit.gl.layer psx"
    }
   },
   {
    "box": {
     "id": "c6",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      500.0,
      630.0,
      400.0,
      22.0
     ],
     "text": "Resolution (exact fractions of 720p)"
    }
   },
   {
    "box": {
     "id": "r0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      500.0,
      655.0,
      100.0,
      22.0
     ],
     "text": "dim 320 180"
    }
   },
   {
    "box": {
     "id": "q0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      500.0,
      690.0,
      100.0,
      22.0
     ],
     "text": "set snap 320 180"
    }
   },
   {
    "box": {
     "id": "t0",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      500.0,
      720.0,
      40.0,
      22.0
     ],
     "text": "t b"
    }
   },
   {
    "box": {
     "id": "r1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      610.0,
      655.0,
      100.0,
      22.0
     ],
     "text": "dim 640 360"
    }
   },
   {
    "box": {
     "id": "q1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      610.0,
      690.0,
      100.0,
      22.0
     ],
     "text": "set snap 640 360"
    }
   },
   {
    "box": {
     "id": "t1",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      610.0,
      720.0,
      40.0,
      22.0
     ],
     "text": "t b"
    }
   },
   {
    "box": {
     "id": "c7",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      380.0,
      230.0,
      75.0,
      22.0
     ],
     "text": "Silhouette"
    }
   },
   {
    "box": {
     "id": "sil",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      "bang"
     ],
     "patching_rect": [
      455.0,
      230.0,
      60.0,
      22.0
     ],
     "format": 6,
     "minimum": 0.0,
     "maximum": 1.0,
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "ps",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      525.0,
      230.0,
      130.0,
      22.0
     ],
     "text": "prepend set silhouette"
    }
   },
   {
    "box": {
     "id": "sb0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      670.0,
      230.0,
      30.0,
      22.0
     ],
     "text": "0."
    }
   },
   {
    "box": {
     "id": "sb1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      705.0,
      230.0,
      30.0,
      22.0
     ],
     "text": "1."
    }
   },
   {
    "box": {
     "id": "c8",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      745.0,
      230.0,
      250.0,
      22.0
     ],
     "text": "0 = lit, 1 = black shapes against the fog"
    }
   },
   {
    "box": {
     "id": "z0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      960.0,
      170.0,
      60.0,
      22.0
     ],
     "text": "set 0."
    }
   },
   {
    "box": {
     "id": "zt",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      960.0,
      140.0,
      40.0,
      22.0
     ],
     "text": "t b"
    }
   },
   {
    "box": {
     "id": "sn0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      870.0,
      75.0,
      90.0,
      22.0
     ],
     "text": "scene hangar"
    }
   },
   {
    "box": {
     "id": "sn1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      965.0,
      75.0,
      90.0,
      22.0
     ],
     "text": "scene fossils"
    }
   },
   {
    "box": {
     "id": "sn2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1065.0,
      75.0,
      90.0,
      22.0
     ],
     "text": "scene reef"
    }
   },
   {
    "box": {
     "id": "k0",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      380.0,
      265.0,
      75.0,
      22.0
     ],
     "text": "Scramble"
    }
   },
   {
    "box": {
     "id": "scr",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      455.0,
      265.0,
      60.0,
      22.0
     ],
     "minimum": 0.0,
     "maximum": 1.0,
     "format": 6,
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "pscr",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      525.0,
      265.0,
      125.0,
      22.0
     ],
     "text": "prepend set scramble"
    }
   },
   {
    "box": {
     "id": "st",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      660.0,
      265.0,
      40.0,
      22.0
     ],
     "text": "step"
    }
   },
   {
    "box": {
     "id": "k1",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      705.0,
      265.0,
      170.0,
      22.0
     ],
     "text": "click, or bang it on a beat"
    }
   },
   {
    "box": {
     "id": "k2",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      880.0,
      265.0,
      40.0,
      22.0
     ],
     "text": "BPM"
    }
   },
   {
    "box": {
     "id": "bpm",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      920.0,
      265.0,
      60.0,
      22.0
     ],
     "minimum": 0.0,
     "maximum": 600.0,
     "format": 6,
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "pb",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      990.0,
      265.0,
      95.0,
      22.0
     ],
     "text": "prepend tempo"
    }
   },
   {
    "box": {
     "id": "k3",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      380.0,
      295.0,
      75.0,
      22.0
     ],
     "text": "Cell size"
    }
   },
   {
    "box": {
     "id": "ce0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      455.0,
      295.0,
      112.0,
      22.0
     ],
     "text": "set scramble_cells 4."
    }
   },
   {
    "box": {
     "id": "ce1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      570.0,
      295.0,
      112.0,
      22.0
     ],
     "text": "set scramble_cells 8."
    }
   },
   {
    "box": {
     "id": "ce2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      685.0,
      295.0,
      112.0,
      22.0
     ],
     "text": "set scramble_cells 16."
    }
   },
   {
    "box": {
     "id": "ce3",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      800.0,
      295.0,
      112.0,
      22.0
     ],
     "text": "set scramble_cells 32."
    }
   },
   {
    "box": {
     "id": "ce4",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      915.0,
      295.0,
      112.0,
      22.0
     ],
     "text": "set scramble_cells 64."
    }
   },
   {
    "box": {
     "id": "sh",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      1040.0,
      295.0,
      55.0,
      22.0
     ],
     "format": 6,
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "psh",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1105.0,
      295.0,
      160.0,
      22.0
     ],
     "text": "prepend set scramble_shift"
    }
   },
   {
    "box": {
     "id": "pk",
     "maxclass": "newobj",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1105.0,
      325.0,
      70.0,
      22.0
     ],
     "text": "pack 0. 0."
    }
   },
   {
    "box": {
     "id": "k4",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      1040.0,
      325.0,
      60.0,
      22.0
     ],
     "text": "Slide"
    }
   },
   {
    "box": {
     "id": "z1",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1030.0,
      170.0,
      30.0,
      22.0
     ],
     "text": "t b"
    }
   },
   {
    "box": {
     "id": "z2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1070.0,
      170.0,
      45.0,
      22.0
     ],
     "text": "set 0."
    }
   },
   {
    "box": {
     "id": "sx0",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      430.0,
      105.0,
      97.0,
      22.0
     ],
     "text": "scene statues"
    }
   },
   {
    "box": {
     "id": "sx1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      535.0,
      105.0,
      97.0,
      22.0
     ],
     "text": "scene anatomy"
    }
   },
   {
    "box": {
     "id": "sx2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      640.0,
      105.0,
      97.0,
      22.0
     ],
     "text": "scene colossus"
    }
   },
   {
    "box": {
     "id": "wlk-tbb",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "bang",
      "bang"
     ],
     "patching_rect": [
      20.0,
      150.0,
      40.0,
      22.0
     ],
     "text": "t b b"
    }
   },
   {
    "box": {
     "id": "wlk-w0",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      20.0,
      785.0,
      620.0,
      22.0
     ],
     "text": "WALK: turn on, then click the render window. WASD or arrows move, drag looks, space jumps, shift runs, F goes back to the start."
    }
   },
   {
    "box": {
     "id": "wlk-wt",
     "maxclass": "toggle",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      "int"
     ],
     "patching_rect": [
      20.0,
      813.0,
      24.0,
      24.0
     ],
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "wlk-w1",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      48.0,
      814.0,
      150.0,
      22.0
     ],
     "text": "walk (off = guided)"
    }
   },
   {
    "box": {
     "id": "wlk-wp",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      20.0,
      847.0,
      85.0,
      22.0
     ],
     "text": "prepend walk"
    }
   },
   {
    "box": {
     "id": "wlk-kd",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 4,
     "outlettype": [
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      210.0,
      813.0,
      50.0,
      22.0
     ],
     "text": "key"
    }
   },
   {
    "box": {
     "id": "wlk-ku",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 4,
     "outlettype": [
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      335.0,
      813.0,
      50.0,
      22.0
     ],
     "text": "keyup"
    }
   },
   {
    "box": {
     "id": "wlk-md",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 5,
     "outlettype": [
      "",
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      450.0,
      813.0,
      80.0,
      22.0
     ],
     "text": "modifiers 20"
    }
   },
   {
    "box": {
     "id": "wlk-pd",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      210.0,
      847.0,
      110.0,
      22.0
     ],
     "text": "prepend keydown"
    }
   },
   {
    "box": {
     "id": "wlk-pu",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      335.0,
      847.0,
      100.0,
      22.0
     ],
     "text": "prepend keyup"
    }
   },
   {
    "box": {
     "id": "wlk-ch",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "",
      "",
      ""
     ],
     "patching_rect": [
      450.0,
      847.0,
      55.0,
      22.0
     ],
     "text": "change"
    }
   },
   {
    "box": {
     "id": "wlk-psp",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      515.0,
      847.0,
      100.0,
      22.0
     ],
     "text": "prepend sprint"
    }
   },
   {
    "box": {
     "id": "wlk-w2",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      640.0,
      789.0,
      70.0,
      22.0
     ],
     "text": "Head bob"
    }
   },
   {
    "box": {
     "id": "wlk-bb",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      "bang"
     ],
     "patching_rect": [
      710.0,
      785.0,
      55.0,
      22.0
     ],
     "format": 6,
     "minimum": 0.0,
     "maximum": 4.0,
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "wlk-pbb",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      640.0,
      815.0,
      80.0,
      22.0
     ],
     "text": "prepend bob"
    }
   },
   {
    "box": {
     "id": "wlk-w3",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      790.0,
      789.0,
      110.0,
      22.0
     ],
     "text": "look without drag"
    }
   },
   {
    "box": {
     "id": "wlk-il",
     "maxclass": "toggle",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      "int"
     ],
     "patching_rect": [
      900.0,
      785.0,
      24.0,
      24.0
     ],
     "parameter_enable": 0
    }
   },
   {
    "box": {
     "id": "wlk-pil",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      790.0,
      815.0,
      110.0,
      22.0
     ],
     "text": "prepend idlelook"
    }
   },
   {
    "box": {
     "id": "wlk-rsp",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      930.0,
      815.0,
      60.0,
      22.0
     ],
     "text": "respawn"
    }
   },
   {
    "box": {
     "id": "wlk-m1",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1000.0,
      815.0,
      65.0,
      22.0
     ],
     "text": "mode fly"
    }
   },
   {
    "box": {
     "id": "wlk-m2",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      1075.0,
      815.0,
      75.0,
      22.0
     ],
     "text": "mode walk"
    }
   },
   {
    "box": {
     "id": "wlk-wk",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "",
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      895.0,
      700.0,
      22.0
     ],
     "text": "v8 psx.walk.js"
    }
   },
   {
    "box": {
     "id": "wlk-rt",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 4,
     "outlettype": [
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      260.0,
      930.0,
      160.0,
      22.0
     ],
     "text": "route step jump land"
    }
   },
   {
    "box": {
     "id": "wlk-w4",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      260.0,
      957.0,
      420.0,
      22.0
     ],
     "text": "step walk|run, jump, land <speed>: connect these to your sounds"
    }
   },
   {
    "box": {
     "id": "wlk-hra",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      700.0,
      930.0,
      65.0,
      22.0
     ],
     "text": "route scn"
    }
   },
   {
    "box": {
     "id": "wlk-hrb",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "",
      ""
     ],
     "patching_rect": [
      775.0,
      930.0,
      80.0,
      22.0
     ],
     "text": "route param"
    }
   },
   {
    "box": {
     "id": "wlk-lb2",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      900.0,
      865.0,
      60.0,
      22.0
     ],
     "text": "loadbang"
    }
   },
   {
    "box": {
     "id": "wlk-hk",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      900.0,
      895.0,
      380.0,
      50.0
     ],
     "text": "viewsize 1280 720, hook scn pos v_pos, hook scn right v_right, hook scn up v_up, hook scn fwd v_fwd, hook scn tanfov v_tanfov, hook scn lap v_lap"
    }
   },
   {
    "box": {
     "id": "wlk-sw",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      975.0,
      865.0,
      300.0,
      22.0
     ],
     "text": "sendwindow idlemouse 1, sendwindow mousewheel 1"
    }
   },
   {
    "box": {
     "id": "ed-t",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "patching_rect": [
      745.0,
      105.0,
      160.0,
      22.0
     ],
     "text": "All scenes, with your own"
    }
   },
   {
    "box": {
     "id": "ed-m",
     "maxclass": "umenu",
     "numinlets": 1,
     "numoutlets": 3,
     "patching_rect": [
      905.0,
      105.0,
      160.0,
      22.0
     ],
     "outlettype": [
      "int",
      "",
      ""
     ]
    }
   },
   {
    "box": {
     "id": "ed-p",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "patching_rect": [
      1075.0,
      105.0,
      90.0,
      22.0
     ],
     "text": "prepend scene",
     "outlettype": [
      ""
     ]
    }
   },
   {
    "box": {
     "id": "ed-r",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "patching_rect": [
      1175.0,
      105.0,
      50.0,
      22.0
     ],
     "text": "scenes",
     "outlettype": [
      ""
     ]
    }
   }
  ],
  "lines": [
   {
    "patchline": {
     "source": [
      "s1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "s2",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "s3",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sp",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sq",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e0",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e2",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e3",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e4",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e5",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e6",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e7",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e8",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "tog",
      0
     ],
     "destination": [
      "en",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "en",
      0
     ],
     "destination": [
      "w",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "lb",
      0
     ],
     "destination": [
      "s1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      0
     ],
     "destination": [
      "mat",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      1
     ],
     "destination": [
      "skm",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      2
     ],
     "destination": [
      "cam",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      3
     ],
     "destination": [
      "g1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "g1",
      0
     ],
     "destination": [
      "m1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      4
     ],
     "destination": [
      "g2",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "g2",
      0
     ],
     "destination": [
      "m2",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      5
     ],
     "destination": [
      "m2",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      6
     ],
     "destination": [
      "tx",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      7
     ],
     "destination": [
      "m3",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "node",
      0
     ],
     "destination": [
      "low",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "low",
      0
     ],
     "destination": [
      "lay",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "r0",
      0
     ],
     "destination": [
      "node",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "r0",
      0
     ],
     "destination": [
      "t0",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "t0",
      0
     ],
     "destination": [
      "q0",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "q0",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "r1",
      0
     ],
     "destination": [
      "node",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "r1",
      0
     ],
     "destination": [
      "t1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "t1",
      0
     ],
     "destination": [
      "q1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "q1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sb0",
      0
     ],
     "destination": [
      "sil",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sb1",
      0
     ],
     "destination": [
      "sil",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sil",
      0
     ],
     "destination": [
      "ps",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ps",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e8",
      0
     ],
     "destination": [
      "zt",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "zt",
      0
     ],
     "destination": [
      "z0",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "z0",
      0
     ],
     "destination": [
      "sil",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sn0",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sn1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sn2",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "scr",
      0
     ],
     "destination": [
      "pscr",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "pscr",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "st",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "bpm",
      0
     ],
     "destination": [
      "pb",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "pb",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ce0",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ce1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ce2",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ce3",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ce4",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sh",
      0
     ],
     "destination": [
      "pk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "pk",
      0
     ],
     "destination": [
      "psh",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "psh",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "e8",
      0
     ],
     "destination": [
      "z1",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "z1",
      0
     ],
     "destination": [
      "z2",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "z2",
      0
     ],
     "destination": [
      "scr",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "z2",
      0
     ],
     "destination": [
      "bpm",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "z2",
      0
     ],
     "destination": [
      "sh",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sx0",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sx1",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "sx2",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "w",
      1
     ],
     "destination": [
      "wlk-tbb",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-tbb",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-tbb",
      1
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "w",
      2
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      8
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-wt",
      0
     ],
     "destination": [
      "wlk-wp",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-wp",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-kd",
      0
     ],
     "destination": [
      "wlk-pd",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-ku",
      0
     ],
     "destination": [
      "wlk-pu",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-md",
      0
     ],
     "destination": [
      "wlk-ch",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-ch",
      0
     ],
     "destination": [
      "wlk-psp",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-bb",
      0
     ],
     "destination": [
      "wlk-pbb",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-il",
      0
     ],
     "destination": [
      "wlk-pil",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-pd",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-pu",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-psp",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-pbb",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-pil",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-rsp",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-m1",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-m2",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-wk",
      0
     ],
     "destination": [
      "cam",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-wk",
      1
     ],
     "destination": [
      "wlk-rt",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-wk",
      2
     ],
     "destination": [
      "wlk-hra",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-hra",
      0
     ],
     "destination": [
      "wlk-hrb",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-hrb",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-lb2",
      0
     ],
     "destination": [
      "wlk-hk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-lb2",
      0
     ],
     "destination": [
      "wlk-sw",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-hk",
      0
     ],
     "destination": [
      "wlk-wk",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "wlk-sw",
      0
     ],
     "destination": [
      "w",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "lb",
      0
     ],
     "destination": [
      "ed-r",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ed-r",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "js",
      9
     ],
     "destination": [
      "ed-m",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ed-m",
      1
     ],
     "destination": [
      "ed-p",
      0
     ]
    }
   },
   {
    "patchline": {
     "source": [
      "ed-p",
      0
     ],
     "destination": [
      "js",
      0
     ]
    }
   }
  ]
 }
}