"""Bausteine für die aufgeschnittenen Zimmer: Werkstoffe, Grundformen, Sessel, Wandgerät, Außengerät, Luftbahnen, Licht."""
import bpy, math
from mathutils import Vector as V
WARM, KALT = (.95, .22, .03), (.05, .42, .85)


def mat(n, c, r=.6, spec=.3, leuchten=0, rau=None, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; s = nt.nodes['Principled BSDF']; s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = r; s.inputs['Specular IOR Level'].default_value = spec
    if leuchten: s.inputs['Emission Color'].default_value = (*c, 1); s.inputs['Emission Strength'].default_value = leuchten
    for a, v in k.items(): s.inputs[a.replace('_', ' ')].default_value = v
    if rau:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n_ = nt.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = rau[0]; n_.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], n_.inputs[0]); b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = rau[1]; b.inputs['Distance'].default_value = .003; nt.links.new(n_.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], s.inputs['Normal'])
    return m
def obj(v, f, m, glatt=False):
    me = bpy.data.meshes.new('o'); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m)
    if glatt: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); return o
def box(x0, x1, y0, y1, z0, z1, m, bev=0, seg=4):
    o = obj([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, bool(bev))
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'NONE'
    return o
def rohr(p, q, r, m, n=24):
    p, q = V(p), V(q); d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(); return o
def draht(pts, r, m, kreis=False):
    c = bpy.data.curves.new('d', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = not kreis; s.use_cyclic_u = kreis; s.order_u = 4
    for a, b in zip(s.points, pts): a.co = (*b, 1)
    c.materials.append(m); o = bpy.data.objects.new('d', c); bpy.context.scene.collection.objects.link(o); return o
def polster(w, t, h, loc, rot, m, bev=.09, blaeh=.02):
    o = box(-w/2, w/2, -t/2, t/2, -h/2, h/2, m, min(bev, h * .46), 6); su = o.modifiers.new('s', 'SUBSURF'); su.levels = su.render_levels = 2; tx = bpy.data.textures.new('t', 'CLOUDS'); tx.noise_scale = .32; dd = o.modifiers.new('d', 'DISPLACE'); dd.texture = tx; dd.strength = blaeh; dd.mid_level = .5; o.rotation_euler = rot; o.location = loc; return o
def luft(pts, farbe, r=.011, st=1.0):
    c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.resolution_u = 24; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for a, b in zip(s.points, pts): a.co = (*b, 1)
    m = bpy.data.materials.new('l'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*farbe, 1); em.inputs[1].default_value = 1.1
    uv = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(uv.outputs['UV'], se.inputs[0]); nt.links.new(se.outputs['X'], ra.inputs[0]); el = ra.color_ramp.elements; el[0].position = 0; el[0].color = (0, 0, 0, 1); el[1].position = 1; el[1].color = (0, 0, 0, 1); q = el.new(.22); q.color = (st, st, st, 1); q = el.new(.60); q.color = (st * .8,) * 3 + (1,)
    nt.links.new(ra.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); c.materials.append(m); o = bpy.data.objects.new('l', c); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False
def strich(n, c):  # Schnittfläche: immer gleiche Farbe, egal welches Licht im Zimmer ist
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); nt.links.new(e.outputs[0], o.inputs[0]); return m
def stoffe():
    W = dict(WAND=mat('wand', (.82, .84, .85), .95, .08, rau=(26, .15)), SCHNITT=strich('schnitt', (.008, .042, .066)), BODEN=mat('boden', (.52, .39, .27), .5, .35, rau=(6, .15)), WEISS=mat('weiss', (.86, .87, .88), .35, .4), PLAST=mat('plast', (.90, .91, .92), .28, .5), GRAU=mat('grau', (.55, .60, .63), .45), DUNKEL=mat('dunkel', (.03, .04, .05), .5), METALL=mat('metall', (.6, .62, .64), .3, .5, Metallic=1.0), HOLZ=mat('holz', (.34, .21, .12), .45, .4), STOFF=mat('stoff', (.28, .42, .50), .96, .08, rau=(300, .5), Sheen_Weight=.35), TEPPICH=mat('teppich', (.72, .77, .79), 1, .02, rau=(90, 1)), PFLASTER=mat('pflaster', (.60, .62, .62), .95, .05, rau=(18, .5)), LAKEN=mat('laken', (.82, .86, .89), .95, .05, rau=(240, .3)), DECKE=mat('decke', (.45, .64, .74), .95, .05, rau=(240, .35)))
    return W
def hitze(st=1.25):  # Blick nach draußen: glühender Himmel
    m = bpy.data.materials.new('hitze'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], cr.inputs[0]); nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0]); em.inputs[1].default_value = st
    e = cr.color_ramp.elements; e[0].position = .05; e[0].color = (.95, .33, .06, 1); e[1].position = .95; e[1].color = (1, .78, .36, 1); return m
def leer():
    o = bpy.data.objects.new('leer', None); bpy.context.scene.collection.objects.link(o); return o
def sessel(W, ort, dreh_, gr=1.06, breit=1.0):  # breit > 1 ergibt ein Sofa
    S = leer(); q = breit * .41; t = [polster(2 * q - .12, .70, .17, (0, 0, .40), (math.radians(3), 0, 0), W['STOFF']), polster(2 * q - .06, .17, .62, (0, .36, .70), (math.radians(-14), 0, 0), W['STOFF']), polster(.12, .74, .34, (-q, .02, .46), (0, 0, 0), W['STOFF'], .05), polster(.12, .74, .34, (q, .02, .46), (0, 0, 0), W['STOFF'], .05), box(-q, q, -.34, .38, .27, .32, W['HOLZ'], .01)]
    for x in (-1, 1):
        for y in (-1, 1): t.append(rohr((x * (q - .05), y * .30 + .02, .30), (x * q, y * .36 + .02, 0), .017, W['HOLZ']))
    for o in t: o.parent = S
    S.location = ort; S.rotation_euler[2] = math.radians(dreh_); S.scale = (gr,) * 3; return S
def wandgeraet(W, gx, y, gz, gw=.88, gh=.28, gd=.20):
    box(gx - gw/2, gx + gw/2, y - gd, y - .01, gz, gz + gh, W['PLAST'], .042, 8); box(gx - gw/2 + .05, gx + gw/2 - .05, y - gd + .014, y - .06, gz - .006, gz + .03, W['DUNKEL'], .008); o = box(-(gw/2 - .06), gw/2 - .06, -.10, 0, -.006, .006, W['PLAST'], .005); o.location = (gx, y - gd + .10, gz - .004); o.rotation_euler[0] = math.radians(31); box(gx - gw/2 + .045, gx + gw/2 - .045, y - gd - .0006, y - gd + .004, gz + .072, gz + .0745, W['DUNKEL'])
def aussengeraet(W, ax0, ya, az=.14, b=.76, h=.54):  # gibt die Mitte des Lüfters zurück
    ax1 = ax0 + b; box(ax0, ax1, ya - .14, ya + .15, az, az + h, W['PLAST'], .022, 5); R = h * .42; cx, cz = ax0 + R + .062, az + h / 2
    rohr((cx, ya - .132, cz), (cx, ya - .1425, cz), R, W['GRAU'], 72); rohr((cx, ya - .135, cz), (cx, ya - .1435, cz), R * .94, W['DUNKEL'], 72)
    for r in (.22, .37, .53, .68, .83, .94): draht([(cx + r * R * math.cos(2 * math.pi * i / 24), ya - .152, cz + r * R * math.sin(2 * math.pi * i / 24)) for i in range(24)], .0032, W['PLAST'], True)
    for i in range(12): an = 2 * math.pi * i / 12; draht([(cx + .13 * R * math.cos(an), ya - .152, cz + .13 * R * math.sin(an)), (cx + .53 * R * math.cos(an + .25), ya - .154, cz + .53 * R * math.sin(an + .25)), (cx + .96 * R * math.cos(an + .5), ya - .150, cz + .96 * R * math.sin(an + .5))], .003, W['PLAST'])
    rohr((cx, ya - .15, cz), (cx, ya - .158, cz), R * .14, W['PLAST'], 40)
    for i in range(8): box(ax1 - .17, ax1 - .03, ya - .1425, ya - .139, az + h * (.15 + i * .093), az + h * (.16 + i * .093), W['GRAU'])
    for x in (ax0 + .12, ax1 - .12): box(x - .03, x + .03, ya - .17, ya + .18, .0, az + .002, W['GRAU'], .006)
    return cx, cz
def abluft(cx, ya, cz, r=.13, n=7):
    for i in range(n): an = 2 * math.pi * i / n; c, s = r * math.cos(an), r * math.sin(an); luft([(cx + c, ya - .17, cz + s), (cx + .04 + c * 1.15, ya - .36, cz + s * 1.15), (cx + .10 + c * 1.35, ya - .56, cz + .04 + s * 1.3), (cx + .20 + c * 1.5, ya - .74, cz + .14 + s * 1.5), (cx + .30 + c * 1.6, ya - .86, cz + .28 + s * 1.6)], WARM, .0095, .9)
def fenster(W, x0, x1, z0, z1, y, tiefe=.13, offen=0):
    box(x0 - .02, x1 + .02, y + tiefe + .002, y + tiefe + .004, z0 - .02, z1 + .02, hitze()); f0, f1 = y + .05, y + .10
    for q in [(x0, x0 + .045, z0, z1), (x1 - .045, x1, z0, z1), (x0 + .045, x1 - .045, z0, z0 + .045), (x0 + .045, x1 - .045, z1 - .045, z1)]: box(q[0], q[1], f0, f1, q[2], q[3], W['WEISS'], .005)
    b, h = x1 - x0 - .09, z1 - z0 - .09; F = leer(); F.location = (x0 + .045, f0 + .004, z0 + .045); F.rotation_euler[2] = math.radians(-offen)
    for q in [(0, .05, 0, h), (b - .05, b, 0, h), (.05, b - .05, 0, .05), (.05, b - .05, h - .05, h)]: box(q[0], q[1], -.02, .02, q[2], q[3], W['WEISS'], .005).parent = F
    box(b - .035, b - .02, -.05, -.02, h * .46, h * .46 + .10, W['METALL'], .004).parent = F; box(x0 - .03, x1 + .03, y - .10, y + .01, z0 - .03, z0, W['WEISS'], .005)
def licht(e_, g, p, z, f, sicht=False):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e_; l.size = g; l.color = f; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (V(z) - V(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = sicht; return o
def aufnahme(pfad, mitte, breite, px, hoehe, spp, welt=(1, 1, 1), st=.55, az=-13, el=17, ev=.5):  # orthografisch, für alle Bilder dieselbe Richtung
    sc = bpy.context.scene; az, el = math.radians(az), math.radians(el); d = V((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el))); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = breite; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); co.location = V(mitte) - d * 12; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*welt, 1); w.node_tree.nodes['Background'].inputs[1].default_value = st
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 7; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 5; sc.render.film_transparent = True; sc.render.resolution_x = px; sc.render.resolution_y = round(px * hoehe / breite); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = ev; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = pfad; bpy.ops.render.render(write_still=True)
