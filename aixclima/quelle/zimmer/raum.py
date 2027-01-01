"""Kühles Zimmer, draußen Hitze. Drei Lichtdurchgänge als EXR (sonne, himmel, fuell), Fenster bleibt transparent."""
import bpy, math, random, argparse, os
from mathutils import Vector, noise
P = argparse.ArgumentParser(); P.add_argument('--w', type=int, default=960); P.add_argument('--h', type=int, default=540); P.add_argument('--spp', type=int, default=24); P.add_argument('--out', default='out/raum'); P.add_argument('--hoch', action='store_true'); P.add_argument('--ohne', action='store_true'); P.add_argument('--weit', action='store_true'); P.add_argument('--buero', action='store_true'); P.add_argument('--mensch', default=''); P.add_argument('--rand', default=''); P.add_argument('--nur', default='sonne,himmel,fuell'); a = P.parse_args()
random.seed(3); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data
def mat(n, c, r=.6, spec=.3, **k):
    m = D.materials.new(n); m.use_nodes = True; s = m.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = r; s.inputs['Specular IOR Level'].default_value = spec
    for kk, v in k.items(): s.inputs[kk.replace('_', ' ')].default_value = v
    return m, m.node_tree, s
def bump(nt, s, scale, st, dist=.01, typ='ShaderNodeTexNoise', coord='Object', sc3=None):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs[coord], mp.inputs[0]); mp.inputs['Scale'].default_value = sc3 or (1, 1, 1)
    n = nt.nodes.new(typ); n.inputs['Scale'].default_value = scale; nt.links.new(mp.outputs[0], n.inputs[0])
    if typ == 'ShaderNodeTexNoise': n.inputs['Detail'].default_value = 8
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = dist; nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], s.inputs['Normal']); return n
def obj(n, v, f, m, smooth=False):
    me = D.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = D.objects.new(n, me); sc.collection.objects.link(o); return o
def box(x0, x1, y0, y1, z0, z1, m, bev=0, sub=0, seg=3):
    o = obj('b', [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'NONE'; o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o
WAND, nt, s = mat('wand', (.83, .84, .84), .92, .1); bump(nt, s, 26, .22, .004)
WEISS, _, _ = mat('weiss', (.86, .87, .87), .38, .4); PLAST, _, _ = mat('plast', (.90, .91, .92), .28, .5); DUNKEL, _, _ = mat('dunkel', (.03, .035, .04), .5); METALL, _, _ = mat('metall', (.55, .56, .57), .32, .5, Metallic=1.0)
HOLZ2, _, _ = mat('holz2', (.34, .21, .12), .45, .4)
# Eichendielen
BOD, nt, s = mat('boden', (.5, .36, .24), .42, .45)
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2); nt.links.new(tc.outputs['Object'], mp.inputs[0]); br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 2.1; br.inputs['Row Height'].default_value = .16; br.inputs['Mortar Size'].default_value = .0022; br.offset = .37; br.inputs[1].default_value = (.60, .47, .34, 1); br.inputs[2].default_value = (.47, .345, .235, 1); br.inputs[3].default_value = (.12, .08, .05, 1); nt.links.new(mp.outputs[0], br.inputs[0])
m2 = nt.nodes.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (14, .9, 1); nt.links.new(tc.outputs['Object'], m2.inputs[0]); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 9; no.inputs['Distortion'].default_value = .6; nt.links.new(m2.outputs[0], no.inputs[0])
rm = nt.nodes.new('ShaderNodeMapRange'); rm.inputs[1].default_value = .3; rm.inputs[2].default_value = .7; rm.inputs[3].default_value = .72; rm.inputs[4].default_value = 1.14; nt.links.new(no.outputs[0], rm.inputs[0]); mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; nt.links.new(br.outputs[0], mu.inputs[0]); nt.links.new(rm.outputs[0], mu.inputs['Scale']); nt.links.new(mu.outputs[0], s.inputs['Base Color'])
bu = nt.nodes.new('ShaderNodeBump'); bu.inputs[0].default_value = .16; bu.inputs[1].default_value = .004; nt.links.new(no.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], s.inputs['Normal'])
Y = 2.0; T = .34; FX0, FX1, FZ = (.48, 3.18, 2.21) if a.hoch else (.55, 3.25, 2.78); HO = 7.5
LI, RE = (-14, 11) if a.weit else (-6, 4.7)  # Seitenwände, beim 4:1-Bild weit draußen
obj('boden', [(LI, -6, 0), (RE + .3, -6, 0), (RE + .3, Y + T, 0), (LI, Y + T, 0)], [(0, 1, 2, 3)], BOD)
box(LI, FX0, Y, Y + T, 0, HO, WAND); box(FX1, RE + .3, Y, Y + T, 0, HO, WAND); box(FX0, FX1, Y, Y + T, FZ, HO, WAND); box(LI - .2, LI, -6, Y, 0, HO, WAND); box(RE, RE + .2, -6, Y, 0, HO, WAND)
box(LI, FX0 - .004, Y - .018, Y, 0, .11, WEISS, .004); box(FX1 + .004, RE, Y - .018, Y, 0, .11, WEISS, .004)
# Fenstertür mit zwei Flügeln
fy0, fy1 = Y + .16, Y + .235
for x0, x1, z0, z1 in [(FX0, FX0 + .06, 0, FZ), (FX1 - .06, FX1, 0, FZ), (FX0 + .0605, FX1 - .0605, FZ - .06, FZ), (FX0 + .0605, FX1 - .0605, 0, .05)]: box(x0, x1, fy0, fy1, z0, z1, WEISS, .006)
mi = (FX0 + FX1) / 2
for x0, x1 in [(FX0 + .061, mi - .001), (mi + .001, FX1 - .061)]:
    for q in [(x0, x0 + .065, .051, FZ - .061), (x1 - .065, x1, .051, FZ - .061), (x0 + .0655, x1 - .0655, .051, .17), (x0 + .0655, x1 - .0655, FZ - .13, FZ - .061)]: box(q[0], q[1], fy0 - .021, fy1 - .021, q[2], q[3], WEISS, .005)
box(mi - .05, mi - .03, fy0 - .075, fy0 - .02, 1.02, 1.06, METALL, .004); box(mi - .15, mi - .03, fy0 - .085, fy0 - .068, 1.03, 1.052, METALL, .006)
# Wandgerät
gx, gz, gw, gh, gd = (-.25, 2.13, .82, .26, .19) if a.hoch else (-2.02, 2.63, .98, .30, .215)
g = box(gx - gw/2, gx + gw/2, Y - gd, Y - .012, gz, gz + gh, PLAST, .045, seg=8); box(gx - gw/2 + .02, gx + gw/2 - .02, Y - .02, Y, gz + .02, gz + gh - .02, WEISS)
box(gx - gw/2 + .055, gx + gw/2 - .055, Y - gd + .014, Y - .06, gz - .006, gz + .03, DUNKEL, .008)
fl = box(-(gw/2 - .06), gw/2 - .06, -.10, 0, -.006, .006, PLAST, .005); fl.location = (gx, Y - gd + .10, gz - .004); fl.rotation_euler[0] = math.radians(31)
for i in range(4): f2 = box(-(gw/2 - .08), gw/2 - .08, -.05, 0, -.002, .002, DUNKEL); f2.location = (gx, Y - gd + .15, gz + .004 + i * .001); f2.rotation_euler[0] = math.radians(20 + i * 8)
box(gx - gw/2 + .045, gx + gw/2 - .045, Y - gd - .0006, Y - gd + .004, gz + .072, gz + .0745, DUNKEL)
# Vorhänge aus Leinen, der linke weht leicht herein
LEIN, nt, s = mat('leinen', (.86, .87, .86), .95, .05); bump(nt, s, 420, .25, .002)
tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.86, .88, .88, 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .5; ou = nt.nodes['Material Output']; nt.links.new(s.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
def vorhang(x0, x1, falten, weh, seed, zt=2.98):
    nx, nz = falten * 14, 90; v = []; r = random.Random(seed); ph = [r.uniform(-.7, .7) for _ in range(falten + 2)]; am = [r.uniform(.75, 1.25) for _ in range(falten + 2)]
    for k in range(nz + 1):
        t = k / nz; z = zt - t * (zt - .015)
        for i in range(nx + 1):
            u = i / nx; q = u * falten; j = int(q); w = q - j; A = (am[j] * (1 - w) + am[j + 1] * w); pp = ph[j] * (1 - w) + ph[j + 1] * w; auf = .045 + .035 * t
            yy = math.sin(q * 2 * math.pi + pp * t * 1.6) * auf * A; xx = math.sin(q * 4 * math.pi + pp) * .012 * (1 + t); b = weh * (t ** 1.8) * (.35 + .65 * math.sin(u * math.pi * .9 + .25)); n = noise.noise(Vector((u * 3.1, t * 2.2, seed)))
            v.append((x0 + (x1 - x0) * u * (1 + .10 * t) + xx + b * .55 + n * .05 * t, Y - .16 + yy - b + n * .06 * t, z + b * b * .22))
    f = [(k * (nx + 1) + i, k * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i) for k in range(nz) for i in range(nx)]; obj('vorhang', v, f, LEIN, True)
if a.hoch: vorhang(.27, .64, 6, .09, 5, 2.41)  # Handybild: niedrigeres Fenster, damit Gerät, Fenster und Sessel auch auf kurzen Bildschirmen zusammen zu sehen sind
else: vorhang(-.02, .74, 8, .30, 5)
vorhang(3.10, 3.98, 9, .05, 9)
def rohr(p, q, r, m, n=20):
    p, q = Vector(p), Vector(q); d = (q - p); bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(); return o
SZ = 2.43 if a.hoch else 3.0; rohr((.21 if a.hoch else -.18, Y - .16, SZ), (4.15, Y - .16, SZ), .013, METALL)
# Sessel
STOFF, nt, s = mat('stoff', (.30, .43, .50), .96, .08, Sheen_Weight=.35); bump(nt, s, 300, .5, .003); KISSEN, nt, s = mat('kissen', (.80, .82, .80), .95, .05); bump(nt, s, 260, .5, .003)
def polster(w, t, h, loc, rot, m, bev=.09, blaeh=.02):
    o = box(-w/2, w/2, -t/2, t/2, -h/2, h/2, m, min(bev, h * .46), seg=6); su = o.modifiers.new('s', 'SUBSURF'); su.levels = su.render_levels = 2; tx = D.textures.new('t', 'CLOUDS'); tx.noise_scale = .32; dd = o.modifiers.new('d', 'DISPLACE'); dd.texture = tx; dd.strength = blaeh; dd.mid_level = .5; o.rotation_euler = rot; o.location = loc; return o
S = D.objects.new('sessel', None); sc.collection.objects.link(S)
teile = [polster(.70, .70, .17, (0, 0, .40), (math.radians(3), 0, 0), STOFF), polster(.76, .17, .62, (0, .36, .70), (math.radians(-14), 0, 0), STOFF), polster(.12, .74, .34, (-.41, .02, .46), (0, 0, 0), STOFF, .05), polster(.12, .74, .34, (.41, .02, .46), (0, 0, 0), STOFF, .05), polster(.46, .15, .34, (.06, .19, .66), (math.radians(-20), math.radians(9), 0), KISSEN, .07, .03), box(-.42, .42, -.34, .38, .27, .32, HOLZ2, .01)]
for x in (-1, 1):
    for y in (-1, 1): teile.append(rohr((x * .36, y * .30 + .02, .30), (x * .41, y * .36 + .02, 0), .017, HOLZ2))
for o in teile: o.parent = S
S.location = (.82, .30, 0) if a.hoch else (2.25, .62, 0); S.rotation_euler[2] = math.radians(-33); S.scale = (1.08, 1.08, 1.08)
if a.buero:  # Gewerbe: Schreibtisch statt Sessel, die Figur sitzt dahinter und schaut ins Zimmer
    for o in teile: o.hide_render = True
    EICHE2, nt, s = mat('eiche2', (.60, .45, .31), .45, .35); bump(nt, s, 5, .10, .003, sc3=(.6, 9, 9)); LAPTOP, _, _ = mat('laptop', (.62, .65, .68), .32, .5, Metallic=.85); NETZ2, nt, s = mat('netz2', (.16, .21, .25), .85, .15); bump(nt, s, 320, .5, .002); BLAU, _, _ = mat('blau', (.10, .25, .36), .6); PAPIER, _, _ = mat('papier', (.88, .88, .86), .9); BILDSCHIRM, _, _ = mat('bs', (.75, .85, .9), .4)
    def rein(*l):
        for o in l: o.parent = S
    bw = .78 if a.hoch else 1.0
    rein(box(-bw, bw, -1.02, -.30, .712, .742, EICHE2, .004)); rein(box(-bw + .03, bw - .03, -.98, -.962, .30, .71, WEISS, .003))
    for x in (-bw + .05, bw - .05):
        rein(rohr((x, -.97, 0), (x, -.97, .712), .019, WEISS), rohr((x, -.35, 0), (x, -.35, .712), .019, WEISS), rohr((x, -.97, .70), (x, -.35, .70), .014, WEISS))
    # Laptop, man sieht den Deckel von hinten
    rein(box(-.165, .165, -.74, -.51, .742, .756, LAPTOP, .004)); d = box(-.165, .165, -.004, .004, 0, .225, LAPTOP, .003); d.location = (0, -.742, .752); d.rotation_euler[0] = math.radians(17); rein(d)
    rein(box(-.72 * bw, -.72 * bw + .21, -.86, -.56, .742, .746, PAPIER), box(-.72 * bw + .012, -.72 * bw + .222, -.85, -.55, .746, .750, PAPIER), box(.44 * bw, .44 * bw + .17, -.84, -.60, .742, .768, BLAU, .003), box(.44 * bw + .008, .44 * bw + .16, -.832, -.608, .768, .786, PAPIER, .002))
    # Bürostuhl
    rein(polster(.50, .48, .09, (0, .02, .465), (0, 0, 0), NETZ2, .04, .01), polster(.46, .07, .56, (0, .285, .84), (math.radians(-9), 0, 0), NETZ2, .03, .008), rohr((0, .03, .42), (0, .03, .10), .028, METALL), rohr((0, .26, .46), (0, .30, .70), .018, METALL))
    for i in range(5): w = 2 * math.pi * i / 5 + .3; rein(rohr((0, .03, .10), (.29 * math.cos(w), .03 + .29 * math.sin(w), .07), .016, METALL), rohr((.29 * math.cos(w) - .012, .03 + .29 * math.sin(w), .03), (.29 * math.cos(w) + .012, .03 + .29 * math.sin(w), .03), .03, DUNKEL))
    S.location = (.90, .95, 0) if a.hoch else (2.30, 1.02, 0); S.rotation_euler[2] = math.radians(-17); S.scale = (1.06, 1.06, 1.06)
# Beistelltisch mit Glas und Karaffe
TX, TY, TZ = -5 if a.hoch or a.buero else 1.17, .50, .50  # beim Handybild außerhalb, dort sitzt der Schalter
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.235, depth=.022, location=(TX, TY, TZ - .011)); o = bpy.context.object; o.data.materials.append(WEISS); b = o.modifiers.new('b', 'BEVEL'); b.width = .005; b.segments = 3; bpy.ops.object.shade_smooth_by_angle(); rohr((TX, TY, 0), (TX, TY, TZ - .02), .014, METALL); bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.14, depth=.012, location=(TX, TY, .006)); bpy.context.object.data.materials.append(METALL)
GLAS, _, _ = mat('glas', (1, 1, 1), .0, .5, Transmission_Weight=1.0, IOR=1.47); WASSER, _, _ = mat('wasser', (.93, .98, 1), 0, .5, Transmission_Weight=1.0, IOR=1.33); EIS, nt, s = mat('eis', (.96, .99, 1), .08, .5, Transmission_Weight=.86, IOR=1.31)
def dreh(prof, m, loc, n=48):
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]; o = obj('dreh', v, f, m, True); o.location = loc; return o
gl = (TX - .06, TY - .08, TZ + .001); dreh([(.0001, 0), (.036, 0), (.040, .13), (.0375, .13), (.034, .010), (.0001, .010)], GLAS, gl); dreh([(.0001, .0105), (.0337, .0105), (.0366, .098), (.0001, .098)], WASSER, gl)
for i in range(5): o = box(-.0125, .0125, -.0125, .0125, -.0125, .0125, EIS, .003); o.location = (gl[0] + random.uniform(-.015, .015), gl[1] + random.uniform(-.015, .015), gl[2] + .055 + i * .014); o.rotation_euler = [random.uniform(0, 3) for _ in range(3)]
ka = (TX + .07, TY + .05, TZ + .001); dreh([(.0001, 0), (.052, 0), (.055, .02), (.052, .11), (.030, .17), (.026, .205), (.032, .235), (.030, .235), (.0235, .205), (.0275, .17), (.049, .11), (.052, .02), (.049, .006), (.0001, .006)], GLAS, ka); dreh([(.0001, .0065), (.0485, .0065), (.0515, .021), (.0486, .11), (.036, .148), (.0001, .148)], WASSER, ka)
if a.buero:  # Tasse und Wasserglas auf dem Schreibtisch
    for q, l in ((dreh([(.0001, 0), (.034, 0), (.040, .085), (.0365, .085), (.031, .008), (.0001, .008)], WEISS, (0, 0, 0)), (.27, -.62, .7425)), (dreh([(.0001, 0), (.032, 0), (.036, .12), (.0335, .12), (.030, .009), (.0001, .009)], GLAS, (0, 0, 0)), (-.30, -.60, .7425)), (dreh([(.0001, .0095), (.0297, .0095), (.0326, .085), (.0001, .085)], WASSER, (0, 0, 0)), (-.30, -.60, .7425))): q.parent = S; q.location = l
# Teppich
TEP, nt, s = mat('teppich', (.70, .75, .77), 1, .02); bump(nt, s, 90, 1, .02); o = box(.55, 3.75, -.75, 1.35, 0, .016, TEP, .006)
# Pflanze in der Ecke
BL, nt, s = mat('blatt', (.055, .13, .055), .42, .45); tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.20, .34, .08, 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .28; ou = nt.nodes['Material Output']; nt.links.new(s.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); STIEL, _, _ = mat('stiel', (.10, .16, .06), .6); TOPF, nt, s = mat('topf', (.70, .72, .71), .85, .2); bump(nt, s, 60, .3, .004)
PX, PY = -5 if a.hoch else -.36, 1.42; dreh([(.0001, 0), (.13, 0), (.165, .31), (.152, .31), (.145, .28), (.0001, .28)], TOPF, (PX, PY, 0))
def blatt(l, b, bieg):
    v, f = [], []; n, m = 18, 8
    for i in range(n + 1):
        t = i / n; w = b * math.sin(math.pi * min(1, t ** .72)) * (1 - .25 * t) + .001
        for j in range(m + 1): u = j / m * 2 - 1; v.append((u * w, t * l, -bieg * l * t * t + abs(u) * w * .34 + math.sin(t * 17) * .004 * abs(u)))
    for i in range(n):
        for j in range(m): k = i * (m + 1) + j; f.append((k, k + 1, k + m + 2, k + m + 1))
    return obj('blatt', v, f, BL, True)
for i in range(15):
    an = i * 2.39996 + .3; h = .30 + .62 * (i / 14) + random.uniform(-.05, .06); ne = .24 - .14 * (i / 14); top = Vector((PX + math.cos(an) * ne, min(PY + math.sin(an) * ne, Y - .12), .28 + h)); c = D.curves.new('s', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0065; sp = c.splines.new('BEZIER'); sp.bezier_points.add(1); p0, p1 = sp.bezier_points; p0.co = (PX + math.cos(an) * .04, PY + math.sin(an) * .04, .26); p0.handle_left = p0.co; p0.handle_right = p0.co + Vector((0, 0, h * .55)); p1.co = top; p1.handle_left = top - Vector((math.cos(an) * ne * .6, math.sin(an) * ne * .6, h * .2)); p1.handle_right = top; co = D.objects.new('s', c); c.materials.append(STIEL); sc.collection.objects.link(co)
    bl = blatt(random.uniform(.27, .38), random.uniform(.075, .10), random.uniform(.35, .7)); bl.location = top; bl.rotation_euler = (math.radians(random.uniform(18, 48)), 0, an - math.pi / 2)
if a.weit:  # links ein Sideboard, rechts eine Stehlampe, damit die langen Wände bewohnt wirken
    EICHE, nt, s = mat('eiche', (.52, .37, .24), .5, .35); bump(nt, s, 5, .12, .003, sc3=(.6, 6, 9)); SX0, SX1 = -8.75, -6.95
    box(SX0, SX1, Y - .46, Y - .03, .20, .74, EICHE, .008)
    for i in range(3): q = SX0 + .03 + i * (SX1 - SX0 - .06) / 3; box(q + .006, q + (SX1 - SX0 - .06) / 3 - .006, Y - .474, Y - .455, .226, .714, EICHE, .006)
    for x in (SX0 + .12, SX1 - .12):
        for y in (Y - .40, Y - .10): rohr((x, y, .21), (x, y, 0), .016, DUNKEL)
    dreh([(.0001, 0), (.06, 0), (.10, .10), (.085, .22), (.035, .30), (.042, .33), (.034, .33), (.028, .30), (.0001, .29)], TOPF, (SX0 + .36, Y - .25, .741)); dreh([(.0001, 0), (.07, 0), (.15, .075), (.142, .075), (.066, .008), (.0001, .008)], TOPF, (SX1 - .42, Y - .26, .741))
    lx, ly = 5.15, Y - .55; rohr((lx, ly, .02), (lx, ly, 1.62), .011, METALL); dreh([(.0001, 0), (.15, 0), (.15, .018), (.0001, .02)], METALL, (lx, ly, 0)); dreh([(.21, 0), (.155, .30)], LEIN, (lx, ly, 1.44), 64)
if a.ohne:
    for o in list(sc.collection.objects):
        if o.data and getattr(o.data, 'materials', None) and any(m and m.name in ('blatt', 'stiel', 'topf') for m in o.data.materials): o.hide_render = True
# Licht: drei Quellen, je Durchgang eine
L = {}
def licht(n, typ, e, **k):
    l = D.lights.new(n, typ); l.energy = e; o = D.objects.new(n, l); sc.collection.objects.link(o); [setattr(l, x, y) for x, y in k.items()]; L[n] = o; o.visible_camera = False; return o
so = licht('sonne', 'SUN', 7, angle=.012); so.rotation_euler = Vector((.30, .86, .52)).to_track_quat('Z', 'Y').to_euler()
hi = licht('himmel', 'AREA', 150, shape='RECTANGLE', size=2.9, size_y=2.9); hi.location = ((FX0 + FX1) / 2, Y + .9, 1.6); hi.rotation_euler = (math.radians(-90), 0, 0)
fu = licht('fuell', 'AREA', 210, shape='RECTANGLE', size=7, size_y=5); fu.location = (-2.2, -4.6, 4.6); fu.rotation_euler = (math.radians(52), 0, math.radians(-12))
c = D.cameras.new('c'); co = D.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
if a.hoch: co.location = (.46, -3.6, 1.32); c.sensor_fit = 'HORIZONTAL'; c.lens = 80; c.shift_y = .54
else: co.location = (-.12, -4.75, 1.32); c.lens = 31.5; c.shift_y = .055
if a.weit:  # gleiche Kamera und gleiche Höhe wie quer, nur mehr Wand: 1.467 Bildhöhen links, .755 rechts
    k = (16 / 9) / 4; c.lens *= k; c.shift_y *= k; c.shift_x = -.089; fu.data.size = 15; fu.data.energy = 365; fu.location.x = -1.6; fu.rotation_euler[2] = math.radians(-3)
co.rotation_euler = (math.radians(90), 0, 0)
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = a.spp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 14; cy.diffuse_bounces = 4; cy.transparent_max_bounces = 8; cy.sample_clamp_indirect = 6; cy.caustics_refractive = False; cy.caustics_reflective = False
sc.render.film_transparent = True; cy.film_transparent_glass = True; cy.film_transparent_roughness = .1; w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1); wn = w.node_tree; lp = wn.nodes.new('ShaderNodeLightPath'); mr = wn.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .05; mr.inputs[4].default_value = 1.6; wn.links.new(lp.outputs['Is Transmission Ray'], mr.inputs[0]); wn.links.new(mr.outputs[0], wn.nodes['Background'].inputs[1]); cy.transmission_bounces = 14; sc.render.use_persistent_data = True; sc.render.resolution_x = a.w; sc.render.resolution_y = a.h; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'
def durchgaenge(ziel):
    for n in a.nur.split(','):
        for k, o in L.items(): o.hide_render = k != n
        sc.render.filepath = os.path.abspath(f'{ziel}-{n}.exr'); bpy.ops.render.render(write_still=True)
if a.rand: sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = [float(x) for x in a.rand.split(',')]
if a.mensch:  # --mensch name=haltung oder name=0.35 (Stelle auf dem Weg von heiß nach kühl) oder name=a:b:anteil, mit --rand x0,x1,y0,y1 nur der Ausschnitt
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mensch as M
    for o in list(sc.collection.objects):
        if o.data and getattr(o.data, 'materials', None) and any(m and m.name == 'kissen' for m in o.data.materials): o.hide_render = True
    for e in a.mensch.split(','):
        n, q = e.split('='); q = q.split(':'); l = M.baue(M.misch(M.H[q[0]], M.H[q[1]], float(q[2])) if len(q) == 3 else M.H[q[0]] if q[0] in M.H else M.weg_pose(float(q[0])), S); durchgaenge(f'{a.out}-{n}'); M.weg(l)
else: durchgaenge(a.out)
