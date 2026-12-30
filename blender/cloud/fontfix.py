"""For a .blend that was built on the Windows desktop and is rendered on a Linux pod: point every text object at
the Liberation font that has the same letter widths as the Windows font it was built with (Arial, Times New Roman,
Courier New), so the text renders as it will in the pod's own builds. Does nothing where the font file exists.

  blender -b scene.blend -P blender/cloud/fontfix.py -P blender/render.py -- --out ... --frames ...
"""
import os

import bpy

LIB = "/usr/share/fonts/truetype/liberation/"
MAP = {
    "arial.ttf": "LiberationSans-Regular.ttf", "arialbd.ttf": "LiberationSans-Bold.ttf",
    "ariali.ttf": "LiberationSans-Italic.ttf", "arialbi.ttf": "LiberationSans-BoldItalic.ttf",
    "times.ttf": "LiberationSerif-Regular.ttf", "timesbd.ttf": "LiberationSerif-Bold.ttf",
    "timesi.ttf": "LiberationSerif-Italic.ttf", "timesbi.ttf": "LiberationSerif-BoldItalic.ttf",
    "cour.ttf": "LiberationMono-Regular.ttf", "courbd.ttf": "LiberationMono-Bold.ttf",
    "couri.ttf": "LiberationMono-Italic.ttf", "courbi.ttf": "LiberationMono-BoldItalic.ttf",
}
swap = {}
for f in list(bpy.data.fonts):
    if f.filepath in ("", "<builtin>") or os.path.exists(bpy.path.abspath(f.filepath)):
        continue
    name = f.filepath.replace("\\", "/").split("/")[-1].lower()
    new = LIB + MAP.get(name, "LiberationSans-Bold.ttf")
    if os.path.exists(new):
        swap[f] = bpy.data.fonts.load(new, check_existing=True)
        if name not in MAP:
            print("FONTFIX no match for", name, "-> LiberationSans-Bold", flush=True)
n = 0
for cu in bpy.data.curves:
    if not isinstance(cu, bpy.types.TextCurve):
        continue
    for slot in ("font", "font_bold", "font_italic", "font_bold_italic"):
        f = getattr(cu, slot)
        if f in swap:
            setattr(cu, slot, swap[f])
            n += 1
print("FONTFIX", len(swap), "fonts,", n, "slots", flush=True)
