"""New Glenn (video 18), set TABLE: a model table in a bright modern room, with scale models and dioramas.
It is the same room as the DESK set (desk.py): daylight, light walls and floor, light oak, slim black steel, white
shelves with a few tidy boxes. Nothing in it is dark wood or dark green (the first version was a dark workshop;
its sheet is kept as out/newglenn/sets/table_sheet_v1_dark.png).
Sizes are real, in meters: the table top is z = 0, its front edge is at y = -0.6, cameras stand on the -Y side.

Build one state and render its stills (desktop, Git Bash):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/table.py -- out/newglenn/table_hero.blend --state HERO
  "$B" -b out/newglenn/table_hero.blend -P blender/render.py -- --out out/newglenn/sets/table_hero --frames 0,1 --scale 50 --samples 32 --overwrite
Or build and render every view of the state in one go, named <state>_<view>.png (--scale and --samples optional):
  "$B" -b --factory-startup -P blender/newglenn/table.py -- out/newglenn/table_hero.blend --state HERO --stills out/newglenn/sets/table

States (each saves a .blend with one camera per frame 0, 1, ...; the views are listed in VIEWS):
  HERO      the large rocket model on its turntable, brass plate NEW GLENN          hero, plate
  GAUGE     the same with the height gauge slid up to the nose                      gauge, gauge_wide
  SPLIT     the stages parted, clear nose cone, the seven bells                     split, bells
  FLIGHTS   three small models on numbered stands with tags, the ship and booster   three, ship
  CRATES    the line of customer crates, the first two open                         crates, line
  STRINGS   the coast model from above, red strings from every crate to the pad     strings
  LANDER    the Moon lander model on its gray base                                  lander
  COAST     the coast model, one lit pad, one pin                                   pad, shore
  BURN      the coast model, the pad a dark burn mark                               burn, empty_shore
  PAD2016   the coast model with a second, plain pad along the shore                pad2016
  REPLACE   the burnt pad piece lifted out, a new piece on its way in               replace
  FLORIDA   the relief model of Florida (dark sea), a point and a ring of light     florida
  DESERT    the desert diorama with its dusk backdrop, the engine in the stand      stand, wide
  SCORCHED  the same after the explosion, with a price tag                          scorched
  DOMINOES  dominoes from a tiny valve to the tall rocket model                     dominoes
  PROPS     brass markers 1-4, the TEST STAND label, the paper bricks, the tokens   props
  BOLTED    the large model's base bolted to the table, tag NOT A LAUNCH            bolted

All states, then the sheet (3 columns, 1920 px wide):
  for S in HERO GAUGE SPLIT FLIGHTS CRATES STRINGS LANDER COAST BURN PAD2016 REPLACE FLORIDA DESERT SCORCHED DOMINOES PROPS BOLTED; do
    "$B" -b --factory-startup -P blender/newglenn/table.py -- out/newglenn/table_$(echo $S | tr A-Z a-z).blend --state $S --stills out/newglenn/sets/table; done
  mkdir -p out/newglenn/sets/table_sheet_src; i=0
  for v in hero_hero flights_three coast_pad crates_crates desert_stand florida_florida dominoes_dominoes lander_lander burn_burn \
           hero_plate gauge_gauge split_split split_bells flights_ship crates_line strings_strings coast_shore pad2016_pad2016 \
           replace_replace desert_wide scorched_scorched props_props bolted_bolted gauge_gauge_wide; do
    i=$((i+1)); cp out/newglenn/sets/table/$v.png out/newglenn/sets/table_sheet_src/$(printf %02d $i).png; done
  ffmpeg -y -start_number 1 -i out/newglenn/sets/table_sheet_src/%02d.png -vf "scale=640:360,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='%{eif\\:n+1\\:d}':x=12:y=10:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6,tile=3x8" -frames:v 1 out/newglenn/sets/table_sheet.png

The models are functions in table_models.py (rocket_model, big_rocket, turntable, height_gauge, numbered_model,
ship_model, crate, crate_line, strings, moon_lander, coast_model, pad_piece, map_pin, florida_relief,
desert_diorama, test_stand, domino_row, valve, brass_marker, tag, tag_on_stand, tent_label, brass_plate,
money_stack, token_tray, base_bolts, desk_lamp, magnifier, and the room's tidy dressing: storage_box, binder_row,
book_stack, pen_cup, drawer_unit, drawing_tubes, potted_plant, shelf_rocket, shelf_globe). A sequence build imports
build_table() and the models it needs:  from table import build_table, camera;  import table_models as tm
Light: daylight is the key and is the same in every build (the constants DAYLIGHT_*, WORLD, WASH_W below); the
arguments of build_table() that used to light the dark workshop (lamp_power, key, fill, rim, soft, practicals,
world) are accents on top of it. Scenes use e2f.cycles()'s view (AgX, exposure 0), as the DESK set does.
Everything is our own generic design: no logos, no people. Text on plates and tags is the storyboard's wording.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
from table_models import *  # noqa: E402,F401,F403

TABLE_W, TABLE_D, FLOOR_Z = 2.4, 1.2, -0.86
WALL_Y = 3.8          # the back wall, with its shelves: far enough behind the table to go soft
SIDE_X = 3.6          # the side walls
MAT_T = 0.003         # thickness of the cutting mat
WARM = (1.0, 0.86, 0.70)   # the lamp and the extra key: a little warmer than the daylight
COOL = (0.82, 0.89, 1.0)   # the top fill and the back light: a little cooler

# The daylight, the same in every build (it does not depend on build_table's arguments):
DAYLIGHT_AT = (-2.3, -2.1, 2.1)        # a big soft light that stands in for a window behind the camera's left
DAYLIGHT_W = 215.0                     # its watts (desk.py: 240 at about the same distance)
WORLD = ((0.80, 0.86, 0.95), 0.14)     # sky-colored ambient light (color, strength), as desk.WORLD
WASH_W = dict(back=90.0, left=36.0, right=42.0)   # soft light on the three walls, as from the windows and the ceiling
# The old dark-room lights are accents on top of it. Watts per unit of the old arguments:
LAMP_K = 0.20         # the desk lamp: lamp_power x this
KEY_K = 0.35          # the extra key: key x this
FILL_W = 12.0         # the soft top light: this x fill
RIM_W = 4.0           # the cool light from behind: this x rim
SOFT_W = 16.0         # the big panel behind the camera: this x soft
LED_W = 3.0           # the glow of the LED strips under the wall shelves: this x practicals


# ----------------------------------------------------------------------------- the room and the table

ALL_BACK = ("jars", "cup", "chest", "glue", "books", "rolls", "offcuts", "magnifier")


def _window(col, m, x0=-3.25, x1=-2.25, z0=0.05, z1=1.60):
    """A window on the back wall at the left edge of the wide views, as in the DESK set: bright sky, a white
    frame, a roller blind drawn a quarter of the way down."""
    sky, _ = e2f.mat_emission("window_sky", (0.80, 0.88, 1.0), 5.0)
    y = WALL_Y
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    e2f.box("window_sky", (w, 0.002, h), (cx, y - 0.003, cz), col, sky, bevel=0)
    f = 0.05
    for name, size, loc in [("l", (f, 0.06, h + 2 * f), (x0 - f / 2, y - 0.02, cz)), ("r", (f, 0.06, h + 2 * f), (x1 + f / 2, y - 0.02, cz)),
                            ("t", (w, 0.06, f), (cx, y - 0.02, z1 + f / 2)), ("b", (w + 2 * f + 0.04, 0.11, 0.03), (cx, y - 0.04, z0 - 0.015)),
                            ("m", (0.026, 0.03, h), (cx, y - 0.02, cz))]:
        e2f.box("window_" + name, size, loc, col, m["white_coat"], bevel=0.002)
    e2f.box("blind_fabric", (w - 0.008, 0.002, h * 0.26), (cx, y - 0.036, z1 - h * 0.13), col, m["white_coat"], bevel=0)
    e2f.box("blind_bar", (w - 0.008, 0.012, 0.016), (cx, y - 0.036, z1 - h * 0.26), col, m["white_coat"], bevel=0.002)


def _wall_shelf(col, m, name, x0, x1, z, led):
    """A slim white floating shelf on the back wall (its top is at z), with an LED strip under its front edge."""
    w, d = x1 - x0, 0.30
    e2f.box(name, (w, d, 0.030), ((x0 + x1) / 2, WALL_Y - d / 2, z - 0.015), col, m["white_coat"], bevel=0.003)
    e2f.box(name + "_led", (w - 0.10, 0.012, 0.003), ((x0 + x1) / 2, WALL_Y - d + 0.03, z - 0.0318), col, led, bevel=0)
    return WALL_Y - d + 0.02    # y of the front of the things that stand on it


def _backdrop(col, m, led):
    """The calm back of the room: a low white sideboard with an oak top along the back wall, two floating shelves
    above it and a white bookcase on the right wall, with a few tidy boxes, binders and two models."""
    top = -0.12                                           # the sideboard's top, a little below the table's
    x0, x1, d = -1.75, 2.75, 0.46
    cx, cy = (x0 + x1) / 2, WALL_Y - d / 2
    e2f.box("sideboard", (x1 - x0, d, top - 0.030 - (FLOOR_Z + 0.10)), (cx, cy, (top - 0.030 + FLOOR_Z + 0.10) / 2), col, m["white_coat"], bevel=0.004)
    e2f.box("sideboard_top", (x1 - x0 + 0.03, d + 0.02, 0.030), (cx, cy - 0.01, top - 0.015), col, m["oak"], bevel=0.003)
    e2f.box("sideboard_plinth", (x1 - x0 - 0.10, d - 0.08, 0.10), (cx, cy, FLOOR_Z + 0.05), col, m["leg_steel"], bevel=0)
    n = 6
    for i in range(1, n):                                 # the gaps between its doors
        e2f.box(f"sideboard_gap{i}", (0.006, 0.004, top - 0.07 - (FLOOR_Z + 0.12)), (x0 + (x1 - x0) * i / n, WALL_Y - d - 0.001, (top - 0.07 + FLOOR_Z + 0.12) / 2), col, m["box_dark"], bevel=0)
    y = WALL_Y - d + 0.16
    tm.potted_plant(col, (-1.35, y, top), 1.5, name="room_plant")
    tm.storage_box(col, (-0.62, y, top), (0.42, 0.30, 0.20), "box_gray", name="room_box0")
    tm.storage_box(col, (-0.62, y, top + 0.20), (0.36, 0.28, 0.14), "white_coat", name="room_box1")
    tm.book_stack(col, (0.30, y, top), name="room_books")
    tm.shelf_rocket(col, (1.05, y + 0.02, top), 0.56, name="room_rocket0")
    tm.storage_box(col, (2.10, y, top), (0.44, 0.30, 0.24), "white_coat", name="room_box2")
    # two floating shelves
    ya = _wall_shelf(col, m, "wall_shelf_a", -1.30, 1.50, 0.62, led)
    tm.binder_row(col, (-1.18, ya, 0.62), 5, name="room_binders0")
    tm.shelf_globe(col, (-0.38, ya + 0.14, 0.62), 0.12, name="room_globe")
    # (the shelf is left bare from x = 0.1 to 0.6: that is where the big model's nose stands in the wide views)
    tm.storage_box(col, (0.86, ya + 0.14, 0.62), (0.40, 0.26, 0.16), "white_coat", name="room_box3")
    tm.storage_box(col, (0.86, ya + 0.14, 0.78), (0.34, 0.24, 0.12), "box_blue", name="room_box4")
    tm.binder_row(col, (1.16, ya, 0.62), 4, ("white_coat", "box_gray", "box_gray"), name="room_binders1")
    yb = _wall_shelf(col, m, "wall_shelf_b", -0.10, 2.70, 1.24, led)
    tm.storage_box(col, (0.22, yb + 0.14, 1.24), (0.42, 0.26, 0.22), "box_gray", name="room_box5")
    tm.shelf_rocket(col, (0.80, yb + 0.14, 1.24), 0.40, name="room_rocket1")
    tm.binder_row(col, (1.28, yb, 1.24), 5, ("box_gray", "white_coat", "box_blue"), name="room_binders2")
    tm.storage_box(col, (2.30, yb + 0.14, 1.24), (0.40, 0.26, 0.16), "white_coat", name="room_box6")
    # a white bookcase on the right wall, sparsely filled
    bx, y0, y1, bd = SIDE_X - 0.10, 1.75, 3.35, 0.34      # toward the back corner: the wall beside the table stays plain
    zs = (-0.80, -0.36, 0.08, 0.52, 0.96, 1.40)
    for i, z in enumerate(zs):
        e2f.box(f"bookcase_{i}", (bd, y1 - y0, 0.026), (bx - bd / 2, (y0 + y1) / 2, z - 0.013), col, m["white_coat"], bevel=0.002)
    for i, yy in enumerate((y0, (y0 + y1) / 2, y1)):
        e2f.box(f"bookcase_side{i}", (bd, 0.026, zs[-1] - FLOOR_Z), (bx - bd / 2, yy, (zs[-1] + FLOOR_Z) / 2), col, m["white_coat"], bevel=0.002)
    things = [(1, 0.22, 0.52, 0.20, "box_gray"), (1, 1.12, 0.46, 0.24, "white_coat"), (2, 0.20, 0.40, 0.16, "white_coat"), (2, 1.05, 0.56, 0.22, "box_blue"),
              (3, 0.16, 0.60, 0.26, "white_coat"), (3, 1.18, 0.40, 0.18, "box_gray"), (4, 0.24, 0.44, 0.20, "box_gray"), (4, 1.02, 0.50, 0.14, "white_coat")]
    for i, (zi, yy, w, h, c) in enumerate(things):
        e2f.box(f"bookcase_box{i}", (0.26, w, h), (bx - bd / 2 - 0.02, y0 + yy + w / 2, zs[zi] + h / 2), col, m[c], bevel=0.003)


def _dressing(col, m, back=ALL_BACK, front=True):
    """A few tidy things on the table: a back row that goes soft behind the models, and a steel rule, a pencil and
    a craft knife at the front edge. Every name of ALL_BACK is accepted; 'glue' and 'offcuts' (the old workshop
    clutter) now add nothing."""
    if "jars" in back:      # where the paint jars stood: two small storage boxes
        tm.storage_box(col, (-0.66, 0.48, 0), (0.20, 0.14, 0.075), "white_coat", name="back_box0")
        tm.storage_box(col, (-0.66, 0.48, 0.075), (0.17, 0.12, 0.055), "box_gray", name="back_box1")
    if "cup" in back:
        tm.pen_cup(col, (-0.36, 0.50, 0), name="pen_cup")
    if "chest" in back:
        tm.drawer_unit(col, (0.30, 0.49, 0), name="chest")
    if "books" in back:
        tm.book_stack(col, (-0.12, 0.48, 0), yaw=2.0, name="back_books")
    if "rolls" in back:
        tm.drawing_tubes(col, (0.72, 0.53, 0), 2, name="plan_tubes")
    if "magnifier" in back:
        tm.magnifier(col, (0.98, 0.42, 0), (0.80, 0.22, 0.30), (0.74, 0.12, 0.0), name="bench_magnifier")
    if front:
        e2f.box("rule", (0.32, 0.028, 0.0012), (0.62, -0.47, 0.0006), col, m["steel"], bevel=0.0002).rotation_euler = (0, 0, math.radians(4))
        tm.rod("pencil", (-0.83, -0.49, 0.004), (-0.66, -0.47, 0.004), 0.0037, col, m["matte_black"], seg=6)
        tm.rod("pencil_tip", (-0.66, -0.47, 0.004), (-0.645, -0.4682, 0.004), 0.0020, col, m["alu"], seg=6)
        tm.rod("knife", (0.90, -0.40, 0.005), (1.03, -0.43, 0.005), 0.0045, col, m["alu"], seg=10)
        e2f.box("knife_blade", (0.03, 0.008, 0.0006), (0.888, -0.3972, 0.005), col, m["steel"], bevel=0).rotation_euler = (0, 0, math.radians(-13))


def build_table(lamp=True, lamp_base=(-0.98, 0.36), lamp_head=(-0.50, 0.02, 0.62), lamp_aim=(0.0, 0.0, 0.05), lamp_power=22.0, lamp_angle=100.0,
                key=0.0, key_from=(-1.7, -1.9, 2.0), key_aim=(0.0, 0.0, 0.4), key_size=0.9, key_color=WARM,
                fill=1.0, rim=1.0, rim_from=(1.5, 1.4, 1.5), rim_aim=None, soft=1.0, practicals=1.0, world=1.0,
                mat_at=None, back=ALL_BACK, front=True):
    """Build the bright modern room and the light oak model table into the current scene, with its lights.

    The room is the DESK set's room seen from a model table: light walls and floor, a window at the left, a low
    white sideboard and two floating shelves on the back wall, a light oak table on slim black steel legs.
    Daylight is the key light and is the same whatever the arguments: the sky-colored ambient world, one big soft
    'window' light from behind the camera's left (DAYLIGHT_AT) and a soft wash on each wall.

    The arguments are the old dark workshop's, kept so every caller still works; each is now an accent on top of
    the daylight. lamp: the adjustable desk lamp (a real spot light inside its head): foot at lamp_base, head at
    lamp_head, pointing at lamp_aim; its light is lamp_power x LAMP_K watts. key: an extra soft light from
    off-frame for tall subjects (key x KEY_K watts). fill / rim / soft: multipliers on the soft top light, the
    cool light from behind and the big panel behind the camera (it is what brass plates reflect). practicals:
    the glow of the LED strips under the wall shelves. world: nudges the ambient light (0 to 2 gives 80% to 120%).
    mat_at = (x, y) puts the pale gray cutting mat there (its top is z = MAT_T). back: which things stand in the
    back row of the table (see ALL_BACK); front: the rule, pencil and knife.
    Returns dict(col, lamp, key, fill, rim, soft, bulbs) as before (lamp = tm.desk_lamp's dict or None; key and
    soft = None when they are 0; bulbs = the LED strips' strength socket), plus daylight (the window light) and
    washes (the three wall lights), for a shot that has to turn the room down."""
    col = e2f.collection("table")
    m = tm.mats()
    scene = bpy.context.scene
    e2f.world(scene, WORLD[0], WORLD[1] * (0.8 + 0.2 * min(2.0, max(0.0, world))))
    # room: light walls and floor, white baseboards, a window at the left of the back wall
    e2f.box("floor", (10, 9, 0.2), (0, 0.6, FLOOR_Z - 0.1), col, m["floor"], bevel=0)
    e2f.box("wall_back", (10, 0.2, 5), (0, WALL_Y + 0.1, 1.2), col, m["wall"], bevel=0)
    e2f.box("baseboard_back", (2 * SIDE_X, 0.014, 0.09), (0, WALL_Y - 0.007, FLOOR_Z + 0.045), col, m["white_coat"], bevel=0.002)
    for sx in (-1, 1):
        e2f.box(f"wall_side{sx}", (0.2, 9, 5), (sx * SIDE_X, 0.6, 1.2), col, m["wall"], bevel=0)
        e2f.box(f"baseboard_side{sx}", (0.014, 9, 0.09), (sx * (SIDE_X - 0.107), 0.6, FLOOR_Z + 0.045), col, m["white_coat"], bevel=0.002)
    _window(col, m)
    led, led_strength = e2f.mat_emission("shelf_led", (1.0, 0.93, 0.82), LED_W * practicals)
    _backdrop(col, m, led)
    # table: a light oak top on a slim black steel frame
    tt, leg = 0.032, 0.045
    lx, ly = TABLE_W / 2 - 0.10, TABLE_D / 2 - 0.09
    e2f.box("table_top", (TABLE_W, TABLE_D, tt), (0, 0, -tt / 2), col, m["table"], bevel=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e2f.box(f"table_leg{sx}{sy}", (leg, leg, -FLOOR_Z - tt), (sx * lx, sy * ly, (FLOOR_Z - tt) / 2), col, m["leg_steel"], bevel=0.002)
        e2f.box(f"table_foot{sx}", (leg, 2 * ly, leg), (sx * lx, 0, FLOOR_Z + leg / 2), col, m["leg_steel"], bevel=0.002)
        e2f.box(f"table_rail{sx}", (leg, 2 * ly, 0.030), (sx * lx, 0, -tt - 0.015), col, m["leg_steel"], bevel=0.002)
    e2f.box("table_stretcher", (2 * lx, 0.020, 0.05), (0, ly, -tt - 0.045), col, m["leg_steel"], bevel=0.002)
    if mat_at:
        e2f.box("cutting_mat", (0.90, 0.60, MAT_T), (mat_at[0], mat_at[1], MAT_T / 2), col, tm.mat_cutting_mat(), bevel=0.0008)
    _dressing(col, m, back or (), front)
    # daylight: always the same
    out = {"col": col, "lamp": None, "key": None, "soft": None}
    out["daylight"] = e2f.area_light("daylight", DAYLIGHT_AT, (0.0, 0.05, 0.25), (2.0, 1.6), DAYLIGHT_W, (1.0, 0.97, 0.93), col)
    out["washes"] = [
        e2f.area_light("wash_back", (0.4, 1.5, 1.9), (0.4, WALL_Y, 1.0), (5.0, 1.0), WASH_W["back"], (1.0, 0.98, 0.95), col),
        e2f.area_light("wash_left", (-1.7, 1.0, 1.9), (-SIDE_X, 1.4, 1.2), (3.0, 1.0), WASH_W["left"], (1.0, 0.98, 0.95), col),
        e2f.area_light("wash_right", (1.7, 1.0, 1.9), (SIDE_X, 1.4, 1.2), (3.0, 1.0), WASH_W["right"], (1.0, 0.98, 0.95), col),
    ]
    # the old lights, as accents
    if lamp:
        out["lamp"] = tm.desk_lamp(col, (lamp_base[0], lamp_base[1], 0.0), lamp_head, lamp_aim, lamp_power * LAMP_K, 1.0, WARM, lamp_angle, name="desk_lamp")
    if key:
        out["key"] = e2f.area_light("key", key_from, key_aim, (key_size, key_size), key * KEY_K, key_color, col)
    out["fill"] = e2f.area_light("fill", (0.0, -0.4, 2.6), (0, 0, 0), (3.0, 2.0), FILL_W * fill, COOL, col)
    out["rim"] = e2f.area_light("rim", rim_from, rim_aim or lamp_aim, (0.7, 0.35), RIM_W * rim, COOL, col)
    if soft:
        out["soft"] = e2f.area_light("soft", (0.4, -3.3, 1.5), (0, 0, 0.3), (3.2, 1.8), SOFT_W * soft, (1.0, 0.96, 0.90), col)
    out["bulbs"] = led_strength
    return out


def camera(name, target, az, dist, height, lens=50, fstop=2.0):
    """An orbit camera focused on `target`. az 90 = straight in front of the table (camera on -Y), bigger az swings
    it to the left; height is above the target."""
    rig = e2f.Rig(name, lens=lens, fstop=fstop)
    rig.cam.data.clip_start = 0.02
    rig.cam.data.clip_end = 60
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- states


def state_hero(gauge=False, split=0.0, clear_nose=False):
    t = build_table(lamp_head=(-0.50, -0.14, 0.50), lamp_aim=(-0.02, -0.14, 0.04), lamp_power=42.0, key=52.0, key_from=(-1.9, -2.1, 1.9), key_aim=(0, 0.05, 0.55),
                    rim=3.2, rim_from=(1.7, 1.5, 1.6), rim_aim=(0, 0.05, 0.6), mat_at=(-0.62, -0.26))
    big = tm.big_rocket(t["col"], (0.0, 0.10, 0.0), 0.9, "NEW GLENN", spin=-28.0, split=split, clear_nose=clear_nose)
    if gauge:
        big["gauge"] = tm.height_gauge(t["col"], (0.36, 0.10, 0.0), 0.9, big["top"], 1.0, 0.36)
    return big


def state_flights():
    t = build_table(lamp_head=(-0.78, -0.06, 0.66), lamp_aim=(-0.25, -0.02, 0.10), lamp_power=34.0, key=24.0, key_from=(-1.1, -1.9, 1.3), key_aim=(0, 0, 0.2),
                    rim=1.6, rim_aim=(0, 0, 0.2), mat_at=(0.05, -0.12), back=("jars", "cup", "rolls", "offcuts"))
    col = t["col"]
    texts = {1: ("FLIGHT 1\nREACHED ORBIT\nBOOSTER LOST", "amber", 0.0), 2: ("FLIGHT 2\nFULL SUCCESS\nLANDED", "green", 0.0), 3: ("FLIGHT 3\nAPRIL 2026\nSAME BOOSTER\nLANDED AGAIN", "amber", 0.0)}
    out = {}
    for n, x in ((1, -0.36), (2, -0.02), (3, 0.32)):
        txt, color, soot = texts[n]
        out[n] = tm.numbered_model(col, n, (x, -0.04, MAT_T), 0.3, txt, color, soot)
    ship = tm.ship_model(col, (0.20, 0.36, 0.0), 0.42, 8.0)
    out["ship"] = ship
    bpy.context.view_layer.update()
    deck = ship["root"].matrix_world @ Vector(ship["deck"])
    s = 0.3 / tm.ROCKET_H
    ring, rh = tm.rocket_ring(col, s, tuple(deck), name="ship_ring")
    out["booster"] = tm.rocket_model(col, (deck.x, deck.y, deck.z + rh), 0.3, "booster", soot=0.7, upper=False)
    return out


def state_crates(strings_on=False):
    if strings_on:
        t = build_table(lamp_head=(-0.55, 0.25, 0.75), lamp_aim=(0.0, 0.0, 0.0), lamp_power=34.0, key=30.0, key_from=(-0.6, -1.2, 2.2), key_aim=(0, -0.1, 0), back=(), front=False)
        col = t["col"]
        coast = tm.coast_model(col, (0.0, 0.18, 0.0), lamp=False)
        line = tm.crate_line(col, (0.0, -0.38, 0.0), 6, (0, 1), 0.33, tag_text=None)
        tm.strings(col, line["tops"], coast["pin_head"], sag=0.004)
        return {"coast": coast, "crates": line}
    t = build_table(lamp_head=(-0.95, -0.25, 0.50), lamp_aim=(-0.52, -0.08, 0.05), lamp_power=18.0, key=9.0, key_from=(-1.4, -1.6, 1.3), key_aim=(-0.3, 0, 0.1),
                    lamp_base=(-1.08, 0.30), rim_aim=(-0.3, 0, 0.1), back=("jars", "cup", "books", "rolls"))
    col = t["col"]
    line = tm.crate_line(col, (0.10, -0.02, 0.0), 6, (0, 1), 0.245, tag_text="AMAZON\n24 LAUNCHES\nBOOKED")
    big = tm.big_rocket(col, (0.55, 0.34, 0.0), 0.9, None, plinth=False)
    return {"crates": line, "big": big}


def state_lander():
    t = build_table(lamp_base=(-0.95, 0.10), lamp_head=(-0.50, -0.10, 0.26), lamp_aim=(0.0, 0.0, 0.11), lamp_power=9.0, lamp_angle=80.0, fill=0.6, rim=1.3, rim_aim=(0, 0, 0.12),
                    soft=0.7, back=("jars", "cup", "rolls"))
    return tm.moon_lander(t["col"], (0.0, 0.0, 0.0), plate_text="NASA\nA MOON LANDER")


def state_coast(pad="lit", second=None, wide_light=False):
    back = ("jars", "cup", "rolls", "offcuts")
    if wide_light:  # the little lamp is out; the bench lamp shows the whole shore
        t = build_table(lamp_base=(-0.95, 0.42), lamp_head=(-0.30, 0.06, 0.55), lamp_aim=(0.12, 0.0, 0.0), lamp_power=13.0, fill=0.9, rim=0.8, rim_aim=(0.14, 0, 0.02), soft=0.5, back=back)
    else:
        t = build_table(lamp=False, fill=1.2, rim=0.9, rim_aim=(0.14, 0, 0.02), soft=0.5, back=back)
    return tm.coast_model(t["col"], (0.0, 0.0, 0.0), pad=pad, second_pad=second, lamp=not wide_light)


def state_florida():
    t = build_table(lamp=False, fill=0.7, rim=1.8, rim_from=(-1.2, 1.3, 1.1), rim_aim=(0, 0, 0), soft=0.0, practicals=0.8)
    return tm.florida_relief(t["col"], (0.0, -0.10, 0.0), 0.70)


def state_desert(scorched=False):
    t = build_table(lamp=False, fill=0.50, rim=0.0, soft=0.0, back=(), practicals=0.6)
    col = t["col"]
    d = tm.desert_diorama(col, (0.0, 0.0, 0.0), scorched=scorched)
    sx, sy, sz = d["stand_xyz"]
    # the low sun: a warm light raking in from the left; the painted sky lights the rest
    d["sun"] = tm.spot("dusk_sun", (sx - 1.25, sy - 0.30, 0.34), (sx, sy, 0.08), 60.0, angle=40, blend=0.6, color=(1.0, 0.48, 0.20), col=col, radius=0.03)
    d["sky_fill"] = e2f.area_light("dusk_sky", (sx + 0.2, sy - 0.5, 1.0), (sx, sy, 0.05), (1.2, 0.8), 2.4, (0.45, 0.55, 1.0), col)
    if scorched:
        d["tag"] = tm.tag(col, "TEXAS:\nIT COST\nA TEST STAND", (sx + 0.205, sy - 0.105, 0.021), 0.125, 0.078, "paper", -16.0, 14.0, name="price_tag")
        tm.string("price_string", (sx + 0.205 - 0.053, sy - 0.118, 0.062), (sx + 0.052, sy - 0.017, 0.10), col, tm.mats()["string"], 0.012, 0.0006)
    return d


def state_dominoes():
    t = build_table(lamp_base=(-1.08, 0.42), lamp_head=(-1.0, 0.05, 0.50), lamp_aim=(-0.72, -0.10, 0.03), lamp_power=14.0, key=40.0, key_from=(-1.9, -1.9, 1.9), key_aim=(0.3, 0, 0.4),
                    rim=1.5, rim_from=(1.8, 1.4, 1.6), rim_aim=(0.5, 0, 0.5), back=("jars", "cup", "books", "chest"), front=False)
    col = t["col"]
    out = {"valve": tm.valve(col, (-1.0, -0.10, 0.0), 1.7, 18.0)}
    out["valve_tag"] = tm.tag_on_stand(col, "ONE VALVE", (-0.93, 0.05, 0.0), 0.17, 0.18, 0.062, "paper", -25.0, 6.0, name="valve_tag")
    row = tm.domino_row(col, (-0.92, -0.10, 0.0), 11, 0.036, 0.40, 0.60)
    out["row"] = row
    out["big"] = tm.big_rocket(col, (-0.92 + row["end"] + 0.22, -0.10, 0.0), 0.9, None, plinth=False)
    return out


def state_props():
    t = build_table(lamp_head=(-0.55, -0.02, 0.50), lamp_aim=(0.0, -0.05, 0.03), lamp_power=18.0, key=16.0, key_from=(-0.8, -1.8, 1.2), key_aim=(0, 0, 0.1), rim_aim=(0, 0, 0.1), mat_at=(0.0, -0.14))
    col = t["col"]
    out = {"markers": [tm.brass_marker(col, n, (-0.30 + i * 0.105, -0.27 + i * 0.012, MAT_T), -6.0 + i * 4) for i, n in enumerate((1, 2, 3, 4))]}
    out["label"] = tm.tent_label(col, "TEST STAND", (0.24, -0.29, MAT_T), 0.11, 0.04, yaw=-8.0)
    out["money"] = tm.money_stack(col, (0.30, 0.02, MAT_T), yaw=14.0)
    out["tokens"] = tm.token_tray(col, (-0.20, 0.05, MAT_T), 12, 2, yaw=6.0)
    return out


def state_bolted():
    t = build_table(lamp_head=(-0.52, -0.30, 0.42), lamp_aim=(0.0, -0.22, 0.02), lamp_power=20.0, key=26.0, key_from=(-1.6, -2.0, 1.7), key_aim=(0, 0, 0.4), rim=2.0, rim_aim=(0, 0.05, 0.5))
    col = t["col"]
    big = tm.big_rocket(col, (0.0, 0.0, 0.0), 0.9, None, plinth=False)
    big["bolts"] = tm.base_bolts(col, (0.0, 0.0, 0.0), 0.174, 4, "NOT A LAUNCH")
    return big


def state_replace():
    t = build_table(lamp_base=(-0.95, 0.42), lamp_head=(-0.30, 0.06, 0.55), lamp_aim=(0.12, 0.0, 0.0), lamp_power=13.0, fill=0.9, rim=0.8, rim_aim=(0.14, 0, 0.02), soft=0.5, back=("jars", "cup", "rolls", "offcuts"))
    col = t["col"]
    coast = tm.coast_model(col, (0.0, 0.0, 0.0), pad=None, pin=False, lamp=False, burn=True)
    px, py, pz = coast["pad_xyz"]
    new = tm.pad_piece(col, (px + 0.012, py - 0.008, pz + 0.055), "new", 6.0, name="new_pad")   # on its way down into the socket
    new["root"].rotation_euler = (math.radians(7), math.radians(-9), math.radians(6))
    old = tm.pad_piece(col, (px - 0.135, py - 0.004, pz + 0.006), "burnt", -18.0, name="old_pad")  # set aside on the land beside it
    old["root"].rotation_euler = (math.radians(3), math.radians(4), math.radians(-18))
    coast.update(new_piece=new, old_piece=old)
    return coast


STATES = {
    "HERO": lambda: state_hero(),
    "GAUGE": lambda: state_hero(gauge=True),
    "SPLIT": lambda: state_hero(split=0.10, clear_nose=True),
    "FLIGHTS": state_flights,
    "CRATES": lambda: state_crates(),
    "STRINGS": lambda: state_crates(True),
    "LANDER": state_lander,
    "COAST": lambda: state_coast("lit"),
    "BURN": lambda: state_coast("burnt", wide_light=True),
    "PAD2016": lambda: state_coast("lit", second="plain", wide_light=True),
    "FLORIDA": state_florida,
    "DESERT": lambda: state_desert(False),
    "SCORCHED": lambda: state_desert(True),
    "DOMINOES": state_dominoes,
    "PROPS": state_props,
    "BOLTED": state_bolted,
    "REPLACE": state_replace,
}

PADX, PADY = tm.coast_pad_xy()
VIEWS = {
    # state: [(camera name, target, az, dist, height above target, lens, fstop)]
    "HERO": [("hero", (0.0, -0.02, 0.30), 96, 4.2, 0.85, 50, 0.6), ("plate", (0.0, -0.13, 0.12), 100, 1.5, 0.34, 50, 2.0)],
    "GAUGE": [("gauge", (0.17, 0.10, 0.95), 86, 1.45, 0.10, 50, 1.4), ("gauge_wide", (0.08, 0.05, 0.47), 94, 3.9, 0.5, 50, 0.7)],
    "SPLIT": [("split", (0.0, 0.10, 0.85), 104, 1.38, 0.05, 50, 1.4), ("bells", (0.0, 0.10, 0.185), 100, 0.60, 0.03, 50, 2.8)],
    "FLIGHTS": [("three", (0.07, -0.04, 0.105), 92, 1.50, 0.26, 50, 2.0), ("ship", (0.20, 0.36, 0.10), 40, 0.85, 0.22, 50, 2.8)],
    "CRATES": [("crates", (-0.44, -0.08, 0.02), 112, 0.92, 0.50, 50, 2.0), ("line", (0.0, 0.0, 0.10), 118, 1.9, 0.45, 50, 2.0)],
    "STRINGS": [("strings", (0.0, -0.08, 0.0), 90, 1.75, 1.75, 35, 4.0)],
    "LANDER": [("lander", (0.04, 0.0, 0.115), 100, 1.0, 0.10, 60, 2.2)],
    "COAST": [("pad", (PADX - 0.012, PADY, 0.045), 78, 0.50, 0.20, 50, 4.0), ("shore", (0.06, -0.02, 0.02), 82, 1.3, 0.56, 40, 2.8)],
    "BURN": [("burn", (PADX - 0.012, PADY, 0.035), 78, 0.55, 0.24, 50, 4.0), ("empty_shore", (0.04, -0.04, 0.0), 84, 1.15, 0.55, 35, 2.8)],
    "PAD2016": [("pad2016", (-0.10, PADY, 0.03), 96, 0.80, 0.34, 50, 2.4)],
    "FLORIDA": [("florida", (0.04, -0.12, 0.0), 90, 0.95, 1.22, 32, 2.8)],
    "DESERT": [("stand", (0.03, -0.085, 0.115), 99, 0.78, 0.035, 40, 2.0), ("wide", (0.0, -0.02, 0.08), 96, 1.35, 0.20, 40, 2.8)],
    "SCORCHED": [("scorched", (0.08, -0.095, 0.075), 99, 0.84, 0.06, 40, 2.2)],
    "DOMINOES": [("dominoes", (-0.20, -0.10, 0.24), 128, 2.1, 0.07, 35, 1.2)],
    "PROPS": [("props", (0.02, -0.22, 0.02), 94, 1.15, 0.50, 50, 2.4)],
    "BOLTED": [("bolted", (0.0, -0.22, 0.03), 96, 0.85, 0.30, 50, 2.4)],
    "REPLACE": [("replace", (PADX - 0.05, PADY - 0.02, 0.035), 84, 0.58, 0.36, 50, 4.0)],
}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "table.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "HERO"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    STATES[STATE]()
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
    if "--stills" in argv:  # render this state's views right away, as <dir>/<state>_<view>.png
        import time
        d = os.path.abspath(argv[argv.index("--stills") + 1])
        scene.render.resolution_percentage = int(argv[argv.index("--scale") + 1]) if "--scale" in argv else 50
        scene.cycles.samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 32
        os.makedirs(d, exist_ok=True)
        for i, v in enumerate(views):
            scene.frame_set(i)
            scene.render.filepath = os.path.join(d, f"{STATE.lower()}_{v[0]}.png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"FRAME {STATE} {v[0]} {time.time() - t0:.1f}s", flush=True)
