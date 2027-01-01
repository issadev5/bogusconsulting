"""Schlafzimmer bei Nacht: draußen noch warm, drinnen kühl, die Figur schläft.
Aufruf: nacht.py --out <datei.png> [--w 3240 --h 1200 --spp 48]   Ausschnitt fürs Handy schneidet bilder.py daraus."""
import bpy, math, random, argparse, os, sys
from mathutils import Vector as V, noise
P = argparse.ArgumentParser(); P.add_argument('--w', type=int, default=1080); P.add_argument('--h', type=int, default=400); P.add_argument('--spp', type=int, default=24); P.add_argument('--out', default='nacht.png'); a = P.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data


def mat(n, c, r=.6, spec=.3, leuchten=0, farbe=None, rau=None, **k):
    m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; s = nt.nodes['Principled BSDF']
    s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = r; s.inputs['Specular IOR Level'].default_value = spec
    if leuchten: s.inputs['Emission Color'].default_value = (*(farbe or c), 1); s.inputs['Emission Strength'].default_value = leuchten
    for a_, v in k.items(): s.inputs[a_.replace('_', ' ')].default_value = v
    if rau:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n_ = nt.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = rau[0]; n_.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], n_.inputs[0])
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = rau[1]; b.inputs['Distance'].default_value = .003; nt.links.new(n_.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], s.inputs['Normal'])
    return m


def obj(v, f, m, glatt=False):
    me = D.meshes.new('o'); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m)
    if glatt: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = D.objects.new('o', me); sc.collection.objects.link(o); return o


def box(x0, x1, y0, y1, z0, z1, m, bev=0, seg=4):
    o = obj([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, bool(bev))
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'NONE'
    return o


def dreh(prof, m, loc, n=64):
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    o = obj(v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)], m, True); o.location = loc; return o


def polster(w, t, h, loc, m, bev, blaeh, dreh_=(0, 0, 0)):
    o = box(-w / 2, w / 2, -t / 2, t / 2, -h / 2, h / 2, m, bev, 6); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
    tx = D.textures.new('t', 'CLOUDS'); tx.noise_scale = .22; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = blaeh; d.mid_level = .5; o.location = loc; o.rotation_euler = dreh_; return o


WAND = mat('wand', (.34, .41, .45), .95, .08, rau=(26, .2)); WEISS = mat('weiss', (.80, .83, .85), .4); PLAST = mat('plast', (.90, .92, .93), .28, .5); DUNKEL = mat('dunkel', (.03, .04, .05), .5)
LAKEN = mat('laken', (.80, .85, .88), .95, .05, rau=(240, .3)); DECKE = mat('decke', (.62, .76, .84), .95, .05, rau=(240, .35), Sheen_Weight=.3); KOPFTEIL = mat('kopfteil', (.11, .20, .26), .95, .08, rau=(300, .5), Sheen_Weight=.35)
HOLZ = mat('holz', (.34, .22, .14), .5, .3, rau=(9, .2)); BODEN = mat('boden', (.30, .24, .20), .5, .35, rau=(6, .2)); LEIN = mat('lein', (.72, .78, .82), .95, .05); METALL = mat('metall', (.6, .6, .6), .3, .5, Metallic=1.0)
Y = 1.95; L_, R_ = -9, 6
# Raum mit Fensteröffnung
FX0, FX1, FZ0, FZ1 = 2.02, 3.10, .92, 2.20
obj([(L_, -7, 0), (R_, -7, 0), (R_, Y, 0), (L_, Y, 0)], [(0, 1, 2, 3)], BODEN)
for q in [(L_, FX0, 0, 4), (FX1, R_, 0, 4), (FX0, FX1, 0, FZ0), (FX0, FX1, FZ1, 4)]: box(q[0], q[1], Y, Y + .3, q[2], q[3], WAND)
box(L_, R_, Y - .016, Y, 0, .10, mat('leiste', (.42, .52, .58), .6), .003)
fm = (FX0 + FX1) / 2
for q in [(FX0 + .001, FX0 + .05, FZ0 + .001, FZ1 - .001), (FX1 - .05, FX1 - .001, FZ0 + .001, FZ1 - .001), (fm - .03, fm + .03, FZ0 + .001, FZ1 - .001)] + [(x0, x1, z0, z0 + .049) for x0, x1 in ((FX0 + .0505, fm - .0305), (fm + .0305, FX1 - .0505)) for z0 in (FZ0 + .001, FZ1 - .05)]: box(q[0], q[1], Y + .10, Y + .16, q[2], q[3], WEISS, .004)
box(FX0 - .04, FX1 + .04, Y - .06, Y + .1, FZ0 - .035, FZ0, WEISS, .006)
# Draußen: warme Nacht mit Dächern, erleuchteten Fenstern und Mond
H = D.materials.new('himmel'); H.use_nodes = True; nt = H.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], cr.inputs[0]); nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0]); em.inputs[1].default_value = 1.0
e = cr.color_ramp.elements; e[0].position = .16; e[0].color = (.95, .36, .12, 1); e[1].position = .78; e[1].color = (.030, .065, .16, 1); q = e.new(.34); q.color = (.42, .17, .17, 1); q = e.new(.52); q.color = (.10, .10, .22, 1)
box(-2, 14, 16, 16.1, -1.5, 9, H)
DACH = mat('dach', (.05, .05, .08), .9); HELL = mat('hell', (1, .6, .2), .5, leuchten=3.2, farbe=(1, .55, .18))
for i in range(13):
    x = 1.2 + i * .62 + random.uniform(-.1, .1); w = random.uniform(.55, .8); h = random.uniform(.55, 1.15); y = 9 + random.uniform(0, 2.2)
    obj([(x - w / 2, y, -1), (x + w / 2, y, -1), (x + w / 2, y, h), (x, y, h + w * .55), (x - w / 2, y, h)], [(0, 1, 2, 3, 4)], DACH)
    for _ in range(random.choice((0, 1, 1, 2))): fx, fz = x + random.uniform(-.2, .16), h - random.uniform(.12, .4); obj([(fx, y - .02, fz), (fx + .07, y - .02, fz), (fx + .07, y - .02, fz + .10), (fx, y - .02, fz + .10)], [(0, 1, 2, 3)], HELL)
# Vorhang rechts und links vom Fenster
def vorhang(x0, x1, falten, zt=2.42, zb=.03):
    nx, nz = falten * 14, 50; v = []; r = random.Random(falten); am = [r.uniform(.75, 1.25) for _ in range(falten + 2)]
    for k in range(nz + 1):
        t = k / nz
        for i in range(nx + 1): u = i / nx * falten; j = int(u); A = am[j] * (1 - u + j) + am[j + 1] * (u - j); v.append((x0 + (x1 - x0) * i / nx * (1 + .06 * t), Y - .15 + math.sin(u * 2 * math.pi + t * .5) * (.035 + .02 * t) * A, zt - t * (zt - zb)))
    obj(v, [(k * (nx + 1) + i, k * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i) for k in range(nz) for i in range(nx)], LEIN, True)
vorhang(1.68, 2.02, 5); vorhang(3.02, 3.60, 8)
def rohr(p, q, r, m):
    p, q = V(p), V(q); d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(); return o
rohr((1.55, Y - .15, 2.44), (3.75, Y - .15, 2.44), .012, METALL)
# Wandgerät
gx, gz, gw, gh, gd = .78, 2.02, .90, .28, .20
box(gx - gw / 2, gx + gw / 2, Y - gd, Y - .012, gz, gz + gh, PLAST, .042, 8); box(gx - gw / 2 + .055, gx + gw / 2 - .055, Y - gd + .014, Y - .06, gz - .006, gz + .03, DUNKEL, .008)
fl = box(-(gw / 2 - .06), gw / 2 - .06, -.10, 0, -.006, .006, PLAST, .005); fl.location = (gx, Y - gd + .10, gz - .004); fl.rotation_euler[0] = math.radians(31)
box(gx - gw / 2 + .045, gx + gw / 2 - .045, Y - gd - .0006, Y - gd + .004, gz + .072, gz + .0745, DUNKEL); box(gx + gw / 2 - .14, gx + gw / 2 - .105, Y - gd - .002, Y - gd + .002, gz + .045, gz + .052, mat('led', (.3, .8, 1), leuchten=7, farbe=(.35, .8, 1)))
# Bett: Kopfteil links, Matratze, Kissen
M = .50; BY0, BY1 = .20, 1.62
polster(.13, 1.56, .92, (-.10, .91, .56), KOPFTEIL, .05, .012); box(-.02, 2.16, BY0 - .03, BY1 + .03, .13, .27, KOPFTEIL, .03); polster(2.10, 1.42, .25, (1.05, .91, M - .125), LAKEN, .07, .008)
for x in (.06, 2.06):
    for y in (BY0 + .06, BY1 - .06): rohr((x, y, 0), (x, y, .14), .022, HOLZ)
polster(.50, .74, .17, (.27, .62, M + .060), LAKEN, .075, .035, (0, math.radians(-3), math.radians(4))); polster(.44, .62, .17, (.25, 1.28, M + .09), LAKEN, .07, .035, (0, math.radians(-12), 0))
# Figur auf der Seite, Gesicht zu uns
import mensch as F
S = D.objects.new('s', None); sc.collection.objects.link(S); k = 1.06; S.scale = (k, k, k); S.rotation_euler = (0, math.radians(-90), 0); BYC = .66; S.location = (.285 + k * 1.245, BYC, M + .205)
F.baue(dict(becken=(0, 0, .580), lehne=0, seite=0, kopf=(4, 7, -4), rh=(-.155, -.235, 1.13), rell=(-.2, -1, -.6), lh=(-.02, -.300, .99), lell=(.7, -.5, -.7), rf=(-.10, -.34, -.10), lf=(.10, -.28, -.14), rk=(0, -1, 0), lk=(0, -1, 0), s=1.0, brust=0), S)
# Bettdecke als Höhenfeld: die Figur von oben abtasten, dann wie ein Tuch darüber spannen
import numpy as np
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
for o in S.children:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); k0 = len(vs); mw = ev.matrix_world; vs += [mw @ q.co for q in me.vertices]; fs += [tuple(i + k0 for i in q.vertices) for q in me.polygons]; ev.to_mesh_clear()
BVH = BVHTree.FromPolygons(vs, fs); GX, GY, GD = np.arange(.55, 2.35, .02), np.arange(-.1, 1.85, .02), .02
roh = np.full((len(GY), len(GX)), M + .035)
for j, y in enumerate(GY):
    for i, x in enumerate(GX):
        h = BVH.ray_cast(V((x, y, 3)), V((0, 0, -1)))
        if h[0] is not None and h[0].z > M: roh[j, i] = h[0].z + .045
tuch = roh.copy()
for dy in range(-16, 17):  # Zeltform: das Tuch fällt von jedem hohen Punkt schräg ab
    for dx in range(-16, 17):
        q = math.hypot(dx, dy) * GD
        if 0 < q <= .33: r = np.full_like(roh, -9); r[max(0, dy):len(GY) + min(0, dy), max(0, dx):len(GX) + min(0, dx)] = roh[max(0, -dy):len(GY) + min(0, -dy), max(0, -dx):len(GX) + min(0, -dx)]; tuch = np.maximum(tuch, r - q * 1.05 - q * q * .8)
for _ in range(5): t = np.pad(tuch, 1, mode='edge'); tuch = np.maximum((t[1:-1, 1:-1] * 2 + t[:-2, 1:-1] + t[2:, 1:-1] + t[1:-1, :-2] + t[1:-1, 2:]) / 6, roh - .012)
def hoehe(x, y):
    fx, fy = min(max((x - GX[0]) / GD, 0), len(GX) - 1.01), min(max((y - GY[0]) / GD, 0), len(GY) - 1.01); i, j = int(fx), int(fy); u, w = fx - i, fy - j
    g = (tuch[j, i] * (1 - u) + tuch[j, i + 1] * u) * (1 - w) + (tuch[j + 1, i] * (1 - u) + tuch[j + 1, i + 1] * u) * w
    return float(g) + .012 + abs(noise.noise(V((x * 2.1, y * 3.4, 1.7)))) * .030 + abs(noise.noise(V((x * 5.2 + y * 2.3, y * 4.1 - x * 1.6, 4.2)))) * .026 + noise.noise(V((x * 11, y * 9, 8))) * .005
X0, X1 = .70, 2.13; nx, ny = 190, 190; haengt = .33; v = []; tiefe = BY1 + .02 - BY0
for j in range(ny + 1):
    s = j / ny * (tiefe + haengt)
    for i in range(nx + 1):
        u = i / nx; x = X0 + (X1 - X0) * u + .022 * math.sin(s * 6 + 1) * (1 - u)
        if s <= tiefe: y = BY1 + .02 - s; z = hoehe(x, y); kante = max(0, (s - tiefe + .12) / .12); z -= kante ** 2 * .035
        else: q = s - tiefe; z0 = hoehe(x, BY0) - .035; y = BY0 - .075 * (1 - math.exp(-q * 16)) - math.sin(x * 17 + math.sin(x * 5) * 1.5) * .022 * min(1, q * 6); z = z0 - q - .02 * math.sin(x * 4)
        if u < .05: z += .026 * math.sin(min(1, u / .05) * math.pi)
        v.append((x, y, z))
d = obj(v, [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)], DECKE, True); m = d.modifiers.new('d', 'SOLIDIFY'); m.thickness = .05; m.offset = 0; m = d.modifiers.new('b', 'BEVEL'); m.width = .02; m.segments = 3; m.limit_method = 'ANGLE'; m.angle_limit = 1; m = d.modifiers.new('g', 'SMOOTH'); m.iterations = 6
# Nachttisch mit Lampe und Wasserglas
TX, TY, TZ = -.66, 1.18, .50
box(TX - .24, TX + .24, TY - .20, TY + .20, .22, TZ, HOLZ, .012); box(TX - .225, TX + .225, TY - .206, TY - .19, .25, TZ - .03, mat('lade', (.40, .27, .18), .5, rau=(9, .2)), .006)
for x in (-.19, .19):
    for y in (-.15, .15): rohr((TX + x, TY + y, .22), (TX + x, TY + y, 0), .013, DUNKEL)
dreh([(.0001, 0), (.085, 0), (.085, .014), (.012, .022), (.012, .20), (.0001, .20)], METALL, (TX - .05, TY + .02, TZ)); SCHIRM = mat('schirm', (1, .86, .66), .9, leuchten=1.5, farbe=(1, .62, .30)); dreh([(.135, 0), (.095, .17)], SCHIRM, (TX - .05, TY + .02, TZ + .17))
GLAS = mat('glas', (1, 1, 1), 0, .5, Transmission_Weight=1.0, IOR=1.45); dreh([(.0001, 0), (.030, 0), (.034, .11), (.0315, .11), (.028, .008), (.0001, .008)], GLAS, (TX + .14, TY - .07, TZ + .001))
box(.10, 3.4, -.95, .35, 0, .016, mat('teppich', (.40, .50, .56), 1, .02, rau=(90, 1)), .006)
# Licht: Mond von rechts durchs Fenster, kühle Füllung, warme Lampe
def licht(typ, e_, loc, ziel, farbe, **k_):
    l = D.lights.new('l', typ); l.energy = e_; l.color = farbe; [setattr(l, x, y) for x, y in k_.items()]; o = D.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(ziel) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
licht('AREA', 78, (1.7, -3.6, 4.2), (.9, .8, .6), (.74, .87, 1), size=2.6); licht('AREA', 22, (-3.0, -4.2, 3.4), (-1, 1.9, 1), (.58, .78, 1), size=4); licht('AREA', 30, (2.55, 1.84, 1.6), (.6, .4, .5), (.58, .76, 1), shape='RECTANGLE', size=.95, size_y=1.2)
licht('POINT', 10, (TX - .05, TY + .02, TZ + .24), (0, 0, 0), (1, .60, .28), shadow_soft_size=.05)
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .20, .32, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
c = D.cameras.new('c'); co = D.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; co.location = (.55, -5.6, 1.42); co.rotation_euler = (math.radians(90), 0, 0); c.sensor_width = 36; c.lens = 35; c.shift_x = -.088; c.shift_y = -.012
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = a.spp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.sample_clamp_indirect = 5; cy.caustics_refractive = cy.caustics_reflective = False
sc.render.resolution_x = a.w; sc.render.resolution_y = a.h; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .55; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True)
