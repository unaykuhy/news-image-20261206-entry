"""Session 3c: reconstruct the existing page as flat printed typography.

Authored from assets/entry.png and the locked source/data table before reading
blender_scene3.py; its typography parameters were subsequently compared to keep
the font, sizes and positions exact. The thirteen card PNGs are never changed.
Only their twelve selected images and the original map artwork retain 3D content.
All page objects are zero-thickness surfaces under an orthographic camera.
"""

import binascii
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import zlib

import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from news3_data import ANCHOR, CARDS, DATE_CHECK, DRAND_ROUND, STORIES, TICKER

ASSETS = ROOT / "assets"
FLAT_ASSETS = ASSETS / "session3c"
ORIGINAL_SHA256 = "72ea155d5201237607f3701d837e625755e83d6fc5acdac32d3ad2a9a1bb4275"
FONT_DIR = Path("/usr/share/fonts/truetype/noto")
PAPER = (.94, .936, .89)
INK = (.018, .045, .057)
TEAL = (.045, .28, .30)
RED = (.69, .04, .07)
GOLD = (.96, .64, .20)
WHITE = (.99, .99, .97)
PALE = (.87, .90, .87)
MATERIALS = {}
FONTS = {}
LAYER = 0


def read_rgb_png(path):
    """Decode the existing RGB8 PNG losslessly using only the standard library."""
    data = path.read_bytes() if isinstance(path, Path) else path
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, packed = 8, bytearray()
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        kind, payload = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", payload)
            assert (depth, color, interlace) == (8, 2, 0)
        elif kind == b"IDAT":
            packed.extend(payload)
        pos += length + 12
    raw, rows, previous = zlib.decompress(packed), [], bytearray(width * 3)
    stride = width * 3
    for y in range(height):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for x in range(stride):
            left = row[x - 3] if x >= 3 else 0
            above = previous[x]
            upper_left = previous[x - 3] if x >= 3 else 0
            if mode == 1:
                predictor = left
            elif mode == 2:
                predictor = above
            elif mode == 3:
                predictor = (left + above) // 2
            elif mode == 4:
                p = left + above - upper_left
                distances = (abs(p - left), abs(p - above), abs(p - upper_left))
                predictor = (left, above, upper_left)[distances.index(min(distances))]
            else:
                assert mode == 0
                predictor = 0
            row[x] = (row[x] + predictor) & 255
        rows.append(bytes(row))
        previous = row
    return width, height, rows


def write_crop(path, rows, x, y, width, height):
    """Preserve the existing map pixels; do not rebuild its 3D geography."""
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", binascii.crc32(kind + payload) & 0xffffffff))
    raster = b"".join(b"\0" + row[x * 3:(x + width) * 3]
                      for row in rows[y:y + height])
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raster, 9)) + chunk(b"IEND", b""))
    path.write_bytes(data)


def preserve_maps():
    FLAT_ASSETS.mkdir(parents=True, exist_ok=True)
    world = FLAT_ASSETS / "map_world.png"
    middle = FLAT_ASSETS / "map_middle_east.png"
    flag_atlas = FLAT_ASSETS / "reference_flags.png"
    if world.exists() and middle.exists() and flag_atlas.exists():
        return
    source = ASSETS / "entry.png"
    original = source.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        original = subprocess.run(["git", "show", "40ac05d3763571b6d0fcbff9f289918707648782:assets/entry.png"],
                                  cwd=ROOT, capture_output=True, check=True).stdout
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA256
    width, height, rows = read_rgb_png(original)
    assert (width, height) == (1024, 1024)
    write_crop(world, rows, 12, 679, 280, 109)
    write_crop(middle, rows, 13, 818, 116, 103)
    # Reuse the existing tiny drawn flags as a planar sprite atlas. This retains
    # every original flag shape and color instead of redrawing any flag.
    positions = [(18 + i % 4 * 252, 239 + i // 4 * 165) for i in range(12)]
    positions += [(320 + i // 19 * 356, int(681 + i % 19 * 13.65)) for i in range(37)]
    atlas_rows = [b"".join(rows[y + dy][x * 3:(x + 14) * 3] for x, y in positions)
                  for dy in range(8)]
    write_crop(flag_atlas, atlas_rows, 0, 0, 14 * len(positions), 8)


def linear_channel(value):
    value /= 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def rgba(color):
    if isinstance(color, tuple):
        return color + (1,)
    return tuple(linear_channel(int(color[i:i + 2], 16)) for i in (0, 2, 4)) + (1,)


def emission(color):
    if color in MATERIALS:
        return MATERIALS[color]
    mat = bpy.data.materials.new("Flat ink " + str(color))
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    shader = nodes.new("ShaderNodeEmission")
    shader.inputs["Color"].default_value = rgba(color)
    shader.inputs["Strength"].default_value = 1
    output = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(shader.outputs[0], output.inputs["Surface"])
    MATERIALS[color] = mat
    return mat


def surface_object(obj, role):
    global LAYER
    LAYER += 1
    # Large enough separation for Cycles ray precision; surfaces stay thickness 0.
    # Orthographic projection makes this draw order independent of visual size.
    obj.location.z = LAYER * 0.1
    obj["page_role"] = role
    # Explicit visibility, independent of material or renderer defaults.
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    bpy.context.collection.objects.link(obj)
    return obj


def polygon(name, points, color, role="panel"):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, 1024 - y, 0) for x, y in points], [], [tuple(range(len(points)))])
    mesh.update()
    obj = surface_object(bpy.data.objects.new(name, mesh), role)
    obj.data.materials.append(emission(color))
    return obj


def rect(x, y, width, height, color, name="Flat panel"):
    return polygon(name, [(x, y), (x + width, y), (x + width, y + height),
                          (x, y + height)], color)


def line(x1, y1, x2, y2, width, color):
    import math
    length = math.hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    dx, dy = (y2 - y1) / length * width / 2, (x2 - x1) / length * width / 2
    return polygon("Flat rule", [(x1 - dx, y1 + dy), (x2 - dx, y2 + dy),
                                  (x2 + dx, y2 - dy), (x1 + dx, y1 - dy)], color)


def disk(x, y, radius, color):
    import math
    return polygon("Flat label disc", [(x + radius * math.cos(a * math.tau / 32),
                                        y + radius * math.sin(a * math.tau / 32))
                                       for a in range(32)], color)


def font(weight):
    if weight not in FONTS:
        suffix = "" if weight == "Regular" else weight
        FONTS[weight] = bpy.data.fonts.load(str(FONT_DIR / ("NotoSansDisplay-Condensed" + suffix + ".ttf")))
    return FONTS[weight]


def text(body, x, top, size, color=INK, weight="Regular", width=None):
    curve = bpy.data.curves.new("Printed text", "FONT")
    curve.body = body
    curve.font = font(weight)
    # Retain the precise session 3b TTF size, line spacing and baseline mapping.
    curve.size = size * 1.465
    curve.space_line = .71
    curve.align_y = "TOP_BASELINE"
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.extrude = 0
    curve.bevel_depth = 0
    curve.bevel_resolution = 0
    curve.offset = 0
    curve.resolution_u = 12
    obj = surface_object(bpy.data.objects.new("Ink: " + body.replace("\n", " / ")[:90], curve), "text")
    baseline = top + size * .98
    obj.location.x, obj.location.y = x, 1024 - baseline
    obj.data.materials.append(emission(color))
    obj["font_size_pixels"] = size
    obj["baseline_from_top"] = baseline
    obj["reference_top"] = top
    if width is not None:
        bpy.context.view_layer.update()
        if obj.dimensions.x > width:
            obj.scale.x = width / obj.dimensions.x
    return obj


def image_panel(path, x, y, width, height, role="illustration", uv_box=None):
    obj = polygon(path.stem, [(x, y), (x + width, y), (x + width, y + height),
                             (x, y + height)], WHITE, role)
    mat = bpy.data.materials.new("Unlit original image: " + path.name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(path), check_existing=True)
    texture.interpolation = "Linear"
    shader = nodes.new("ShaderNodeEmission")
    output = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(texture.outputs["Color"], shader.inputs["Color"])
    mat.node_tree.links.new(shader.outputs[0], output.inputs["Surface"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    uv = obj.data.uv_layers.new(name="Original image")
    u0, v0, u1, v1 = uv_box if uv_box else (0, 0, 1, 1)
    for loop, value in zip(uv.data, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]):
        loop.uv = value
    return obj


def reference_flag(index, x, y, width, height):
    """Display the same flag pixels on a shadow-free, zero-thickness quad."""
    return image_panel(FLAT_ASSETS / "reference_flags.png", x, y, width, height,
                       "flat_flag", (index / 49, 1 - height / 8,
                                     (index * 14 + width) / (49 * 14), 1))


def heading():
    rect(0, 0, 1024, 1024, PAPER, "Paper")
    rect(12, 10, 5, 75, RED, "Masthead accent")
    text("SUNDAY EDITION / THE WORLD IN ONE DAY", 25, 10, 9, TEAL, "Bold")
    text("Sunday 6 December 2026", 23, 24, 43, INK, "Black", 775)
    rect(819, 28, 193, 34, RED, "Edition count")
    text("40 DATED STORIES", 830, 35, 20, WHITE, "Bold", 171)
    text("01 GAZA  Hamas chief killed    /    02 GAMBIA  Count narrows    /    03 RIYADH  Drone hits Faisaliah Tower",
         24, 70, 12, INK, "Bold", 982)
    rect(12, 89, 1000, 23, INK, "Sunday UTC strip")
    text("SUNDAY IN UTC", 22, 95, 9.6, GOLD, "Bold")
    for i, label in enumerate(["02:41  CIA Ratcliffe", "03:00  Gambia count",
                               "13:00  F1 starts", "14:00  Chess Game 10",
                               "22:00  Eisenkot deadline"]):
        text(label, 155 + i * 171, 95, 9.6, WHITE, "Bold", 165)
    numbers = [("1,536,000", "META UNDER-16 ACCOUNTS BLOCKED"),
               ("1,146,474", "GAMBIA REGISTERED VOTERS"),
               ("227,642", "NORTHERN CYPRUS VOTERS"),
               ("15,000", "BONDI VIGIL ATTENDANCE"),
               ("6,750", "DOHA DELEGATES / 126 COUNTRIES"),
               ("46°C", "ROXBY DOWNS, AUSTRALIA")]
    for i, (value, label) in enumerate(numbers):
        x = 12 + i * 167
        rect(x, 118, 163, 40, WHITE, "Number box")
        text(value, x + 8, 119, 25, TEAL, "Black")
        text(label, x + 8, 147, 7.2, INK, "Bold", 149)


def cards():
    for i, (number, region, headline, summary, why, timestamp) in enumerate(CARDS):
        x, y = 12 + i % 4 * 252, 165 + i // 4 * 165
        rect(x, y, 244, 164, WHITE, "Card printed area")
        image_panel(ASSETS / "session3" / f"card_{number:02}.png", x, y, 244, 70)
        if number == 25:
            rect(x, y + 60, 244, 10, INK, "Flat race result strip")
            text("Norris +8.790 • Russell +9.533 • Hamilton +15.802 • Hadjar 8th",
                 x + 4, y + 62, 5.8, WHITE, "Bold", 236)
        lead = number in (1, 2, 3)
        rect(x + 5, y + 5, 25, 19, GOLD if lead else INK, "Card number label")
        text(f"{number:02}", x + 10, y + 7, 15, INK if lead else WHITE, "Bold")
        reference_flag(i, x + 6, y + 74, 14, 8)
        text(region, x + 24, y + 74, 7.7, TEAL, "Bold", 214)
        text(headline, x + 6, y + 85, 15.1, INK, "Bold", 232)
        text(summary, x + 6, y + 117, 8.1, INK, "Regular", 232)
        text("WHY IT MATTERS: " + why, x + 6, y + 136, 6.6, TEAL, "Bold", 232)
        status = STORIES[number - 1][3]
        pill_width = min(81, 12 + len(status) * 3.7)
        rect(x + 6, y + 146, pill_width, 9, RED if "TODAY" in status else TEAL, "Flat status pill")
        text(status, x + 9, y + 147, 6.2, WHITE, "Bold", pill_width - 5)
        text(timestamp, x + 6, y + 157, 6, INK, "Regular", 232)


def flat_map_numbers(x, y, width, zoom=False):
    """Cover old shaded label faces; print all forty numbers as flat ink."""
    import math
    bounds = (27, 61, 10, 40) if zoom else (-180, 180, -58, 82)
    west, east, south, north = bounds
    scale = width / (east - west)
    height = (north - south) * scale
    inset = {1, 3, 13, 14, 19, 24, 25, 35, 40}
    shifts = {1: (-12, 5), 2: (-6, 0), 3: (11, 7), 6: (7, -8),
              7: (-13, -8), 9: (-14, 0), 10: (-4, -6), 11: (13, 8),
              13: (-13, -8), 14: (18, 15), 15: (-6, 10), 17: (8, -2),
              19: (-8, -4), 23: (-2, -12), 24: (17, 6), 25: (15, -4),
              26: (-12, 4), 27: (-3, -13), 29: (-15, 10), 30: (9, 6),
              31: (5, -6), 33: (-3, 12), 35: (20, 21), 38: (-6, 6),
              39: (6, -10), 40: (-12, 15)}
    occupied = []
    for story in STORIES:
        number, lon, lat = story[0], story[7], story[8]
        if not (west <= lon <= east and south <= lat <= north):
            continue
        if (number in inset) != zoom:
            continue
        px, py = x + (lon - west) * scale, y + (north - lat) * scale
        dx, dy = shifts.get(number, (0, 0))
        if zoom:
            dx, dy = dx * .7, dy * .7
        desired = (max(x + 5, min(x + width - 5, px + dx)),
                   max(y + 5, min(y + height - 5, py + dy)))
        radius = 5.5 if number <= 3 else 3.9
        qx, qy = desired
        found = False
        for distance in range(0, 33, 3):
            for direction in range(16):
                a = direction * math.tau / 16
                tx, ty = desired[0] + distance * math.cos(a), desired[1] + distance * math.sin(a)
                if not (x + radius <= tx <= x + width - radius and
                        y + radius <= ty <= y + height - radius):
                    continue
                if all(math.hypot(tx - ox, ty - oy) > radius + old_radius + 1
                       for ox, oy, old_radius in occupied):
                    qx, qy, found = tx, ty, True
                    break
            if found:
                break
        occupied.append((qx, qy, radius))
        # Covers the original sphere edge/halo as well as its baked lettering.
        disk(qx, qy, radius + (1.6 if number <= 3 else .7),
             GOLD if number <= 3 else TEAL)
        obj = text(f"{number:02}", qx - radius * .68, qy - radius * .62,
                   6.7 if number <= 3 else 5, INK if number <= 3 else WHITE, "Bold")
        obj["map_story_number"] = number


def maps():
    text("THE WORLD / 40 NUMBERED LOCATIONS", 12, 663, 10, TEAL, "Bold", 275)
    image_panel(FLAT_ASSETS / "map_world.png", 12, 679, 280, 109, "map")
    flat_map_numbers(12, 679, 280)
    text("ONE SCALE X = Y  •  82°N TO 58°S", 13, 791, 6.8, TEAL, "Bold")
    text("MIDDLE EAST / ENLARGED", 13, 805, 8, TEAL, "Bold")
    image_panel(FLAT_ASSETS / "map_middle_east.png", 13, 818, 116, 103, "map")
    flat_map_numbers(13, 818, 116, True)
    text("GAMBIA / THE COUNT", 138, 806, 8, TEAL, "Bold", 150)
    rows = ["03:00  49.04% / 18.87% in", "10:00  49.90% / 64.15% in",
            "14:50  39.0% / 84% in", "Barrow 259,480 votes",
            "Darboe 233,961 / 35.2%", "~665,000 votes counted", "NO IEC DECLARATION"]
    for i, row in enumerate(rows):
        text(row, 138, 819 + i * 10, 8, RED if i == 6 else INK,
             "Bold" if i == 6 else "Regular", 151)
    text("Gold: leads 01–03. Nine Mideast pins are in the inset.", 13, 925, 6.5, TEAL, "Regular", 280)


def register():
    text("04–40 / COMPLETE DATED REGISTER", 304, 663, 10, TEAL, "Bold")
    text("01–03 APPEAR ABOVE AND ON THE MAP", 783, 665, 7, INK, "Bold", 228)
    for i, story in enumerate(STORIES[3:]):
        number, headline, stamp, status, source, country, code, lon, lat = story
        x, y = 304 + i // 19 * 356, 680 + i % 19 * 13.65
        if i % 19 % 2 == 0:
            rect(x - 2, y - 1, 352, 13.65, PALE, "Flat register row")
        text(f"{number:02}", x, y, 8.1, TEAL, "Bold")
        reference_flag(12 + i, x + 16, int(y + 1), 12, 7)
        text(headline, x + 32, y, 8.1, INK, "Bold", 315)
        extra = {10: " • 127 drones; SES 24 hurt / Zelenskyy 29 incl. 4 children",
                 20: " • 36 Balasore + 5 Bhadrak; ~350 treated; 15 arrested"}.get(number, "")
        text(stamp + " • " + status + " • " + source + extra,
             x + 17, y + 8.2, 5, INK, "Regular", 330)


def footer():
    rect(12, 941, 1000, 43, (.88, .89, .83), "Flat date check")
    text("DATE CHECK — 6 DEC 2026 ONLY", 20, 944, 8, RED, "Bold")
    exclusions = [
        "LEFT OUT: Hormuz 5 tankers (5 Dec, reported 23:34 UTC) • Reko Diq (4 Dec) • Fort Hood (5 Dec, 19:17 UTC) • Kaniv 12 killed (4 Dec night) • US F-16 near Hormuz (4 Dec)",
        "Zaporizhzhia tree drone (5 Dec, 5 hurt) • France visas (5 Dec) • UK / NATO missiles (4 Dec) • Lavrov / NATO (5 Dec) • MI6 warning (5 Dec) • Rajoelina warrant (4 Dec)",
        "Japan ¥15m visa bar (4 Dec) • Japan EVs >5% (4 Dec) • Indonesia $194bn (5 Dec) • Pentagon $45bn (5 Dec) • Machado convoy (5 Dec) • Lula surgery (5 Dec) • Bolton 6 months (4 Dec) • Fujian 26 dead (4 Dec)",
    ]
    for i, label in enumerate(exclusions):
        text(label, 20, 955 + i * 9, 6.6, INK, "Regular", 984)
    text("CONFIRMED = two or more outlets  •  REPORTED = one outlet  •  CLAIM = one side’s claim  •  OFFICIAL = attributed statement  •  TODAY / COUNTING / DEVELOPING = unfinished",
         13, 987, 6.9, INK, "Bold", 999)
    text("SOURCES: Reuters · AP · AFP · IEC · Alkamba Times · BBC · NSW Police · ABC · BoM · CNA · QNA · FIDE · Formula 1 · PTI · NYT · FIBA · Pakistan FO · others listed above / SOURCES.md",
         13, 997, 6.8, TEAL, "Regular", 999)
    rect(0, 1008, 1024, 16, INK, "Flat market ticker")
    text("FRI 4 DEC CLOSE", 10, 1012, 7.3, GOLD, "Bold")
    text("  •  ".join(TICKER), 113, 1012, 8, WHITE, "Bold", 900)


def audit():
    """Assert actual Blender geometry/materials, not just intended settings."""
    objects = list(bpy.context.scene.objects)
    texts = [o for o in objects if o.type == "FONT"]
    panels = [o for o in objects if o.get("page_role") == "panel"]
    surfaces = [o for o in objects if o.type in {"FONT", "MESH"}]
    assert texts and panels
    assert not [o for o in objects if o.type == "LIGHT"]
    for obj in surfaces:
        assert not obj.visible_shadow and not obj.modifiers, obj.name
        if obj.type == "MESH":
            assert all(v.co.z == 0 for v in obj.data.vertices), obj.name
        for mat in obj.data.materials:
            kinds = {node.bl_idname for node in mat.node_tree.nodes}
            allowed = {"ShaderNodeEmission", "ShaderNodeOutputMaterial"}
            if obj.get("page_role") in {"illustration", "map", "flat_flag"}:
                allowed.add("ShaderNodeTexImage")
            assert kinds == allowed, obj.name
    for obj in texts + panels:
        assert obj.visible_shadow is False, obj.name
        assert not obj.modifiers, obj.name
        assert tuple(obj.rotation_euler) == (0, 0, 0), obj.name
        if obj.type == "FONT":
            curve = obj.data
            assert curve.extrude == curve.bevel_depth == curve.offset == 0, obj.name
            assert curve.dimensions == "2D" and curve.bevel_resolution == 0
        else:
            assert all(v.co.z == 0 for v in obj.data.vertices), obj.name
        for mat in obj.data.materials:
            kinds = {n.bl_idname for n in mat.node_tree.nodes}
            assert kinds == {"ShaderNodeEmission", "ShaderNodeOutputMaterial"}, obj.name
    assert bpy.context.scene.camera.data.type == "ORTHO"
    assert sorted(o["map_story_number"] for o in texts if "map_story_number" in o) == list(range(1, 41))
    card_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in sorted((ASSETS / "session3").glob("*.png"))}
    report = {
        "session": "3c", "anchor": ANCHOR, "drand_round": DRAND_ROUND,
        "original_reference_sha256": ORIGINAL_SHA256,
        "reference": "New scene authored from entry.png first; typography parameters compared with scene3 afterwards",
        "text_count": len(texts), "panel_count": len(panels),
        "all_text_extrude": 0, "all_text_bevel_depth": 0, "all_text_offset": 0,
        "all_text_dimensions": "2D", "all_panel_vertex_local_z": 0,
        "all_surface_cast_shadow": False, "all_mesh_vertex_local_z": 0,
        "text_panel_modifiers": 0, "text_panel_cast_shadow": False,
        "text_panel_material": "Emission only; cannot receive lighting/shadow",
        "lights": 0, "camera": "ORTHO", "card_png_sha256": card_hashes,
        "flat_map_number_count": len([o for o in texts if "map_story_number" in o]),
        "blender_version": bpy.app.version_string,
        "dithering": bpy.context.scene.render.dither_intensity,
        "panel_objects": [{"name": o.name, "vertex_z": [v.co.z for v in o.data.vertices],
                           "visible_shadow": o.visible_shadow, "modifier_count": len(o.modifiers)}
                          for o in panels],
        "text_objects": [{"name": o.name, "body": o.data.body,
                          "font": Path(o.data.font.filepath).name,
                          "size": o.data.size, "extrude": o.data.extrude,
                          "pixel_size": o["font_size_pixels"],
                          "bevel_depth": o.data.bevel_depth, "offset": o.data.offset,
                          "visible_shadow": o.visible_shadow,
                          "x": o.location.x, "top": o["reference_top"],
                          "scale_x": o.scale.x,
                          "map_story_number": o.get("map_story_number"),
                          "baseline": o["baseline_from_top"]}
                         for o in texts],
    }
    (ROOT / "flatness3c.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    return report


def main():
    preserve_maps()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.filter_width = 0.8
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 100
    scene.render.dither_intensity = 0
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.world.color = (0, 0, 0)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0
    camera = bpy.data.objects.new("Page orthographic camera", bpy.data.cameras.new("Page camera"))
    scene.collection.objects.link(camera)
    camera.location = (512, 512, 2000)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1024
    camera.data.clip_end = 3000
    scene.camera = camera
    heading()
    cards()
    maps()
    register()
    footer()
    report = audit()
    scene.render.filepath = str(ASSETS / "entry.png")
    bpy.context.preferences.filepaths.save_version = 0
    old_backup = FLAT_ASSETS / "page_flat.blend1"
    if old_backup.exists():
        old_backup.unlink()
    bpy.ops.wm.save_as_mainfile(filepath=str(FLAT_ASSETS / "page_flat.blend"))
    bpy.ops.render.render(write_still=True)
    report["entry_sha256"] = hashlib.sha256((ASSETS / "entry.png").read_bytes()).hexdigest()
    (ROOT / "flatness3c.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"FLAT AUDIT: {report['text_count']} text objects, {report['panel_count']} panels; all passed", flush=True)
    print(f"SESSION 3C COMPLETE {ANCHOR} {DRAND_ROUND}", flush=True)
    # Avoid the host's known PulseAudio shutdown stall after synchronous writes.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stderr.flush()
        os._exit(2)
