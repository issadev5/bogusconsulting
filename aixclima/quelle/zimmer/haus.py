"""Aufgeschnittenes Haus: eine Anlage für einen Raum (split) oder ein Außengerät für drei Räume (multi). Freigestellt.
Aufruf: haus.py <ordner> [spp] [pixel je Meter] [split,multi]"""
import bpy, math, random, sys, os
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import *
import mensch as M
A = sys.argv + [''] * 4; ZIEL, SPP, PX, WAS = A[1] or '.', int(A[2] or 12), int(A[3] or 110), (A[4] or 'split,multi').split(',')
HEISS, KUEHL = (1, .62, .32), (.74, .90, 1)


def szene(art):
    random.seed(5); bpy.ops.wm.read_factory_settings(use_empty=True); W = stoffe(); B, T, WD, H1, KN, FI = 2.62, 2.0, .13, 2.30, 1.15, 2.95  # halbe Breite, Tiefe, Wandstärke, Geschosshöhe, Kniestock, First über dem Dachboden
    E = H1 + .16; S_ = W['SCHNITT']; DACH = mat('dach', (.055, .095, .125), .7, .3, rau=(14, .5))
    def platte(pts, y0, y1, m): n = len(pts); obj([(x, y, z) for y in (y0, y1) for x, z in pts], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], m)
    def wand(pts, y0=.0015, y1=T + WD): platte(pts, y0, y1, W['WAND']); platte(pts, 0, .0016, S_)
    # Böden, Außenwände, Trennwand oben, Dach
    wand([(-B - WD, -.12), (B + WD, -.12), (B + WD, 0), (-B - WD, 0)]); wand([(-B, H1), (B, H1), (B, E), (-B, E)])
    for s in (-1, 1): wand([(s * B, 0), (s * (B + WD), 0), (s * (B + WD), E + KN), (s * B, E + KN)][::s])
    wand([(-.065, E), (.065, E), (.065, E + FI - .05), (-.065, E + FI - .05)]); k = (FI - KN) / B
    for s in (-1, 1): wand([(0, E + FI), (0, E + FI + .17), (s * (B + WD + .30), E + KN - k * .43 + .17), (s * (B + WD + .30), E + KN - k * .43)][::-s]); platte([(0, E + FI + .17), (0, E + FI + .20), (s * (B + WD + .33), E + KN - k * .46 + .20), (s * (B + WD + .33), E + KN - k * .46 + .17)][::-s], -.03, T + WD + .05, DACH)
    for z in (.002, E + .002): obj([(-B, .001, z), (B, .001, z), (B, T, z), (-B, T, z)], [(0, 1, 2, 3)], W['BODEN'])
    # Rückwand mit Fenstern
    F = [(.95, 1.85, .90, 1.80), (-1.86, -1.14, E + .80, E + 1.48), (1.26, 1.90, E + .80, E + 1.48)]
    def rueck(z0, z1, fe):
        xs = [-B] + [x for f in sorted(fe) for x in f[:2]] + [B]
        for i in range(0, len(xs), 2): box(xs[i], xs[i + 1], T, T + WD, z0, z1, W['WAND'])
        for f in fe: box(f[0], f[1], T, T + WD, z0, f[2], W['WAND']); box(f[0], f[1], T, T + WD, f[3], z1, W['WAND'])
    rueck(0, H1, F[:1]); hoch = lambda x: E + KN + (B - abs(x)) * k
    for x0, x1 in ((-B, F[1][0]), (F[1][1], 0), (0, F[2][0]), (F[2][1], B)): platte([(x0, E), (x1, E), (x1, hoch(x1)), (x0, hoch(x0))], T, T + WD, W['WAND'])
    for x0, x1, z0, z1 in F[1:]: box(x0, x1, T, T + WD, E, z0, W['WAND']); platte([(x0, z1), (x1, z1), (x1, hoch(x1)), (x0, hoch(x0))], T, T + WD, W['WAND'])
    for f in F: fenster(W, *f, T, WD)
    # unten: Wohnzimmer mit Sofa und Figur, Stehlampe, Sideboard
    box(-1.75, .75, .35, 1.55, .002, .016, W['TEPPICH'], .006); kuehl_unten = art == 'multi' or art == 'split'; so = sessel(W, (-.55, 1.12, .012), 0, 1.06, 2.1); fi = leer(); fi.location = (-.95, 1.12, .012); fi.scale = (1.06,) * 3; M.baue(M.H['kuehl_a'], fi)
    box(1.30, 2.42, T - .46, T - .04, .16, .62, W['HOLZ'], .01); [rohr((x, T - .25, .16), (x, T - .25, 0), .016, W['DUNKEL']) for x in (1.42, 2.30)]; rohr((-2.25, 1.5, 0), (-2.25, 1.5, 1.45), .012, W['METALL']); bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.19, radius2=.13, depth=.26, location=(-2.25, 1.5, 1.52), end_fill_type='NOTHING'); bpy.context.object.data.materials.append(W['LAKEN']); rohr((-2.25, 1.5, 0), (-2.25, 1.5, .018), .14, W['METALL'])
    # oben links: Bett, oben rechts: Schreibtisch
    box(-2.42, -.62, .55, 1.62, E + .10, E + .26, W['HOLZ'], .02); polster(1.76, 1.02, .22, (-1.52, 1.085, E + .36), (0, 0, 0), W['LAKEN'], .06, .01); box(-2.47, -2.39, .52, 1.65, E + .05, E + .84, W['HOLZ'], .03); polster(.40, .62, .15, (-2.13, 1.10, E + .53), (0, math.radians(-6), 0), W['LAKEN'], .06, .03); polster(1.18, 1.10, .13, (-1.26, 1.075, E + .49), (0, 0, 0), W['DECKE'], .05, .045)
    for x in (-2.32, -.72): rohr((x, .62, E + .10), (x, .62, E), .022, W['DUNKEL'])
    box(.95, 2.05, 1.18, 1.78, E + .70, E + .735, W['HOLZ'], .006); [rohr((x, y, E), (x, y, E + .70), .016, W['METALL']) for x in (1.01, 1.99) for y in (1.24, 1.72)]; box(1.27, 1.73, 1.56, 1.585, E + .82, E + 1.10, W['DUNKEL'], .006); box(1.44, 1.56, 1.50, 1.62, E + .735, E + .745, W['METALL'], .002); box(1.485, 1.515, 1.585, 1.60, E + .74, E + .90, W['METALL'])
    polster(.42, .40, .07, (1.50, .92, E + .46), (0, 0, 0), W['STOFF'], .03, .01); polster(.40, .06, .42, (1.50, .74, E + .74), (math.radians(8), 0, 0), W['STOFF'], .025, .008); rohr((1.5, .92, E + .42), (1.5, .92, E + .06), .022, W['METALL']); rohr((1.5, .92, E), (1.5, .92, E + .05), .20, W['DUNKEL'])
    # Geräte und Leitungen: blau gezeichnet, damit man den Weg sieht
    ROHR = strich('rohr', (.012, .17, .40)); ge = [(-.62, T, 1.64)] + ([(-.56, T, E + 1.66), (.64, T, E + 1.66)] if art == 'multi' else [])
    for g in ge: wandgeraet(W, *g, *((.86,) if g[2] < H1 else (.70, .24, .19)))
    box(B + WD, B + WD + 1.25, 0, T + WD, -.12, 0, W['PFLASTER']); cx, cz = aussengeraet(W, B + WD + .16, .55, .14, .88 if art == 'multi' else .76, .66 if art == 'multi' else .54); wx = B + WD + .05; yv = T - .03
    def leitung(p, r=.016):
        for a, b in zip(p, p[1:]): rohr(a, b, r, ROHR, 16)
        for a in p[1:-1]: bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=a, segments=16, ring_count=10); bpy.context.object.data.materials.append(ROHR)
    za = .62 if art == 'multi' else .50; unten = lambda d: [(wx + d, .9 - d, za + d), (B + WD + .30, .9 - d, za + d), (B + WD + .30, .69, za + d)]
    leitung([(-.20, yv, 1.84), (wx, yv, 1.84), (wx, .9, 1.84), *unten(0)])
    if art == 'multi':
        leitung([(.98, yv, E + 1.76), (1.12, yv, E + 1.76), (1.12, yv, E + .60), (wx + .06, yv, E + .60), (wx + .06, .84, E + .60), *unten(.06)]); leitung([(-.22, yv, E + 1.76), (-.12, yv, E + 1.76), (-.12, yv, E + .40), (wx + .12, yv, E + .40), (wx + .12, .78, E + .40), *unten(.12)])
    # Licht je Raum
    oben = KUEHL if art == 'multi' else HEISS
    for x, z, f, e, g in ((0, 1.9, KUEHL, 46, 1.9), (-1.25, E + 1.55, oben, 25, .8), (1.25, E + 1.55, oben, 25, .8)): licht(e, g, (x, -.05, z), (x, 1.5, z - 1.25), f)
    for g in ge:
        b = .30 if g[2] < H1 else .22; weit = 1 if g[2] < H1 else .62; r = -1 if g[0] < 0 and g[2] > H1 else 1
        for i in range(9 if weit == 1 else 7): u = i / (8 if weit == 1 else 6) - .5; x = g[0] + u * 2 * b; h = .5 - u * r; luft([(x, T - .22, g[2] - .01), (x + .05 * r, T - .40, g[2] - .10), (x + .34 * weit * r, T - .62, g[2] - .22 - .08 * h), (x + .80 * weit * r, T - .82, g[2] - .46 - .20 * h), (x + 1.12 * weit * r, T - .98, g[2] - .85 - .22 * h), (x + 1.20 * weit * r, T - 1.1, g[2] - 1.25)], KALT, .010, .95)
    abluft(cx, .55, cz, .15)
    licht(120, 4, (-3, -6, 7), (0, 1, 2), (1, .96, .9)); licht(70, 4, (5, -5, 4), (1.5, 1, 1.5), (1, .9, .8))
    aufnahme(os.path.abspath(f'{ZIEL}/{art}.png'), (.42, 1, 2.62), 8.2, round(8.2 * PX), 6.3, SPP, (.9, .95, 1), .42, az=-9, el=9, ev=.75)


os.makedirs(ZIEL, exist_ok=True)
for art in WAS: szene(art)
