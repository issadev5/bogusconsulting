"""Wandgerät in fünf Schichten, orthografisch gerendert. Auf der Seite schieben sich die Schichten per Verschiebung auseinander.
Aufruf: schnitt.py <ordner> [spp] [breite]"""
import bpy, math, sys, os
from mathutils import Vector as V
o_, spp, W_ = sys.argv[1], int((sys.argv + ['', '24'])[2] or 24) if len(sys.argv) > 2 else 24, int(sys.argv[3]) if len(sys.argv) > 3 else 1100
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data; T = {}; aktiv = [None]
def mat(n, c, r=.5, m=0, spec=.4, **k):
    q = D.materials.new(n); q.use_nodes = True; s = q.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = r; s.inputs['Metallic'].default_value = m; s.inputs['Specular IOR Level'].default_value = spec
    for a, v in k.items(): s.inputs[a.replace('_', ' ')].default_value = v
    return q
WEISS = mat('weiss', (.86, .88, .89), .30); GRAU = mat('grau', (.62, .66, .69), .45); ALU = mat('alu', (.93, .96, .98), .34, .55); KUPFER = mat('kupfer', (.86, .42, .22), .24, 1); DUNKEL = mat('dunkel', (.035, .05, .06), .42); PLATINE = mat('platine', (.03, .20, .15), .5); RAHMEN = mat('rahmen', (.36, .62, .74), .45); LICHT = mat('licht', (.3, .8, 1), .4, Emission_Color=(.25, .75, 1, 1), Emission_Strength=1.6); STAHL = mat('stahl', (.6, .62, .64), .3, 1)
NETZ = D.materials.new('netz'); NETZ.use_nodes = True; nt = NETZ.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .70, .82, 1); b.inputs['Alpha'].default_value = .46; b.inputs['Roughness'].default_value = .6
def dazu(o, m=None, bev=0, seg=4, solid=0):
    if m: o.data.materials.append(m)
    if solid: q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = solid; q.offset = 0
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(40)
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    T.setdefault(aktiv[0], []).append(o); return o
def netz(v, f, m, smooth=False, **k):
    me = D.meshes.new('n'); me.from_pydata([tuple(p) for p in v], [], f)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return dazu(D.objects.new('n', me), m, **k)
def box(x0, x1, y0, y1, z0, z1, m, bev=0, **k): return netz([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, bev=bev, **k)
def zug(profil, x0, x1, m, dicke=.005, bev=.0015):  # Profil (y, z) entlang der Breite ziehen
    n = len(profil); return netz([(x, y, z) for x in (x0, x1) for y, z in profil], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, True, solid=dicke, bev=bev, seg=2)
def rohr(p, q, r, m, n=32):
    p, q = V(p), V(q); d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; bpy.ops.object.shade_smooth_by_angle(); return dazu(o, m)
def draht(pts, r, m):
    c = D.curves.new('d', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3
    for a, b in zip(s.points, pts): a.co = (*b, 1)
    return dazu(D.objects.new('d', c), m)
B, H = .46, .30
bogen = lambda cy, cz, r, a0, a1, n=12: [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
# 1 Front mit Luftklappe
aktiv[0] = 'front'; P = [(-.075, H)] + bogen(-.165, H - .045, .045, 90, 180) + [(-.213, .075)] + bogen(-.193, .072, .020, 180, 250, 8)
zug(P, -B, B, WEISS, .007)
for x in (-B, B): netz([(x, y, z) for y, z in P + [(-.075, .055)]], [tuple(range(len(P) + 1))], WEISS, solid=.007, bev=.002)
f = zug([(-.200, .044), (-.180, .030), (-.145, .018), (-.105, .012)], -B + .03, B - .03, WEISS, .007); zug([(-.150, .046), (-.125, .036), (-.095, .032)], -B + .05, B - .05, GRAU, .004)
box(B - .115, B - .085, -.2168, -.213, .098, .104, LICHT); box(-B + .01, B - .01, -.2166, -.2125, .1185, .1200, GRAU)
# 2 Filter
aktiv[0] = 'filter'
for x0, x1 in ((-B + .03, -.006), (.006, B - .03)):
    z0, z1, y = .062, .285, -.150; netz([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], NETZ)
    for q in [(x0, x1, z0, z0 + .011), (x0, x1, z1 - .011, z1), (x0, x0 + .011, z0, z1), (x1 - .011, x1, z0, z1)]: box(q[0], q[1], y - .006, y + .006, q[2], q[3], RAHMEN, .002)
    for i in range(1, 5): x = x0 + (x1 - x0) * i / 5; box(x - .0022, x + .0022, y - .004, y + .004, z0, z1, RAHMEN)
    for i in range(1, 4): z = z0 + (z1 - z0) * i / 4; box(x0, x1, y - .004, y + .004, z - .0022, z + .0022, RAHMEN)
    n = 62; [box(x0, x1, y - .0006, y + .0006, z0 + (z1 - z0) * i / n - .0004, z0 + (z1 - z0) * i / n + .0004, RAHMEN) for i in range(1, n)]
    box((x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y - .014, y - .005, z0 - .004, z0 + .012, RAHMEN, .003)
# 3 Wärmetauscher
aktiv[0] = 'tauscher'
def block(yo, zo, yu, zu, t):
    d = V((0, yu - yo, zu - zo)); L = d.length; u = d.normalized(); q = V((0, -u.z, u.y)) * t / 2; a, b = V((0, yo, zo)), V((0, yu, zu)); n = 176; b0, b1 = -B + .075, B - .10; v, f = [], []
    for i in range(n):
        x = b0 + (b1 - b0) * i / (n - 1)
        for dx in (-.0006, .0006): v += [p + V((x + dx, 0, 0)) for p in (a + q, a - q, b - q, b + q)]
        k = i * 8; f += [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4)] + [(k + j, k + 4 + j, k + 4 + (j + 1) % 4, k + (j + 1) % 4) for j in range(4)]
    netz(v, f, ALU)
    m = max(2, int(L / .021)); reihen = [a + u * (L * (i + .5) / m) for i in range(m)]
    for p in reihen: rohr(p + V((b0 - .012, 0, 0)), p + V((b1 + .012, 0, 0)), .0042, KUPFER, 14)
    for e, s in ((b0 - .012, -1), (b1 + .012, 1)):
        for i in range(0 if s < 0 else 1, m - 1, 2): p, r = reihen[i] + V((e, 0, 0)), reihen[i + 1] + V((e, 0, 0)); draht([p, p + V((s * .016, 0, 0)), (p + r) / 2 + V((s * .024, 0, 0)), r + V((s * .016, 0, 0)), r], .0045, KUPFER)
block(-.088, .275, -.128, .085, .026); block(-.074, .275, -.030, .130, .026)
draht([(B - .085, -.10, .14), (B - .045, -.10, .14), (B - .040, -.090, .12), (B - .042, -.07, .08), (B - .045, -.055, .055)], .006, KUPFER); draht([(B - .085, -.115, .17), (B - .034, -.115, .17), (B - .026, -.095, .14), (B - .026, -.07, .08), (B - .029, -.055, .055)], .0045, KUPFER)
# 4 Lüfterwalze
aktiv[0] = 'luefter'; cy, cz, R = -.078, .118, .050; seg = 9; x0, x1 = -B + .085, B - .135
for i in range(seg + 1): x = x0 + (x1 - x0) * i / seg; rohr((x - .0016, cy, cz), (x + .0016, cy, cz), R + .0006, DUNKEL, 56)
v, f = [], []; nb = 34
for s in range(seg):
    a, b = x0 + (x1 - x0) * s / seg, x0 + (x1 - x0) * (s + 1) / seg
    for i in range(nb):
        w = 2 * math.pi * (i + s * .33) / nb; k = len(v)
        for x in (a, b):
            for j in range(5): r = R * (.74 + .26 * j / 4); q = w + .30 * math.sin(j / 4 * 1.5); v.append((x, cy + r * math.cos(q), cz + r * math.sin(q)))
        f += [(k + j, k + j + 1, k + 6 + j, k + 5 + j) for j in range(4)]
netz(v, f, DUNKEL, True, solid=.0011); rohr((x0 - .035, cy, cz), (x0, cy, cz), .006, STAHL); rohr((x1, cy, cz), (x1 + .022, cy, cz), .008, STAHL); rohr((x1 + .020, cy, cz), (x1 + .072, cy, cz), .040, STAHL, 56)
# 5 Rückwand mit Steuerung
aktiv[0] = 'wand'; P = [(-.105, .012), (-.075, .022), (-.045, .045)] + bogen(-.078, .118, .066, -45, 38, 14) + [(-.020, .175), (-.012, .21), (-.010, H - .006), (-.072, H - .004)]
zug(P, -B + .012, B - .012, WEISS, .006)
for x in (-B + .012, B - .012): netz([(x, y, z) for y, z in [(-.110, .012), (0, .012), (0, H - .004), (-.072, H - .004), (-.110, .25)]], [(0, 1, 2, 3, 4)], WEISS, solid=.006, bev=.002)
box(-B + .012, B - .012, -.005, .001, .012, H - .004, GRAU); box(B - .098, B - .018, -.112, -.012, .06, .27, WEISS, .004); box(B - .090, B - .026, -.1155, -.1125, .075, .255, PLATINE, .001)
for a, b, z0, z1, m in ((.080, .055, .20, .235, DUNKEL), (.045, .034, .205, .24, STAHL), (.078, .040, .150, .185, GRAU), (.080, .066, .095, .13, DUNKEL), (.055, .036, .09, .125, KUPFER)): box(B - a, B - b, -.128, -.115, z0, z1, m, .002)
box(B - .083, B - .070, -.121, -.115, .137, .143, LICHT)
# Licht und Kamera: schräg von rechts vorn, orthografisch
A, E = math.radians(float(os.environ.get('A', 46))), math.radians(float(os.environ.get('E', 20))); r = V((math.cos(A), math.sin(A), 0)); d = V((-math.sin(A) * math.cos(E), math.cos(A) * math.cos(E), -math.sin(E))); mitte = V((0, -.105, .155)); c = D.cameras.new('c'); c.type = 'ORTHO'; K = D.objects.new('c', c); sc.collection.objects.link(K); K.location = mitte - d * 6; K.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = K
BR = 2 * B * math.cos(A) + .22 * math.sin(A) + .05; HH = .30 * math.cos(E) + (2 * B * math.sin(A) + .22 * math.cos(A)) * math.sin(E) + .04; c.ortho_scale = max(BR, HH)
def licht(e, g, p, f=(1, 1, 1)): l = D.lights.new('l', 'AREA'); l.energy = e; l.size = g; l.color = f; o = D.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (mitte - V(p)).to_track_quat('-Z', 'Y').to_euler()
licht(31, 1.6, (-1.6, -1.6, 2.2)); licht(17, 2.4, (2.6, -1.4, .9), (.80, .92, 1)); licht(12, 1.2, (.3, 1.4, 2.0), (1, .95, .88))
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.70, .82, .90, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
sc.render.engine = 'CYCLES'; cy_ = sc.cycles; cy_.samples = spp; cy_.use_denoising = True; cy_.denoiser = 'OPENIMAGEDENOISE'; cy_.max_bounces = 7; sc.render.film_transparent = True; sc.render.resolution_x = W_; sc.render.resolution_y = round(W_ * HH / BR); sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
os.makedirs(o_, exist_ok=True); s = .42
print('ANTEILE Breite', round(BR, 4), 'Hoehe', round(HH, 4), 'Schritt je Schicht x', round(-math.sin(A) * s / BR, 4), 'y', round(math.cos(A) * math.sin(E) * s / HH, 4))
for n in (sys.argv[4].split(',') if len(sys.argv) > 4 else T):
    for k, l in T.items():
        for o in l: o.hide_render = k != n
    sc.render.filepath = os.path.abspath(f'{o_}/{n}.png'); bpy.ops.render.render(write_still=True)
if '--web' in sys.argv:  # legt die Webbilder nach public/assets/img/geraete
    from PIL import Image
    Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/img/geraete')
    for n in T: Image.open(f'{o_}/{n}.png').save(f'{Z}/teil-{n}.webp', quality=84, alpha_quality=88, method=6)
