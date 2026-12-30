"""Blick aus dem Fenster: aufgeheizte Dächer, Dom im Dunst. Ergebnis: EXR + PNG."""
import bpy, math, random, sys, argparse
import numpy as np
P = argparse.ArgumentParser(); P.add_argument('--w', type=int, default=960); P.add_argument('--h', type=int, default=720); P.add_argument('--spp', type=int, default=32); P.add_argument('--out', default='out/draussen'); a = P.parse_args()
random.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data
SONNE = (math.radians(12.5), math.radians(7))  # Höhe, Seite (rechts der Blickachse)
sd = (math.sin(SONNE[1]) * math.cos(SONNE[0]), math.cos(SONNE[1]) * math.cos(SONNE[0]), math.sin(SONNE[0]))
def mat(n, bau):
    m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); s = bau(nt)
    # Luftperspektive: mit der Entfernung zieht heller, heißer Dunst über alles
    cam = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'DIVIDE'; mr.inputs[1].default_value = -430; nt.links.new(cam.outputs['View Distance'], mr.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; nt.links.new(mr.outputs[0], ex.inputs[0]); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(ex.outputs[0], iv.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, .56, .20, 1); em.inputs[1].default_value = 1.5
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(iv.outputs[0], mx.inputs[0]); nt.links.new(s.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def diff(c, rau=.8, noise=0, bump=None):
    def b(nt):
        s = nt.nodes.new('ShaderNodeBsdfPrincipled'); s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = rau
        if noise:
            tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = noise; n.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Object'], n.inputs[0])
            r = nt.nodes.new('ShaderNodeMix'); r.data_type = 'RGBA'; r.inputs[6].default_value = (*[x * .6 for x in c], 1); r.inputs[7].default_value = (*[min(1, x * 1.35) for x in c], 1); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[2], s.inputs['Base Color'])
        if bump:
            tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = bump; w.inputs['Distortion'].default_value = .4; nt.links.new(tc.outputs['Object'], w.inputs[0]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs[0].default_value = .8; bu.inputs[1].default_value = .06; nt.links.new(w.outputs[1], bu.inputs['Height']); nt.links.new(bu.outputs[0], s.inputs['Normal'])
        return s
    return b
ZIEGEL = [mat(f'z{i}', diff(c, .75, 1.3, 1.6)) for i, c in enumerate([(.42, .13, .06), (.36, .11, .06), (.50, .19, .09), (.22, .12, .10), (.30, .10, .07)])]
WAND = [mat(f'w{i}', diff(c, .9, .5)) for i, c in enumerate([(.62, .50, .38), (.70, .60, .46), (.36, .15, .09), (.42, .20, .12), (.74, .68, .58), (.55, .40, .28)])]
GLAS = mat('glas', diff((.05, .06, .08), .15)); RAHMEN = mat('rahmen', diff((.75, .72, .66))); BLATT = [mat(f'b{i}', diff(c, .9, 3)) for i, c in enumerate([(.10, .15, .04), (.14, .18, .05), (.08, .12, .04)])]; KUPFER = mat('kupfer', diff((.20, .30, .26), .7, .4)); STEIN = mat('stein', diff((.42, .36, .28), .9, .6)); BODEN = mat('boden', diff((.30, .24, .16), .95, .05))
def mesh(n, v, f, m, loc=(0, 0, 0), rz=0):
    me = D.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m); o = D.objects.new(n, me); o.location = loc; o.rotation_euler[2] = rz; sc.collection.objects.link(o); return o
def box(x, y, z, w, t, h, m, rz=0): return mesh('box', [(sx * w / 2, sy * t / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, (x, y, z), rz)
def haus(x, y, w, t, h, rh, quer, z0=-14):
    W = random.choice(WAND); Z = random.choice(ZIEGEL); box(x, y, z0, w, t, h, W); u = .35; zt = z0 + h
    if quer:  # First parallel zur Straße
        v = [(-w/2-.1, -t/2-u, -.15), (w/2+.1, -t/2-u, -.15), (w/2+.1, 0, rh), (-w/2-.1, 0, rh), (-w/2-.1, t/2+u, -.15), (w/2+.1, t/2+u, -.15)]; mesh('dach', v, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], Z, (x, y, zt))
        for _ in range(random.choice([0, 1, 2])):
            gx = random.uniform(-w/3, w/3); box(x + gx, y - t * .27, zt + rh * .22, 1.5, 1.6, 1.5, W); box(x + gx, y - t * .27 - .82, zt + rh * .22 + .35, 1.0, .05, .95, GLAS); mesh('gd', [(-.95, -1, 0), (.95, -1, 0), (0, -1, .8), (-.95, 1.2, 0), (.95, 1.2, 0), (0, 1.2, .8)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], Z, (x + gx, y - t * .27, zt + rh * .22 + 1.5))
    else:
        v = [(-w/2-u, -t/2-.1, -.15), (0, -t/2-.1, rh), (w/2+u, -t/2-.1, -.15), (-w/2-u, t/2+.1, -.15), (0, t/2+.1, rh), (w/2+u, t/2+.1, -.15)]; mesh('dach', v, [(0, 1, 4, 3), (1, 2, 5, 4)], Z, (x, y, zt)); mesh('giebel', [(-w/2, -t/2, 0), (w/2, -t/2, 0), (0, -t/2, rh * .97)], [(0, 1, 2)], W, (x, y, zt)); box(x, y - t/2 - .03, zt + rh * .25, .9, .06, 1.2, GLAS)
    n = max(2, int(w / 2.1)); et = int(h / 3.1)
    for i in range(n):
        for k in range(et):
            wx = x - w/2 + (i + .5) * w / n; wz = zt - 2.5 - k * 3.1
            if wz > z0 + 1: box(wx, y - t/2 - .03, wz - .08, 1.12, .08, 1.76, RAHMEN); box(wx, y - t/2 - .06, wz, .96, .06, 1.6, GLAS)
    if random.random() < .8: box(x + random.uniform(-w/3, w/3), y + random.uniform(-.8, 1), zt + rh * .55, .7, .9, rh * .75, random.choice(WAND[2:4]))
def reihe(y, x0, x1, hm, var, rh):
    x = x0
    while x < x1:
        w = random.uniform(6, 9.5); haus(x + w/2, y + random.uniform(-.6, .6), w - .05, random.uniform(9, 11), hm + random.uniform(-var, var), rh + random.uniform(-.7, .9), random.random() < .66); x += w + (random.uniform(2, 5) if random.random() < .12 else 0)
reihe(30, -40, 46, 9.4, 1.0, 4.0); reihe(52, -60, 70, 11, 1.4, 4.4); reihe(80, -80, 100, 12.2, 1.6, 4.6); reihe(118, -110, 140, 13.4, 2, 5); reihe(165, -150, 180, 14.5, 2.4, 5.4)
def baum(x, y, z, r):
    for _ in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r * random.uniform(.5, .75), location=(x + random.uniform(-r, r) * .6, y + random.uniform(-r, r) * .5, z + random.uniform(-r, r) * .5)); o = bpy.context.object; o.data.materials.append(random.choice(BLATT)); t = D.textures.new('t', 'CLOUDS'); t.noise_scale = .5; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .9
for x, y, r in [(-9, 21, 2.6), (15, 22, 3.0), (3, 42, 3.2), (-22, 41, 3), (27, 66, 4), (-14, 67, 3.6), (8, 98, 4.4)]: baum(x, y, -6.4 if y < 30 else -3.6, r)
box(0, 200, -14.5, 900, 900, .4, BODEN)
# Aachener Dom, vereinfacht: Westturm, Oktogon mit gefalteter Kuppel, gotische Chorhalle
def ring(n, r, z, falt=0): return [((r * (1 + (falt if i % 2 else 0))) * math.cos(2 * math.pi * i / n + math.pi / n), (r * (1 + (falt if i % 2 else 0))) * math.sin(2 * math.pi * i / n + math.pi / n), z) for i in range(n)]
def dreh(n, prof, m, loc, falt=0):
    v = []; [v.extend(ring(n, r, z, falt)) for r, z in prof]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]; return mesh('dreh', v, f, m, loc)
X, Y, Z0 = -14, 205, -9
dreh(8, [(8.2, 0), (8.2, 27), (8.6, 27.2), (8.6, 28)], STEIN, (X, Y, Z0)); dreh(16, [(8.4, 28), (8.3, 30), (7.4, 33.5), (5.2, 37), (2.4, 39.2), (1.5, 39.8)], KUPFER, (X, Y, Z0), .09); dreh(8, [(1.5, 39.8), (1.5, 43), (1.9, 43.2), (.9, 45), (.05, 48)], KUPFER, (X, Y, Z0))
for k in range(8):
    an = 2 * math.pi * k / 8; dreh(4, [(.05, 33.6), (1.0, 29.6), (1.0, 27)], STEIN, (X + 8.6 * math.cos(an), Y + 8.6 * math.sin(an), Z0))
box(X - 17, Y, Z0, 8.4, 8.4, 40, STEIN); dreh(8, [(5.4, 40), (4.9, 42), (4.6, 52), (5.0, 52.2), (.05, 74)], KUPFER, (X - 17, Y, Z0))
for s in (-1, 1): dreh(8, [(2.2, 0), (2.2, 34), (2.6, 34.2), (.05, 42)], STEIN, (X - 17 + s * 6.6, Y - 1, Z0))
CH = X + 24; box(CH, Y, Z0, 24, 13, 32, STEIN); mesh('chordach', [(-12.4, -7, 0), (12.4, -7, 0), (12.4, 7, 0), (-12.4, 7, 0), (-12.4, 0, 14), (6, 0, 14)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (0, 4, 3)], KUPFER, (CH, Y, Z0 + 32)); dreh(6, [(1.1, 44), (1.1, 49), (.05, 60)], KUPFER, (CH - 2, Y, Z0))
for i in range(7): box(CH - 10.5 + i * 3.5, Y - 7, Z0, .9, 1.4, 34.5, STEIN); box(CH - 8.75 + i * 3.5, Y - 6.55, Z0 + 8, 1.9, .2, 21, GLAS)
# Himmel: ausgeblichen, um die Sonne fast weiß
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(bg.outputs[0], out.inputs[0])
g = nt.nodes.new('ShaderNodeTexCoord'); dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = sd; nt.links.new(g.outputs['Generated'], dp.inputs[0])
r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .55; e[0].color = (.40, .42, .46, 1); e[1].position = .90; e[1].color = (1.0, .55, .18, 1)
for p, c in [(.965, (1.5, .98, .46, 1)), (.990, (2.6, 1.95, 1.1, 1)), (.9985, (9, 7.4, 5, 1))]: x = e.new(p); x.color = c
nt.links.new(dp.outputs['Value'], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.15
L = D.lights.new('sonne', 'SUN'); L.energy = 9; L.angle = .02; L.color = (1, .72, .42); lo = D.objects.new('sonne', L); from mathutils import Vector; lo.rotation_euler = Vector(sd).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(lo)
c = D.cameras.new('c'); co = D.objects.new('c', c); co.location = (0, 0, -1.2); co.rotation_euler = (math.radians(92.0), 0, 0); c.lens = 58; c.clip_end = 3000; sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = a.spp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; sc.render.resolution_x = a.w; sc.render.resolution_y = a.h; sc.render.threads_mode = 'AUTO'; sc.view_settings.view_transform = 'AgX'
import os; b = os.path.abspath(a.out); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = b + '.exr'; bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format = 'PNG'; D.images['Render Result'].save_render(b + '.png')
