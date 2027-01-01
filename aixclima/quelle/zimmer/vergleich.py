"""Derselbe Raum, drei Lösungen: Ventilator, mobiles Gerät, fest eingebaute Klimaanlage. Aufgeschnittenes Zimmer, orthografisch, freigestellt.
Aufruf: vergleich.py <ordner> [spp] [pixel je Meter] [ventilator,mobil,klima]"""
import bpy, math, random, sys, os
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import *
import mensch as M
A = sys.argv + [''] * 4; ZIEL, SPP, PX, WAS = A[1] or '.', int(A[2] or 12), int(A[3] or 150), (A[4] or 'ventilator,mobil,klima').split(',')
# Licht im Zimmer, Haltung der Figur, Bildbreite in Metern und Bildmitte
LAGE = {'ventilator': ((1, .66, .36), (1, .62, .34), 'heiss_a', 3.9, -.06), 'mobil': ((1, .83, .64), (.95, .78, .62), 'lau', 3.9, -.06), 'klima': ((.82, .93, 1), (.62, .84, 1), 'kuehl_a', 5.1, .46)}


def szene(art):
    random.seed(5); bpy.ops.wm.read_factory_settings(use_empty=True); farbe, welt, haltung, breite, mx = LAGE[art]; W = stoffe(); WAND, SCHNITT, BODEN, WEISS, PLAST, GRAU, DUNKEL, METALL, HOLZ, STOFF, TEPPICH, PFLASTER = [W[n] for n in 'WAND SCHNITT BODEN WEISS PLAST GRAU DUNKEL METALL HOLZ STOFF TEPPICH PFLASTER'.split()]
    X0, X1, YH, Z1, WD = -1.50, 1.30, 1.95, 2.36, .13; FX0, FX1, FZ0, FZ1 = .20, 1.02, .92, 1.98
    # Boden und Wände, Schnittflächen dunkel wie in einer Bauzeichnung
    box(X0 - WD, X1 + WD, 0, YH + WD, -.10, 0, SCHNITT); obj([(X0, .001, .002), (X1, .001, .002), (X1, YH, .002), (X0, YH, .002)], [(0, 1, 2, 3)], BODEN)
    for q in [(X0, FX0, 0, Z1), (FX1, X1, 0, Z1), (FX0, FX1, 0, FZ0), (FX0, FX1, FZ1, Z1)]: box(q[0], q[1], YH, YH + WD, q[2], q[3], WAND)
    for x0, x1 in ((X0 - WD, X0), (X1, X1 + WD)): box(x0, x1, .0015, YH + WD, 0, Z1, WAND); box(x0, x1, 0, .0015, 0, Z1, SCHNITT); box(x0, x1, 0, YH + WD, Z1, Z1 + .003, SCHNITT)
    box(X0, X1, YH, YH + WD, Z1, Z1 + .003, SCHNITT); box(X0, X1, YH - .014, YH, .002, .09, WEISS, .003); fenster(W, FX0, FX1, FZ0, FZ1, YH, WD, 38 if art == 'mobil' else 0)
    box(-1.22, .62, .36, 1.56, .002, .016, TEPPICH, .006); M.baue(M.H[haltung], sessel(W, (-.28, 1.06, .012), -12))
    if art == 'ventilator':
        P = leer(); P.location = (.78, .62, 0); P.rotation_euler[2] = math.radians(-62); K = V((0, -.10, 1.02)); R = .225; neu = []
        neu += [rohr((0, 0, .002), (0, 0, .03), .17, WEISS, 64), rohr((0, 0, .03), (0, 0, .95), .013, METALL), rohr((0, 0, .03), (0, 0, .46), .019, WEISS), rohr((0, .09, 1.02), (0, -.035, 1.02), .058, WEISS, 48), rohr((0, 0, .93), (0, .02, 1.0), .03, WEISS, 32)]
        for y, ringe in ((-.045, (.06, .10, .14, .18, .215)), (-.16, (.045, .09, .135, .18, .215))):
            for r in ringe: w = 0 if r > .2 else (.012 if y < -.1 else -.008) * (1 - r / R); neu.append(draht([(r * math.cos(2 * math.pi * i / 24), y - w, 1.02 + r * math.sin(2 * math.pi * i / 24)) for i in range(24)], .0021, METALL, True))
            for i in range(30): an = 2 * math.pi * i / 30; neu.append(draht([(.03 * math.cos(an), y - (.012 if y < -.1 else -.008), 1.02 + .03 * math.sin(an)), (.13 * math.cos(an), y - (.009 if y < -.1 else -.006), 1.02 + .13 * math.sin(an)), (R * math.cos(an), y, 1.02 + R * math.sin(an)), (R * math.cos(an), y + (.055 if y < -.1 else -.05), 1.02 + R * math.sin(an))], .0016, METALL))
        neu.append(draht([(R * math.cos(2 * math.pi * i / 32), -.10, 1.02 + R * math.sin(2 * math.pi * i / 32)) for i in range(32)], .007, WEISS, True)); neu.append(rohr((0, -.172, 1.02), (0, -.168, 1.02), .034, WEISS, 40))
        FL = mat('fl', (.45, .62, .70), .35, .5); neu.append(rohr((0, -.06, 1.02), (0, -.13, 1.02), .032, FL, 40))
        for i in range(4):
            v = []; n, m_ = 10, 8; w0 = 2 * math.pi * i / 4 + .5
            for a in range(n + 1):
                r = .028 + (.195 - .028) * a / n; bw = .32 + .62 * math.sin(a / n * 2.2)
                for b_ in range(m_ + 1): w = w0 + (b_ / m_ - .5) * bw; v.append((r * math.cos(w), -.095 + (b_ / m_ - .5) * .052, 1.02 + r * math.sin(w)))
            o = obj(v, [(a * (m_ + 1) + b_, a * (m_ + 1) + b_ + 1, (a + 1) * (m_ + 1) + b_ + 1, (a + 1) * (m_ + 1) + b_) for a in range(n) for b_ in range(m_)], FL, True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .004; neu.append(o)
        for o in neu: o.parent = P
        mw = P.matrix_basis.copy()
        for i in range(9): y_, z_ = random.uniform(-.17, .17), random.uniform(-.17, .17); luft([mw @ V((y_ * (1 + k * .22), -.24 - k * .30, 1.02 + z_ * (1 + k * .25) - .02 * k + .03 * math.sin(k * 1.7 + i))) for k in range(6)], WARM, .0085, .85)
    if art == 'mobil':
        gx, gy = .86, 1.05; box(gx - .22, gx + .22, gy - .19, gy + .19, .05, .80, PLAST, .055, 8); box(gx - .165, gx + .165, gy - .1935, gy - .16, .62, .725, DUNKEL, .010)
        for i in range(5): box(gx - .158, gx + .158, gy - .1985, gy - .172, .632 + i * .019, .637 + i * .019, PLAST, .001)
        for i in range(11): box(gx - .15, gx + .15, gy - .1925, gy - .186, .16 + i * .026, .168 + i * .026, GRAU, .001)
        box(gx - .10, gx + .10, gy - .09, gy + .0, .799, .803, DUNKEL, .002)
        for x in (-.15, .15):
            for y in (-.12, .12): rohr((gx + x - .012, gy + y, .028), (gx + x + .012, gy + y, .028), .026, DUNKEL)
        # Abluftschlauch zum offenen Fenster
        from mathutils.geometry import interpolate_bezier as ib; ps = ib(V((gx - .02, gy + .17, .62)), V((gx - .02, gy + .62, .62)), V((gx - .18, YH - .55, 1.16)), V((gx - .20, YH + .12, 1.12)), 64)
        for a, b_ in zip(ps, ps[1:]):
            d = (b_ - a).normalized(); q = d.to_track_quat('Z', 'Y').to_euler(); bpy.ops.mesh.primitive_torus_add(major_radius=.066, minor_radius=.0105, major_segments=36, minor_segments=8, location=a, rotation=q); bpy.context.object.data.materials.append(WEISS); bpy.ops.object.shade_smooth()
        for i in range(6): x = gx + (i - 2.5) * .05; luft([(x, gy - .22, .68), (x - .05, gy - .40, .70), (x - .16 - i * .01, gy - .58, .66), (x - .30, gy - .74 - i * .02, .55), (x - .42, gy - .84, .42)], KALT, .0085, .9)
        for i in range(6): z = 1.28 + i * .105; luft([(FX1 - .16 - i * .03, YH + .09, z), (FX1 - .16, YH - .16, z + .02), (FX1 - .30 - i * .03, YH - .42, z + .05 * math.sin(i)), (FX0 + .25 - i * .06, YH - .62, z + .03), (FX0 - .12 - i * .05, YH - .72, z - .05)], WARM, .0095, .95)
    if art == 'klima':
        gx, gz = -.62, 1.84; wandgeraet(W, gx, YH, gz); box(gx + .42, X1, YH - .065, YH - .005, gz + .15, gz + .21, WEISS, .012); rohr((X1 + WD - .02, YH - .25, gz + .18), (X1 + WD + .035, YH - .25, gz + .18), .035, WEISS)
        ya, ax = .46, X1 + WD + .10; box(X1 + WD, X1 + WD + 1.05, 0, YH + WD, -.10, 0, PFLASTER); cx, cz = aussengeraet(W, ax, ya)
        draht([(X1 + WD + .03, YH - .25, gz + .18), (X1 + WD + .05, YH - .27, gz + .17), (X1 + WD + .05, YH - .30, gz), (X1 + WD + .05, YH - .32, 1.0), (X1 + WD + .05, YH - .4, .50), (X1 + WD + .07, ya + .5, .36), (ax + .10, ya + .30, .34), (ax + .14, ya + .13, .36)], .022, WEISS)
        for i in range(13):  # die kühle Luft zieht über die Figur hinweg durchs ganze Zimmer und sinkt dann ab
            u = i / 12; x = gx - .34 + u * .68; h = 1 - u; luft([(x, YH - .22, gz - .01), (x + .06, YH - .34, gz - .05), (x + .36 + .10 * u, YH - .48, gz - .07 - .06 * h), (x + .92 + .10 * u, YH - .62, gz - .12 - .16 * h), (x + 1.34 - .02 * u, YH - .74, gz - .42 - .34 * h), (x + 1.44 - .08 * u, YH - .9, gz - .92 - .34 * h), (x + 1.32 - .14 * u, YH - 1.05, .42 + .16 * u)], KALT, .0085, .95)
        abluft(cx, ya, cz)
    licht(165, 2.4, (-2.2, -3.4, 4.2), (0, 1, .6), farbe); licht(60, 3.0, (2.6, -3.2, 2.6), (.4, 1, .8), farbe)
    aufnahme(os.path.abspath(f'{ZIEL}/{art}.png'), (mx, .9, 1.13), breite, round(breite * PX), 3.4, SPP, welt, ev=.72)


os.makedirs(ZIEL, exist_ok=True)
for art in WAS: szene(art)
