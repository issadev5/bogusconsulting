"""Figur im Sessel. Haltung als Zahlenwerte: 'heiss_a'/'heiss_b' (wischt sich die Stirn), 'kuehl_a'/'kuehl_b' (lehnt sich zurück, atmet)."""
import bpy, math
from mathutils import Vector as V, Matrix, Euler
# Sesselkoordinaten: Blick nach -y, rechte Körperseite bei -x, Sitzfläche bei z=.485
H = {
 'heiss_a': dict(becken=(0, .05, .580), lehne=-13, seite=3, kopf=(17, -8, 10), rh=(-.085, -.150, 1.215), rell=(-1.0, -.45, .02), lh=(.205, -.375, .690), lell=(1.0, .15, .1), rf=(-.19, -.47, .05), lf=(.21, -.45, .05), rk=(-.40, -.6, 1), lk=(.45, -.6, 1), s=0.0, brust=0),
 'heiss_b': dict(becken=(0, .05, .580), lehne=-10, seite=0, kopf=(11, 3, 5), rh=(.050, -.190, 1.240), rell=(-1.0, -.65, .12), lh=(.205, -.375, .690), lell=(1.0, .15, .1), rf=(-.19, -.47, .05), lf=(.21, -.45, .05), rk=(-.40, -.6, 1), lk=(.45, -.6, 1), s=0.0, brust=.014),
 'mitte_a': dict(becken=(0, .04, .580), lehne=-2, seite=0, kopf=(2, 0, 4), rh=(-.33, -.30, 1.07), rell=(-1.0, .10, -.35), lh=(.36, -.30, .93), lell=(1.0, .10, -.30), rf=(-.17, -.52, .05), lf=(.19, -.50, .05), rk=(-.36, -.5, 1), lk=(.40, -.5, 1), s=.35, brust=.022),
 'mitte_b': dict(becken=(0, .01, .580), lehne=12, seite=0, kopf=(-5, 2, 5), rh=(-.33, .02, 1.34), rell=(-1.0, -.15, .05), lh=(.33, .02, 1.33), lell=(1.0, -.15, .05), rf=(-.12, -.66, .05), lf=(.14, -.63, .07), rk=(-.24, -.2, 1), lk=(.27, -.2, 1), s=.8, brust=.016),
 'kuehl_a': dict(becken=(0, -.02, .580), lehne=25, seite=0, kopf=(-9, 3, 6), rh=(-.075, .315, 1.225), rell=(-1.0, -.25, .28), lh=(.075, .315, 1.225), lell=(1.0, -.25, .28), rf=(-.07, -.79, .050), lf=(.07, -.76, .125), rk=(-.15, 0, 1), lk=(.15, 0, 1), s=1.0, brust=0),
 'lau': dict(becken=(0, .05, .580), lehne=6, seite=-3, kopf=(4, -6, -24), rh=(-.415, -.245, .700), rell=(-1.0, .25, .1), lh=(.415, -.245, .700), lell=(1.0, .25, .1), rf=(-.17, -.50, .05), lf=(.19, -.47, .05), rk=(-.36, -.5, 1), lk=(.40, -.5, 1), s=.24, brust=.006),
 'buero_heiss': dict(becken=(0, .03, .565), lehne=-9, seite=2, kopf=(13, -6, 8), rh=(-.060, -.205, 1.205), rell=(-1.0, -.55, .05), lh=(.24, -.44, .785), lell=(1.0, .25, -.1), rf=(-.16, -.38, .05), lf=(.18, -.36, .05), rk=(-.3, -.6, 1), lk=(.3, -.6, 1), s=0.0, brust=0),
 'buero_kuehl': dict(becken=(0, .05, .565), lehne=1, seite=0, kopf=(7, 2, 5), rh=(-.115, -.520, .800), rell=(-1.0, .15, -.45), lh=(.115, -.520, .800), lell=(1.0, .15, -.45), rf=(-.14, -.40, .05), lf=(.16, -.38, .05), rk=(-.3, -.6, 1), lk=(.3, -.6, 1), s=1.0, brust=0),
 'kuehl_b': dict(becken=(0, -.02, .580), lehne=24, seite=0, kopf=(-12, 3, 7), rh=(-.075, .315, 1.228), rell=(-1.0, -.25, .33), lh=(.075, .315, 1.228), lell=(1.0, -.25, .33), rf=(-.07, -.79, .050), lf=(.07, -.76, .125), rk=(-.15, 0, 1), lk=(.15, 0, 1), s=1.0, brust=.014)}
WEG = ['heiss_a', 'mitte_a', 'mitte_b', 'kuehl_a']  # vom Schwitzen zum Zurücklehnen
def weg_pose(t):  # weiche Bahn durch die Zwischenhaltungen (Catmull-Rom)
    n = len(WEG) - 1; q = min(max(t, 0), 1) * n; i = min(int(q), n - 1); f = q - i; P = [H[WEG[min(max(i + k, 0), n)]] for k in (-1, 0, 1, 2)]
    c = lambda a, b, d, e: b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a)))
    r = {k: tuple(c(*w) for w in zip(*[p[k] for p in P])) if isinstance(P[0][k], tuple) else c(*[p[k] for p in P]) for k in P[0]}; r['s'] = min(1, max(0, r['s'])); return r
def misch(a, b, t):
    r = {}
    for k in a: r[k] = tuple(x + (y - x) * t for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * t
    return r
def stoff(n, c, r=.8, spec=.2, sss=0):
    m = bpy.data.materials.get(n)
    if not m: m = bpy.data.materials.new(n); m.use_nodes = True
    s = m.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = r; s.inputs['Specular IOR Level'].default_value = spec
    if sss: s.inputs['Subsurface Weight'].default_value = sss; s.inputs['Subsurface Radius'].default_value = (.02, .008, .005); s.inputs['Subsurface Scale'].default_value = .6
    return m
def baue(p, eltern):
    sc = bpy.context.scene; neu = []; s = p['s']; mm = lambda a, b: tuple(x + (y - x) * s for x, y in zip(a, b))
    HAUT = stoff('haut', mm((.78, .45, .33), (.76, .50, .37)), .48, .35, .12); HEMD = stoff('hemd', (.84, .86, .87), .92, .05); HOSE = stoff('hose', (.045, .085, .15), .9, .08); HAAR = stoff('haar', (.050, .028, .018), .55, .35); DU = stoff('gesicht', (.055, .02, .018), .6, .1); SCHUH = stoff('schuh', (.86, .87, .87), .6, .2); PERLE = stoff('perle', (.10, .25, .45), .05, .9); e_ = PERLE.node_tree.nodes['Principled BSDF']; e_.inputs['Emission Color'].default_value = (.05, .15, .55, 1); e_.inputs['Emission Strength'].default_value = .8
    def netz(teile, m, vox=.011, glatt=10, falten=0):  # Kugelketten verschmelzen zu einer Form
        vs, fs = [], []
        for a, b, ra, rb in teile:
            a, b = V(a), V(b); d = b - a; L = d.length; z = d.normalized() if L > 1e-6 else V((0, 0, 1)); x = z.orthogonal().normalized(); y = z.cross(x); n = 20; ringe = []
            for i in range(7): w = -math.pi / 2 + math.pi / 2 * i / 6; ringe.append((a + z * math.sin(w) * ra, math.cos(w) * ra))
            for i in range(7): w = math.pi / 2 * i / 6; ringe.append((b + z * math.sin(w) * rb, math.cos(w) * rb))
            o = len(vs)
            for c, r in ringe: vs += [c + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * max(r, 1e-4) for k in range(n)]
            for i in range(13): fs += [(o + i * n + k, o + i * n + (k + 1) % n, o + (i + 1) * n + (k + 1) % n, o + (i + 1) * n + k) for k in range(n)]
            fs += [tuple(o + k for k in reversed(range(n))), tuple(o + 13 * n + k for k in range(n))]
        me = bpy.data.meshes.new('mensch'); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(m); ob = bpy.data.objects.new('mensch', me); sc.collection.objects.link(ob); ob.parent = eltern
        r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True
        if glatt: g = ob.modifiers.new('g', 'SMOOTH'); g.factor = .5; g.iterations = glatt
        if falten: tx = bpy.data.textures.get('falten') or bpy.data.textures.new('falten', 'CLOUDS'); tx.noise_scale = .075; dd = ob.modifiers.new('d', 'DISPLACE'); dd.texture = tx; dd.strength = falten; dd.mid_level = .5
        neu.append(ob); return ob
    def ik(a, z, l1, l2, pol):
        a, z = V(a), V(z); d = z - a; L = min(d.length, (l1 + l2) * .999); u = d.normalized(); z = a + u * L; q = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - q * q)); w = V(pol); w = (w - u * w.dot(u)).normalized(); return a + u * q + w * h, z
    B = V(p['becken']); R = Matrix.Rotation(math.radians(-p['lehne']), 3, 'X') @ Matrix.Rotation(math.radians(p['seite']), 3, 'Y')
    krumm = (1 - s) * .035; W = lambda x, y, z: B + R @ V((x, y, z)); b = p['brust']; br = lambda z: W(0, krumm * math.sin(z / .5 * math.pi), z)
    # Oberkörper im T-Shirt
    SL, SR = W(.175, -.012 + b * .3 - krumm * .4, .435 + b * .6), W(-.175, -.012 + b * .3 - krumm * .4, .435 + b * .6)
    rh, lh = V(p['rh']), V(p['lh']); re_, rh = ik(SR, rh, .285, .255, p['rell']); le, lh = ik(SL, lh, .285, .255, p['lell'])
    t = []
    for x in (-.055, .055): t += [(W(x, .005, .0), W(x * 1.10, krumm * .6, .17), .100, .096), (W(x * 1.10, krumm * .6, .17), W(x * 1.45, krumm * .8 - b, .33), .096, .104 + b), (W(x * 1.45, krumm * .8 - b, .33), W(x * 1.6, 0, .43), .104 + b, .062)]
    t += [(SL, SR, .060, .060), (W(0, .005, .44), W(0, 0, .485), .070, .056)]
    for a, c in ((SL, le), (SR, re_)): t.append((a, V(a).lerp(c, .52), .061, .062))
    netz(t, HEMD, falten=.012)
    # Arme und Hände
    for a, e_, h, pol in ((SL, le, lh, 1), (SR, re_, rh, -1)):
        u = (h - e_).normalized(); netz([(V(a).lerp(e_, .45), e_, .044, .037), (e_, V(e_).lerp(h, .35), .038, .039), (V(e_).lerp(h, .35), h, .039, .025), (h, h + u * .045, .029, .034), (h + u * .045, h + u * .110, .031, .018), (h + u * .02, h + u * .060 + V((-pol * .036, -.012, .012)), .016, .011)], HAUT, .008, 6)
    # Kurze Hose, Beine, Schuhe
    hl, hr = W(.092, -.02, -.005), W(-.092, -.02, -.005); kr, fr = ik(hr, p['rf'], .435, .43, p['rk']); kl, fl = ik(hl, p['lf'], .435, .43, p['lk'])
    netz([(W(-.06, 0, .0), W(.06, 0, .0), .106, .106), (hl, V(hl).lerp(kl, .80), .092, .079), (hr, V(hr).lerp(kr, .80), .092, .079)], HOSE, falten=.012)
    for hu, k, f in ((hl, kl, fl), (hr, kr, fr)):
        netz([(V(hu).lerp(k, .7), k, .066, .054), (k, V(k).lerp(f, .35), .054, .056), (V(k).lerp(f, .35), f + V((0, .01, .055)), .056, .033)], HAUT, .010, 8)
        u = (f - k).normalized(); vor = V((0, -1, 0)); vor = (vor - u * vor.dot(u) * .8).normalized(); vor.z = max(vor.z, -.10 if f.z < .08 else -.6)
        if s > .3: vor = vor.lerp(V((0, -.80, .60)), min(1, (s - .3) / .7)).normalized()
        netz([(f + V((0, .03, .0)), f + vor * .07, .038, .039), (f + vor * .07, f + vor * .165, .040, .031), (f + V((0, .015, .05)), f + V((0, .01, .070)), .037, .036)], SCHUH, .009, 6)
    # Kopf
    N = W(0, -.008, .475); kn, kt, kd = p['kopf']; Q = R @ (Euler((math.radians(kn), math.radians(kt), math.radians(-kd)), 'XYZ').to_matrix()) @ Matrix.Rotation(math.radians(p['lehne'] * .55 if s > .5 else p['lehne'] * .3), 3, 'X')
    C = N + (R @ V((0, -.012, .055))) + Q @ V((0, -.012, .122)); K = lambda x, y, z: C + Q @ V((x, y, z)); rx, ry, rz = .083, .098, .118
    netz([(N, K(0, .012, -.07), .050, .047)], HAUT, .008, 4)
    def ell(c, r, m, n=48, rot=None):
        v, f = [], []; q2 = Q @ rot if rot else Q
        for i in range(n // 2 + 1):
            th = math.pi * i / (n // 2)
            for k in range(n): ph = 2 * math.pi * k / n; v.append(tuple(V(c) + q2 @ V((r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)))))
        f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(n // 2) for k in range(n)]
        me = bpy.data.meshes.new('mensch'); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ob = bpy.data.objects.new('mensch', me); sc.collection.objects.link(ob); ob.parent = eltern; neu.append(ob); return ob
    def schmelz(obs, m, vox=.006, glatt=6):
        vs, fs = [], []
        for o in obs: k = len(vs); vs += [tuple(v.co) for v in o.data.vertices]; fs += [tuple(i + k for i in q.vertices) for q in o.data.polygons]; neu.remove(o); bpy.data.objects.remove(o)
        me = bpy.data.meshes.new('mensch'); me.from_pydata(vs, [], fs); me.materials.append(m); ob = bpy.data.objects.new('mensch', me); sc.collection.objects.link(ob); ob.parent = eltern; r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True; g = ob.modifiers.new('g', 'SMOOTH'); g.factor = .5; g.iterations = glatt; neu.append(ob); return ob
    schmelz([ell(K(0, 0, .008), (rx, ry, rz * .93), HAUT), ell(K(0, -.022, -.058), (.058, .066, .058), HAUT), ell(K(rx * .98, .012, -.012), (.013, .020, .030), HAUT), ell(K(-rx * .98, .012, -.012), (.013, .020, .030), HAUT), ell(K(0, -ry - .004, -.022), (.013, .017, .020), HAUT)], HAUT, .0045, 4)
    schmelz([ell(K(0, .020, .040), (.091, .100, .100), HAAR), ell(K(0, .050, -.005), (.082, .068, .085), HAAR), ell(K(.018, -.045, .106), (.058, .050, .030), HAAR, rot=Matrix.Rotation(-.18, 3, 'Y')), ell(K(-.035, -.028, .104), (.045, .052, .032), HAAR), ell(K(.052, -.012, .092), (.036, .055, .036), HAAR)], HAAR, .0055, 3)
    def auf(u, v, d=.0015):  # Punkt auf der Gesichtsfläche, u seitlich, v Höhe in Metern
        q = max(0, 1 - (u / rx) ** 2 - ((v - .008) / (rz * .93)) ** 2); y = -ry * math.sqrt(q)
        if v < -.02: q2 = max(0, 1 - (u / .058) ** 2 - ((v + .058) / .058) ** 2); y = min(y, -.022 - .066 * math.sqrt(q2))
        return K(u, y - d, v)
    def strich(pts, r, m=DU):
        c = bpy.data.curves.new('mensch', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; sp = c.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for q, w in zip(sp.points, pts): q.co = (*w, 1)
        c.materials.append(m); ob = bpy.data.objects.new('mensch', c); sc.collection.objects.link(ob); ob.parent = eltern; neu.append(ob)
    for q in (-1, 1):
        strich([auf(q * (.034 + i * .0155), .014 + (1 - i * i) * (.0015 + .0085 * s) - i * (1 - s) * .0055, .001) for i in (-1, -.5, 0, .5, 1)], .0036)
        strich([auf(q * (.034 + i * .019), .043 + s * .004 + (1 - i * i) * .004 - i * (1 - s) * .010, .001) for i in (-1, -.4, .3, 1)], .0043, HAAR)
    # Mund: offen und schnaufend, dann ein Lächeln
    n = 28; aus = []
    for k in range(n):
        w = 2 * math.pi * k / n; cx, sz = math.cos(w), math.sin(w); o = (cx * .0145, -.066 + sz * .0125 + b * sz * .25); l = (cx * .034, -.062 + (cx * cx) * .013 + sz * .0042 * (1 - .5 * cx * cx)); aus.append(auf(o[0] + (l[0] - o[0]) * s, o[1] + (l[1] - o[1]) * s, .0022))
    me = bpy.data.meshes.new('mensch'); me.from_pydata([tuple(v) for v in aus], [], [tuple(range(n))]); me.materials.append(DU); ob = bpy.data.objects.new('mensch', me); sc.collection.objects.link(ob); ob.parent = eltern; neu.append(ob)
    # Schweißperlen verschwinden mit der Kühle
    g = max(0, 1 - s * 2.2)
    if g > .05:
        for u, v, r in ((.050, .056, .0105), (.070, .022, .0095), (.062, -.030, .0115), (-.064, -.012, .0105), (.018, .074, .0085)): ell(auf(u, v, .002), (r * g * .82, r * g * .8, r * g * 1.25), PERLE, 20)
    return neu
def weg(l):
    for o in l:
        d = o.data; bpy.data.objects.remove(o)
        (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.curves).remove(d)
