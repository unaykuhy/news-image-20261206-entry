"""Session 3f: unpadded story numbers and left-aligned register metadata.

Targeted edits to the session 3e compositor; locked content/artwork retained.
No network, card rendering, map rendering, or initialization.
"""

import hashlib
import json
import math
import os
from pathlib import Path
import sys
import traceback

import bpy


def exit_on_error(kind, value, tb):
    # Avoid the host's audio shutdown stall when a build assertion fails.
    traceback.print_exception(kind, value, tb)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(2)


sys.excepthook = exit_on_error

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from news3_data import ANCHOR, DRAND_ROUND, CARDS, STORIES, TICKER
from verify3d import read_png, png

OUT = ROOT / "assets/session3f"
OUT.mkdir(parents=True, exist_ok=True)
PAPER = "FAFAF5"
INK = "172D35"
TEAL = "12616B"
RED = "B4243D"
PALE = "E9EFEC"
WHITE = "FFFFFF"
YELLOW = "F5D27A"
FONT_DIR = Path("/usr/share/fonts/truetype")
FONTS = {
    "headline": FONT_DIR / "liberation/LiberationSerif-Regular.ttf",
    "body": FONT_DIR / "noto/NotoSansDisplay-CondensedMedium.ttf",
    "medium": FONT_DIR / "noto/NotoSansDisplay-CondensedMedium.ttf",
}

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_adaptive_sampling = True
scene.cycles.seed = 0
scene.cycles.use_animated_seed = False
scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
scene.render.filter_size = 1.0
scene.render.threads_mode = "FIXED"
scene.render.threads = 8
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.image_settings.compression = 100
scene.render.film_transparent = False
scene.render.dither_intensity = 0
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
scene.world.color = (0, 0, 0)
fonts = {key: bpy.data.fonts.load(str(path)) for key, path in FONTS.items()}
materials = {}
audit = []
fit_errors = []
panels = []


def linear(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def material(color):
    if color in materials:
        return materials[color]
    m = bpy.data.materials.new("Flat " + color)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    nodes.clear()
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs[0].default_value = tuple(linear(int(color[i:i+2], 16) / 255) for i in (0, 2, 4)) + (1,)
    output = nodes.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(emission.outputs[0], output.inputs[0])
    materials[color] = m
    return m


def visibility(obj):
    obj.visible_shadow = False
    for prop in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(obj, prop, False)


def rect(name, x, y, w, h, color, z=0):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(0, 0, 0), (w, 0, 0), (w, -h, 0), (0, -h, 0)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (x, 1024-y, z)
    obj.data.materials.append(material(color))
    visibility(obj)
    panels.append(obj)
    return obj


def picture(name, path, x, y, w, h, uv=(0, 0, 1, 1), z=2):
    obj = rect(name, x, y, w, h, PAPER, z)
    m = bpy.data.materials.new(name + " preserved pixels")
    m.use_nodes = True
    nodes = m.node_tree.nodes
    nodes.clear()
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    tex.interpolation = "Linear"
    emission = nodes.new("ShaderNodeEmission")
    output = nodes.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(tex.outputs["Color"], emission.inputs[0])
    m.node_tree.links.new(emission.outputs[0], output.inputs[0])
    obj.data.materials.clear()
    obj.data.materials.append(m)
    layer = obj.data.uv_layers.new(name="Preserved image UV")
    u0, v0, u1, v1 = uv
    for loop, co in zip(layer.data, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]):
        loop.uv = co
    return obj


def text(body, x, y, px, font="body", color=INK, width=None, zone="", z=6, align="LEFT"):
    """px is measured capital ink height, not an inflated em/font-size number."""
    curve = bpy.data.curves.new("Type " + body[:60], "FONT")
    curve.body = body
    curve.font = fonts[font]
    curve.align_x = align
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.extrude = 0
    curve.bevel_depth = 0
    curve.bevel_resolution = 0
    curve.offset = 0
    curve.resolution_u = 12
    curve.size = 100
    obj = bpy.data.objects.new("Ink " + body[:65], curve)
    scene.collection.objects.link(obj)
    # Measure this font's actual H so every reported px corresponds to raster ink.
    curve.body = "H"
    bpy.context.view_layer.update()
    h = obj.dimensions.y
    curve.size = 100 * px / h
    curve.body = body
    curve.space_line = 1
    bpy.context.view_layer.update()
    bounds = [obj.matrix_world @ __import__("mathutils").Vector(p) for p in obj.bound_box]
    top = max(p.y for p in bounds)
    center_offset = (min(p.x for p in bounds)+max(p.x for p in bounds))/2 if align == "CENTER" else 0
    obj.location = (x-center_offset, 1024-y-top, z)
    curve.materials.append(material(color))
    visibility(obj)
    bpy.context.view_layer.update()
    row = {"body": body, "zone": zone, "font": FONTS[font].name, "cap_height_px": px,
           "em_px": curve.size, "x": x, "top": y, "width": round(obj.dimensions.x, 3),
           "height": round(obj.dimensions.y, 3), "max_width": width}
    if align == "CENTER":
        row.update({"x": x-obj.dimensions.x/2, "align": align, "center_x": x})
    audit.append(row)
    if width is not None and obj.dimensions.x > width + .25:
        fit_errors.append(row)
    return obj


def line(body, x, y, px=10, **kwargs):
    return text(body, x, y, px, **kwargs)


def measure(body, px, font):
    obj = text(body, 0, -1000, px, font)
    result = obj.dimensions.x
    audit.pop()
    curve = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    return result


def wrap(body, px, font, width):
    lines = []
    current = ""
    for word in body.split():
        candidate = (current + " " + word).strip()
        if current and measure(candidate, px, font) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def flag(number, x, y, w=15, h=8):
    if number == 4:
        # Indonesia is also an empty tile in the preserved atlas.
        rect("Indonesia white", x, y, w, h, WHITE, 5)
        return rect("Indonesia red", x, y, w, h/2, "E32B3B", 5.1)
    if number == 37:
        # The historical atlas has an empty Madagascar tile; restore its flat flag.
        rect("Madagascar white", x, y, w, h, WHITE, 5)
        rect("Madagascar red", x+w/3, y, 2*w/3, h/2, "E93B43", 5.1)
        return rect("Madagascar green", x+w/3, y+h/2, 2*w/3, h/2, "128456", 5.1)
    # 49 * 14 px: twelve original card flags, followed by register 4–40.
    index = number-1 if number <= 3 else 12+number-4
    start = index * 14
    return picture("Flag %d" % number, ROOT / "assets/session3c/reference_flags.png",
                   x, y, w, h, (start/686, 0, (start+14)/686, 1), z=5)


def status_color(status):
    return RED if status in ("TODAY", "DEADLINE TODAY", "DEVELOPING") else TEAL


def pill(status, x, y, px=10):
    obj = text(status, x+3, y+1, px, "medium", WHITE, zone="card status", z=8)
    rect("Status " + status, x, y, obj.dimensions.x+6, px+3, status_color(status), 7)
    return obj.dimensions.x+6


rect("Paper", 0, 0, 1024, 1024, PAPER, -2)
rect("Masthead rule", 10, 7, 4, 71, RED)
line("SUNDAY EDITION / THE WORLD IN ONE DAY", 22, 7, 10.5, font="medium", color=TEAL, zone="header")
text("Sunday 6 December 2026", 21, 17, 36, "headline", width=789, zone="header")
rect("Edition count", 815, 28, 199, 34, RED)
text("40 DATED STORIES", 824, 36, 17, "medium", WHITE, width=182, zone="header")
line("1 GAZA Hamas chief killed   /   2 GAMBIA Count narrows   /   3 RIYADH Drone hits Faisaliah Tower",
     22, 68, 10, font="medium", width=988, zone="header leads")
rect("UTC strip", 10, 83, 1004, 19, INK)
utc = [(20, "SUNDAY IN UTC"), (157, "02:41 CIA Ratcliffe"), (354, "03:00 Gambia count"),
       (559, "13:00 F1 start"), (718, "14:00 Chess Game 10"), (888, "22:00 Eisenkot deadline")]
for x, body in utc:
    line(body, x, 88, 9.5, font="medium", color=YELLOW if x == 20 else WHITE, zone="UTC")

numbers = [("1,536,000", "META U16 BLOCKS / AUSTRALIA"), ("1,146,474", "GAMBIAN REGISTERED VOTERS"),
           ("227,642", "N. CYPRUS REGISTERED VOTERS"), ("15,000", "BONDI VIGIL ATTENDANCE"),
           ("6,750", "DOHA DELEGATES / 126 NATIONS"), ("46°C", "ROXBY DOWNS, AUSTRALIA")]
for i, (number, label) in enumerate(numbers):
    x = 10 + i*168
    rect("Number box", x, 106, 164, 35, WHITE)
    text(number, x+6, 108, 20, "medium", TEAL, width=152, zone="six numbers")
    line(label, x+6, 134, 8.6, width=153, zone="six number labels")

# Shorter factual summaries retain every story. Locked data is never edited.
summaries = {
 1: ["Hamas confirms its chief's death.", "Reports place the killing overnight."],
 2: ["Barrow 39.0%; Darboe 35.2%; 84% in.", "No official IEC declaration."],
 3: ["267 m; coalition: no casualties; 4 drones.", "Four drones intercepted; no Houthi claim."],
 6: ["Ukrainian media report a drone strike.", "Overnight timing is approximate."],
 13: ["227,642 voters; 50 seats; 998 stations.", "Polls close 16:00 UTC; no result."],
 17: ["Washington condemns the encounter.", "Philippine reports describe the clash."],
 21: ["Roxby Downs reaches 46°C.", "Crews extinguish a grassfire."],
 25: ["1:27:36.635; Piastri +1.672.", "Champion Antonelli third, +2.315."],
 29: ["Gukesh White; Sindarov leads 5½–3½.", "14:00 UTC start; result pending."],
 31: ["50/97 Congress seats; turnout 71.85%.", "Turnout 71.85%; count status retained."],
 35: ["6,750 delegates from 126 countries.", "The forum closes on Sunday."],
 40: ["Formation deadline: 22:00 UTC.", "No outcome is asserted."],
}
card_times = {1:"6 Dec • overnight", 2:"6 Dec • 14:50 GMT", 3:"6 Dec afternoon, before 16:11 UTC",
              6:"5 Dec • ~23:00 UTC", 13:"6 Dec • 06:00–16:00 UTC", 17:"6 Dec • time not supplied",
              21:"6 Dec • daytime", 25:"6 Dec • finish ~14:30 UTC", 29:"6 Dec • 14:00 UTC",
              31:"6 Dec • time not supplied", 35:"6 Dec • time not supplied", 40:"6 Dec • 22:00 UTC"}
why_compact = {
 1: "A shift in conflict command.", 2: "The count remains open.", 3: "No Houthi claim; 4 intercepted.",
 6: "Industrial site under scrutiny.", 13: "Choosing a new parliament.", 17: "Maritime tensions remain high.",
 21: "Heat pressures fire crews.", 25: "Season ends at Yas Marina.", 29: "A must-win game in progress.",
 31: "Council control shifts.", 35: "A global diplomatic audience.", 40: "Government formation deadline.",
}
for index, (number, region, headline, summary, why, timestamp) in enumerate(CARDS):
    x = 10 + (index % 4)*253
    y = 144 + (index // 4)*108
    story = STORIES[number-1]
    rect("Card %d" % number, x, y, 245, 106, WHITE)
    picture("Existing 3D card %d" % number, ROOT / ("assets/session3/card_%02d.png" % number),
            x, y, 102, 42.5)
    rect("Card number", x+3, y+1, 24, 18, INK, 4)
    text(str(number), x+6, y+3, 13, "medium", WHITE, zone="card numbers")
    flag(number, x+31, y+3, 18, 10)
    line(region.split(" • ")[0], x+3, y+45, 8.6, width=99, color=TEAL, zone="card region")
    titles = wrap(headline.replace("\n", " "), 12.4, "headline", 135)
    if len(titles) > 3:
        fit_errors.append({"zone":"card headline line count", "number":number, "lines":titles})
    for j, titleline in enumerate(titles):
        text(titleline, x+107, y+2+j*17.5, 12.4, "headline", width=135, zone="card headlines")
    # One short summary line frees space for complete card source attributions.
    line(summaries[number][0], x+4, y+55, 9, width=237, zone="card summaries")
    line("WHY IT MATTERS: " + why_compact[number], x+4, y+68, 8.6, color=TEAL, width=237, zone="card why")
    pill(story[3], x+4, y+81, 8.6)
    obj = line(card_times[number].replace(" • ", " / ").replace("time not supplied", "time n/s").replace("before ", "<"), x, y+82, 8.6, zone="card time")
    obj.location.x = x+241-audit[-1]["width"]
    audit[-1]["x"] = obj.location.x
    line(story[4], x+4, y+94, 8.6, width=237, zone="card sources")

# Register: preserve all 37 exact headlines; every date, time, status and source.
line("THE WORLD / 40 NUMBERED LOCATIONS", 10, 471, 10, font="medium", color=TEAL, width=279, zone="map heading")
line("4–40 / COMPLETE DATED REGISTER", 300, 471, 11, font="medium", color=TEAL, zone="register heading")
line("UTC / TIME N/S = NOT SUPPLIED", 704, 471, 10, color=TEAL, zone="register heading")

REGISTER_Y = 485
cursors = {0: REGISTER_Y, 1: REGISTER_Y}
register_rows = []
for number in range(4, 41):
    col = 0 if number <= 22 else 1
    index = number-4 if col == 0 else number-23
    x = 300 + col*359
    y = cursors[col]
    _, headline, time, status, source, country, code, lon, lat = STORIES[number-1]
    line(str(number), x, y, 10, font="medium", color=TEAL, zone="register numbers")
    flag(number, x+19, y+1, 14, 8)
    title = line(headline.upper(), x+37, y, 10, font="medium", width=316, zone="register headlines")
    short_time = time.replace("6 Dec, ", "6 Dec ").replace(" / ", "/").replace("UTC", "").strip()
    if time == "6 Dec":
        short_time = "6 Dec time n/s"
    metadata = short_time + " · " + status + " · " + source.replace(" / ", "/")
    meta_top = y + title.dimensions.y + .6
    meta = line(metadata.upper(), x+37, meta_top, 8.6, font="medium", width=316, zone="register metadata")
    height = title.dimensions.y + meta.dimensions.y + 1.0
    rect("Register row %d" % number, x-2, y-.4, 354, height, PALE if index % 2 == 0 else PAPER, 0)
    title_bounds = [title.matrix_world @ __import__("mathutils").Vector(p) for p in title.bound_box]
    meta_bounds = [meta.matrix_world @ __import__("mathutils").Vector(p) for p in meta.bound_box]
    register_rows.append({"number":number,"top":y,"height":height,"title_height":title.dimensions.y,"metadata_height":meta.dimensions.y,
                          "entry_left_x":x+37,"title_ink_left_x":min(p.x for p in title_bounds),
                          "metadata_ink_left_x":min(p.x for p in meta_bounds),
                          "metadata_align":meta.data.align_x,"title_align":title.data.align_x})
    cursors[col] += height

# Preserve both maps as images. Only flat number labels and leaders are drawn.
picture("Existing 3D world map", ROOT / "assets/session3c/map_world.png", 10, 489, 280, 109)
line("ONE SCALE X = Y / 58°S TO 82°N", 10, 605, 9, color=TEAL, zone="map caption")
line("MIDDLE EAST", 10, 624, 10, font="medium", color=TEAL, zone="map caption")
picture("Existing 3D Middle East", ROOT / "assets/session3c/map_middle_east.png", 10, 644, 116, 103)
line("GAMBIA / THE COUNT", 136, 624, 9.5, font="medium", color=TEAL, zone="Gambia detail")
gambia = ["03:00 GMT: 49.04%", "18.87% counted", "10:00 GMT: 49.90%", "64.15% counted", "14:50 GMT: 84% in",
          "Barrow 39.0% / 259,480", "Darboe 35.2% / 233,961", "About 665,000 votes"]
for i, body in enumerate(gambia):
    line(body, 136, 642+i*12, 9.5, width=154, zone="Gambia detail")
line("NO IEC DECLARATION", 136, 740, 9.5, font="medium", color=RED, width=154, zone="Gambia detail")
extra = ["10 ZAPORIZHZHIA / 127 DRONES", "SES: 24 hurt. Zelenskyy: 29; 4 children.",
         "20 ODISHA / 41 DEATHS", "36 Balasore + 5 Bhadrak; ~350 treated.", "15 arrests; CM orders inquiry.",
         "25 F1 / CHAMPION ANTONELLI 3RD, +2.315", "Norris +8.790; Russell +9.533", "Hamilton +15.802; Hadjar eighth."]
for i, body in enumerate(extra):
    line(body, 10, 774+i*12, 9.1, font="medium" if i in (0, 2, 5) else "body", width=279, zone="particulars")

# Enlarge all forty existing map numbers; cover their original tiny faces.
# Only these measured label coordinates are taken from the old flatness audit.
# Neither historical scene is read, imported, or run.
old_labels = [t for t in json.loads((ROOT/"flatness3c.json").read_text())["text_objects"] if t.get("map_story_number")]
label_boxes = []
for region, bounds, old_origin in [("world", (10,489,280,109), (12,679)), ("middle_east", (10,644,116,103), (13,818))]:
    placed = []
    bx, by, bw, bh = bounds
    candidates = [t for t in old_labels if (t["top"] < 800) == (region == "world")]
    for item in candidates:
        number = item["map_story_number"]
        ax = item["x"]-old_origin[0]+bx+3.5
        ay = item["top"]-old_origin[1]+by+2.5
        rect("Cover old map number %d" % number, ax-4, ay-3, 8, 6, "32616C", 3)
        # Deterministic nearest available label box, with enough air for 8 px ink.
        options = []
        for cy in range(by+7, by+bh-6, 14):
            for cx in range(bx+11, bx+bw-10, 21):
                if all(abs(cx-px) >= 20 or abs(cy-py) >= 13 for px,py in placed):
                    options.append(((cx-ax)**2+(cy-ay)**2, cx, cy))
        _, cx, cy = min(options)
        placed.append((cx,cy))
        dx, dy = cx-ax, cy-ay
        distance = math.hypot(dx,dy)
        if distance > 4:
            leader = rect("Map label leader %d" % number, ax, ay, distance, .65, "C2DBD5", 3.5)
            leader.rotation_euler.z = math.atan2(-dy,dx)
        fill = YELLOW if number <= 3 else "174957"
        rect("Flat map label %d" % number, cx-9.5, cy-5.8, 19, 12.6, fill, 4)
        text(str(number), cx-8, cy-4.3, 8.6, "medium", INK if number <= 3 else WHITE, zone="map numbers", z=5)
        label_boxes.append({"number":number,"region":region,"anchor":[ax,ay],"center":[cx,cy]})

# Date exclusions are grouped as short phrases; all nineteen remain present.
date_top = max(882, max(cursors.values())+3)
rect("Date check", 10, date_top, 1004, 958-date_top, PALE)
line("DATE CHECK / 6 DEC 2026 ONLY — EARLIER NEWS LEFT OUT", 18, date_top+4, 10.5, font="medium", color=RED, zone="date check heading")
date_lines = [
 "5 Dec: Hormuz, 5 tankers claimed ablaze (23:34 UTC); Fort Hood execution (19:17 UTC); Zaporizhzhia Xmas tree drone, 5 hurt; France halves Russian visas;",
 "Lavrov / Ukraine in NATO; MI6 warning; Indonesia $194bn projects; Pentagon $45bn munitions; Machado convoy stoned; Lula surgery.",
 "4 Dec: Reko Diq mine attack; Kaniv, 12 killed (night); US F-16 lost near Hormuz; UK backs NATO downing missiles; Rajoelina warrant; Japan ¥15m visa bar;",
 "Japan EVs >5%; Bolton jailed 6 months; Fujian tunnel fire, 26 dead. Stories 4–6: 6 Dec local date, explicitly 5 Dec UTC. Japan weekday conflict: 4 Dec retained."
]
for i, body in enumerate(date_lines):
    line(body, 18, date_top+20+i*11.5, 9.2, width=988, zone="date check")

key = ["STATUS: CONFIRMED = 2+ outlets; REPORTED = 1 outlet; CLAIM = one side; OFFICIAL = attributed official statement.",
       "COUNTING / TODAY / DEVELOPING / DEADLINE TODAY = unfinished. Locked labels retained. Illustrations: reconstructions."]
for i, body in enumerate(key):
    line(body, 12, 959+i*12.5, 9.7, width=1000, zone="status definitions")
rect("Market ticker", 0, 994, 1024, 30, INK)
line("FRI 4 DEC CLOSE  /  " + "  ·  ".join(TICKER[:6]).replace("−", "-"), 10, 998, 9.2, font="medium", color=WHITE, width=1004, zone="ticker")
line("  ·  ".join(TICKER[6:]).replace("−", "-"), 10, 1012, 8.6, font="medium", color=WHITE, width=1004, zone="ticker")

camera_data = bpy.data.cameras.new("Orthographic page")
camera = bpy.data.objects.new("Orthographic page", camera_data)
scene.collection.objects.link(camera)
camera.location = (512, 512, 1000)
camera.data.type = "ORTHO"
camera.data.ortho_scale = 1024
camera.data.clip_end = 2000
scene.camera = camera
scene.render.filepath = str(ROOT / "assets/entry.png")

manifest = {
 "session": "3f", "anchor": ANCHOR, "drand_round": DRAND_ROUND,
 "targeted_edit_of_session": "3e", "base_commit": "609019c",
 "blender_version": bpy.app.version_string,
 "text_objects": audit, "fit_errors": fit_errors,
 "story_manifest": [{"number": s[0], "headline": s[1], "time": s[2], "status": s[3], "sources": s[4], "flag": s[6]} for s in STORIES],
 "card_numbers": [c[0] for c in CARDS],
 "map_labels": label_boxes,
 "register_rows": register_rows,
 "date_check_top": date_top,
 "fonts": {k:str(v) for k,v in FONTS.items()},
 "text_count": len(audit),
 "all_text_flat": all(o.data.dimensions == "2D" and o.data.extrude == 0 and o.data.bevel_depth == 0 and o.data.offset == 0 and not o.modifiers and not o.visible_shadow for o in scene.objects if o.type == "FONT"),
 "all_panels_flat": all(all(v.co.z == 0 for v in o.data.vertices) and not o.modifiers and not o.visible_shadow for o in panels),
 "all_materials_unlit": all(all(n.type in {"OUTPUT_MATERIAL", "EMISSION", "TEX_IMAGE"} for n in slot.material.node_tree.nodes) for o in scene.objects for slot in o.material_slots if slot.material),
 "render_samples": scene.cycles.samples,
 "adaptive_sampling": scene.cycles.use_adaptive_sampling,
 "pixel_filter": scene.cycles.pixel_filter_type,
 "lights": len([o for o in scene.objects if o.type == "LIGHT"]),
 "camera": camera.data.type,
 "preserved_sha256": {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/"SOURCES.md", ROOT/"news3_data.py", *sorted((ROOT/"assets/session3").glob("*.png")), *sorted((ROOT/"assets/session3c").glob("*.png"))]},
}
(ROOT / "typography3f.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n")
print("FIT ERRORS", json.dumps(fit_errors, ensure_ascii=False), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "page_large_type.blend"))
if os.environ.get("NEWS_LAYOUT_ONLY"):
    print("LAYOUT CHECK COMPLETE", flush=True)
    os._exit(0)
scene.render.filepath = str(ROOT / "assets/entry.png")
bpy.ops.render.render(write_still=True)
# Losslessly repack the RGB raster with stdlib zlib; no resampling/quantization.
entry_path = ROOT/"assets/entry.png"
w, h, channels, raster, _ = read_png(entry_path)
png(entry_path, w, h, raster, channels, optimize=True)
assert entry_path.stat().st_size <= 1024*1024
manifest["entry_sha256"] = hashlib.sha256((ROOT/"assets/entry.png").read_bytes()).hexdigest()
(ROOT / "typography3f.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n")
print("SESSION 3F COMPLETE", ANCHOR, DRAND_ROUND, flush=True)
os._exit(0)
