"""New Glenn (video 18), set DESK: a bright modern office desk in daylight. Sizes are in meters.

Documents, quotes, dates and forms are shown here as real paper objects (the props are in desk_props.py).

Stills for the set sheet (desktop, Git Bash), one .blend per state, one camera per frame:
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/desk.py -- out/newglenn/desk_hero.blend --state HERO
  "$B" -b out/newglenn/desk_hero.blend -P blender/render.py -- --out out/newglenn/sets/desk_hero --frames 0,1,2,3 --scale 50 --samples 32 --overwrite
All states (a .blend has one frame per view, so give render.py exactly the state's frames):
  for s in HERO:0,1,2,3 MONTHS:0 PLANNER:0 QUOTE:0,1 FOLDER:0 REPORT:0,1 CHECK:0 TIMELINE:0 STRIPS:0 DIAGNOSIS:0 PROPS:0,1 BOARD:0,1 TRAYS:0; do
    l=$(echo ${s%%:*} | tr A-Z a-z)
    "$B" -b --factory-startup -P blender/newglenn/desk.py -- out/newglenn/desk_$l.blend --state ${s%%:*}
    "$B" -b out/newglenn/desk_$l.blend -P blender/render.py -- --out out/newglenn/sets/desk_$l --frames ${s##*:} --scale 50 --samples 32 --overwrite
  done
The tiled sheet (20 stills, 3 columns, 1920 px wide; the last tile stays black):
  cd out/newglenn/sets && ffmpeg -y -i desk_hero/f_0000.png -i desk_hero/f_0001.png -i desk_quote/f_0000.png \
    -i desk_folder/f_0000.png -i desk_report/f_0000.png -i desk_check/f_0000.png -i desk_hero/f_0002.png \
    -i desk_timeline/f_0000.png -i desk_diagnosis/f_0000.png -i desk_report/f_0001.png -i desk_quote/f_0001.png \
    -i desk_trays/f_0000.png -i desk_hero/f_0003.png -i desk_months/f_0000.png -i desk_planner/f_0000.png \
    -i desk_strips/f_0000.png -i desk_board/f_0000.png -i desk_board/f_0001.png -i desk_props/f_0000.png \
    -i desk_props/f_0001.png -filter_complex \
    "[0][1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19]concat=n=20:v=1,scale=640:360,tile=3x7" \
    -frames:v 1 -update 1 desk_sheet.png

States (frames = views):
  HERO       0 hero, 1 calendar (May 2026: pin on 22, ring on 28), 2 planner (red string June 1 to December 31),
             3 shelf of binders with one empty slot
  MONTHS     0 the other calendar pages on the wall: June 2026 (pin on 1), December 2026 (31 ringed), January 2027
             (with a pinned NOT PUBLIC tag)
  PLANNER    0 the planner close: pins on June 1 and August 5 and a pen bracket between them
  QUOTE      0 quote card with its source line, 1 the empty tray with the amber tag
  FOLDER     0 the POST-MORTEM folder, five tabbed sections fanned
  REPORT     0 the report cover with the empty number box and the amber NOT PUBLIC tag, 1 the tag close
  CHECK      0 the nine-box checklist beside the stamped ACCEPTED letter
  TIMELINE   0 the paper strip across the desk
  STRIPS     0 two strips one above the other, the longer one with a pen bracket and its label
  DIAGNOSIS  0 the clipboard form and marker 1
  PROPS      0 the globe with its two rings and the satellite, 1 the ruler, the glass of water, a photo print
  BOARD      0 the pin board on the wall, 1 the plan drawing of the pad unrolled on the desk
  TRAYS      0 two trays (CLOSED with the letter, and an empty one) and numbered markers 1-4

The sequence builds import build_desk() and the prop functions:
  import desk, desk_props as dp
  D = desk.build_desk(None, calendar=dict(month="JUNE", year=2026, pins=(1,)))   # the room, nothing on the desk
  card = dp.quote_card("...", "...").at(0.0, -0.12, D["top"] + 0.0004, turn=3)
Room axes: X along the desk (it is 1.8 m wide, centered on 0), +Y toward the wall, Z up. The cameras stand on the
-Y side. D["top"] is the work surface: the bare oak, or the gray felt desk mat with blotter=True. A scene that uses the
set also needs desk.daylight_world(scene): the ambient half of the daylight.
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
import desk_props as dp  # noqa: E402
from desk_props import Ink, P, emp, mat, put, slab, tube, vlathe  # noqa: E402

DESK_Z = 0.76                 # top of the desk
DESK_W, DESK_D = 1.80, 0.86
WALL_Y = 0.47                 # the wall behind the desk
BLOTTER = (0.90, 0.54, -0.12)  # the felt desk mat: width, depth, center y
TOP = DESK_Z + 0.003          # top of the desk mat
CAL_AT = (0.58, 1.44)         # wall calendar (x, z of its middle)
PLAN_AT = (-0.26, 1.46)       # year planner / pin board
SHELF_AT = (1.36, 1.22)       # binder shelf (x of its middle, z of its top surface)
LAMP_BASE = (-0.72, 0.30)
LAMP_HEAD = (-0.46, 0.07, 0.37)  # middle of the light bar: x, y, height above the desk
DAYLIGHT_AT = (-2.3, -1.9, 2.0)  # the big soft light that stands in for a second window, behind the camera's left
WORLD = ((0.80, 0.86, 0.95), 0.14)   # sky-colored ambient light (color, strength); see daylight_world()


def stand_in(name="pad_night", frame=0):
    """The picture on a photo print: a still of one of the sets, kept in blender/newglenn/photos/ so that it
    travels with the scripts (a rented pod gets only blender/). A new one is copied there from
    out/newglenn/sets/<name>/f_<frame>.png. dp.mat_photo() stops the build if the file is missing."""
    return os.path.join(HERE, "photos", f"{name}_f_{frame:04d}.png")


def daylight_world(scene):
    """The ambient half of the daylight (the other half is the 'window' light build_desk() makes). Every scene
    that uses this set needs it: without it the room is lit from one side only and goes dark."""
    return e2f.world(scene, *WORLD)


# ----------------------------------------------------------------------------- the room


def desk_lamp(col, power):
    """A slim LED task lamp: a round base, a thin post, and a flat arm whose end is the light bar. It is only an
    accent; daylight is the key light."""
    root = emp("lamp", None, (LAMP_BASE[0], LAMP_BASE[1], DESK_Z))
    black = mat("matte_black")
    vlathe("lamp_base", [(0.0, 0.0), (0.0, 0.074), (0.007, 0.074), (0.010, 0.070), (0.010, 0.0)], 48, [black], parent=root)
    H = LAMP_HEAD[2]
    dx, dy = LAMP_HEAD[0] - LAMP_BASE[0], LAMP_HEAD[1] - LAMP_BASE[1]
    reach = math.hypot(dx, dy)
    tube("lamp_post", [(0, 0, 0.008), (0, 0, H + 0.004)], 0.0055, black, root, smooth=False)
    arm = emp("lamp_arm", root, (0, 0, 0), (0, 0, math.atan2(dy, dx)))
    e2f.box("lamp_arm_bar", (reach - 0.13, 0.012, 0.010), ((reach - 0.13) / 2 - 0.01, 0, H), col, black, bevel=0.002).parent = arm
    e2f.box("lamp_head", (0.30, 0.040, 0.010), (reach, 0, H), col, black, bevel=0.003).parent = arm
    glow, _ = e2f.mat_emission("lamp_led", (1.0, 0.90, 0.76), 6.0)
    e2f.box("lamp_led", (0.27, 0.024, 0.0010), (reach, 0, H - 0.0052), col, glow, bevel=0).parent = arm
    li = bpy.data.lights.new("lamp_light", "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = 0.27, 0.024
    li.energy = power
    li.color = (1.0, 0.90, 0.76)
    lo = e2f.link(bpy.data.objects.new("lamp_light", li), col)
    put(lo, arm, (reach, 0, H - 0.008))
    return root, li


def hard_hat(x, y, turn=0.0):
    root = emp("hard_hat", None, (x, y, DESK_Z), (0, 0, math.radians(turn)))
    white = dp.mat_mottled("hat_white", (0.66, 0.66, 0.63), rough=0.38, scale=30.0, contrast=0.08, bump=0.02)
    prof = [(0.0, 0.0), (0.0, 0.128), (0.005, 0.131), (0.010, 0.113)] + [(0.010 + 0.120 * math.sin(math.radians(a)), 0.113 * math.cos(math.radians(a)) ** 0.85) for a in range(8, 91, 8)] + [(0.130, 0.0)]
    vlathe("hard_hat_shell", prof, 64, [white], parent=root)
    for yy in (-0.036, 0.0, 0.036):
        k = math.sqrt(1 - (yy / 0.113) ** 2)
        pts = [(0.113 * k * math.sin(math.radians(a)), yy, 0.010 + 0.120 * k * math.cos(math.radians(a)) ** 0.9) for a in range(-80, 81, 16)]
        tube("hard_hat_rib", pts, 0.0055, white, root)
    root.scale = (1.14, 1.0, 1.0)
    return root


def notebook(x, y, turn=0.0):
    root = emp("notebook", None, (x, y, DESK_Z), (0, 0, math.radians(turn)))
    cover = dp.mat_mottled("notebook_cover", (0.085, 0.095, 0.110), rough=0.7, scale=1800.0, contrast=0.2, bump=0.15)
    slab("notebook_back", 0.135, 0.210, 0.0018, cover, root, bevel=0.0006)
    slab("notebook_pages", 0.129, 0.204, 0.012, mat("paper"), root, -0.002, 0, 0.0018)
    slab("notebook_front", 0.135, 0.210, 0.0018, cover, root, 0, 0, 0.0138, bevel=0.0006)
    slab("notebook_band", 0.008, 0.212, 0.0164, mat("rubber"), root, 0.046, 0, 0.0)
    return root


def mug(x, y, turn=0.0):
    """A white ceramic mug of coffee."""
    root = emp("mug", None, (x, y, DESK_Z), (0, 0, math.radians(turn)))
    white = e2f.mat_plain("mug_ceramic", (0.66, 0.65, 0.63), rough=0.28, **{"Coat Weight": 0.4})
    vlathe("mug_body", [(0.0, 0.0), (0.0, 0.036), (0.004, 0.041), (0.092, 0.041), (0.095, 0.0395), (0.092, 0.0375), (0.008, 0.0365), (0.008, 0.0)], 48, [white], parent=root)
    Ink().disc(0, 0, 0.0372, 32).build("mug_coffee", e2f.mat_plain("coffee", (0.030, 0.014, 0.007), rough=0.08), root, 0.078)
    tube("mug_handle", [(0.038, 0, 0.078), (0.060, 0, 0.074), (0.068, 0, 0.048), (0.060, 0, 0.024), (0.038, 0, 0.020)], 0.0052, white, root)
    return root


def pen_cup(x, y):
    root = emp("pen_cup", None, (x, y, DESK_Z))
    gray = dp.mat_mottled("cup_concrete", (0.30, 0.31, 0.32), rough=0.8, scale=500.0, contrast=0.15, bump=0.08)
    vlathe("pen_cup_body", [(0.0, 0.0), (0.0, 0.040), (0.100, 0.040), (0.100, 0.037), (0.004, 0.037), (0.004, 0.0)], 32, [gray], parent=root)
    for i, (a, lean, m) in enumerate([(20, 0.022, "enamel"), (140, 0.026, "alu"), (250, 0.02, "pin_red"), (320, 0.028, "white_coat")]):
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube(f"pen_cup_pen_{i}", [(-dx * 0.012, -dy * 0.012, 0.006), (dx * lean, dy * lean, 0.150 + 0.01 * i)], 0.0038, mat(m), root, smooth=False)
    return root


def file_stack(x, y, turn=0.0):
    """A small stack of light folders."""
    root = emp("file_stack", None, (x, y, DESK_Z), (0, 0, math.radians(turn)))
    gray = dp.mat_paper("folder_gray", (0.50, 0.51, 0.52), rough=0.8)
    z = 0.0
    for i, (m, t, a) in enumerate([(gray, 0.010, 3), (mat("blue_paper"), 0.006, -4), (mat("manila"), 0.012, 2), (mat("paper"), 0.004, -7)]):
        slab(f"file_stack_{i}", 0.30, 0.235, t, m, root, 0.004 * i, 0.003 * i, z, bevel=0.0008, turn=a)
        z += t + 0.0004
    return root


def laptop(x, y, turn=0.0):
    """A closed aluminum laptop."""
    root = emp("laptop", None, (x, y, DESK_Z), (0, 0, math.radians(turn)))
    alu = mat("alu")
    dp.plate("laptop_base", dp.rounded(0.312, 0.221, 0.012), 0.0085, alu, root, z=0.0012, bevel=0.0015)
    dp.plate("laptop_gap", dp.rounded(0.306, 0.215, 0.011), 0.0010, mat("matte_black"), root, z=0.0093)
    dp.plate("laptop_lid", dp.rounded(0.312, 0.221, 0.012), 0.0050, alu, root, z=0.0101, bevel=0.0015)
    return root


def plant(x, y, seed=3):
    """A small plant with upright leaves in a white pot."""
    import random
    rnd = random.Random(seed)
    root = emp("plant", None, (x, y, DESK_Z))
    pot = e2f.mat_plain("pot_white", (0.66, 0.66, 0.64), rough=0.42)
    vlathe("plant_pot", [(0.0, 0.0), (0.0, 0.040), (0.004, 0.043), (0.090, 0.052), (0.090, 0.047), (0.078, 0.0465), (0.078, 0.0)], 48, [pot], parent=root)
    Ink().disc(0, 0, 0.0468, 32).build("plant_soil", dp.mat_mottled("soil", (0.035, 0.025, 0.018), rough=0.95, scale=400.0, contrast=0.5, bump=0.6), root, 0.0785)
    leaf = dp.mat_mottled("leaf", (0.050, 0.170, 0.060), rough=0.42, scale=45.0, contrast=0.35, bump=0.03)
    for i in range(11):
        a = math.radians(i * 137.5)
        rad = 0.006 + 0.0030 * i
        h, wl, lean = rnd.uniform(0.13, 0.25) * (1.0 - 0.03 * i), rnd.uniform(0.024, 0.034), 4.0 + 2.6 * i + rnd.uniform(-3, 3)
        outline = [(-wl * 0.30, 0.0), (-wl * 0.50, h * 0.30), (-wl * 0.42, h * 0.70), (-wl * 0.16, h * 0.94), (0.0, h),
                   (wl * 0.16, h * 0.94), (wl * 0.42, h * 0.70), (wl * 0.50, h * 0.30), (wl * 0.30, 0.0)]
        e = emp(f"plant_leaf_{i}", root, (rad * math.cos(a), rad * math.sin(a), 0.076), (math.radians(90 - lean), 0, a - math.pi / 2))
        dp.plate(f"plant_blade_{i}", outline, 0.0012, leaf, e)
    return root


def window(col, x0=-1.98, x1=-1.14, z0=0.92, z1=2.20):
    """A window on the back wall at the left edge of the frame: bright sky outside, a white frame, a roller blind
    drawn a quarter of the way down."""
    frame = e2f.mat_plain("window_frame", (0.66, 0.66, 0.65), rough=0.45)
    sky, _ = e2f.mat_emission("window_sky", (0.80, 0.88, 1.0), 5.0)
    y = WALL_Y
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    e2f.box("window_sky", (w, 0.002, h), (cx, y - 0.003, cz), col, sky, bevel=0)
    e2f.box("window_pane", (w, 0.004, h), (cx, y - 0.014, cz), col, mat("glass"), bevel=0)
    f = 0.045
    for name, size, loc in [("l", (f, 0.06, h + 2 * f), (x0 - f / 2, y - 0.02, cz)), ("r", (f, 0.06, h + 2 * f), (x1 + f / 2, y - 0.02, cz)),
                            ("t", (w, 0.06, f), (cx, y - 0.02, z1 + f / 2)), ("b", (w + 2 * f + 0.04, 0.11, 0.03), (cx, y - 0.04, z0 - 0.015)),
                            ("m", (0.024, 0.03, h), (cx, y - 0.02, cz))]:
        e2f.box("window_" + name, size, loc, col, frame, bevel=0.002)
    blind = e2f.mat_plain("blind", (0.68, 0.68, 0.66), rough=0.8)
    e2f.box("blind_fabric", (w - 0.008, 0.002, h * 0.26), (cx, y - 0.036, z1 - h * 0.13), col, blind, bevel=0)
    e2f.box("blind_bar", (w - 0.008, 0.012, 0.016), (cx, y - 0.036, z1 - h * 0.26), col, frame, bevel=0.002)


def build_desk(state="HERO", calendar=None, planner=None, board=False, shelf=None, blotter=False, dressing="full", mug_at=(-0.44, 0.10), lamp=0.8,
               daylight=240.0, wash=None, moon=None):
    """Build the room, the desk, the lamp and the wall into the current scene; if `state` names a layout, dress
    the desk for it. The room is a bright modern office in daylight: light walls, a light oak desk on slim black
    steel legs, a window at the left. Call daylight_world(scene) as well (the ambient half of the light).
    Returns a dict: col, top (work surface z), desk_z, wall_y, lights {name: light datablock}, and the wall props
    (calendar, planner, board, shelf).

    calendar / planner / shelf: dicts of options for dp.wall_calendar / dp.year_planner / dp.binder_shelf, or
    False to leave them off (the default calendar is May 2026 with the pin on 22 and the ring on 28; the default
    planner has the red string from June 1 to December 31). board=True hangs the pin board where the planner
    is. blotter=True lays a gray felt desk mat under the work area (D["top"] is then the mat). dressing: 'full', 'back' (only
    the row at the back of the desk, for shots that need the whole top) or 'none'. mug_at: where the coffee mug
    stands (put it just behind a document so the shot has something out of focus behind the paper). daylight:
    watts of the big soft key light (D["lights"]["window"]); lamp: watts of the LED task lamp. wash: {name: watts}
    for extra soft spots on the wall props ('calendar', 'planner', 'shelf') and a fill from the camera side
    ('front'); all are off by default, daylight does the work. moon: old name of `daylight`, still accepted."""
    if moon is not None:
        daylight = moon
    dp.reset_materials()
    col = e2f.collection("desk")
    dp.use_collection(col)
    D = {"col": col, "top": TOP if blotter else DESK_Z, "desk_z": DESK_Z, "wall_y": WALL_Y - 0.001, "lights": {}}

    # floor, wall, desk
    wall = dp.mat_mottled("wall", (0.46, 0.46, 0.445), rough=0.88, scale=160.0, contrast=0.035, bump=0.04)
    floor = dp.mat_mottled("floor", (0.40, 0.40, 0.385), rough=0.55, scale=14.0, contrast=0.10, bump=0.02)
    white = mat("white_coat")
    e2f.box("floor", (7.0, 6.0, 0.1), (0, -2.0, -0.05), col, floor, bevel=0)
    e2f.box("wall", (7.0, 0.1, 3.2), (0, WALL_Y + 0.05, 1.6), col, wall, bevel=0)
    e2f.box("baseboard", (7.0, 0.014, 0.09), (0, WALL_Y - 0.007, 0.045), col, white, bevel=0.002)
    oak = dp.mat_wood("desk_oak", (0.56, 0.42, 0.27), (0.42, 0.30, 0.18), scale=1.0, coat=0.0, rough=0.55)
    steel = e2f.mat_plain("desk_steel", (0.016, 0.016, 0.018), rough=0.5)
    tt = 0.028
    e2f.box("desk_top", (DESK_W, DESK_D, tt), (0, 0, DESK_Z - tt / 2), col, oak, bevel=0.003)
    leg, ly = 0.036, DESK_D / 2 - 0.07
    for sx in (-1, 1):
        lx = sx * (DESK_W / 2 - 0.10)
        for sy in (-1, 1):
            e2f.box(f"desk_leg_{sx}_{sy}", (leg, leg, DESK_Z - tt), (lx, sy * ly, (DESK_Z - tt) / 2), col, steel, bevel=0.002)
        e2f.box(f"desk_foot_{sx}", (leg, 2 * ly, leg), (lx, 0, leg / 2), col, steel, bevel=0.002)
        e2f.box(f"desk_rail_{sx}", (leg, 2 * ly, 0.028), (lx, 0, DESK_Z - tt - 0.014), col, steel, bevel=0.002)
    e2f.box("desk_stretcher", (DESK_W - 0.20, 0.018, 0.05), (0, ly, DESK_Z - tt - 0.045), col, steel, bevel=0.002)
    if blotter:
        bw, bd, by = BLOTTER
        felt = dp.mat_mottled("desk_mat", (0.35, 0.36, 0.37), rough=0.95, scale=2600.0, contrast=0.14, bump=0.25)
        b = dp.plate("blotter", dp.rounded(bw, bd, 0.016), 0.003, felt, None, z=DESK_Z)
        b.location = (0, by, DESK_Z)

    # light: daylight from a big window behind the camera's left (the key), the LED lamp (an accent), and
    # optional extras that are off unless a shot asks for them
    lamp_root, lamp_light = desk_lamp(col, lamp)
    D["lamp"], D["lights"]["lamp"] = lamp_root, lamp_light
    window(col)
    key = e2f.area_light("daylight", DAYLIGHT_AT, (0.0, 0.05, DESK_Z + 0.25), (2.0, 1.6), daylight, (1.0, 0.97, 0.93), col)
    D["lights"]["window"] = key.data
    W = {"calendar": 0.0, "planner": 0.0, "shelf": 0.0, "front": 0.0}
    W.update(wash or {})
    for name, (x, z), cone in (("calendar", CAL_AT, 44), ("planner", PLAN_AT, 62), ("shelf", (SHELF_AT[0] - 0.1, SHELF_AT[1] + 0.16), 54)):
        li = bpy.data.lights.new("wash_" + name, "SPOT")      # a soft pool on a wall prop, from up and to the left
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = W[name], (1.0, 0.97, 0.93), math.radians(cone), 1.0, 0.08
        lo = e2f.link(bpy.data.objects.new("wash_" + name, li), col)
        lo.location = (x - 0.60, WALL_Y - 1.15, z + 0.70)
        lo.rotation_euler = (Vector((x, WALL_Y, z)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        D["lights"][name] = li
    li = e2f.area_light("wash_front", (0.8, -2.4, 1.9), (0.0, 0.0, DESK_Z), (1.4, 1.0), W["front"], (1.0, 0.98, 0.95), col)
    D["lights"]["front"] = li.data

    # the wall
    wy = D["wall_y"]
    if calendar is not False:
        opts = calendar or dict(month="MAY", year=2026, pins=(22,), rings=(28,), counted=(23, 24, 25, 26, 27, 28))
        D["calendar"] = dp.wall_calendar(**opts).on_wall(CAL_AT[0], CAL_AT[1], wy, roll=-0.8)
    if board:
        pics = [stand_in("pad_night", 0), stand_in("pad_after", 0), stand_in("pad_night", 2), stand_in("pad_after", 1)]
        D["board"] = dp.evidence_board(pics).on_wall(PLAN_AT[0], PLAN_AT[1], wy)
    elif planner is not False:
        opts = dict(year=2026, pins=((6, 1), (12, 31)), string=((6, 1), (12, 31)))
        opts.update(planner or {})
        D["planner"] = dp.year_planner(**opts).on_wall(PLAN_AT[0], PLAN_AT[1], wy, roll=0.4)
    if shelf is not False:
        opts = dict(n=9, empty=5)
        opts.update(shelf or {})
        D["shelf"] = dp.binder_shelf(**opts)
        D["shelf"].root.location = (SHELF_AT[0], WALL_Y, SHELF_AT[1])

    # sparse, out-of-focus dressing; the middle of the desk stays free for the shot's own props
    if dressing in ("full", "back"):
        plant(-0.42, 0.31)
        laptop(-0.13, 0.26, turn=2)
        file_stack(0.25, 0.29, turn=3)
        pen_cup(0.50, 0.33)
        hard_hat(0.68, 0.18, turn=-150)
        mug(mug_at[0], mug_at[1], turn=200 if mug_at[0] < 0 else -35)
    if dressing == "full":
        notebook(0.62, -0.22, turn=-10)
        pn = dp.pen("pen_dressing")
        pn.root.location = (0.50, -0.20, DESK_Z)
        pn.root.rotation_euler = (0, 0, math.radians(104))
    if state in LAYOUTS:
        LAYOUTS[state](D)
    return D


# ----------------------------------------------------------------------------- layouts (what lies on the desk)

Q_FLY = "\u201cWe will fly again before the end of this year.\u201d"
Q_EARLY = "\u201ctoo early to know the root cause\u201d"
Q_REBUILD = "\u201crebuild whatever needs rebuilding\u201d"


def layout_hero(D):
    z = D["top"]
    D["folder"] = dp.folder("POST-MORTEM").at(0.0, -0.14, z + 0.0004, turn=-4)
    D["photo"] = dp.photo_print(stand_in("pad_night", 0), w=0.17).at(0.30, -0.24, z + 0.0004, turn=-14)


def layout_quote(D):
    z = D["top"]
    D["card_3"] = dp.quote_card(Q_REBUILD, "JEFF BEZOS").at(-0.235, -0.03, z + 0.0004, turn=7)
    D["card_2"] = dp.quote_card(Q_EARLY, "JEFF BEZOS").at(0.05, 0.055, z + 0.0010, turn=-5)
    D["card"] = dp.quote_card(Q_FLY, "THE COMPANY\u2019S CEO, JUNE 1").at(-0.03, -0.10, z + 0.0016, turn=2)
    tray = dp.paper_tray().at(0.27, -0.10, z, turn=-6)
    tag = dp.amber_tag("NOT PUBLIC", attach="clip")
    tag.root.parent = tray.root
    tag.root.location = (0.068, -0.335 / 2 - 0.020, 0.0145)
    tag.root.rotation_euler = (math.radians(31), 0, math.radians(4))
    D["tray"], D["tag"] = tray, tag


def layout_folder(D):
    z = D["top"]
    D["folder"] = dp.folder("POST-MORTEM", tabs=5, fan=1.0).at(0.0, -0.17, z + 0.0004, turn=-3)
    pn = dp.pen()
    pn.at(0.27, -0.20, z, turn=75)


def layout_report(D):
    z = D["top"]
    rep = dp.report_cover().at(-0.03, -0.12, z + 0.0004, turn=3)
    tag = dp.amber_tag("NOT PUBLIC", attach="clip")
    tag.root.parent = rep.root
    tag.root.location = (0.072, 0.100, rep["top"] + 0.0006)
    tag.root.rotation_euler = (0, 0, math.radians(-14))
    D["report"], D["tag"] = rep, tag
    D["sheet"] = dp.document_sheet(seed=8).at(-0.30, -0.02, z + 0.0002, turn=11)


def layout_check(D):
    z = D["top"]
    D["checklist"] = dp.checklist("9 CORRECTIVE ACTIONS", n=9, ticked=(0, 1, 2, 3, 4, 5)).at(-0.122, -0.12, z + 0.0004, turn=2)
    D["letter"] = dp.document_sheet(stamp_text="ACCEPTED", signature=True).at(0.118, -0.115, z + 0.0008, turn=-3)
    pn = dp.pen()
    pn.at(-0.29, -0.20, z, turn=100)


def layout_timeline(D):
    z = D["top"]
    D["strip"] = dp.timeline_strip([(0.40, "PROMISED READY: 2017"), (0.68, "FIRST FLIGHT: JANUARY 2024")], length=1.2, size=0.016).at(0.0, -0.12, z + 0.0004, turn=1.5)


def layout_strips(D):
    """Two strips, one above the other; the longer one is bracketed."""
    z = D["top"]
    D["strip_short"] = dp.timeline_strip([], length=0.52, roll=False, name="strip_short").at(-0.14, 0.02, z + 0.0004, turn=-1.0)
    D["strip"] = dp.timeline_strip([(0.22, "SEPT 2016"), (0.80, "DEC 2017")], length=0.80, roll=False, bracket=(0.22, 0.80, "ABOUT 15 MONTHS"), size=0.016).at(0.0, -0.13, z + 0.0004, turn=1.0)


def layout_diagnosis(D):
    z = D["top"]
    D["clipboard"] = dp.clipboard("DIAGNOSIS").at(-0.03, -0.13, z + 0.0004, turn=-3)
    D["marker"] = dp.brass_marker(1).at(0.15, -0.07, z, turn=-8)
    pn = dp.pen()
    pn.at(0.17, -0.20, z, turn=62)


def layout_props(D):
    z = D["top"]
    D["globe"] = dp.desk_globe().at(0.24, 0.02, z, turn=25)
    D["ruler"] = dp.ruler().at(0.0, -0.27, z, turn=2)
    D["glass"] = dp.water_glass().at(-0.20, -0.04, z)
    D["photo"] = dp.photo_print(stand_in("pad_after", 0), w=0.16).at(0.02, -0.14, z + 0.0004, turn=-9)
    D["tag"] = dp.amber_tag("NOT PUBLIC", attach="string").at(-0.25, -0.20, z + 0.0004, turn=8)


def layout_board(D):
    z = D["top"]
    D["plan"] = dp.plan_drawing().at(0.0, -0.11, z + 0.0004, turn=0.8)
    D["marker"] = dp.brass_marker(2).at(-0.36, -0.30, z + 0.0008, turn=14)


def layout_trays(D):
    z = D["top"]
    closed = dp.paper_tray("CLOSED", sheets=6).at(-0.15, -0.06, z, turn=3)
    letter = dp.document_sheet(stamp_text="ACCEPTED", signature=True)
    letter.root.parent = closed.root
    letter.root.location = (0.0, 0.004, closed["floor"] + 0.0004)
    letter.root.rotation_euler = (0, 0, math.radians(-2))
    D["tray_closed"], D["letter"] = closed, letter
    D["tray_empty"] = dp.paper_tray().at(0.14, -0.065, z, turn=-2)
    D["markers"] = [dp.brass_marker(n).at(-0.13 + 0.085 * i, -0.305 - 0.004 * (i % 2), z, turn=(-6, 4, -3, 7)[i]) for i, n in enumerate((1, 2, 3, 4))]


def layout_months(D):
    """The other calendar pages the storyboard needs, side by side (January 2027 hangs in the calendar's place)."""
    wy = D["wall_y"]
    D["june"] = dp.wall_calendar("JUNE", 2026, pins=(1,), name="cal_june").on_wall(CAL_AT[0] - 1.0, CAL_AT[1], wy, roll=0.7)
    D["december"] = dp.wall_calendar("DECEMBER", 2026, rings=(31,), name="cal_december").on_wall(CAL_AT[0] - 0.5, CAL_AT[1], wy, roll=-0.4)
    jan = D["calendar"]
    tag = dp.amber_tag("NOT PUBLIC", attach="pin")
    tag.root.parent = jan.root
    x, y = jan["cell"](13)
    tag.root.location = (x, y, jan["top"] + 0.0006)
    tag.root.rotation_euler = (0, 0, math.radians(-7))
    D["tag"] = tag
    D["folder"] = dp.folder("POST-MORTEM").at(0.0, -0.14, D["top"] + 0.0004, turn=-4)


LAYOUTS = {"MONTHS": layout_months, "HERO": layout_hero, "QUOTE": layout_quote, "FOLDER": layout_folder, "REPORT": layout_report, "CHECK": layout_check, "TIMELINE": layout_timeline, "STRIPS": layout_strips,
           "DIAGNOSIS": layout_diagnosis, "PROPS": layout_props, "BOARD": layout_board, "TRAYS": layout_trays}


# ----------------------------------------------------------------------------- cameras


def camera(name, target, az, dist, height, lens=50, fstop=None, shift=0.0):
    """An orbit camera (see e2f.Rig): az 90 looks straight at the wall. `shift` moves the picture up or down in the
    frame without tilting the camera: a negative value lifts the subject (the captions own the bottom fifth)."""
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8)
    rig.cam.data.clip_start = 0.03
    rig.cam.data.clip_end = 60
    rig.cam.data.dof.use_dof = fstop is not None
    rig.cam.data.shift_y = shift
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- stills sheet

Z = DESK_Z
VIEWS = {
    # state: (build options, [(camera name, target, az, dist, height, lens, fstop, shift, {light: watts})])
    "HERO": (dict(), [
        ("hero", (-0.02, 0.05, 1.03), 96, 2.15, 0.72, 32, 5.6, 0.0, {}),
        ("calendar", (CAL_AT[0] - 0.03, WALL_Y, CAL_AT[1] - 0.015), 82, 1.34, 0.0, 50, 4.0, 0.0, {}),
        ("planner", (PLAN_AT[0] + 0.08, WALL_Y, PLAN_AT[1] - 0.085), 95, 2.0, 0.0, 50, 5.6, 0.0, {}),
        ("shelf", (SHELF_AT[0] - 0.05, WALL_Y - 0.12, SHELF_AT[1] + 0.13), 80, 1.25, 0.10, 50, 4.0, -0.04, {}),
    ]),
    "MONTHS": (dict(calendar=dict(month="JANUARY", year=2027), planner=False), [
        ("months", (CAL_AT[0] - 0.50, WALL_Y, CAL_AT[1] - 0.06), 92, 2.25, 0.0, 50, 5.6, 0.0, {}),
    ]),
    "PLANNER": (dict(planner=dict(pins=((6, 1), (8, 5)), string=None, bracket=((6, 1), (8, 5)))), [
        ("bracket", (PLAN_AT[0] + 0.10, WALL_Y, PLAN_AT[1] + 0.15), 88, 1.05, 0.0, 50, 4.0, 0.0, {}),
    ]),
    "QUOTE": (dict(mug_at=(-0.17, 0.09)), [
        ("quote", (-0.03, -0.10, Z), 84, 0.505, 0.424, 60, 5.6, -0.03, {}),
        ("tray_tag", (0.27, -0.235, Z + 0.02), 99, 0.42, 0.34, 50, 6.3, -0.06, {}),
    ]),
    "FOLDER": (dict(), [
        ("folder", (0.0, -0.08, Z), 92, 0.60, 0.62, 50, 6.3, -0.04, {}),
    ]),
    "REPORT": (dict(mug_at=(0.17, 0.08)), [
        ("report", (0.0, -0.09, Z), 88, 0.60, 0.50, 55, 5.6, -0.03, {}),
        ("tag", (0.037, -0.016, Z + 0.008), 80, 0.22, 0.20, 60, 5.6, -0.06, {}),
    ]),
    "CHECK": (dict(mug_at=(0.20, 0.10)), [
        ("checklist", (0.0, -0.10, Z), 91, 0.62, 0.60, 50, 6.3, -0.03, {}),
    ]),
    "TIMELINE": (dict(dressing="back"), [
        ("strip", (0.02, -0.10, Z), 108, 0.55, 0.43, 40, 5.6, -0.04, {}),
    ]),
    "STRIPS": (dict(mug_at=(0.30, 0.12)), [
        ("strips", (0.0, -0.07, Z), 90, 0.72, 0.62, 45, 6.3, -0.04, {}),
    ]),
    "DIAGNOSIS": (dict(mug_at=(0.19, 0.09)), [
        ("clipboard", (0.03, -0.10, Z), 85, 0.58, 0.49, 55, 5.6, -0.03, {}),
    ]),
    "PROPS": (dict(), [
        ("globe", (0.24, 0.02, Z + 0.150), 96, 0.90, 0.22, 60, 4.0, -0.04, {}),
        ("ruler", (-0.04, -0.17, Z), 84, 0.66, 0.50, 40, 6.3, -0.05, {}),
    ]),
    "BOARD": (dict(board=True, dressing="back"), [
        ("board", (PLAN_AT[0], WALL_Y, PLAN_AT[1] - 0.09), 95, 2.2, 0.0, 50, 5.6, 0.0, {}),
        ("plan", (0.0, -0.08, Z), 92, 0.80, 0.80, 40, 8.0, -0.08, {}),
    ]),
    "TRAYS": (dict(), [
        ("trays", (0.0, -0.11, Z + 0.01), 92, 0.69, 0.58, 45, 8.0, -0.04, {}),
    ]),
}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "desk.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "HERO"
    opts, views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    daylight_world(scene)
    D = build_desk(STATE, **opts)
    base = {k: li.energy for k, li in D["lights"].items()}
    for i, (name, target, az, dist, height, lens, fstop, shift, lights) in enumerate(views):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop, shift)
        e2f.cut_to(scene, rig, i)
        for k, li in D["lights"].items():       # a view may turn a light up or down (a close-up of the wall)
            e2f.key(li, "energy", i, lights.get(k, base[k]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
