"""Session 3b: twelve original Blender dioramas and a flat editorial page.

Authored afresh without reading blender_scene.py. No downloaded imagery,
external maps, network, Pillow, or previous scene imports. Geographic polygons
below are authored from geographic knowledge (51 land components).
"""

import argparse
import math
import os
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from news3_data import ANCHOR, CARDS, DATE_CHECK, DRAND_ROUND, STORIES, TICKER

OUT = ROOT / "assets" / "session3"
OUT.mkdir(parents=True, exist_ok=True)
FONT_DIR = Path("/usr/share/fonts/truetype/noto")
FONTS = {
 "bold": bpy.data.fonts.load(str(FONT_DIR / "NotoSansDisplay-CondensedBold.ttf")),
 "regular": bpy.data.fonts.load(str(FONT_DIR / "NotoSansDisplay-Condensed.ttf")),
 "black": bpy.data.fonts.load(str(FONT_DIR / "NotoSansDisplay-CondensedBlack.ttf")),
}

# Equirectangular coastlines. Identical horizontal and vertical degree scale;
# latitude −58 to 82. Small islands are separate components, never scale icons.
LAND = [
 [(-168,72),(-157,71),(-151,70),(-145,70),(-139,69),(-135,69),(-130,70),(-125,70),(-121,70),(-117,69),(-113,69),(-110,68),(-106,68),(-102,68),(-98,68),(-96,67),(-94,69),(-90,69),(-89,67),(-86,68),(-83,67),(-82,64),(-85,61),(-90,58),(-94,58),(-95,55),(-92,53),(-86,55),(-82,55),(-79,59),(-78,62),(-75,64),(-73,63),(-71,61),(-69,59),(-66,60),(-64,60),(-61,58),(-59,55),(-56,53),(-56,51),(-59,50),(-62,50),(-66,49),(-68,48),(-64,48),(-61,46),(-64,44),(-67,45),(-70,43),(-71,41),(-74,40),(-75,37),(-76,35),(-80,33),(-81,29),(-80,26),(-81,25),(-82,27),(-83,29),(-85,30),(-88,30),(-90,29),(-94,29),(-97,26),(-97,22),(-96,20),(-94,18),(-91,18),(-90,20),(-87,21),(-87,18),(-88,16),(-85,15),(-83,15),(-83,12),(-81,9),(-79,9),(-77,9),(-77,7),(-79,8),(-82,8),(-84,10),(-86,11),(-88,13),(-91,14),(-94,16),(-97,16),(-100,17),(-103,18),(-105,20),(-105,23),(-108,25),(-110,29),(-112,31),(-114,31),(-114,28),(-112,25),(-110,24),(-110,23),(-112,24),(-114,27),(-115,29),(-117,32),(-119,34),(-122,37),(-124,40),(-124,44),(-124,48),(-127,50),(-130,54),(-134,57),(-138,59),(-141,60),(-145,60),(-149,61),(-151,59),(-153,59),(-153,57),(-156,56),(-160,55),(-164,54),(-164,56),(-160,58),(-162,60),(-166,61),(-166,64),(-169,65),(-168,67),(-165,68)],
 [(-81,12),(-78,9),(-77,7),(-77,3),(-79,1),(-81,-4),(-81,-7),(-78,-11),(-76,-15),(-73,-18),(-71,-22),(-71,-28),(-72,-34),(-73,-39),(-74,-43),(-75,-46),(-74,-49),(-71,-53),(-68,-55),(-66,-55),(-66,-52),(-69,-50),(-67,-47),(-65,-43),(-63,-41),(-62,-39),(-58,-38),(-56,-35),(-53,-33),(-51,-30),(-49,-28),(-48,-25),(-45,-23),(-41,-22),(-39,-18),(-38,-14),(-35,-9),(-35,-6),(-37,-3),(-41,-2),(-45,-1),(-49,0),(-50,3),(-52,4),(-55,6),(-58,7),(-61,9),(-63,10),(-66,11),(-69,12),(-72,11),(-74,11),(-76,9),(-78,9)],
 [(-17,21),(-16,24),(-14,27),(-13,28),(-10,30),(-10,33),(-6,36),(-2,35),(1,36),(5,37),(9,37),(11,34),(14,33),(18,31),(21,32),(25,32),(28,31),(32,31),(33,29),(34,26),(36,23),(38,20),(40,16),(43,12),(46,11),(50,12),(51,11),(50,8),(48,5),(45,2),(42,-1),(40,-4),(40,-9),(39,-12),(41,-16),(38,-20),(35,-22),(35,-26),(33,-29),(30,-31),(28,-33),(25,-34),(21,-35),(18,-34),(16,-29),(14,-24),(12,-18),(12,-12),(13,-8),(12,-5),(9,-2),(9,2),(8,4),(5,5),(1,5),(-3,5),(-5,5),(-8,5),(-11,7),(-13,9),(-15,11),(-17,14),(-17,17)],
 [(-10,36),(-9,39),(-9,43),(-6,44),(-2,43),(1,43),(3,43),(5,44),(7,44),(8,42),(10,43),(12,45),(13,45),(14,44),(15,42),(16,40),(18,40),(20,39),(20,37),(23,37),(24,38),(24,41),(27,41),(29,41),(30,42),(28,44),(30,46),(33,46),(35,46),(36,45),(38,47),(39,46),(40,44),(41,42),(42,41),(39,41),(36,42),(33,42),(30,41),(27,40),(26,39),(27,37),(30,36),(33,36),(36,36),(36,34),(35,32),(34,30),(35,28),(38,24),(40,20),(43,16),(44,13),(47,13),(50,15),(53,16),(56,18),(59,22),(58,24),(56,26),(53,26),(51,25),(50,27),(48,30),(50,30),(52,27),(54,26),(57,25),(60,25),(63,25),(66,25),(68,24),(70,22),(72,21),(73,18),(74,15),(76,10),(77,8),(79,9),(80,13),(81,16),(84,19),(87,21),(89,22),(91,22),(93,20),(94,17),(96,16),(98,16),(98,11),(99,8),(100,6),(101,3),(103,1),(104,2),(104,5),(102,8),(100,10),(100,13),(101,13),(103,11),(105,9),(107,10),(109,12),(109,15),(108,18),(106,20),(108,21),(110,21),(111,22),(114,22),(117,23),(119,25),(121,28),(122,31),(121,34),(119,35),(120,37),(122,37),(124,40),(126,40),(126,37),(128,35),(130,35),(130,38),(129,41),(131,43),(135,43),(138,47),(140,50),(141,53),(140,55),(138,55),(135,54),(137,57),(141,59),(145,59),(148,60),(152,59),(156,57),(157,54),(159,52),(160,54),(161,57),(164,60),(168,60),(173,62),(179,65),(179,69),(173,70),(169,69),(165,70),(160,70),(156,72),(151,71),(145,72),(140,72),(135,71),(131,71),(127,73),(122,74),(117,73),(113,74),(108,76),(103,77),(98,76),(95,74),(90,74),(86,73),(82,72),(78,72),(74,70),(70,69),(67,68),(63,68),(60,70),(57,70),(54,68),(51,67),(48,68),(45,68),(42,67),(41,65),(38,64),(35,65),(33,67),(31,69),(29,71),(25,71),(22,70),(20,68),(17,67),(15,66),(13,64),(11,62),(7,61),(5,59),(6,58),(8,58),(10,60),(11,58),(12,56),(12,55),(10,54),(8,55),(8,57),(6,57),(5,54),(4,52),(2,51),(0,49),(-2,49),(-5,48),(-4,46),(-1,44),(-3,44),(-6,44),(-9,43)],
 [(113,-22),(114,-26),(115,-30),(115,-33),(118,-35),(122,-34),(126,-33),(130,-32),(133,-32),(136,-35),(139,-36),(141,-38),(145,-39),(148,-38),(150,-36),(151,-33),(153,-29),(153,-25),(151,-22),(149,-20),(147,-18),(146,-16),(144,-14),(143,-11),(142,-11),(141,-14),(140,-17),(138,-17),(136,-15),(136,-13),(133,-12),(131,-12),(130,-14),(127,-14),(125,-15),(123,-17),(121,-18),(118,-20),(115,-21)],
 [(-73,60),(-65,61),(-58,63),(-51,65),(-48,68),(-45,71),(-41,74),(-24,77),(-20,80),(-28,82),(-42,82),(-55,81),(-61,78),(-67,76),(-72,72),(-74,67)],
 [(-8,50),(-5,50),(-3,51),(1,51),(2,53),(-1,55),(-2,57),(-3,59),(-5,59),(-6,57),(-5,55),(-4,54),(-5,52)],
 [(-11,52),(-10,55),(-8,56),(-6,55),(-6,52),(-8,51)],
 [(-24,64),(-22,66),(-19,67),(-15,66),(-13,65),(-16,64),(-20,63)],
 [(7,58),(8,61),(12,64),(14,66),(17,69),(22,70),(27,71),(31,70),(28,68),(25,66),(24,64),(20,63),(19,60),(17,58),(15,56),(13,56),(12,58),(10,59)],
 [(8,41),(9,43),(9.5,41.5),(9,41)],
 [(8,39),(8.5,41),(9.5,41),(10,39.5),(9,39)],
 [(12,38),(13,38.5),(15.6,38),(15,36.7),(13.5,36.7)],
 [(23.5,35.2),(26.4,35.3),(25.5,34.9),(24,34.8)],
 [(32.3,35.1),(33,35.6),(34.6,35.7),(34,35),(33,34.6)],
 [(43,-12),(46,-14),(49,-13),(50,-16),(49,-20),(47,-25),(45,-26),(44,-24),(44,-20),(43,-16)],
 [(79.7,9.8),(81,8),(81.8,6.5),(80.5,5.8),(79.8,7)],
 [(95,5),(98,4),(100,1),(102,-1),(105,-5),(105,-6),(102,-5),(99,-2),(97,1)],
 [(105,-6),(109,-6),(112,-7),(114,-7),(115,-8),(112,-8.5),(108,-8)],
 [(109,7),(113,7),(116,5),(119,5),(118,2),(117,-1),(116,-4),(113,-4),(111,-2),(109,1)],
 [(119,-5),(120,-5.5),(122,-5),(123,-4),(122,-3),(121,-3),(121,0),(124,1),(125,1.5),(124,2),(121,1),(120,0)],
 [(130,-1),(134,-1),(138,-2),(141,-3),(145,-5),(148,-6),(151,-6),(151,-9),(148,-10),(145,-8),(142,-9),(139,-8),(137,-5),(134,-4),(132,-2),(130,-2)],
 [(120,18),(122,18),(123,16),(122,14),(121,13),(120,14)],
 [(119,12),(120,11),(119,9),(117,8),(118,10)],
 [(122,12),(125,12),(125,10),(123,9),(122,10)],
 [(123,9),(126,9),(127,7),(125,5),(123,7)],
 [(120,22),(121,25),(122,25),(122,23),(121,22)],
 [(130,31),(132,32),(132,34),(130,34),(129,33)],
 [(132,34),(134,34.5),(135,34),(134,33)],
 [(131,34),(134,35),(136,36),(138,38),(140,39),(141,41),(142,41),(142,39),(141,36),(139,35),(137,34),(135,34)],
 [(140,42),(141,45),(144,45),(146,44),(145,42),(143,42)],
 [(142,46),(143,49),(143,53),(141,54),(141,50)],
 [(146,-41),(148,-41),(148,-43),(147,-44),(145,-43),(144,-41)],
 [(172,-34),(174,-35),(176,-37),(178,-38),(178,-40),(176,-41),(174,-40),(175,-38),(173,-37)],
 [(173,-41),(174,-42),(172,-44),(170,-46),(167,-47),(166,-46),(168,-44),(170,-43)],
 [(-85,22),(-82,23),(-79,22),(-76,21),(-74,20),(-77,20),(-80,21),(-83,21)],
 [(-74,20),(-71,20),(-68,19),(-69,18),(-72,18)],
 [(-67,18.5),(-65,18.5),(-65,18),(-67,18)],
 [(-79,18.5),(-76,18.5),(-76,18),(-78,18)],
 [(-68,-53),(-65,-54),(-64,-55),(-68,-55),(-70,-54)],
 [(-59,-51),(-58,-51),(-57,-52),(-60,-52)],
 [(-56,47),(-53,47),(-53,49),(-55,51),(-57,50),(-59,48)],
 [(-78,61),(-74,63),(-69,65),(-65,67),(-63,70),(-67,72),(-72,71),(-76,68),(-78,65)],
 [(-85,63),(-82,65),(-80,64),(-81,62)],
 [(-115,69),(-110,70),(-106,72),(-110,74),(-116,73),(-119,71)],
 [(-125,72),(-122,74),(-118,74),(-119,72)],
 [(-100,73),(-94,75),(-86,76),(-80,79),(-81,82),(-89,82),(-97,80),(-100,77)],
 [(10,77),(15,80),(24,80),(25,78),(20,77)],
 [(47,-13),(48,-12),(49,-12),(49,-13)],
 [(115,-8),(116,-8),(117,-9),(119,-9),(120,-8),(118,-8)],
 [(124,-9),(127,-8),(128,-9),(125,-10)],
]
assert len(LAND) == 51, len(LAND)

def mat(name, color, metallic=0, rough=.55, flat=False):
    key = (name, flat)
    if key in MATERIALS:
        return MATERIALS[key]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color[:3], 1)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    node = nt.nodes.new('ShaderNodeEmission' if flat else 'ShaderNodeBsdfPrincipled')
    if flat:
        node.inputs['Color'].default_value = (*color[:3], 1)
        node.inputs['Strength'].default_value = 1
    else:
        node.inputs['Base Color'].default_value = (*color[:3], 1)
        node.inputs['Metallic'].default_value = metallic
        node.inputs['Roughness'].default_value = rough
    nt.links.new(node.outputs[0], out.inputs['Surface'])
    MATERIALS[key] = m
    return m

MATERIALS = {}
COLORS = {'ink':(.018,.045,.057), 'paper':(.94,.936,.89), 'white':(.99,.99,.97),
 'teal':(.045,.28,.30), 'gold':(.96,.64,.20), 'red':(.69,.04,.07),
 'sand':(.57,.39,.24), 'steel':(.25,.34,.38), 'blue':(.03,.21,.45),
 'green':(.055,.32,.18), 'orange':(.95,.22,.045), 'glass':(.12,.40,.50)}

def mm(c, flat=False, metal=0):
    return mat(str(c), COLORS.get(c,c) if isinstance(c,str) else c, metal, flat=flat)

def cube(name, loc, scale, color, bevel=0, rot=0, flat=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale; o.rotation_euler.z=rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mm(color,flat))
    if bevel:
        mod=o.modifiers.new('machined edges','BEVEL'); mod.width=bevel; mod.segments=2
        o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o

def sphere(name, loc, scale, color, metal=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mm(color,metal=metal))
    for p in o.data.polygons:p.use_smooth=True
    return o

def cyl(name, loc, radius, depth, color, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(mm(color))
    bevel=o.modifiers.new('rim bevel','BEVEL'); bevel.width=min(.04,radius*.12); bevel.segments=2
    o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o

def cone(name, loc, r1, r2, depth, color, vertices=32):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc)
    o=bpy.context.object;o.name=name;o.data.materials.append(mm(color));return o

def path(name, points, radius, color):
    cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.bevel_depth=radius;cv.bevel_resolution=2
    s=cv.splines.new('POLY');s.points.add(len(points)-1)
    for p,v in zip(s.points,points):p.co=(*v,1)
    o=bpy.data.objects.new(name,cv);bpy.context.collection.objects.link(o);o.data.materials.append(mm(color));return o

def mesh(name, points, faces, color, flat=False):
    me=bpy.data.meshes.new(name);me.from_pydata(points,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(mm(color,flat));return ob

def label3(s,loc,size=.3,color='white',rotation=(math.pi/2,0,0)):
    cu=bpy.data.curves.new('lettering','FONT');cu.body=s;cu.font=FONTS['bold'];cu.size=size;cu.align_x='CENTER';cu.extrude=.001
    ob=bpy.data.objects.new(s,cu);bpy.context.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=rotation;ob.data.materials.append(mm(color));return ob

def camera(loc,target,scale):
    bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=scale;bpy.context.scene.camera=c
    c.data.clip_end=5000

def reset(w=720,h=300):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=100
    sc.render.film_transparent=False;sc.world.color=(.18,.18,.18)
    if hasattr(sc.render,'dither_intensity'):sc.render.dither_intensity=0
    sc.view_settings.view_transform='AgX';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
    sc.render.threads_mode='FIXED';sc.render.threads=8
    for name,loc,power,size in [('large softbox',(-3,-4,9),1500,7),('rim',(5,2,7),1050,5)]:
        bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()

def render(pathname):
    sc=bpy.context.scene;sc.render.filepath=str(pathname);bpy.ops.render.render(write_still=True);print('SAVED',pathname,flush=True)

def base(color='sand'):
    cube('diorama plinth',(0,0,-.18),(10,5.4,.36),color,.18)

def building(x,y,w,d,h,color='paper',damaged=False):
    cube('concrete structure',(x,y,h/2),(w,d,h),color,.035)
    cube('roof parapet',(x,y,h+.04),(w+.08,d+.08,.10),'sand',.02)
    for k in range(max(1,int(h/.38))):
        for j in range(max(1,int(w/.32))):
            xx=x-w/2+.18+j*.32;zz=.23+k*.38
            if zz<h-.1:cube('recessed window',(xx,y-d/2-.012,zz),(.15,.025,.18),'ink',.012)
    if damaged:
        for j in range(5):
            cube('broken concrete',(x+random.uniform(-w/2,w/2),y+random.uniform(-d/2,d/2),h+.10),(.3,.26,.2),'sand',.025,random.random())

def person(x,y,z=0,shirt='teal'):
    sphere('head',(x,y,z+.68),(.10,.10,.12),(.53,.31,.20))
    cube('jacket',(x,y,z+.40),(.24,.16,.38),shirt,.06)
    for dx in [-.075,.075]:cube('trouser',(x+dx,y,z+.14),(.085,.10,.28),'ink',.025)
    path('arm',[(x-.14,y,z+.55),(x-.20,y-.06,z+.29)],.045,shirt)
    path('arm',[(x+.14,y,z+.55),(x+.20,y-.06,z+.29)],.045,shirt)

def palm(x,y,h=1.8):
    path('palm trunk',[(x,y,0),(x+.06,y,h)],.07,'sand')
    for a in range(7):
        an=a*math.tau/7;path('palm frond',[(x+.06,y,h),(x+.42*math.cos(an),y+.42*math.sin(an),h+.15),(x+.75*math.cos(an),y+.75*math.sin(an),h-.20)],.045,'green')

def boat(x,y,color='white',coastguard=False):
    p=[(x-1.8,y-.38,.08),(x+1.15,y-.38,.08),(x+1.85,y,.08),(x+1.15,y+.38,.08),(x-1.8,y+.38,.08),
       (x-1.65,y-.30,.47),(x+1.1,y-.30,.47),(x+1.6,y,.47),(x+1.1,y+.30,.47),(x-1.65,y+.30,.47)]
    mesh('cutwater hull',p,[(0,1,2,3,4),(5,9,8,7,6),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],color)
    cube('deck',(x-.3,y,.50),(2.5,.65,.12),'steel',.04)
    cube('wheelhouse',(x-.4,y,.94),(1.1,.54,.8),'white',.08)
    for xx in [-.72,-.38,-.04]:cube('bridge window',(x+xx,y-.28,1.08),(.23,.02,.26),'glass',.015)
    path('antenna',[(x-.6,y,1.36),(x-.6,y,2.0)],.025,'steel')
    for sy in [-.30,.30]:path('rail',[(x-1.55,y+sy,.75),(x+.8,y+sy,.75)],.025,'white')
    if coastguard:
        cube('red coastguard stripe',(x+.65,y-.385,.3),(.24,.025,.32),'red',rot=-.4)
        label3('COAST GUARD',(x-.5,y-.303,.79),.13,'ink')

def car(x,y,color='blue'):
    cube('carbon floor',(x,y,.22),(2.8,1.13,.10),'ink',.08)
    sphere('aero monocoque',(x-.1,y,.43),(1.0,.31,.20),color)
    cone('nose',(x+1.0,y,.38),.18,.10,.9,color,12).rotation_euler.y=math.pi/2
    cube('front wing',(x+1.25,y,.22),(.22,1.5,.10),'ink',.035)
    cube('rear wing',(x-1.2,y,.69),(.27,1.30,.12),color,.03)
    for xx in [-.91,.84]:
        for yy in [-.65,.65]:
            o=cyl('slick tire',(x+xx,y+yy,.38),.32,.25,'ink');o.rotation_euler.x=math.pi/2
            o=cyl('wheel hub',(x+xx,y+yy*1.16,.38),.13,.018,'steel');o.rotation_euler.x=math.pi/2
    sphere('helmet',(x-.20,y,.65),(.14,.14,.17),'gold')
    path('halo',[(x-.60,y-.22,.68),(x-.05,y-.22,.79),(x+.20,y,.79),(x-.05,y+.22,.79),(x-.60,y+.22,.68)],.032,'ink')
    label3('1',(x+.4,y-.32,.4),.25,'gold')

def chess_piece(x,y,white,kind):
    c='paper' if white else 'ink'
    cyl('piece foot',(x,y,.14),.25,.12,c)
    cone('turned stem',(x,y,.40),.18,.09,.46,c)
    cyl('collar',(x,y,.65),.17,.10,c)
    if kind in ['K','Q']:
        sphere('crown',(x,y,.81),(.16,.16,.17),c)
        if kind=='K':cube('king cross',(x,y,1.03),(.07,.07,.25),c);cube('cross bar',(x,y,1.06),(.22,.07,.06),c)
        else:
            for a in range(6):sphere('queen coronet',(x+.13*math.cos(a),y+.13*math.sin(a),.97),(.045,.045,.07),c)
    elif kind=='R':
        cyl('rook tower',(x,y,.80),.17,.26,c)
        for a in range(4):cube('battlement',(x+.12*math.cos(a*math.pi/2),y+.12*math.sin(a*math.pi/2),.97),(.11,.11,.16),c,.01)
    elif kind=='N':
        sphere('horse neck',(x,y,.80),(.12,.15,.22),c);sphere('horse muzzle',(x+.10,y-.06,.93),(.20,.12,.10),c)
    else:sphere('pawn head',(x,y,.80),(.14,.14,.14),c)

def make_card(n):
    reset();random.seed(20261206+n)
    if n==1:
        base((.40,.37,.29));cube('road',(0,-1,.01),(10,1.2,.04),'steel')
        for x,y,w,h in [(-3,1,1.4,2.3),(-1.4,1.2,1.3,3.2),(.1,1.1,1.2,1.9),(1.8,1.5,1.6,3),(3.5,1,1.3,2.1)]:building(x,y,w,1.25,h,damaged=True)
        for i in range(65):
            cube('rubble debris',(random.uniform(-4.6,4.6),random.uniform(-2.4,.7),.13),(.12+random.random()*.3,.12+random.random()*.25,.1+random.random()*.15),'sand',.03,random.random()*4)
        for x in [-1.8,.3,2.1]:person(x,-1.4,shirt='ink')
        palm(-4,-.2,2.1)
    elif n==2:
        base((.39,.52,.40));cube('counting table',(0,-.2,.68),(7,2,.20),'sand',.1)
        for x,c,initial in [(-2,'green','B'),(0,'red','D'),(2,'blue','COUNT')]:
            cyl('marble ballot drum',(x,-.15,1.22),.58,.92,c);cyl('drum lid',(x,-.15,1.71),.60,.09,'steel')
            cube('marble intake',(x,-.15,1.82),(.16,.16,.17),'ink',.02);label3(initial,(x,-.74,1.16),.35)
        for i in range(28):sphere('counted marble',(-3.1+i*.21,-.8+random.random()*.22,.86),(.07,.07,.07),'paper')
        cube('count board',(0,1.25,2.4),(5,.10,1.55),'ink',.06)
        label3('84% COUNTED',(0,1.18,2.64),.55,'gold');label3('39.0%   |   35.2%',(0,1.18,2.13),.45)
        for x in [-3.9,3.9]:person(x,.3,shirt='paper')
    elif n==3:
        base((.52,.44,.33));cube('boulevard',(0,-1.4,.02),(10,.95,.06),'steel')
        for i in range(7):building(-4+i*1.3,1.4,.6,.65,.6+random.random()*1.4,'sand')
        for a in [0,math.pi/2,math.pi,math.pi*1.5]:
            dx,dy=math.cos(a),math.sin(a)
            mesh('Faisaliah taper',[(dx*.92-dy*.62,dy*.92+dx*.62,0),(dx*.92+dy*.62,dy*.92-dx*.62,0),(dx*.12+dy*.06,dy*.12-dx*.06,4.5),(dx*.12-dy*.06,dy*.12+dx*.06,4.5)],[(0,1,2,3)],'steel')
        sphere('Faisaliah glass globe',(0,0,3.22),(.48,.48,.48),'glass',.65)
        for z in [i*.24 for i in range(1,17)]:
            rr=.92*(1-z/4.6);path('tower floor band',[(-rr,-rr,z),(rr,-rr,z),(rr,rr,z),(-rr,rr,z),(-rr,-rr,z)],.018,'paper')
        path('spire',[(0,0,4.4),(0,0,5)],.025,'steel')
        for i in range(9):sphere('impact smoke',(.45+i*.13,-.25,2.8+i*.1),(.21,.20,.21),'steel')
        cube('drone fuselage',(-2.3,-.5,3.5),(.62,.16,.12),'ink',.04);cube('drone wing',(-2.3,-.5,3.5),(.16,1.2,.06),'ink',.03)
        for x in [-3,2.3,3.5]:palm(x,-.4,1.2)
    elif n==5:
        base('blue')
        verts=[];faces=[];nx=90;ny=45
        for j in range(ny):
            for i in range(nx):
                xx=-5+i*10/(nx-1);yy=-2.7+j*5.4/(ny-1)
                zz=.08+.09*math.sin(xx*2.4+yy*3)+.045*math.cos(xx*4-yy*2)
                verts.append((xx,yy,zz))
        for j in range(ny-1):
            for i in range(nx-1):
                k=j*nx+i;faces.append((k,k+1,k+1+nx,k+nx))
        ocean=mesh('sculpted ocean swells',verts,faces,(.015,.28,.37))
        for f in ocean.data.polygons:f.use_smooth=True
        for j in range(8):
            yy=-2.3+j*.65
            path('breaking whitewater',[(xx,yy+.1*math.sin(xx*2),.2+.09*math.sin(xx*2.4+yy*3)) for xx in [i*.12-4.8 for i in range(81)]],.025,(.61,.83,.84))
        sphere('great white body',(-.65,-.25,.37),(1.75,.42,.44),(.22,.30,.32))
        sphere('white shark underside',(-.45,-.30,.23),(1.55,.36,.25),(.68,.73,.69))
        sphere('shark snout',(1.0,-.25,.41),(.62,.35,.25),(.26,.34,.35))
        for yy in [-.57,.07]:sphere('black shark eye',(.85,yy,.55),(.055,.04,.055),'ink')
        mesh('dorsal fin',[(-1.1,-.25,.60),(-.9,-.25,1.55),(-.22,-.25,.68),(-1.1,-.19,.60),(-.9,-.19,1.55),(-.22,-.19,.68)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2)],(.20,.27,.29))
        for side in [-1,1]:
            mesh('pectoral fin',[(-.1,-.25+side*.30,.33),(-.9,-.25+side*1.20,.12),(-1.2,-.25+side*.28,.32)],[(0,1,2)],(.19,.28,.30))
        mesh('crescent tail',[(-2.0,-.25,.35),(-2.9,-.25,1.25),(-2.65,-.25,.30),(-2.9,-.25,-.18),(-2,-.25,.18)],[(0,1,2,3,4)],(.20,.27,.29))
        for k in range(5):path('shark gill',[(-.10-k*.13,-.64,.52),(-.16-k*.13,-.68,.35)],.018,'ink')
        path('shark jaw',[(.5,-.59,.30),(1,-.57,.25),(1.4,-.45,.31)],.018,'ink')
        for k in range(9):
            mesh('small visible tooth',[(.55+k*.075,-.604,.30),(.58+k*.075,-.605,.25),(.60+k*.075,-.604,.30)],[(0,1,2)],'white')
        board=sphere('surfboard',(2.4,1.0,.25),(1.35,.36,.10),'orange');board.rotation_euler.z=-.30
        path('board stringer',[(1.2,1.35,.35),(3.6,.65,.35)],.025,'paper')
        # A visible surfer, wearing a dark wetsuit, leaning over the board.
        person(2.45,1.0,.30,'ink')
        for i in range(24):sphere('surf spray',(2+random.uniform(-1.3,1.4),1+random.uniform(-.5,.5),random.uniform(.25,.60)),(.04,.04,.05),'white')
    elif n==6:
        base((.32,.36,.30));cube('factory floor',(0,0,.04),(9,4.6,.10),'steel',.05)
        for x in [-3,-1.7,-.4]:
            cyl('chemical storage tank',(x,.6,1.12),.58,2.2,'paper');sphere('tank dome',(x,.6,2.2),(.58,.58,.18),'paper')
            for z in [.3,1.2,2.0]:path('tank ring',[(x+.59*math.cos(i*math.tau/32),.6+.59*math.sin(i*math.tau/32),z) for i in range(33)],.025,'steel')
            path('transfer pipe',[(x,-.05,.3),(x,-.6,.3),(x,-.6,1.6),(2,-.6,1.6)],.09,'steel')
        building(2,1,2,1.4,1.7,'sand');cyl('stack',(2.6,1.1,2.5),.18,3.1,'steel')
        for i in range(12):sphere('smoke',(2.65+i*.10,1.1,4+i*.08),(.25+i*.015,.24,.26),'ink')
        for i in range(9):cone('small fire',(1.2+random.random()*.8,.3+random.random()*.4,.55),.14,0,.6,'orange')
        for x in [-3.8,-3.4]:person(x,-1.8,shirt='orange')
    elif n==13:
        base((.56,.48,.35));building(0,1.3,6,1.1,2.2,'paper')
        for x in [-2,0,2]:cube('school doorway',(x,.72,.85),(.8,.04,1.7),'teal',.04)
        cube('polling table',(-.4,-.5,.68),(3,1.1,.16),'sand',.06)
        cube('ballot box',(-.4,-.5,1.12),(.85,.68,.75),'glass',.05);cube('ballot lid',(-.4,-.5,1.52),(.92,.73,.07),'paper',.03)
        cube('ballot slot',(-.4,-.5,1.56),(.36,.045,.015),'ink');cube('ballot paper',(-.25,-.5,1.82),(.27,.02,.45),'white',.015,rot=.2)
        label3('50 SEATS',(0,.70,1.85),.43,'ink')
        for i in range(7):person(-3.5+i*.85,-1.5,shirt=['teal','paper','red'][i%3])
        palm(3.7,1,2.3)
    elif n==17:
        base('blue');cube('ocean',(0,0,.035),(10,5.4,.08),(.04,.33,.48),.1)
        boat(-1.4,.8,'white',True);boat(1.2,-1.0,'steel',True)
        for k in range(4):
            path('water cannon jet',[(-.4,.5,1.1),(.3,-.1,1.55),(1,-.6,1.2),(1.6,-1,.6)],.045+k*.016,(.60,.82,.87))
        for i in range(38):sphere('spray droplets',(1.6+random.uniform(-.5,.5),-1+random.uniform(-.4,.4),random.uniform(.4,1.3)),(.035,.035,.035),'white')
        for k in range(9):path('ocean crest',[(random.uniform(-4,4),-2+k*.5,.11),(random.uniform(-4,4),-2+k*.5,.13)],.025,(.24,.55,.64))
    elif n==21:
        base((.61,.29,.10));cube('outback road',(-1,0,.035),(2.4,5.3,.05),'steel')
        for y in [-2,-1,0,1,2]:cube('road line',(-1,y,.07),(.08,.45,.015),'paper')
        for i in range(45):
            x=random.choice([-1,1])*random.uniform(2.1,4.6);y=random.uniform(-2.2,2.2)
            for j in range(3):path('dry grass',[(x,y,.01),(x+random.uniform(-.12,.12),y,.25)],.015,'sand')
        cube('fire truck',(0,-.5,.55),(1.5,.8,.8),'red',.10)
        cube('truck cabin',(.6,-.5,.84),(.6,.8,.9),'red',.1);cube('windscreen',(.92,-.5,1),(.02,.65,.30),'glass')
        for xx in [-.5,.6]:
            for yy in [-.95,-.05]:sphere('truck tire',(xx,yy,.29),(.22,.10,.22),'ink')
        path('fire hose',[(.6,-.9,.5),(1.3,-1.6,.1),(2.5,-1.4,.1),(2.5,-.6,.6)],.04,'gold')
        person(2.5,-.8,shirt='gold');path('water jet',[(2.5,-.6,.6),(3.0,0,.9),(3.5,.8,.2)],.035,'white')
        cube('temperature board',(-3,1.3,1.55),(2.1,.12,1.2),'ink',.06);label3('46°C',(-3,1.22,1.35),.8,'gold')
        for x in [2.6,3.4,4]:path('charred trunk',[(x,1,0),(x+.1,1,1.2),(x-.1,1,1.6)],.06,'ink')
    elif n==25:
        base('teal');cube('race circuit',(0,0,.025),(10,3.5,.06),'steel')
        for x in [i*.55-4.5 for i in range(18)]:cube('kerb',(x,-1.8,.08),(.55,.32,.12),'red' if int((x+4.5)/.55)%2 else 'white')
        car(.5,-.4,'blue');car(-2.7,1.0,'orange')
        for i in range(10):cube('grandstand tier',(0,2.0+i*.06,.2+i*.14),(9,.40,.12),'paper')
        for i in range(35):sphere('grandstand spectator',(-4+random.random()*8,2+random.random()*.5,.6+random.random()*.8),(.045,.045,.08),random.choice(['red','gold','blue']))
        label3('ABU DHABI',(0,2.25,2.1),.5,'ink')
        for i in range(8):cube('finish checker',(-.6+i*.2,-1.5,.07),(.2,.2,.015),'white' if i%2 else 'ink')
    elif n==29:
        base((.22,.12,.07))
        for x in range(8):
            for y in range(8):cube('chess square',((x-3.5)*.63,(y-3.5)*.63,.06),(.63,.63,.12),'paper' if (x+y)%2 else 'teal')
        for x,y,w,k in [(-1.58,-2.2,True,'R'),(-.32,-2.2,True,'K'),(.95,-1.58,True,'Q'),(1.58,-.95,True,'N'),(-2.2,-.95,True,'P'),(-.32,-.32,True,'P'),(1.58,.95,False,'P'),(-.95,1.58,False,'P'),(.32,2.2,False,'K'),(2.2,2.2,False,'R'),(-1.58,.95,False,'Q')]:chess_piece(x,y,w,k)
        cube('chess clock',(3.4,.5,.5),(1.8,.8,.85),'ink',.1)
        label3('GAME 10',(3.4,.08,.54),.31,'gold');label3('5½–3½',(-3.6,.3,.4),.33,'white',rotation=(0,0,0))
    elif n==31:
        base((.49,.39,.27))
        for x,y,h in [(-3,1.2,3.4),(-1,1.6,3),(1.5,1.7,3.8),(3.5,1.4,2.8)]:
            cone('Himalayan peak',(x,y,h/2),1.8,0,h,'sand',5);cone('snow cap',(x,y,h*.86),.48,0,h*.29,'paper',5)
        building(0,-.3,2.9,1.2,1.25,'paper');cube('council doorway',(0,-.92,.48),(.5,.03,.95),'ink')
        for x in [-1.1,-.7,.7,1.1]:cube('monastery window',(x,-.92,.77),(.18,.025,.28),'red')
        cube('election tally board',(-2.6,-.8,1.1),(1.5,.14,1.7),'teal',.05);label3('50 / 97',(-2.6,-.88,1.17),.38,'white');label3('71.85%',(-2.6,-.88,.65),.28,'gold')
        for i in range(6):person(.2+i*.5,-1.7,shirt=['orange','paper','green'][i%3])
        path('prayer flags',[(-4,0,1.8),(0,-.2,1.5),(4,0,1.8)],.02,'ink')
        for i in range(14):cube('prayer flag',(-3.8+i*.56,-.05,1.6),(.22,.02,.28),['blue','white','red','green','gold'][i%5])
    elif n==35:
        base((.30,.31,.32));cube('forum stage',(0,1,.26),(9,2,.45),'ink',.12)
        cube('forum screen',(0,1.5,2.0),(7,.14,2.8),'teal',.06)
        label3('DOHA FORUM',(0,1.40,2.5),.65);label3('6,750  /  126 COUNTRIES',(0,1.40,1.8),.39,'gold')
        for i in range(5):
            cube('armchair',(-2.8+i*1.4,.9,.75),(.7,.6,.7),'paper',.12);person(-2.8+i*1.4,.7,.4,'ink')
        for row in range(3):
            for col in range(12):
                x=-4.5+col*.8;y=-.5-row*.65
                cube('audience chair',(x,y,.28),(.40,.4,.50),'teal',.06);sphere('delegate head',(x,y,.86),(.09,.09,.12),'sand');cube('delegate jacket',(x,y,.60),(.26,.16,.32),'ink',.05)
    elif n==40:
        base((.44,.38,.27));building(0,1.0,7.8,1.7,1.6,'paper')
        for i in range(13):cube('Knesset colonnade',(-3.5+i*.58,-.02,1.12),(.14,.16,1.75),'sand',.015)
        cube('government roof',(0,1,2.1),(8.4,2.2,.24),'paper',.04)
        cube('deadline clock',(0,-.8,1.5),(3.6,.18,1.2),'ink',.06);label3('22:00 UTC',(0,-.90,1.29),.64,'gold')
        for x in [-3,3]:path('flagpole',[(x,-1.2,0),(x,-1.2,2.5)],.025,'steel')
        for x in [-3,3]:
            cube('Israeli flag',(x+.35,-1.2,2.25),(.65,.02,.40),'white');cube('blue stripe',(x+.35,-1.215,2.40),(.65,.02,.05),'blue');cube('blue stripe',(x+.35,-1.215,2.10),(.65,.02,.05),'blue')
            for a in [0,math.pi]:path('Star of David',[(x+.35+.08*math.sin(a+k*math.tau/3),-1.235,2.25+.08*math.cos(a+k*math.tau/3)) for k in range(4)],.012,'blue')
        for x in [-1.5,1.8]:person(x,-1.7,shirt='ink')
    camera((7,-12,8),(0,0,1.0),11.3)
    if n==3:camera((7,-13,8),(0,0,2.0),12.7)
    if n==5:camera((5,-10,7),(0,0,.30),10.5)
    render(OUT / f"card_{n:02}.png")

# Flat page coordinate system, origin upper left, one unit per output pixel.
def box(x,y,w,h,color,z=0):return cube('flat panel',(x+w/2,1024-y-h/2,z),(w,h,.02),color,flat=True)

def text(s,x,y,size=10,color='ink',font='regular',width=None,z=.7):
    # Noto's visible glyph height is ~0.68 Blender em; sizes here are pixels.
    cv=bpy.data.curves.new('page type','FONT');cv.body=s;cv.font=FONTS[font];cv.size=size*1.465;cv.space_line=.71
    ob=bpy.data.objects.new(s[:45],cv);bpy.context.collection.objects.link(ob);ob.location=(x,1024-y-size*.98,z);ob.data.materials.append(mm(color,True))
    bpy.context.view_layer.update()
    if width and ob.dimensions.x>width:ob.scale.x=width/ob.dimensions.x
    return ob

def flatpoly(points,color,z=.6):return mesh('flat vector',[(x,1024-y,z) for x,y in points],[tuple(range(len(points)))],color,True)

def star(cx,cy,r,color,n=5,z=.7):
    return flatpoly([(cx+(r if k%2==0 else r*.4)*math.sin(k*math.pi/n),cy-(r if k%2==0 else r*.4)*math.cos(k*math.pi/n)) for k in range(2*n)],color,z)

def flag(code,x,y,w=13,h=8):
    white=(1,1,1);red=(.75,.015,.035);blue=(.015,.12,.43);green=(0,.36,.17);gold=(1,.68,.02);black=(.005,.005,.005)
    def r(rx,ry,rw,rh,c):box(x+rx*w,y+ry*h,rw*w,rh*h,c,.5)
    def tri(pts,c):flatpoly([(x+a*w,y+b*h) for a,b in pts],c,.65)
    def bars(cs,vertical=False):
        for i,c in enumerate(cs):r(i/len(cs) if vertical else 0,0 if vertical else i/len(cs),1/len(cs) if vertical else 1,1 if vertical else 1/len(cs),c)
    r(0,0,1,1,white)
    if code=='GLOBE':
        # No national flag for Bitcoin: outlined globe, drawn in Blender.
        path('globe',[(x+w/2+w*.3*math.cos(a*math.tau/32),1024-y-h/2-h*.48*math.sin(a*math.tau/32),.7) for a in range(33)],.35,mm_globe_color)
        for p in [(.5,0,.02,1),( .2,.47,.6,.04)]:r(*p,blue)
        return
    if code in ['RU','DE','NL','ID','UA','IN','GM','MG','AE','OM','PS','FR','SN']:
        cs={'RU':[white,blue,red],'DE':[black,red,gold],'NL':[red,white,blue],'ID':[red,white],'UA':[blue,gold],'IN':[(1,.4,.02),white,green],'GM':[red,white,blue,white,green],'MG':[red,green],'AE':[green,white,black],'OM':[white,red,green],'PS':[black,white,green],'FR':[blue,white,red],'SN':[green,gold,red]}[code]
        bars(cs,code in ['FR','SN'])
        if code=='IN':star(x+w*.5,y+h*.5,h*.13,blue,12)
        if code=='PS':tri([(0,0),(.42,.5),(0,1)],red)
        if code in ['AE','OM']:r(0,0,.24,1,red)
        if code=='GM':
            for yy,hh,c in [(0,.3,red),(.3,.1,white),(.4,.2,blue),(.6,.1,white),(.7,.3,green)]:r(0,yy,1,hh,c)
        if code=='MG':r(0,0,.3,1,white)
        if code=='SN':star(x+w*.5,y+h*.5,h*.26,green)
    elif code in ['US','MY']:
        for k in range(13 if code=='US' else 14):r(0,k/(13 if code=='US' else 14),1,1/(13 if code=='US' else 14),red if k%2==0 else white)
        r(0,0,.43,.55,blue)
        for xx in range(4):
            for yy in range(3):star(x+w*(.06+xx*.095),y+h*(.09+yy*.16),h*.04,white if code=='US' else gold)
    elif code in ['GB','AU','NZ']:
        r(0,0,1,1,blue);ww=w if code=='GB' else w*.52;hh=h if code=='GB' else h*.54
        flatpoly([(x,y),(x+ww*.1,y),(x+ww,y+hh*.88),(x+ww,y+hh),(x+ww*.9,y+hh),(x,y+hh*.12)],white,.61)
        flatpoly([(x+ww,y),(x+ww,y+hh*.12),(x+ww*.1,y+hh),(x,y+hh),(x,y+hh*.88),(x+ww*.9,y)],white,.61)
        box(x,y+hh*.37,ww,hh*.26,white,.63);box(x+ww*.40,y,ww*.20,hh,white,.63)
        box(x,y+hh*.43,ww,hh*.14,red,.65);box(x+ww*.46,y,ww*.08,hh,red,.65)
        if code!='GB':
            for xx,yy in [(.76,.25),(.68,.60),(.88,.53),(.79,.85)]:star(x+w*xx,y+h*yy,h*.075,white if code=='AU' else red)
    elif code in ['IL','NC']:
        c=blue if code=='IL' else red
        r(0,.12,1,.09,c);r(0,.79,1,.09,c)
        if code=='IL':
            for a in [0,math.pi]:
                pts=[(x+w*.5+h*.22*math.sin(a+k*math.tau/3),1024-y-h*.5-h*.22*math.cos(a+k*math.tau/3),.8) for k in range(4)]
                path('flag hexagram',pts,.28,c)
        else:
            sphere('crescent',(x+w*.45,1024-y-h*.5,.8),(h*.22,h*.22,.02),c);sphere('crescent cutout',(x+w*.49,1024-y-h*.47,.84),(h*.18,h*.18,.02),white);star(x+w*.64,y+h*.5,h*.13,red)
    elif code=='SA':
        r(0,0,1,1,green);text('لا إله إلا الله',x+w*.16,y+h*.12,h*.34,white,width=w*.72,z=.8);r(.24,.72,.56,.055,white)
    elif code=='QA':
        r(0,0,1,1,(.36,.015,.10));tri([(0,0),(.22,0)]+[(.36 if k%2 else .22,k/18) for k in range(19)]+[(0,1)],white)
    elif code=='PH':
        bars([blue,red]);tri([(0,0),(.46,.5),(0,1)],white);star(x+w*.17,y+h*.5,h*.19,gold,8)
        for xx,yy in [(.055,.12),(.055,.88),(.36,.5)]:star(x+w*xx,y+h*yy,h*.065,gold)
    elif code=='CH':r(0,0,1,1,red);r(.40,.18,.20,.64,white);r(.22,.38,.56,.24,white)
    elif code=='PK':
        r(0,0,1,1,green);r(0,0,.23,1,white);sphere('crescent',(x+w*.61,1024-y-h*.5,.8),(h*.28,h*.28,.02),white);sphere('cutout',(x+w*.68,1024-y-h*.43,.84),(h*.25,h*.25,.02),green);star(x+w*.75,y+h*.31,h*.12,white)
    elif code=='LB':bars([red,white,white,red]);tri([(.5,.25),(.3,.68),(.7,.68)],green);r(.46,.57,.08,.20,green)
    elif code=='PT':bars([green,red,red],True);star(x+w*.35,y+h*.5,h*.26,gold,12)
    elif code=='CD':r(0,0,1,1,(.02,.42,.83));tri([(0,.8),(.8,0),(1,0),(0,1)],gold);tri([(0,.87),(.87,0),(.99,0),(.05,1)],red);star(x+w*.16,y+h*.20,h*.20,gold)
    elif code=='KR':
        sphere('taegeuk red',(x+w*.5,1024-y-h*.40,.8),(h*.24,h*.19,.02),red);sphere('taegeuk blue',(x+w*.5,1024-y-h*.60,.8),(h*.24,h*.19,.02),blue)
        for xx,yy in [(.13,.2),(.75,.2),(.13,.72),(.75,.72)]:r(xx,yy,.12,.07,black)
    elif code=='LK':r(0,0,1,1,gold);r(.04,.1,.11,.8,green);r(.17,.1,.11,.8,(1,.3,0));r(.32,.1,.63,.8,(.4,.02,.12));star(x+w*.63,y+h*.5,h*.25,gold,8)

mm_globe_color=(.03,.21,.45)

def image_panel(pathname,x,y,w,h):
    ob=box(x,y,w,h,'paper',.10)
    m=bpy.data.materials.new('original rendered diorama');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(pathname));im.interpolation='Linear'
    emit=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(im.outputs['Color'],emit.inputs['Color']);nt.links.new(emit.outputs[0],out.inputs['Surface'])
    # Cube front face UVs aren't reliable for a page; use an explicit XY quad.
    bpy.data.objects.remove(ob,do_unlink=True)
    me=bpy.data.meshes.new('image quad');me.from_pydata([(x,1024-y-h,.12),(x+w,1024-y-h,.12),(x+w,1024-y,.12),(x,1024-y,.12)],[],[(0,1,2,3)]);me.uv_layers.new()
    for loop,uv in zip(me.uv_layers.active.data,[(0,0),(1,0),(1,1),(0,1)]):loop.uv=uv
    ob=bpy.data.objects.new('rendered image',me);bpy.context.collection.objects.link(ob);ob.data.materials.append(m)

def world_map(x,y,w,zoom=False):
    lon0,lon1,lat0,lat1=(-180,180,-58,82) if not zoom else (27,61,10,40)
    s=w/(lon1-lon0);h=(lat1-lat0)*s
    box(x,y,w,h,(.035,.12,.15),.15)
    def xy(lo,la):return (x+(lo-lon0)*s,y+(lat1-la)*s)
    for a in range(math.ceil(lon0/30)*30,int(lon1),30):
        xx,_=xy(a,0);box(xx,y,.25,h,(.12,.25,.28),.20)
    for a in range(math.ceil(lat0/30)*30,int(lat1),30):
        _,yy=xy(0,a);box(x,yy,w,.25,(.12,.25,.28),.20)
    for poly in LAND:
        # Sutherland–Hodgman clipping keeps coastlines correct in inset.
        ps=list(poly)
        for axis,val,above in [(0,lon0,True),(0,lon1,False),(1,lat0,True),(1,lat1,False)]:
            result=[]
            for p,q in zip(ps,ps[1:]+ps[:1]):
                pin=(p[axis]>=val) if above else (p[axis]<=val);qin=(q[axis]>=val) if above else (q[axis]<=val)
                if pin:result.append(p)
                if pin != qin:
                    t=(val-p[axis])/(q[axis]-p[axis]);result.append(tuple(p[k]+t*(q[k]-p[k]) for k in range(2)))
            ps=result
            if not ps:break
        if len(ps)<3:continue
        pts=[(xy(lo,la)[0],1024-xy(lo,la)[1],.42) for lo,la in ps]
        ob=mesh('geographic land relief',pts,[tuple(range(len(pts)))],(.24,.43,.40))
        sol=ob.modifiers.new('coastal extrusion','SOLIDIFY');sol.thickness=.5
        be=ob.modifiers.new('soft relief edge','BEVEL');be.width=.14;be.segments=2
    ridges=[
        [(-128,58),(-120,49),(-113,42),(-107,35)],
        [(-75,6),(-78,-5),(-73,-18),(-70,-34),(-72,-47)],
        [(68,34),(75,35),(81,30),(89,28),(97,29)],
        [(4,45),(9,47),(15,46)],[(35,5),(38,-3),(35,-12)],
        [(-9,31),(0,34),(8,35)],[(44,37),(48,33),(54,29)],
    ]
    for ridge in ridges:
        for (lo,la),(lo2,la2) in zip(ridge,ridge[1:]):
            if not(lon0<=lo<=lon1 and lon0<=lo2<=lon1 and lat0<=la<=lat1 and lat0<=la2<=lat1):continue
            ax,ay=xy(lo,la);bx,by=xy(lo2,la2);dx=bx-ax;dy=by-ay;ln=max(1,math.hypot(dx,dy));r=.7 if not zoom else 1.2
            mesh('subtle mountain relief',[(ax-dy/ln*r,1024-ay-dx/ln*r,.5),(bx-dy/ln*r,1024-by-dx/ln*r,.5),(bx,1024-by,1.2),(ax,1024-ay,1.2),(ax+dy/ln*r,1024-ay+dx/ln*r,.5),(bx+dy/ln*r,1024-by+dx/ln*r,.5)],[(0,1,2,3),(3,2,5,4)],(.32,.48,.41))
    # Raised numbered labels with thin leaders to the true coordinate.
    shifts={1:(-12,5),2:(-6,0),3:(11,7),6:(7,-8),7:(-13,-8),9:(-14,0),10:(-4,-6),11:(13,8),13:(-13,-8),14:(18,15),15:(-6,10),17:(8,-2),19:(-8,-4),23:(-2,-12),24:(17,6),25:(15,-4),26:(-12,4),27:(-3,-13),29:(-15,10),30:(9,6),31:(5,-6),33:(-3,12),35:(20,21),38:(-6,6),39:(6,-10),40:(-12,15)}
    occupied=[]
    inset_numbers=[1,3,13,14,19,24,25,35,40]
    for row in STORIES:
        n,_,_,_,_,_,_,lo,la=row
        if not(lon0<=lo<=lon1 and lat0<=la<=lat1):continue
        if zoom and n not in inset_numbers:continue
        if not zoom and n in inset_numbers:continue
        px,py=xy(lo,la);dx,dy=shifts.get(n,(0,0));
        if zoom:dx*=.7;dy*=.7
        if not zoom and n in [1,3,13,14,19,24,25,35,40]:
            # Detailed positions are resolved in the adjacent enlarged inset.
            dx*=.8;dy*=.8
        qx=max(x+5,min(x+w-5,px+dx));qy=max(y+5,min(y+h-5,py+dy));lead=n<=3
        r=5.5 if lead else 3.9
        desired=(qx,qy)
        for rr in range(0,33,3):
            found=False
            for a in range(16):
                xx=desired[0]+rr*math.cos(a*math.tau/16);yy=desired[1]+rr*math.sin(a*math.tau/16)
                if not(x+r<=xx<=x+w-r and y+r<=yy<=y+h-r):continue
                if all(math.hypot(xx-ox,yy-oy)>r+orad+1 for ox,oy,orad in occupied):
                    qx,qy=xx,yy;found=True;break
            if found:break
        occupied.append((qx,qy,r))
        path('pin leader',[(px,1024-py,1.0),(qx,1024-qy,1.0)],.25,(.63,.76,.69))
        if lead:sphere('gold halo',(qx,1024-qy,.75),(r+1.5,r+1.5,.1),(.39,.29,.10))
        sphere('raised pin',(qx,1024-qy,1.1),(r,r,.8),'gold' if lead else 'teal')
        text(f'{n:02}',qx-r*.68,qy-r*.62,6.7 if lead else 5.0,'ink' if lead else 'white','bold',z=2)
    return h

def compose():
    reset(1024,1024);sc=bpy.context.scene;sc.cycles.samples=64;sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    if hasattr(sc.cycles,'filter_width'):sc.cycles.filter_width=.8
    bpy.ops.object.light_add(type='AREA', location=(180,460,650))
    bpy.context.object.data.energy=2000000
    bpy.context.object.data.size=500
    # Page primitives and type are emission surfaces: flat color, no shadows.
    box(0,0,1024,1024,'paper',-.1)
    box(12,10,5,75,'red');text('SUNDAY EDITION / THE WORLD IN ONE DAY',25,10,9,'teal','bold')
    text('Sunday 6 December 2026',23,24,43,'ink','black',width=775)
    box(819,28,193,34,'red');text('40 DATED STORIES',830,35,20,'white','bold',width=171)
    text('01 GAZA  Hamas chief killed    /    02 GAMBIA  Count narrows    /    03 RIYADH  Drone hits Faisaliah Tower',24,70,12,'ink','bold',width=982)
    box(12,89,1000,23,'ink');text('SUNDAY IN UTC',22,95,9.6,'gold','bold')
    for i,s in enumerate(['02:41  CIA Ratcliffe','03:00  Gambia count','13:00  F1 starts','14:00  Chess Game 10','22:00  Eisenkot deadline']):text(s,155+i*171,95,9.6,'white','bold',width=165)
    nums=[('1,536,000','META UNDER-16 ACCOUNTS BLOCKED'),('1,146,474','GAMBIA REGISTERED VOTERS'),('227,642','NORTHERN CYPRUS VOTERS'),('15,000','BONDI VIGIL ATTENDANCE'),('6,750','DOHA DELEGATES / 126 COUNTRIES'),('46°C','ROXBY DOWNS, AUSTRALIA')]
    for i,(big,small) in enumerate(nums):
        x=12+i*167;box(x,118,163,40,'white');text(big,x+8,119,25,'teal','black');text(small,x+8,147,7.2,'ink','bold',width=149)
    for idx,c in enumerate(CARDS):
        n,region,head,summary,why,timing=c;col=idx%4;row=idx//4;x=12+col*252;y=165+row*165
        box(x,y,244,164,'white');image_panel(OUT/f'card_{n:02}.png',x,y,244,70)
        if n==25:
            box(x,y+60,244,10,'ink',.35)
            text('Norris +8.790 • Russell +9.533 • Hamilton +15.802 • Hadjar 8th',x+4,y+62,5.8,'white','bold',width=236)
        box(x+5,y+5,25,19,'gold' if n<=3 else 'ink',.4);text(f'{n:02}',x+10,y+7,15,'ink' if n<=3 else 'white','bold',z=.9)
        flag(STORIES[n-1][6],x+6,y+74,14,8);text(region,x+24,y+74,7.7,'teal','bold',width=214)
        text(head,x+6,y+85,15.1,'ink','bold',width=232)
        text(summary,x+6,y+117,8.1,'ink',width=232)
        text('WHY IT MATTERS: '+why,x+6,y+136,6.6,'teal','bold',width=232)
        status=STORIES[n-1][3];pillw=min(81,12+len(status)*3.7)
        box(x+6,y+146,pillw,9,'red' if 'TODAY' in status else 'teal',.35);text(status,x+9,y+147,6.2,'white','bold',width=pillw-5)
        text(timing,x+6,y+157,6.0,'ink',width=232)
    # 37-row complete register, 19 + 18 rows, alongside geographic locator.
    my=663;text('THE WORLD / 40 NUMBERED LOCATIONS',12,my,10,'teal','bold',width=275)
    world_map(12,my+16,280)
    text('ONE SCALE X = Y  •  82°N TO 58°S',13,my+128,6.8,'teal','bold')
    text('MIDDLE EAST / ENLARGED',13,my+142,8,'teal','bold')
    world_map(13,my+155,116,True)
    text('GAMBIA / THE COUNT',138,my+143,8,'teal','bold',width=150)
    for k,s in enumerate(['03:00  49.04% / 18.87% in','10:00  49.90% / 64.15% in','14:50  39.0% / 84% in','Barrow 259,480 votes','Darboe 233,961 / 35.2%','~665,000 votes counted','NO IEC DECLARATION']):text(s,138,my+156+k*10,8,'ink' if k<6 else 'red','bold' if k==6 else 'regular',width=151)
    text('Gold: leads 01–03. Nine Mideast pins are in the inset.',13,my+262,6.5,'teal',width=280)
    text('04–40 / COMPLETE DATED REGISTER',304,my,10,'teal','bold')
    text('01–03 APPEAR ABOVE AND ON THE MAP',783,my+2,7,'ink','bold',width=228)
    for i,st in enumerate(STORIES[3:]):
        n,head,timing,status,source,country,code,lo,la=st;col=i//19;rr=i%19;x=304+col*356;y=my+17+rr*13.65
        if rr%2==0:box(x-2,y-1,352,13.65,(.87,.90,.87),.15)
        text(f'{n:02}',x,y,8.1,'teal','bold');flag(code,x+16,y+1,12,7)
        text(head,x+32,y,8.1,'ink','bold',width=315)
        # Whole dates, uncertain times, status and all attributed sources retained.
        extra={10:' • 127 drones; SES 24 hurt / Zelenskyy 29 incl. 4 children',20:' • 36 Balasore + 5 Bhadrak; ~350 treated; 15 arrested'}.get(n,'')
        text(timing+' • '+status+' • '+source+extra,x+17,y+8.2,5.0,'ink',width=330)
    # Date exclusions retain all 19 earlier stories; no uncertain time invented.
    dy=941;box(12,dy,1000,43,(.88,.89,.83));text('DATE CHECK — 6 DEC 2026 ONLY',20,dy+3,8,'red','bold')
    exclusions=[
      'LEFT OUT: Hormuz 5 tankers (5 Dec, reported 23:34 UTC) • Reko Diq (4 Dec) • Fort Hood (5 Dec, 19:17 UTC) • Kaniv 12 killed (4 Dec night) • US F-16 near Hormuz (4 Dec)',
      'Zaporizhzhia tree drone (5 Dec, 5 hurt) • France visas (5 Dec) • UK / NATO missiles (4 Dec) • Lavrov / NATO (5 Dec) • MI6 warning (5 Dec) • Rajoelina warrant (4 Dec)',
      'Japan ¥15m visa bar (4 Dec) • Japan EVs >5% (4 Dec) • Indonesia $194bn (5 Dec) • Pentagon $45bn (5 Dec) • Machado convoy (5 Dec) • Lula surgery (5 Dec) • Bolton 6 months (4 Dec) • Fujian 26 dead (4 Dec)',
    ]
    for k,s in enumerate(exclusions):text(s,20,dy+14+k*9,6.6,'ink',width=984)
    text('CONFIRMED = two or more outlets  •  REPORTED = one outlet  •  CLAIM = one side’s claim  •  OFFICIAL = attributed statement  •  TODAY / COUNTING / DEVELOPING = unfinished',13,987,6.9,'ink','bold',width=999)
    text('SOURCES: Reuters · AP · AFP · IEC · Alkamba Times · BBC · NSW Police · ABC · BoM · CNA · QNA · FIDE · Formula 1 · PTI · NYT · FIBA · Pakistan FO · others listed above / SOURCES.md',13,997,6.8,'teal',width=999)
    box(0,1008,1024,16,'ink');text('FRI 4 DEC CLOSE',10,1012,7.3,'gold','bold')
    text('  •  '.join(TICKER),113,1012,8,'white','bold',width=900)
    camera((512,512,1800),(512,512,0),1024)
    render(ROOT/'assets'/'entry.png')

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    ap=argparse.ArgumentParser();ap.add_argument('--compose-only',action='store_true');ap.add_argument('--cards-only',action='store_true');ap.add_argument('--cards');opts=ap.parse_args(args)
    if not opts.compose_only:
        for n in ([int(v) for v in opts.cards.split(',')] if opts.cards else [c[0] for c in CARDS]+[5]):make_card(n)
    if not opts.cards_only:compose()
    print('SESSION 3B COMPLETE',ANCHOR,DRAND_ROUND,flush=True)
    # All synchronous writes are complete; avoid host audio shutdown stalls.
    sys.stdout.flush();os._exit(0)

if __name__=='__main__':main()
