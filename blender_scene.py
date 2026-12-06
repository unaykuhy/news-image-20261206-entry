"""Original procedural art and typesetting. Run in Blender 5.3, offline.

The supplied 48-item brief is retained as an explicitly marked editorial proof.
No render is documentary evidence. Sources and dateline caveats: SOURCES.md.
Only Blender-rendered PNGs are written by this build script.
"""

from pathlib import Path
import math
import random
import textwrap

import bpy
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
random.seed(20261206)

# Number, location, headline, brief status, event date, supplied UTC, attribution,
# latitude, longitude. Times are NOT independently verified event timestamps.
NEWS = [
    (1, "PAKISTAN", "8 hostages killed at Reko Diq mine", "CONFIRMED", "06 DEC 2026", "09:00", "Govt PK / Barrick", 28.8, 62.2),
    (2, "USA", "Fort Hood shooter executed by firing squad", "CONFIRMED", "06 DEC 2026", "19:17", "US Army / AP", 31.1, -97.8),
    (3, "HORMUZ", "Five tankers on fire, Iran claims", "CLAIM", "06 DEC 2026", "08:30", "IRGC Navy", 26.6, 56.3),
    (4, "ISRAEL / GAZA", "Israel says it killed Hamas military chief", "CLAIM", "06 DEC 2026", "07:00", "Israel PM Office", 31.5, 34.5),
    (5, "UKRAINE", "12 dead in Russian strikes; Kaniv dam hit", "CONFIRMED", "06 DEC 2026", "06:00", "Ukraine PM / Reuters", 49.8, 31.5),
    (6, "SENEGAL", "About 200 dead in Bargny boat tragedy", "CONFIRMED", "06 DEC 2026", "10:00", "Senegal Presidency", 14.7, -17.2),
    (7, "INDONESIA", "Papua death toll rises to 62", "OFFICIAL", "06 DEC 2026", "05:00", "Indonesian Police", -4.3, 138.0),
    (8, "UK / FRANCE", "3 migrants dead in Channel in two days", "CONFIRMED", "06 DEC 2026", "11:00", "UK Police", 50.9, 1.4),
    (9, "AUSTRALIA", "Surfer killed by shark in NSW", "CONFIRMED", "06 DEC 2026", "04:00", "NSW Police", -33.0, 151.5),
    (10, "AUSTRALIA", "Under-16 social ban hit 1.5m accounts", "OFFICIAL", "06 DEC 2026", "03:00", "Meta / Minister", -35.3, 149.1),
    (11, "FRANCE", "Russian visas to be halved in 2027", "OFFICIAL", "06 DEC 2026", "12:00", "FM Barrot", 48.9, 2.3),
    (12, "YEMEN / SAUDI", "Houthis threaten Riyadh tower, Aramco HQ", "CLAIM", "06 DEC 2026", "13:00", "Houthi statement", 24.7, 46.7),
    (13, "LEBANON", "Hezbollah launches campaign to survive", "DEVELOPING", "06 DEC 2026", "14:00", "Hezbollah / Reuters", 33.9, 35.5),
    (14, "ISRAEL", "Eisenkot government deadline tonight", "DEVELOPING", "06 DEC 2026", "22:00", "Reuters", 31.8, 35.2),
    (15, "VENEZUELA", "Machado convoy stoned", "CONFIRMED", "06 DEC 2026", "15:00", "Opposition / AP", 10.5, -66.9),
    (16, "DR CONGO", "Fighting nears Uvira a year after deal", "DEVELOPING", "06 DEC 2026", "09:30", "Reuters", -3.4, 29.1),
    (17, "USA / RUSSIA", "CIA: Putin unlikely to seek peace till spring", "OFFICIAL", "06 DEC 2026", "16:00", "CIA / Ratcliffe", 38.9, -77.1),
    (18, "TECH", "OpenAI, Anthropic warn of encryption flaws", "CONFIRMED", "06 DEC 2026", "17:00", "OpenAI / Anthropic", 37.8, -122.4),
    (19, "USA / JAPAN", "Hegseth urges Japan defence spending", "OFFICIAL", "06 DEC 2026", "02:00", "US DoD", 35.7, 139.7),
    (20, "BRAZIL", "Lula undergoes successful surgery", "CONFIRMED", "06 DEC 2026", "18:00", "Planalto", -15.8, -47.9),
    (21, "USA", "Celtics beat Pistons; NBA Cup semis", "CONFIRMED", "06 DEC 2026", "03:30", "NBA", 42.4, -71.1),
    (22, "IRAN", "Flu cases pass warning threshold", "OFFICIAL", "06 DEC 2026", "08:00", "Iran Health Ministry", 35.7, 51.4),
    (23, "IRAN", "Women get motorcycle licences", "OFFICIAL", "06 DEC 2026", "07:30", "Iran Police", 32.7, 51.7),
    (24, "CHINA", "26 dead in Fujian tunnel fire", "CONFIRMED", "04 DEC 2026", "20:00", "Xinhua / State Council", 26.1, 119.3),
    (25, "USA", "Bolton jailed 6 months; $2.25m fine", "CONFIRMED", "06 DEC 2026", "19:00", "US Court", 38.9, -77.0),
    (26, "RUSSIA", "Sarov nuclear-centre blast kills 5", "OFFICIAL", "03 DEC 2026", "14:00", "Rosatom", 54.9, 43.3),
    (27, "ECONOMY", "Lagarde chosen to lead World Economic Forum", "CONFIRMED", "04 DEC 2026", "11:00", "WEF", 46.2, 6.1),
    (28, "USA", "Schumer will retire in 2028", "CONFIRMED", "06 DEC 2026", "13:30", "NYT", 40.7, -74.0),
    (29, "USA", "Tests: Texas plant spewing carcinogens", "CONFIRMED", "06 DEC 2026", "12:30", "NYT", 29.8, -95.4),
    (30, "CLIMATE", "El Nino weakens nature's warming defence", "DEVELOPING", "06 DEC 2026", "10:30", "NYT", -1.0, -130.0),
    (31, "USA / CHINA", "Nvidia chief grilled on China", "DEVELOPING", "06 DEC 2026", "15:30", "US Congress / NYT", 38.9, -77.0),
    (32, "GAMBIA", "Voters cast marbles; Barrow leads", "DEVELOPING", "06 DEC 2026", "16:30", "Electoral Commission", 13.5, -16.6),
    (33, "ECUADOR", "Floods, landslides: 1 dead, 3 missing", "CONFIRMED", "06 DEC 2026", "06:30", "Al Jazeera", -0.2, -78.5),
    (34, "PORTUGAL", "Azores flash floods injure 5", "CONFIRMED", "06 DEC 2026", "05:30", "Al Jazeera", 37.7, -25.7),
    (35, "INDONESIA", "East Java market collapse kills 3", "CONFIRMED", "06 DEC 2026", "04:30", "The Hindu", -7.5, 112.2),
    (36, "AUSTRALIA", "45C heat and fire in South Australia", "CONFIRMED", "06 DEC 2026", "02:30", "ABC News", -34.9, 138.6),
    (37, "SRI LANKA", "120 arrested in online-scam raid", "OFFICIAL", "06 DEC 2026", "09:00", "Sri Lanka Police", 6.9, 79.9),
    (38, "MALAYSIA", "MH370 search resumes", "DEVELOPING", "06 DEC 2026", "08:00", "Straits Times", 3.1, 101.7),
    (39, "UK", "MI6 chief warns of AI cyber catastrophe", "OFFICIAL", "06 DEC 2026", "11:30", "MI6", 51.5, -0.1),
    (40, "AUSTRALIA", "Man arrested at Bondi tribute", "CONFIRMED", "06 DEC 2026", "01:00", "ABC News", -33.9, 151.3),
    (41, "USA", "Warren Buffett, 96, buried in Omaha", "CONFIRMED", "06 DEC 2026", "17:30", "AP / Berkshire", 41.3, -96.0),
    (42, "USA", "Congress races shutdown deal due 11 Dec", "DEVELOPING", "06 DEC 2026", "18:30", "Reuters", 38.9, -77.0),
    (43, "USA", "6,000 jobs lost in Nov; Fed set to hike", "OFFICIAL", "06 DEC 2026", "13:00", "BLS / Reuters", 38.9, -77.0),
    (44, "HORMUZ", "US F-16 down; friendly fire probed", "DISPUTED", "06 DEC 2026", "20:00", "NBC / CENTCOM", 26.3, 56.8),
    (45, "USA", "Trump signs energy permitting overhaul", "CONFIRMED", "06 DEC 2026", "21:00", "AP", 38.9, -77.0),
    (46, "USA", "Second Epstein files bill heads to Trump", "CONFIRMED", "06 DEC 2026", "19:30", "AP", 38.9, -77.0),
    (47, "DR CONGO", "Ebola deaths top 6,025", "OFFICIAL", "06 DEC 2026", "10:00", "Congo Health Ministry", -4.3, 15.3),
    (48, "CANADA", "Carney: Canada to miss 2030 climate target", "OFFICIAL", "06 DEC 2026", "14:30", "AP", 45.4, -75.7),
]

CARDS = [1, 2, 3, 4, 5, 6, 9, 15, 24, 32, 41, 44, 47]
CAPTIONS = {
    1: "One Australian, two South Africans and five Pakistanis killed.",
    2: "Nidal Hasan: the first US military execution since 1961.",
    3: "IRGC names no vessels; its account lacks independent confirmation.",
    4: "Israel names Nafez Sabih of Al-Qassam; the claim is unverified.",
    5: "Russian strikes kill 12 and hit the Kaniv dam, Ukraine says.",
    6: "Senegal reports about 200 dead in the tragedy off Bargny.",
    9: "NSW Police report a fatal shark attack on a surfer.",
    15: "The opposition reports stones thrown at Machado's convoy.",
    24: "Authorities report 26 deaths in the Fujian tunnel fire.",
    32: "Marble-ballot voting puts incumbent Adama Barrow ahead.",
    41: "The investor is laid to rest in his hometown of Omaha.",
    44: "Accounts conflict as a friendly-fire investigation is reported.",
    47: "The health ministry puts the Ebola death toll above 6,025.",
}


def rgb(value):
    value = value.lstrip("#")
    a = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in a)


def mat(name, color, metal=0.0, rough=.45, emission=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb(color), 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb(color), 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if not emission:
        noise = m.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 38
        noise.inputs["Detail"].default_value = 4
        bump = m.node_tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .25 if metal < .3 else .10
        bump.inputs["Distance"].default_value = .07 if metal < .3 else .012
        m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*rgb(color), 1)
        bsdf.inputs["Emission Strength"].default_value = 1
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        flat = m.node_tree.nodes.new("ShaderNodeEmission")
        flat.inputs["Color"].default_value = (*rgb(color), 1)
        m.node_tree.links.new(flat.outputs[0], m.node_tree.nodes.get("Material Output").inputs["Surface"])
    return m


def assign(obj, material):
    obj.data.materials.append(material)
    return obj


def box(name, pos, scale, material, bevel=.07):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, material)
    if bevel:
        mod = obj.modifiers.new("Machined edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def sphere(name, pos, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    assign(obj, material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def cylinder(name, pos, radius, depth, material, rotation=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=pos)
    obj = bpy.context.object
    obj.name = name
    if rotation:
        obj.rotation_euler = rotation
    assign(obj, material)
    mod = obj.modifiers.new("Soft rim", "BEVEL")
    mod.width = .025
    mod.segments = 2
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def beam(name, start, end, radius, material):
    a, b = Vector(start), Vector(end)
    obj = cylinder(name, (a + b) / 2, radius, (b - a).length, material)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


def mesh(name, verts, faces, material):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return assign(obj, material)


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def scene3d(number, ground="18343B", eye=(8, -12, 8), target=(0, 0, .4), ortho=10):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.render.resolution_x = 640 if number < 4 else 400
    scene.render.resolution_y = 280 if number < 4 else 170
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 100
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("Blue-hour atmosphere")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.22, .30, .40, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .45
    scene.world = world
    floor = box("Environment", (0, 0, -.5), (200, 200, .4), mat("Environment material", ground), .0)
    bpy.ops.object.camera_add(location=eye)
    camera = bpy.context.object
    camera.data.type = "PERSP"
    camera.data.lens = 52
    aim(camera, target)
    scene.camera = camera
    for name, pos, power, color, size in [
        ("Warm key", (-3, -4, 9), 1700, (1, .77, .48), 7),
        ("Cool fill", (6, 1, 6), 1300, (.42, .68, 1), 5),
        ("Sun rim", (-1, 5, 6), 2100, (1, .58, .26), 4),
    ]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        lamp = bpy.context.object
        lamp.name = name
        lamp.data.energy = power
        lamp.data.color = color
        lamp.data.shape = "DISK"
        lamp.data.size = size
        aim(lamp, (0, 0, 0))
    return scene


def smoke(x, y, z, scale=1):
    def volume(name, fire=False):
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        shader = nodes.new("ShaderNodeVolumePrincipled")
        shader.inputs["Color"].default_value = (.12, .14, .15, 1)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6
        noise.inputs["Detail"].default_value = 5
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = .32
        ramp.color_ramp.elements[1].position = .72
        density = nodes.new("ShaderNodeMath")
        density.operation = "MULTIPLY"
        density.inputs[1].default_value = 4 if fire else 7
        material.node_tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        material.node_tree.links.new(ramp.outputs[0], density.inputs[0])
        material.node_tree.links.new(density.outputs[0], shader.inputs["Density"])
        if fire:
            shader.inputs["Emission Color"].default_value = (1, .17, .012, 1)
            material.node_tree.links.new(density.outputs[0], shader.inputs["Emission Strength"])
        material.node_tree.links.new(shader.outputs[0], output.inputs["Volume"])
        return material
    soot, flame, core = volume("Turbulent soot"), volume("Turbulent flame", True), volume("Fire heart", True)
    for i in range(5):
        sphere("Soot plume", (x + .13 * i, y, z + .42 * i * scale),
               ((.32 + i * .1) * scale, (.30 + i * .08) * scale, .5 * scale), soot)
    sphere("Flame", (x, y, z), (.27 * scale, .27 * scale, .7 * scale), flame)
    sphere("Flame heart", (x, y - .08, z - .1), (.13 * scale, .16 * scale, .4 * scale), core)


def ship(pos, scale=1, angle=0, burning=False):
    before = set(bpy.data.objects)
    hull = mat("Marine steel", "314C5D", .65, .3)
    red = mat("Antifouling red", "8E3D32", .25)
    white = mat("Tanker deck", "D5D7C8", .35)
    pipe = mat("Silver pipe", "899BA5", .8, .23)
    mesh("Ocean tanker hull", [(-3, -.75, 0), (2.1, -.75, 0), (3, 0, .1), (2.1, .75, 0), (-3, .75, 0),
         (-2.8, -.6, -.65), (2.0, -.6, -.65), (2.7, 0, -.4), (2, .6, -.65), (-2.8, .6, -.65)],
         [(0, 1, 2, 3, 4), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0), (5, 9, 8, 7, 6)], hull)
    box("Boot stripe", (-.1, 0, -.34), (5.4, 1.3, .20), red)
    for x in (-1.4, -.45, .5, 1.45):
        cylinder("Cargo tank", (x, 0, .12), .50, .32, white)
    for y in (-.5, .5):
        beam("Deck piping", (-2, y, .25), (2, y, .25), .045, pipe)
    box("Bridge", (-2.35, 0, .55), (.7, 1.05, 1.1), white)
    box("Bridge window", (-2.0, -.02, .83), (.04, .92, .23), hull, .01)
    beam("Mast", (-2.35, 0, 1.1), (-2.35, 0, 1.8), .035, pipe)
    if burning:
        smoke(.65, 0, .5, .8)
    transform = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Scale(scale, 4)
    for obj in set(bpy.data.objects) - before:
        obj.matrix_world = transform @ obj.matrix_world


def car(pos, scale=1, angle=0):
    before = set(bpy.data.objects)
    steel = mat("Armoured lacquer", "293E46", .75, .2)
    glass = mat("Tinted windows", "467180", .7, .12)
    tire = mat("Rubber", "121A1D", rough=.8)
    chrome = mat("Wheel hubs", "A2B1B8", .9, .2)
    box("SUV body", (0, 0, .45), (3.4, 1.5, .7), steel, .16)
    box("SUV cabin", (-.15, 0, 1.03), (1.9, 1.34, .75), steel, .14)
    box("Windshield", (.82, 0, 1.13), (.035, 1.20, .48), glass, .01)
    for y in (-.68, .68):
        for x in (-.65, .2):
            box("Side glass", (x, y, 1.13), (.73, .025, .46), glass, .02)
    for x in (-1, 1):
        for y in (-.77, .77):
            cylinder("All-terrain tire", (x, y, .30), .38, .20, tire, (math.pi / 2, 0, 0))
            cylinder("Metal hub", (x, y * 1.13, .30), .20, .025, chrome, (math.pi / 2, 0, 0))
    for y in (-.5, .5):
        box("Headlamp", (1.72, y, .57), (.03, .30, .16), mat("Headlamp light", "FFF0B5", emission=True), .02)
    transform = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Scale(scale, 4)
    for obj in set(bpy.data.objects) - before:
        obj.matrix_world = transform @ obj.matrix_world


def illustrate(number):
    if number == 1:
        scene = scene3d(number, "A48A66", eye=(9, -13, 11), target=(0, 0, -.3), ortho=12)
        bpy.data.objects["Environment"].location.z = -2.1
        earth = [mat("Copper stratum", color, .12, .85) for color in ("8F674A", "AE8257", "C79C65", "D8B27B")]
        for tier in range(5):
            outer, inner, z = 5.8 - tier * .85, 4.9 - tier * .85, .7 - tier * .36
            verts = []
            for radius in (outer, inner):
                for i in range(96):
                    a = 2 * math.pi * i / 96
                    r = radius + .20 * math.sin(3 * a) + .12 * math.sin(7 * a)
                    verts.append((r * math.cos(a), r * .72 * math.sin(a), z + .06 * math.sin(11 * a)))
            verts.extend([(x, y, zz - .37) for x, y, zz in verts[96:]])
            faces = [(i, (i + 1) % 96, (i + 1) % 96 + 96, i + 96) for i in range(96)]
            faces.extend([(i + 96, (i + 1) % 96 + 96, (i + 1) % 96 + 192, i + 192) for i in range(96)])
            mesh("Terraced copper pit", verts, faces, earth[tier % 4])
        yellow = mat("Excavator enamel", "E6AF39", .4)
        dark = mat("Tracks and cab", "20353A", .6)
        equipment_before = set(bpy.data.objects)
        box("Excavator track", (1.6, -2.8, .9), (1.8, .9, .28), dark)
        box("Excavator body", (1.6, -2.8, 1.25), (1.25, .8, .5), yellow)
        box("Glazed cab", (1.3, -2.8, 1.65), (.6, .7, .5), dark)
        beam("Main boom", (1.8, -2.8, 1.5), (2.8, -2.8, 2.5), .15, yellow)
        beam("Dipper arm", (2.8, -2.8, 2.5), (3.5, -2.8, 1.2), .10, yellow)
        box("Bucket", (3.5, -2.8, 1.1), (.6, .8, .5), dark)
        for obj in set(bpy.data.objects) - equipment_before:
            obj.location.y -= 1.7
        rock = mat("Fractured overburden", "947853", rough=.95)
        for i in range(70):
            a = random.uniform(0, math.tau)
            r = random.uniform(5.7, 8.5)
            s = random.uniform(.10, .45)
            sphere("Overburden rock", (r * math.cos(a), r * .72 * math.sin(a), -.5), (s, s * .8, s * .55), rock)
        for x in (-4, -2.8, -1.6):
            box("Mine buildings", (x, 2.7, 1.15), (1, .6, .65), mat("Dusty concrete", "BDBBAA"))
    elif number == 2:
        scene = scene3d(number, "6A735F", eye=(9, -13, 6), target=(0, 0, 1.4), ortho=11)
        stone = mat("Limestone", "C4B38D", rough=.85)
        dark = mat("Gate iron", "26363C", .6)
        road = mat("Road asphalt", "303C40", rough=.9)
        box("Base road", (0, -1.8, -.2), (4, 14, .16), road)
        for x in (-3.2, 3.2):
            box("Gate pillar", (x, 0, 1.75), (.85, 1, 3.8), stone)
            box("Pillar cap", (x, 0, 3.7), (1.08, 1.2, .18), stone)
        box("Monumental sign", (0, 0, 3.05), (6, .45, .75), dark)
        f = bpy.data.curves.new("Fort Hood lettering", "FONT")
        f.body = "FORT HOOD"
        f.align_x = "CENTER"
        f.size = .5
        obj = bpy.data.objects.new("Base identification", f)
        bpy.context.collection.objects.link(obj)
        obj.location = (0, -.245, 2.87)
        obj.rotation_euler = (math.pi / 2, 0, 0)
        assign(obj, mat("Sign lettering", "DED3B4", .4))
        for x in range(-9, 10):
            if abs(x) > 2:
                beam("Fence rail", (x * .55, .2, 0), (x * .55, .2, 1.9), .025, dark)
        box("Barracks", (0, 5, 1.15), (10, 3, 2.8), stone)
        for x in range(-4, 5):
            box("Barracks window", (x, 3.47, 1.65), (.55, .025, .7), dark, .01)
        beam("Flagpole", (-4, -.4, 0), (-4, -.4, 5), .035, dark)
        box("Flag blue canton", (-3.72, -.4, 4.7), (.5, .03, .4), mat("Flag blue", "33536F"), .0)
        for i in range(7):
            box("Flag stripe", (-3.37, -.39, 4.85 - i * .075), (1.1, .035, .036), mat("Flag red", "AE5A49"), .0)
    elif number == 3:
        scene = scene3d(number, "174C64", eye=(9, -13, 10), target=(0, .6, .3), ortho=14)
        for pos, size, angle, fire in [((-2, -1, .05), 1, -.18, True), ((3, 2, .05), .65, -.1, True),
                                      ((-4, 4, .05), .47, .1, False), ((.5, 5.5, .05), .4, .1, False), ((5.5, 6, .05), .35, -.1, False)]:
            ship(pos, size, angle, fire)
        water = mat("Sea wake", "81B8B9", .2, .25)
        for x, y in [(-5, -1), (1, 2), (-5, 4)]:
            box("Wake", (x, y, -.27), (2, .08, .01), water, .0)
    elif number == 4:
        scene = scene3d(number, "5B6159", eye=(10, -15, 9), target=(0, 1, 1), ortho=12)
        concrete = [mat("Sandstone city", c, rough=.85) for c in ("999E91", "B8B29A", "6D817E")]
        for row in range(4):
            for col in range(7):
                h = random.uniform(1.0, 3.2)
                x, y = (col - 3) * 1.35, row * 1.5
                box("City block", (x, y, h / 2 - .3), (1.05, 1, h), concrete[(col + row) % 3], .04)
                for z in (.5, 1.15, 1.8):
                    if z < h - .4:
                        box("Dark windows", (x, y - .51, z), (.62, .025, .20), mat("Window shadow", "344B50"), .0)
        smoke(1.7, 2.5, 2, 1.4)
    elif number == 5:
        scene = scene3d(number, "2C6572", eye=(9, -13, 8), target=(0, 0, .8), ortho=12)
        concrete = mat("Dam concrete", "9AA9A5", .1, .75)
        white = mat("Spillway foam", "CDE7DF", .1, .2)
        box("Dam body", (0, 1.2, 1), (11, 1.6, 2.8), concrete)
        for x in range(-5, 6, 2):
            box("Dam buttress", (x, 0, 1.2), (.6, 2.5, 3.3), concrete)
            box("Spillway", (x + .9, -.1, .8), (1.1, .15, 2.3), white)
        box("Crest road", (0, 1.2, 2.58), (11.4, 2, .12), mat("Dam crest", "4A5E62"))
        for x in (-4, 0, 4):
            sphere("River foam", (x, -1.5, -.25), (1.4, .7, .06), white)
        smoke(3.1, 2, 2, .9)
    elif number == 6:
        scene = scene3d(number, "1B5A6F", eye=(8, -12, 9), target=(0, 0, 0), ortho=10)
        boat = mat("Weathered timber", "A66C3E", rough=.75)
        rim = mat("Painted gunwale", "52A4A2", .2)
        verts = [(-3, 0, .3), (-2, -1, 0), (2, -1, 0), (3, 0, .3), (2, 1, 0), (-2, 1, 0), (-2, 0, -.35), (2, 0, -.35)]
        mesh("Empty fishing pirogue", verts, [(0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 6, 7), (5, 0, 6)], boat)
        for x in (-1.4, 0, 1.4):
            box("Boat seat", (x, 0, .05), (.24, 1.65, .12), rim)
        bpy.ops.mesh.primitive_torus_add(major_radius=.52, minor_radius=.13, location=(2, -2, -.12))
        assign(bpy.context.object, mat("Rescue buoy", "E79240"))
        for x in range(-4, 5, 2):
            box("Wave highlight", (x, 2, -.28), (1.1, .045, .01), mat("Atlantic glint", "8DC1BD"), .0)
    elif number == 9:
        scene = scene3d(number, "1C6275", eye=(8, -12, 11), target=(0, 0, .1), ortho=9)
        surf = mat("Surfboard ivory", "EEE7D5", .15, .25)
        sphere("Unoccupied surfboard", (1, -.4, -.12), (.48, 2.5, .14), surf).rotation_euler.z = -.5
        sphere("Board stripe", (1, -.4, .015), (.07, 2.2, .015), mat("Board ochre stripe", "C48945"))
        fin = mat("Dorsal fin", "536A70", .1)
        mesh("Shark fin", [(-1.8, .4, -.25), (-.7, .4, -.25), (-1.25, .4, 1.0), (-1.8, .55, -.25), (-.7, .55, -.25), (-1.25, .55, 1.0)],
             [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], fin)
        foam = mat("Sea foam", "B9DAD3", rough=.2)
        for i in range(20):
            sphere("Breaking swell", (-5 + i * .55, 2.6 + math.sin(i * .3) * .3, -.18), (.55, .20, .13), foam)
    elif number == 15:
        scene = scene3d(number, "77796A", eye=(10, -13, 7), target=(0, .5, .6), ortho=11)
        box("City street", (0, 0, -.25), (20, 5, .1), mat("Asphalt", "3C4D51"), .0)
        for x in range(-8, 9, 3):
            box("Road stripe", (x, 0, -.18), (1.6, .08, .01), mat("Road paint", "DBD4AF"), .0)
        car((.6, -.2, -.05), 1, -.13)
        car((-3.7, 1, -.05), .8, -.13)
        stone = mat("Loose stones", "AAA693", rough=.9)
        for x, y in [(3, -1.2), (2.6, -1.5), (3.4, -.8), (1.8, -1.3)]:
            sphere("Stone on road", (x, y, -.05), (.14, .10, .1), stone)
        for x in range(-6, 7, 3):
            box("Caracas streetscape", (x, 6, 1.9), (2.5, 2, 4.3), mat("Stucco", "BCB09A"))
    elif number == 24:
        scene = scene3d(number, "526364", eye=(8, -14, 7), target=(0, .5, 1), ortho=11)
        concrete = mat("Tunnel concrete", "8A9994", rough=.85)
        verts = []
        for y in (0, 3):
            for radius in (3.5, 2.6):
                for i in range(33):
                    a = i * math.pi / 32
                    verts.append((radius * math.cos(a), y, radius * math.sin(a) - .2))
        faces = []
        for i in range(32):
            faces.extend([(i, i + 1, i + 34, i + 33), (i + 33, i + 34, i + 100, i + 99), (i, i + 66, i + 67, i + 1)])
        mesh("Concrete tunnel portal", verts, faces, concrete)
        box("Tunnel darkness", (0, 3, 1.4), (5.2, .1, 3.2), mat("Tunnel void", "17242A"), .0)
        box("Tunnel road", (0, -2, -.26), (5.2, 12, .1), mat("Road blacktop", "34434A"), .0)
        smoke(.4, 1, .25, 1.4)
        for x in (-1.5, 1.5):
            box("Road marking", (x, -2.5, -.19), (.08, 4, .01), mat("Reflective paint", "D6CCAF"), .0)
    elif number == 32:
        scene = scene3d(number, "9D8765", eye=(8, -12, 7), target=(0, 0, 1), ortho=8)
        silver = mat("Metal lids", "C6CEC4", .6, .28)
        for x, color in [(-2.2, "3E7979"), (0, "39784E"), (2.2, "A65649")]:
            painted = mat("Ballot drum paint", color, .45, .3)
            cylinder("Marble ballot drum", (x, .6, .6), .83, 1.8, painted)
            cylinder("Sealed drum lid", (x, .6, 1.53), .88, .10, silver)
            box("Marble ballot slot", (x, .6, 1.60), (.50, .12, .03), mat("Ballot slot", "1F3034"), .03)
            box("Ballot label", (x, -.235, .65), (.60, .025, .45), mat("Paper label", "E9DFBC"), .01)
        marble = mat("Glass marbles", "CADFC4", .5, .08)
        for i in range(13):
            sphere("Voting marble", (-2.8 + i * .4, -1.5 + math.sin(i) * .18, -.15), (.12, .12, .12), marble)
    elif number == 41:
        scene = scene3d(number, "596B5C", eye=(8, -12, 7), target=(0, 0, .7), ortho=9)
        stone = mat("Polished memorial granite", "A4AEA4", .15, .30)
        box("Symbolic memorial", (-.7, .4, .75), (2.4, .65, 2.2), stone, .16)
        box("Memorial plinth", (-.7, .4, -.10), (3, 1.25, .28), stone)
        white = mat("White flowers", "EBE2C3", rough=.65)
        green = mat("Flower stems", "56745A", rough=.8)
        for i in range(8):
            x, y = .8 + i * .12, -.8 + math.sin(i) * .3
            beam("Stem", (x, y, -.23), (x - .4, y + .4, .15), .025, green)
            for j in range(5):
                a = j * math.tau / 5
                sphere("Petal", (x - .4 + .09 * math.cos(a), y + .4 + .09 * math.sin(a), .17), (.11, .08, .04), white)
        skyline = mat("Omaha skyline", "8B9C94", .1, .8)
        for x, h in [(-5, 2.6), (-3.7, 1.9), (-2.5, 3.2), (-1.3, 4.2), (0, 2.7), (1.3, 2.2), (2.5, 3.5), (3.7, 2)]:
            box("Distant skyline", (x, 9, h / 2), (.8, 1, h), skyline, .02)
    elif number == 44:
        scene = scene3d(number, "24596A", eye=(8, -12, 10), target=(0, 0, 1.8), ortho=11)
        metal = mat("Jet fuselage", "91A5AD", .75, .25)
        dark = mat("Jet canopy", "2B444F", .6, .12)
        sphere("Fighter fuselage", (0, 0, 2), (.38, 3.1, .37), metal)
        sphere("Cockpit", (0, -1.15, 2.28), (.26, .68, .22), dark)
        mesh("Swept fighter wings", [(0, -1.1, 2), (-3.1, 1.2, 2), (-2.9, 1.6, 2), (0, .7, 2), (3.1, 1.6, 2), (3.1, 1.2, 2)],
             [(0, 1, 2, 3), (0, 3, 4, 5)], metal)
        mesh("Vertical stabilizer", [(0, 1.4, 2), (0, 2.6, 2), (0, 2.1, 3.4), (0, 1.6, 3.3)], [(0, 1, 2, 3)], metal)
        for x in (-.65, .65):
            mesh("Tailplane", [(0, 1.5, 2), (x * 2, 2.5, 2), (x * 2, 2.8, 2), (0, 2.5, 2)], [(0, 1, 2, 3)], metal)
        cylinder("Engine exhaust", (0, 2.4, 2), .25, .6, dark, (math.pi / 2, 0, 0))
        for i in range(7):
            sphere("Sea whitecap", (-5 + i * 1.5, 4, -.25), (.6, .06, .02), mat("Whitecaps", "8CB6B3"))
    elif number == 47:
        scene = scene3d(number, "849D9A", eye=(8, -12, 7), target=(0, 0, 1), ortho=8)
        white = mat("Laboratory polymer", "D8E4DF", .12, .25)
        glass = mat("Frosted test tubes", "A7D0CE", .25, .17)
        red = mat("Biohazard caps", "A54D45", .25, .3)
        box("Medical tray", (0, 0, .0), (5, 2.3, .25), white)
        box("Test tube rack", (0, .25, .60), (4.2, 1.3, .25), white)
        for i in range(5):
            x = -1.6 + i * .8
            cylinder("Sample tube", (x, .25, .85), .21, 1.9, glass)
            cylinder("Sample fluid", (x, .25, .18), .18, .40, mat("Diagnostic reagent", "C58E59", .1, .17))
            cylinder("Red safety cap", (x, .25, 1.85), .25, .22, red)
            box("Sample ID label", (x, .032, 1.05), (.25, .025, .48), white, .01)
        box("Clinical backdrop", (0, 5, 2), (12, .3, 5), mat("Clinic wall", "ADC2B6"))
        box("Medical cross vertical", (2, 4.8, 2.6), (.35, .05, 1.5), red, .02)
        box("Medical cross horizontal", (2, 4.77, 2.6), (1.5, .05, .35), red, .02)
    else:
        raise ValueError(number)
    scene.render.filepath = str(ASSETS / f"{number:02d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"CARD {number:02d} RENDERED", flush=True)


# Original simplified coastline geometry: no external cartographic data.
LAND = [
    [(-168, 72), (-140, 69), (-126, 56), (-125, 49), (-116, 32), (-105, 23), (-97, 19), (-88, 18), (-82, 9), (-77, 8), (-85, 22), (-81, 25), (-80, 32), (-67, 45), (-56, 52), (-66, 59), (-80, 63), (-94, 72), (-120, 75)],
    [(-74, 59), (-52, 61), (-22, 78), (-43, 83), (-62, 80)],
    [(-81, 12), (-70, 12), (-61, 9), (-50, -1), (-35, -6), (-42, -22), (-53, -34), (-67, -55), (-75, -49), (-72, -28), (-81, -5)],
    [(-17, 36), (-2, 36), (12, 33), (25, 32), (34, 28), (43, 12), (50, 11), (42, -2), (39, -16), (31, -29), (18, -35), (12, -27), (10, -8), (-2, 5), (-13, 7), (-17, 18)],
    [(-10, 36), (-10, 44), (-1, 48), (5, 55), (8, 59), (5, 69), (21, 71), (33, 65), (44, 68), (66, 72), (98, 77), (126, 73), (151, 70), (177, 65), (164, 57), (156, 48), (143, 44), (137, 35), (127, 40), (122, 27), (108, 20), (104, 10), (98, 7), (93, 22), (85, 21), (78, 8), (72, 19), (67, 25), (57, 24), (52, 16), (43, 12), (35, 30), (26, 40), (20, 40), (14, 45), (9, 43), (2, 43)],
    [(112, -22), (122, -14), (135, -12), (142, -11), (147, -21), (154, -28), (150, -37), (138, -39), (128, -34), (115, -35)],
    [(47, -13), (50, -17), (47, -26), (43, -25)],
    [(-8, 50), (-5, 59), (0, 58), (2, 51)],
    [(130, 31), (136, 35), (141, 41), (144, 44), (141, 34)],
    [(96, 5), (104, -5), (119, -8), (133, -4), (141, -3), (151, -6), (145, -10), (128, -8), (115, -10), (104, -7)],
    [(166, -34), (173, -40), (178, -39), (174, -45), (168, -47), (166, -43)],
    [(119, 18), (123, 17), (126, 8), (123, 5), (120, 11)],
    [(44, 0), (43, -3), (41, -2)],
]

INK = "142B35"
PAPER = "F2EDE0"
PALE = "E4DEC9"
GOLD = "DDB873"
MUTED = "9CAFB1"
BG = "101F29"
PANEL = "142D38"
TEAL = "26756E"
STATUS_COLOR = {"CONFIRMED": "26756E", "CLAIM": "A5632C", "OFFICIAL": "426A92", "DEVELOPING": "656188", "DISPUTED": "AB4F48"}
COLORS = {}
FONT_PATH = Path("/usr/share/fonts/truetype/noto")


def ui_mat(color):
    if color not in COLORS:
        COLORS[color] = mat("Ink " + color, color, emission=True)
    return COLORS[color]


def rect(x, y, w, h, color, z=0):
    return mesh("Panel", [(x, 1024 - y, z), (x + w, 1024 - y, z),
                          (x + w, 1024 - y - h, z), (x, 1024 - y - h, z)], [(0, 1, 2, 3)], ui_mat(color))


def path(points, color, width=.6, z=.3):
    data = bpy.data.curves.new("Rule", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = width / 2
    data.resolution_u = 1
    data.bevel_resolution = 0
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, (x, y) in zip(spline.points, points):
        p.co = (x, 1024 - y, z, 1)
    obj = bpy.data.objects.new("Rule", data)
    bpy.context.collection.objects.link(obj)
    assign(obj, ui_mat(color))
    return obj


def disc(x, y, radius, color, z=.5):
    verts = [(x + radius * math.cos(i * math.tau / 40), 1024 - y + radius * math.sin(i * math.tau / 40), z) for i in range(40)]
    return mesh("Map marker", verts, [tuple(range(40))], ui_mat(color))


def txt(body, x, y, size, color=PALE, bold=False, width=None, serif=False, z=1):
    curve = bpy.data.curves.new("Typeset text", "FONT")
    curve.body = body
    curve.size = size * 1.32
    curve.resolution_u = 2
    curve.font = FONTS["serif" if serif else "bold" if bold else "regular"]
    obj = bpy.data.objects.new(body[:36], curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, 1024 - y - size, z)
    assign(obj, ui_mat(color))
    if width:
        bpy.context.view_layer.update()
        if obj.dimensions.x > width:
            obj.scale.x = width / obj.dimensions.x
    return obj


def wrapped(body, x, y, size, width, lines=2, color=INK, bold=False):
    # Exact font width, rather than character count, governs line wrapping.
    words = body.split()
    rows, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        probe = txt(candidate, -2000, -2000, size, bold=bold)
        bpy.context.view_layer.update()
        length = probe.dimensions.x
        bpy.data.objects.remove(probe, do_unlink=True)
        if length > width and current:
            rows.append(current)
            current = word
        else:
            current = candidate
    if current:
        rows.append(current)
    if len(rows) > lines:
        rows = rows[:lines - 1] + [" ".join(rows[lines - 1:])]
    for i, row in enumerate(rows):
        txt(row, x, y + i * size * 1.15, size, color, bold, width)
    return len(rows)


def image_plane(number, x, y, w, h):
    obj = rect(x, y, w, h, "FFFFFF", .15)
    uv = obj.data.uv_layers.new(name="Card UV")
    for loop, co in zip(uv.data, [(0, 1), (1, 1), (1, 0), (0, 0)]):
        loop.uv = co
    material = bpy.data.materials.new("Illustration texture")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(ASSETS / f"{number:02d}.png"))
    material.node_tree.links.new(texture.outputs["Color"], emit.inputs["Color"])
    material.node_tree.links.new(emit.outputs[0], out.inputs[0])
    obj.data.materials.clear()
    obj.data.materials.append(material)


def card(number, x, y, w, lead=False):
    item = NEWS[number - 1]
    _, country, title, status, date, time, source, _, _ = item
    h, ih = (142, 66) if lead else (116, 48)
    rect(x + 1, y + 2, w, h, "09151C", -.1)
    rect(x, y, w, h, PAPER)
    image_plane(number, x, y, w, ih)
    rect(x, y, w, 2, GOLD if lead else "7BA19A", .4)
    rect(x + 7, y + 7, 26 if lead else 21, 20 if lead else 17, GOLD if lead else PANEL, .5)
    txt(f"{number:02d}", x + 11, y + 9, 12 if lead else 10, INK if lead else PAPER, True, z=1.5)
    rect(x + (39 if lead else 34), y + 7, min(w - 48, len(country) * 5.5 + 12), 14, BG, .5)
    txt(country, x + (44 if lead else 39), y + 9, 7.8 if lead else 6.5, PAPER, True, width=w - 55, z=1.5)
    txt("3D ILLUSTRATION", x + w - 76, y + ih - 10, 5.0, "FFFFFF", width=70, z=1.5)
    title_size = 14.3 if lead else 10.0
    wrapped(title.upper(), x + 8, y + ih + 6, title_size, w - 16, 2, bold=True)
    cy = y + (103 if lead else 77)
    wrapped(CAPTIONS[number], x + 8, cy, 8.2 if lead else 6.9, w - 16, 2)
    sy = y + (123 if lead else 96)
    txt(status, x + 8, sy, 7.0 if lead else 6.2, STATUS_COLOR[status], True)
    txt(f"{date}  {time} UTC", x + (111 if lead else 74), sy, 6.3 if lead else 5.7, INK, width=w - (119 if lead else 82))
    txt("SOURCE: " + source, x + 8, sy + 9, 6.3 if lead else 5.8, "59676A", width=w - 16)


def cartography():
    rect(24, 112, 976, 180, PANEL)
    txt("THE WORLD, LOCATED", 36, 121, 9.4, GOLD, True)
    txt("48 NUMBERED PINS  /  APPROXIMATE LOCATIONS; LABELS DISPLACED FOR CLARITY", 435, 122, 6.7, MUTED, width=553)
    def project(lon, lat):
        return 39 + (lon + 180) / 360 * 946, 142 + (80 - lat) / 140 * 139
    for lat in (-40, 0, 40):
        a, b = project(-180, lat), project(180, lat)
        path([a, b], "25424B", .35, .15)
    for lon in range(-150, 181, 30):
        path([project(lon, 80), project(lon, -58)], "25424B", .35, .15)
    for polygon in LAND:
        coords = [project(lon, lat) for lon, lat in polygon]
        mesh("Original coastline", [(x, 1024 - y, .2) for x, y in coords], [tuple(range(len(coords)))], ui_mat("41616A"))
        path(coords + coords[:1], "6D898B", .5, .25)
    used = []
    order = [NEWS[i - 1] for i in (1, 2, 3)] + [row for row in NEWS if row[0] > 3]
    for item in order:
        number, _, _, _, _, _, _, lat, lon = item
        ax, ay = project(lon, lat)
        radius = 11 if number < 4 else 7.2
        candidates = []
        for dy in range(-72, 73, 18):
            for dx in range(-108, 109, 19):
                px, py = ax + dx, ay + dy
                if 38 + radius < px < 986 - radius and 145 + radius < py < 280 - radius:
                    if all(abs(px - qx) > radius + qr + 2 or abs(py - qy) > radius + qr + 2 for qx, qy, qr in used):
                        candidates.append((dx * dx + dy * dy * 1.2, px, py))
        if not candidates:
            raise RuntimeError(f"No collision-free pin position for {number}")
        _, px, py = min(candidates)
        used.append((px, py, radius))
        if abs(px - ax) + abs(py - ay) > 3:
            path([(ax, ay), (px, py)], "68858A", .45, .35)
            disc(ax, ay, 1.3, GOLD if number < 4 else "A2B8B3", .38)
        if number < 4:
            disc(px, py, radius + 5, "293C3D", .4)
            disc(px, py, radius + 2, "796C49", .45)
        disc(px, py, radius, GOLD if number < 4 else TEAL if number in CARDS else BG, .55)
        txt(f"{number:02d}", px - (7.2 if number < 4 else 4.6), py - (6 if number < 4 else 4), 10 if number < 4 else 6.6,
            INK if number < 4 else PAPER, True, z=1.7)


def compose():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COLORS.clear()
    global FONTS
    FONTS = {
        "regular": bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        "bold": bpy.data.fonts.load(str(FONT_PATH / "NotoSansDisplay-CondensedBold.ttf")),
        "serif": bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
    }
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 100
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Page world")
    scene.world.color = (0, 0, 0)
    bpy.ops.object.camera_add(location=(512, 512, 900))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1024
    scene.camera = camera
    rect(0, 0, 1024, 1024, BG, -1)
    rect(24, 12, 38, 3, GOLD)
    txt("SUNDAY, 6 DECEMBER 2026 —", 24, 21, 10.3, GOLD, True)
    txt("VOL. 001  /  EDITORIAL PROOF", 735, 21, 8.1, GOLD, True, width=265)
    masthead = txt("THE WORLD IN ONE DAY", 22, 32, 52, PAPER, True, 980, serif=True)
    masthead.data.space_character = 1.5
    txt("48 STORIES  •  13 PICTURE CARDS  •  WORLD MAP WITH NUMBERED PINS", 24, 87, 8.5, PALE, True, width=700)
    txt("DECEMBER 06 / 2026", 826, 87, 8.2, MUTED, width=174)
    path([(24, 104), (1000, 104)], GOLD, 1)
    cartography()
    txt("THREE LEADS", 24, 300, 8.5, GOLD, True)
    txt("BRIEF DATA: DATELINES, UTC TIMES AND STATUS LABELS NOT ALL INDEPENDENTLY VERIFIED — SEE SOURCES.md", 172, 301, 6.5, MUTED, width=828)
    gap = 10
    leadw = (976 - 2 * gap) / 3
    for col, number in enumerate((1, 2, 3)):
        card(number, 24 + col * (leadw + gap), 318, leadw, True)
    smallw = (976 - 4 * gap) / 5
    for index, number in enumerate(CARDS[3:]):
        card(number, 24 + index % 5 * (smallw + gap), 470 + index // 5 * 126, smallw)
    # Timeline depicts the supplied roundup schedule, not validated event times.
    txt("UTC / BRIEF TIMELINE", 24, 724, 7.5, GOLD, True)
    start, end, ty = 187, 994, 739
    path([(start, ty), (end, ty)], "5D7479", .7)
    for hour in range(0, 25, 3):
        x = start + hour / 24 * (end - start)
        path([(x, ty - 3), (x, ty + 3)], MUTED, .6)
        txt(f"{hour:02d}", x - 5, 723, 5.8, MUTED)
    for number in CARDS:
        hour, minute = map(int, NEWS[number - 1][5].split(":"))
        x = start + (hour + minute / 60) / 24 * (end - start)
        disc(x, ty, 2.2 if number > 3 else 3, GOLD if number < 4 else "80B5AC", .7)
    path([(24, 750), (1000, 750)], "4A6268", .6)
    txt("THE COMPLETE 48-STORY REGISTER", 24, 760, 8.7, PAPER, True)
    txt("STATUS KEY", 435, 761, 5.8, MUTED, True)
    keyx = 492
    for status, color in STATUS_COLOR.items():
        rect(keyx, 762, 4, 5, color)
        txt(status, keyx + 7, 760, 5.9, PALE, True)
        keyx += {"CONFIRMED": 106, "CLAIM": 67, "OFFICIAL": 89, "DEVELOPING": 115, "DISPUTED": 85}[status]
    for index, item in enumerate(NEWS):
        number, country, title, status, date, time, source, _, _ = item
        col, row = index // 12, index % 12
        x, y = 24 + col * 246.5, 779 + row * 16.1
        if row % 2 == 0:
            rect(x - 1, y - 1, 237, 15.7, "142A34")
        txt(f"{number:02d}", x, y, 7.6, GOLD if number < 4 else "84B7AD", True)
        txt(country + " / " + title, x + 17, y, 7.4, PAPER, True, width=219)
        txt(f"{status} · {date} {time} UTC · {source}", x + 17, y + 8.3, 5.8, MUTED, width=219)
        rect(x + 12, y + 9.5, 2.3, 2.3, STATUS_COLOR[status])
    rect(24, 981, 976, 27, GOLD)
    txt("MARKETS*", 34, 988, 8.6, INK, True)
    txt("NASDAQ  −2.37%", 149, 987, 11.5, INK, True, width=192)
    txt("NIKKEI  −2.70%", 361, 987, 11.5, INK, True, width=192)
    txt("BRENT  $91.63", 574, 987, 11.5, INK, True, width=192)
    txt("*BRIEF QUOTES / CLOSE DATES UNVERIFIED", 790, 987, 5.9, INK, True, width=198)
    txt("ORIGINAL 3D EDITORIAL ILLUSTRATIONS • SOURCE ATTRIBUTIONS ABOVE; FULL LEDGER & DATE CORRECTIONS IN SOURCES.md", 24, 1014, 5.9, MUTED, width=976)
    scene.render.filepath = str(ASSETS / "entry.png")
    bpy.ops.render.render(write_still=True)
    print("ENTRY RENDERED: 1024 x 1024", flush=True)


if __name__ == "__main__":
    import sys
    flags = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--compose-only" not in flags:
        selected = [int(n) for n in flags[flags.index("--cards") + 1].split(",")] if "--cards" in flags else CARDS
        for identifier in selected:
            illustrate(identifier)
    if "--cards-only" not in flags:
        compose()
    # PNG writes above are synchronous; avoid this host's PulseAudio exit stall.
    sys.stdout.flush()
    sys.stderr.flush()
    import os
    os._exit(0)
