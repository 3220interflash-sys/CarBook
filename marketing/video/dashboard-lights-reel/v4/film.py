"""The 3D plates for "Ten more minutes": every shot of the film as a sculpted plaster set, lit by one hard sun.
python film.py <shot|all> [--w 720] [--s 6] [--at t1,t2] [--part i/n]      frames go to $PLATES/<shot>/<frame>.jpg
A frame in which nothing has moved since the last one is copied, not rendered again."""
import bpy, json, math, os, sys, time, shutil, warnings
from mathutils import Vector
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
from timing import S, L, E, BEEP, TURN, shots, TOTAL, FPS  # noqa
SH = json.load(open(f"{ROOT}/v4/shapes.json")); OUT = os.environ.get("PLATES", "/tmp/claude-0/s/491817284118/scratchpad/plates")
A = sys.argv[1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d
WPX, SPP = int(opt("--w", 720)), int(opt("--s", 6)); R = math.radians
SAND, DARK, RED, AMB, MINT = "#D9C8B4", "#3E3732", "#93170F", "#D07A08", "#007A51"
SAT = {"red": "#C4130B", "amb": "#F08C06", "mint": "#00A86B"}; CLAY = "#8C8073"
def lin(h): return [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i+2], 16) / 255 for i in (1, 3, 5))]
def ss(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)          # smooth start and stop
def out(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return 1 - (1 - x) ** 3             # fast start, soft landing
def mix(a, b, u): return a + (b - a) * u
# ------------------------------------------------------------ materials
def mat(name, col, rough=.95, bump=0, metal=0, coat=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; c = lin(col)
    b.inputs["Base Color"].default_value = c + [1]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = c + [1]; b.inputs["Emission Strength"].default_value = emit
    if bump:
        tc = N.new("ShaderNodeTexCoord"); big = N.new("ShaderNodeTexNoise"); fine = N.new("ShaderNodeTexNoise")
        big.inputs["Scale"].default_value = 1.1; big.inputs["Detail"].default_value = 5; big.inputs["Roughness"].default_value = .62; fine.inputs["Scale"].default_value = 26; fine.inputs["Detail"].default_value = 3
        K.new(tc.outputs["Object"], big.inputs["Vector"]); K.new(tc.outputs["Object"], fine.inputs["Vector"])
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
        r.color_ramp.elements[0].color = [v * .86 for v in c] + [1]; r.color_ramp.elements[1].color = [min(1, v * 1.06) for v in c] + [1]; K.new(big.outputs["Fac"], r.inputs["Fac"]); K.new(r.outputs["Color"], b.inputs["Base Color"])
        s = N.new("ShaderNodeMath"); s.operation = "MULTIPLY_ADD"; s.inputs[1].default_value = .35; K.new(fine.outputs["Fac"], s.inputs[0]); K.new(big.outputs["Fac"], s.inputs[2])
        p = N.new("ShaderNodeBump"); p.inputs["Strength"].default_value = bump; p.inputs["Distance"].default_value = .05; K.new(s.outputs[0], p.inputs["Height"]); K.new(p.outputs["Normal"], b.inputs["Normal"])
    return m
class Lamp:   # a sign that can be cold clay or alight
    def __init__(s, kind, cold=CLAY, power=.55): s.m = mat("lamp", cold, .34, coat=.5); s.a, s.b, s.p = lin(cold), lin(SAT[kind]), power; s.i = s.m.node_tree.nodes["Principled BSDF"].inputs; s.i["Emission Color"].default_value = s.b + [1]
    def set(s, u): u = put(u); s.i["Base Color"].default_value = [mix(x, y, min(1, u * 1.2)) for x, y in zip(s.a, s.b)] + [1]; s.i["Emission Strength"].default_value = s.p * u
KEY = []
def put(v): KEY.append(round(v, 4)); return v
def loc(o, x=None, y=None, z=None):
    for i, v in enumerate((x, y, z)):
        if v is not None: o.location[i] = put(v)
def rot(o, x=None, y=None, z=None):
    for i, v in enumerate((x, y, z)):
        if v is not None: o.rotation_euler[i] = put(v)
# ------------------------------------------------------------ building blocks
def reset():
    global M; bpy.ops.wm.read_factory_settings(use_empty=True)
    M = {"sand": mat("sand", SAND, .95, .55), "dark": mat("dark", DARK, .95, .35), "panel": mat("panel", "#4B433C", .9, .2), "red": mat("red", RED, .8, .22), "amb": mat("amb", AMB, .8, .22), "mint": mat("mint", MINT, .8, .22),
         "ink": mat("ink", "#1C1A18", .45, coat=.3), "white": mat("white", "#F4EFE8", .45), "steel": mat("steel", "#A7A39C", .28, metal=1), "oil": mat("oil", "#2A1505", .06, coat=1), "clay": mat("clay", "#B9AA98", .9, .2),
         "road": mat("road", "#554C45", .95, .3), "hill": mat("hill", "#C9B196", .95, .5), "far": mat("far", "#B79C80", .95, .4), "tree": mat("tree", "#6F7A5C", .9, .3), "car": mat("car", "#00A86B", .35, coat=.6), "bus": mat("bus", "#B5170F", .4, coat=.4),
         "tuk": mat("tuk", "#D9A015", .45, coat=.4), "glass": mat("glass", "#2A2623", .2, coat=.6), "cream": mat("cream", "#EADCC8", .7), "warm": mat("warm", "#FFB45A", .6, emit=.9), "puff": mat("puff", "#F1E8DC", 1)}
def fin(o, m):
    if o.name not in bpy.context.collection.objects: bpy.context.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(m.m if isinstance(m, Lamp) else M[m]); return o
def bev(o, w):
    if w: b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = 3; b.limit_method = "ANGLE"
    return o
def box(x, y, z, sx, sy, sz, m, rz=0, b=.02, ry=0, org=(0, 0, 0)):   # x,y,z = centre of the base; org moves the pivot
    a = [(i * sx / 2 + org[0], j * sy / 2 + org[1], k * sz + org[2]) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
    me = bpy.data.meshes.new("b"); me.from_pydata(a, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.update(); o = bpy.data.objects.new("b", me); o.location = (x, y, z); o.rotation_euler = (0, ry, rz); return fin(bev(o, b), m)
def cyl(x, y, z, r, d, m, axis="y", b=.015, v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=(x, y, z)); o = bpy.context.object; o.rotation_euler = {"y": (R(90), 0, 0), "x": (0, R(90), 0), "z": (0, 0, 0)}[axis]; return fin(bev(o, b), m)
def ball(x, y, z, r, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=20, location=(x, y, z)); o = bpy.context.object; o.scale = s; bpy.ops.object.shade_smooth(); return fin(o, m)
def flat(k, x, y, z, size, m, depth=.32, rz=0, bv=.012, tilt=0, res=2):
    c = bpy.data.curves.new(k, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth / 2; c.bevel_depth = bv; c.bevel_resolution = res
    for rings in SH[k]["p"]:
        for r in rings:
            s = c.splines.new("POLY"); s.points.add(len(r) - 1); s.use_cyclic_u = True
            for p, (px, py) in zip(s.points, r): p.co = (px * size, py * size, 0, 1)
    o = bpy.data.objects.new(k, c); o.location = (x, y, z); o.rotation_euler = (R(90), tilt, rz); return fin(o, m)
def word(s, x, y, z, size, m="sand", rz=0, th=.07, tilt=0): return flat("T " + s, x, y, z, size * SH["T " + s]["ratio"], m, th, rz, 0, tilt)
def slab(pts, y0, y1, m, b=0):   # an outline in x,z pushed from y0 (front) back to y1
    n = len(pts); v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    me = bpy.data.meshes.new("s"); me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); me.update()
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return fin(bev(bpy.data.objects.new("s", me), b), m)
def ring(x, y, z, r0, r1, m, d, a0=0, a1=360, b=.015):
    n = 72; a = [R(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; full = a1 - a0 >= 360
    v, f = [], []
    for q in a[:n if full else n + 1]:
        for rr, yy in ((r0, 0), (r1, 0), (r1, d), (r0, d)): v.append((rr * math.cos(q), yy, rr * math.sin(q)))
    k = len(v) // 4
    for i in range(k if full else k - 1):
        j = (i + 1) % k
        for e in range(4): f.append((4 * i + e, 4 * j + e, 4 * j + (e + 1) % 4, 4 * i + (e + 1) % 4))
    if not full: f += [(0, 1, 2, 3), (4 * k - 1, 4 * k - 2, 4 * k - 3, 4 * k - 4)]
    me = bpy.data.meshes.new("r"); me.from_pydata(v, [], f); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("r", me); o.location = (x, y, z); return fin(bev(o, b), m)
def group(objs, x=0, y=0, z=0):
    e = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(e); e.location = (x, y, z)
    for o in objs: o.parent = e
    return e
def veil(pts, y, col, strength, axis="Z", stops=((0, 0), (.45, 1), (1, 0)), noise=.6, glow=.8):   # a see-through sheet: mist or a headlight beam
    me = bpy.data.meshes.new("v"); me.from_pydata([(x, y, z) for x, z in pts], [], [tuple(range(len(pts)))]); me.update(); o = bpy.data.objects.new("v", me); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new("v"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); u = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = lin(col) + [1]; em.inputs[1].default_value = glow
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "EASE"; e = rp.color_ramp.elements; e[0].position, e[1].position = stops[0][0], stops[-1][0]
    for (p, v), q in zip(stops, [e[0]] + [e.new(p) for p, _ in stops[1:-1]] + [e[-1]]): q.color = (v, v, v, 1)
    K.new(sp.outputs[axis], rp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .45; K.new(tc.outputs["Object"], nz.inputs["Vector"]); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = noise * 1.6; a.inputs[2].default_value = 1 - noise * .8; K.new(nz.outputs["Fac"], a.inputs[0])
    b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; K.new(rp.outputs[0], b.inputs[0]); K.new(a.outputs[0], b.inputs[1]); c = N.new("ShaderNodeMath"); c.operation = "MULTIPLY"; c.inputs[1].default_value = strength; c.use_clamp = True; K.new(b.outputs[0], c.inputs[0])
    K.new(c.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], u.inputs[0]); me.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def wall(m="sand"): return box(0, 4.5, -20, 60, 1, 40, m, b=0)
def corner(front=-1.6, side=9): h = side / math.sqrt(2); return box(0, front + h, -14, side, side, 14, "sand", R(45), .025)
# ------------------------------------------------------------ light and camera
class Sun:
    def __init__(s, az=-52, el=38, energy=4.9, amb=.22, col=(1, .95, .89)):
        s.l = bpy.data.lights.new("sun", "SUN"); s.l.energy = energy; s.l.angle = R(.8); s.l.color = col; s.o = bpy.data.objects.new("sun", s.l); bpy.context.collection.objects.link(s.o); s.aim(az, el)
        w = bpy.data.worlds.new("w"); w.use_nodes = True; s.w = w.node_tree.nodes["Background"].inputs; s.w[0].default_value = (.95, .9, .84, 1); s.w[1].default_value = amb; bpy.context.scene.world = w; s.k = energy
    def aim(s, az, el): s.d = Vector((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))); s.o.rotation_euler = s.d.to_track_quat("Z", "Y").to_euler()
class Shade:   # a card between the sun and the set; its straight edge crosses the wall at angle a, p units along
    def __init__(s, sun, a, y=3.9, dist=13):
        n = (math.cos(R(a)), math.sin(R(a))); e = (-n[1], n[0]); s.n = n; pts = [(e[0] * 30, e[1] * 30), (-e[0] * 30, -e[1] * 30), (-e[0] * 30 - n[0] * 40, -e[1] * 30 - n[1] * 40), (e[0] * 30 - n[0] * 40, e[1] * 30 - n[1] * 40)]
        me = bpy.data.meshes.new("g"); me.from_pydata([(x, 0, z) for x, z in pts], [], [(0, 1, 2, 3)]); s.o = bpy.data.objects.new("shade", me); bpy.context.collection.objects.link(s.o); s.b = Vector((0, y, 0)) + sun.d * dist
        s.o.visible_camera = s.o.visible_diffuse = s.o.visible_glossy = False
    def at(s, p): loc(s.o, s.b[0] + s.n[0] * p, s.b[1], s.b[2] + s.n[1] * p)
def cam(cx=0, cz=.68, zoom=1, rise=1.68, dist=20):   # looks straight ahead at (cx, cz); rise = how far below that the camera itself sits
    sc = bpy.context.scene
    if not sc.camera: c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; o = bpy.data.objects.new("c", c); o.rotation_euler = (R(90), 0, 0); bpy.context.collection.objects.link(o); sc.camera = o
    o = sc.camera; o.data.lens = put(85 * zoom); loc(o, cx, -dist, cz - rise); o.data.shift_y = rise / (dist * 36 / (85 * zoom))
def dawn(sh, t, a, b, rest, off=9): sh.at(rest + off * (1 - out(t, a - .1, a + 1.3)))   # sunlight opens the shot, shadow closes it
# ------------------------------------------------------------ the dashboard
KEYS = ["eng", "batt", "brake", "temp", "oil"]; LX = [-1.76 + .88 * i for i in range(5)]
def dash(name, a, b):
    reset(); wall(); s = Sun(-46, 40, 1.15, .1, (.70, .83, 1)); s.w[0].default_value = (.55, .68, .85, 1); n = 40; HK = name.startswith("hook")
    gl = bpy.data.lights.new("glow", "AREA"); gl.color = (1, .10, .05); gl.shape = "RECTANGLE"; gl.size, gl.size_y = 5, 1; go = bpy.data.objects.new("glow", gl); go.location = (0, -3.2, 1.6); go.rotation_euler = (R(90), 0, 0); bpy.context.collection.objects.link(go)
    top = [(4.6 * math.cos(math.pi * i / n) * 1.0, 1.35 + 1.05 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    slab(top + [(-4.6, -9), (4.6, -9)], 0, 4, "sand", .03)
    brow = top + [(x * .985, z - .2) for x, z in reversed(top)]; slab(brow, -.95, .02, "sand", .03)
    box(0, .0, .98, 4.5, .1, .86, "panel", b=.05)
    lamps = {k: Lamp("amb" if k == "eng" else "red", "#6B6157", 1.7) for k in KEYS}
    for x, k in zip(LX, KEYS): flat(k, x, -.09, 1.41 - SH[k]["h"] * .3, .6, lamps[k], .07, bv=.008)
    ring(0, -.2, -1.02, 1.5, 1.68, "sand", .4, b=.04); cyl(0, .03, -1.02, 1.52, .1, "panel", b=0)
    for i in range(33):
        q = R(210 - 240 * i / 32); big = i % 4 == 0; r = 1.34; o = box(r * math.cos(q), -.05, -1.02 + r * math.sin(q), .05 if big else .025, .05, .2 if big else .1, "cream", b=0, org=(0, 0, -.1 if big else -.03)); o.rotation_euler = (0, R(90) - q, 0)
    for i, w in enumerate(("0", "40", "80", "120", "160")): q = R(210 - 60 * i); word(w, .98 * math.cos(q), -.04, -1.02 + .98 * math.sin(q) - .08, .2, "cream", th=.03)
    word("KM/H", 0, -.04, -1.62, .13, "cream", th=.03); nd = box(0, -.14, -1.02, .07, .05, 1.2, "white", b=.01); cyl(0, -.16, -1.02, .17, .14, "white")
    for sx, w in ((-1, "CH"), (1, "EF")):
        ring(sx * 2.45, -.16, -.95, .66, .78, "sand", .35, b=.03); cyl(sx * 2.45, .03, -.95, .68, .1, "panel", b=0)
        for i in range(7): q = R(200 - 220 * i / 6); o = box(sx * 2.45 + .52 * math.cos(q), -.05, -.95 + .52 * math.sin(q), .03, .05, .12, "cream", b=0); o.rotation_euler = (0, R(90) - q, 0)
    n1 = box(-2.45, -.1, -.95, .05, .05, .5, "white", b=.01); n2 = box(2.45, -.1, -.95, .05, .05, .5, "white", b=.01); n2.rotation_euler = (0, R(20), 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=3.0, minor_radius=.2, major_segments=160, minor_segments=24, location=(0, -2.4, -5.9), rotation=(R(90), 0, 0)); fin(bpy.context.object, "ink"); bpy.ops.object.shade_smooth()
    sh = Shade(s, 62); bl = lambda t, t0: 0 if t < t0 else (.75 if t < t0 + .07 else .15 if t < t0 + .14 else out(t, t0 + .14, t0 + .4) * .9 + .1)
    wob = lambda t: 0; H0 = BEEP()[0]
    def f(t):
        if HK:   # everything goes wrong at once; the lamps beat together just under three times a second
            u = (t % .4) / .4; bt = max(.12, 1 - ss(u, .42, .62)) * (1 if t < .1 else .35 + .65 * ss(u, -.1, .06)); up = ss(t, H0, b); bt = mix(bt, 1, ss(t, H0, H0 + .15)); gl.energy = put(170 * bt * (1 + 1.5 * up)); last = L("hook", 2)
            for i, k in enumerate(KEYS): lamps[k].set(bt)
            rot(nd, y=R(-120 + 240 * mix(66, 8, ss(t, .5, last + 1.4)) / 160 + 1.6 * (1 + 1.6 * up) * math.sin(t * 41))); rot(n1, y=R(-110 + 150 * mix(.45, 1.35, ss(t, 0, last)))); rot(n2, y=R(20 - 130 * ss(t, .3, last))); sh.at(-3.4 + 4 * (1 - out(t, -.4, .5)))
            if name == "hook": cam(0, .45, mix(1.0, 1.06, ss(t, a, b)), 1.0)
            elif name == "hook2": cam(mix(1.02, 1.16, ss(t, a, b)), 1.62, 2.1, 1.2)
            else: cam(0, mix(.45, 1.05, ss(t, a, b)), mix(1.02, 1.12, ss(t, a, H0)) + .38 * up * up, 1.0)
            return
        gl.energy = put(0)
        spd = {"hook": 52, "lamp": 48, "five": 44, "d_eng": 46, "d_batt": 44, "d_brake": 40, "d_temp": 14, "d_oil": 38}[name]; rot(nd, y=R(-120 + 240 * spd / 160) + wob(t)); rot(n1, y=R(-110 + 150 * (.45 if name != "d_temp" else mix(.5, 1.3, ss(t, a, b)))))
        dawn(sh, t, a, b, -3.4, 7) if name != "hook" else sh.at(-3.4 + 5 * (1 - out(t, -.6, 1.6)) + 7 * ss(t, b - .28, b + .1))
        foc = {"d_eng": 0, "d_batt": 1, "d_brake": 2, "d_temp": 3, "d_oil": 4, "hook": 0, "lamp": 0}.get(name)
        if name == "five":
            c0 = L("road", 4, 3) - .05
            for i, k in enumerate(KEYS): lamps[k].set(bl(t, c0))
            cam(0, .72, 1.0)
        else:
            t0 = {"hook": .1, "lamp": L("road", 2, 2)}.get(name, a + .15)
            pv = foc - 1 if name.startswith("d_") and foc else None
            if pv is not None: t0 = TURN(name[2:])
            for i, k in enumerate(KEYS): lamps[k].set(bl(t, t0) if i == foc else 1 - ss(t, a + .3, a + .42) if i == pv else 0)
            if pv is not None:   # slide along the panel from the last sign to this one
                X0, X1 = (max(-1.1, min(1.1, LX[q])) for q in (pv, foc)); u = min(1, max(0, (t - a - .3) / .7)); cam(X0 + (X1 - X0) * u * u * u * (u * (6 * u - 15) + 10), 1.62, 1.7, 1.2); return
            z = 2.35 if name == "hook" else 1.7; cam(max(-1.1, min(1.1, LX[foc])) if name != "hook" else -1.28, {2.35: 1.62, 1.7: 1.62}[z], z, 1.2)
    return f
# ------------------------------------------------------------ the five signs on their blocks
BLK = lambda t, t0: (t - t0) % .74 < .37
def hero_eng(name, a, b):
    reset(); wall(); s = Sun(-55, 36); slab([(4.0, 7), (7, 7), (7, -7), (-.3, -7)], 3.92, 3.98, "amb"); corner(); la = Lamp("amb", "#A08C74", .5); flat("eng", -.1, .3, .02, 2.5, la, .42, R(14)); sh = Shade(s, 58)
    fl = L("eng", 2, 2) - .05
    def f(t): la.set(1 if t < fl else (1 if BLK(t, fl) else .04)); dawn(sh, t, a, b, -5.6); cam()
    return f
def hero_batt(name, a, b):
    reset(); wall(); s = Sun(-48, 40); slab([(-7, 7), (-3.4, 7), (.2, -7), (-7, -7)], 3.92, 3.98, "red"); box(0, 1.2, -14, 3.9, 4, 14, "sand"); la = Lamp("red", "#A08C74", .3); flat("batt", 0, -.3, .02, 2.2, la, .42, R(-12));
    bars = [Lamp("red", "#B9AA98", .3) for _ in range(6)]; [box(-1.38 + .552 * i, -.83, -1.75, .36, .1, 1.1, bars[i]) for i in range(6)]; sh = Shade(s, 118); d0 = L("batt", 2, 5)
    def f(t):
        la.set(1); [bars[i].set(1 if i < 2 else 1 - ss(t, d0 + .38 * (5 - i), d0 + .38 * (5 - i) + .2)) for i in range(6)]; dawn(sh, t, a, b, -10.4, 15); cam(0, .3, 1, .8)
    return f
def hero_temp(name, a, b):
    reset(); wall(); s = Sun(-60, 30, 4.2, .19, (1, .9, .8)); slab([(3.9, 7), (7, 7), (7, -7), (1.6, -7)], 3.92, 3.98, "red"); k = 2.3 / 8; slab([(-5, -14), (5, -14), (5, 5 * k), (-5, -5 * k)], -1.6, 4, "sand", .02)
    la = Lamp("red", "#A08C74", .5); o = flat("temp", 0, -.6, 0, 1.95, la, .4, tilt=-math.atan(k)); sh = Shade(s, 106); st = a + 1.1
    def f(t): x = mix(-1.15, -.5, out(t, a - .2, st)); loc(o, x=x, z=x * k + .03); la.set(1); dawn(sh, t, a, b, -11.2, 15); cam(0, .85, 1, 1.65)
    return f
def hero_oil(name, a, b):
    reset(); wall(); s = Sun(-50, 40); slab([(3.5, 7), (7, 7), (7, -7), (.2, -7)], 3.92, 3.98, "red"); corner(); la = Lamp("red", "#A08C74", .3); flat("oil", -.25, .15, .02, 2.3, la, .42);
    c = bpy.data.curves.new("d", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .07; c.bevel_resolution = 8; c.use_fill_caps = True; sp = c.splines.new("POLY"); P = [(.76, -.5, .04), (.76, -.78, .05), (.75, -.88, .02), (.74, -.95, -.08)] + [(.74, -.96, -.2 - .15 * i) for i in range(20)]
    sp.points.add(len(P) - 1); [setattr(q, "co", (*p, 1)) for q, p in zip(sp.points, P)]; fin(bpy.data.objects.new("d", c), "oil"); tip = ball(.74, -.96, -.2, .12, "oil", (1, .8, 1.35)); ball(.76, -.55, .02, .16, "oil", (1, 1.2, .25)); sh = Shade(s, 58)
    def f(t):
        u = ss(t, a + .1, min(b, a + 3) + .1); z = mix(-.12, -2.75, u); n = len(P) - 1; i = 3 + max(0, (-.2 - z) / .15) if z < -.2 else 3; c.bevel_factor_end = put(min(1, max(.1, i / n))); loc(tip, z=z); la.set(1); dawn(sh, t, a, b, mix(-5.6, -3.4, u)); cam()
    return f
def lever(name, a, b):   # the real thing, from the side: console, gaiter, steel arm, ribbed grip, push button; its lamp sits above it
    reset(); wall(); s = Sun(-46, 42, 4.6); X, Z = 1.25, -1.25; d = L("brake", 1, 3) + .1; q = L("brake", 3, 4) - .05
    M["arm"] = mat("arm", "#C6C1B8", .35, metal=.35); box(1.05, 3.9, 1.0, 1.7, .16, 1.35, "panel", b=.05); la = Lamp("red", "#6B6157", 1.0); flat("brake", 1.05, 3.78, 1.25, 1.1, la, .08, bv=.008)
    slab([(-7, -2.05), (-1.6, -2.0), (-.2, -1.72), (2.2, -1.62), (7, -1.62), (7, -9), (-7, -9)], -1.5, 2.4, "dark", .06); box(1.0, -.1, -1.74, 1.7, 1.1, .16, "ink", b=.05); boot = ball(X + .02, -.1, -1.55, .62, "ink", (1, .8, .62))
    p = [box(0, 0, 0, 1.5, .2, .24, "arm", b=.05, org=(-.75, 0, -.12)), cyl(-2.2, 0, 0, .27, 1.7, "ink", "x", .1), cyl(-3.12, 0, 0, .13, .22, "arm", "x", .03), cyl(-1.33, 0, 0, .29, .09, "arm", "x", .02)] + [cyl(-1.62 - .16 * i, 0, 0, .285, .05, "panel", "x", .02) for i in range(8)]
    btn = p[2]; g = group(p, X, -.1, Z); word("ON", -1.72, 3.98, 1.5, .5, "red", th=.03); word("OFF", -1.6, 3.98, -.1, .5, "dark", th=.03); sh = Shade(s, 58)
    def f(t):
        ang = mix(41, 7, out(t, d + .12, d + .62)) + 2.5 * ss(t, d - .25, d) * (1 - ss(t, d + .1, d + .2)); rot(g, y=R(ang)); loc(btn, x=-3.12 + .1 * ss(t, d - .3, d - .1) * (1 - ss(t, d + .6, d + .8))); rot(boot, y=R(ang - 20) * .5)
        on = 1 - ss(t, d + .5, d + .6) if t < q else (1 if (t - q) % .4 < .22 else .12); la.set(on); dawn(sh, t, a, b, -5.6); cam(-.1, .2, 1, 1.3)
    return f
def engine(name, a, b):   # one cylinder cut open: piston, rod, crankshaft. Dry, it grinds, glows and seizes
    reset(); wall("dark"); s = Sun(-46, 40, 4.4, .3, (1, .92, .84)); M["steel"] = mat("steel", "#B9B4AB", .38, metal=.35); g0 = L("oil", 3, 1); g1 = E("oil", 4) - .02; CZ, RR, RL = -1.35, .72, 2.05
    slab([(-1.95, 2.35), (-1.12, 2.35), (-1.12, -.1), (-1.55, -.55), (-1.95, -.55)], -.3, 1.4, "clay", .04); slab([(1.95, 2.35), (1.12, 2.35), (1.12, -.1), (1.55, -.55), (1.95, -.55)], -.3, 1.4, "clay", .04)
    slab([(-1.95, 2.38), (1.95, 2.38), (1.95, 2.72), (-1.95, 2.72)], -.3, 1.4, "clay", .04); box(0, 1.6, -4, 9, .3, 9, "panel", b=0); ring(0, .2, CZ, 1.62, 1.9, "clay", 1.1, 150, 390, .03)
    for sd in (-1, 1): [box(sd * 2.12, .3, .1 + .36 * i, .5, .9, .13, "clay", b=.03) for i in range(6)]
    hot = Lamp("red", "#8F8A83", 1.6); hot2 = Lamp("red", "#8F8A83", .8)
    pi = group([box(0, 0, -.55, 2.16, 1.2, 1.1, "steel", b=.05)] + [box(0, -.02, .12 + .15 * i, 2.2, 1.24, .06, "ink", b=.01) for i in range(3)] + [cyl(0, -.62, -.1, .24, .12, "ink")], 0, .3, 0)
    rod = group([box(0, 0, 0, .34, .26, RL, "steel", b=.06), ring(0, -.16, 0, .26, .46, hot, .34), cyl(0, -.16, RL, .3, .3, "steel")], 0, -.55, 0)
    ck = group([slab([(-.42, .95), (.42, .95), (.55, 0), (1.0, -.35), (.8, -.95), (0, -1.2), (-.8, -.95), (-1.0, -.35), (-.55, 0)], -.15, .2, "steel", .05), cyl(0, -.25, 0, .3, .5, hot2), cyl(0, -.35, RR, .25, .7, "ink")], 0, -.1, CZ)
    fl = bpy.data.lights.new("fl", "POINT"); fl.color = (1, .22, .06); fl.shadow_soft_size = .3; fo = bpy.data.objects.new("fl", fl); bpy.context.collection.objects.link(fo); W = 13.0
    sp = [box(0, -1.2, 0, .20, .02, .022, Lamp("amb", "#F08C06", 5), b=0) for _ in range(16)]; [o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].__setattr__("default_value", 2.2) for o in sp]; sh = Shade(s, 58)
    def ang(t):
        if t < g0: return W * (t - a)
        T = g1 - g0; x = min(t, g1) - g0; return W * (g0 - a) + W * (x - .42 * x * x / T) + .10 * math.sin(x * 47) * ss(x, 0, .3)
    def f(t):
        q = ang(t); rot(ck, y=q); px, pz = RR * math.sin(q), CZ + RR * math.cos(q); top = pz + math.sqrt(RL * RL - px * px); hh = ss(t, g0 - .1, g1); k = 0 if t < g1 else math.exp(-(t - g1) * 7) * math.sin((t - g1) * 60) * .06
        loc(rod, x=px + k, z=pz); rot(rod, y=-math.asin(px / RL)); loc(pi, x=k, z=top); hot.set(hh); hot2.set(hh * .9); fl.energy = put(140 * hh); loc(fo, px, -1.5, pz)
        for i, o in enumerate(sp):
            ph = (t * 2.6 + i / 16) % 1; on = g0 < t < g1 + .3; an = i * 2.4 + math.floor(t * 2.6 + i / 16) * 1.7; r = .4 + 1.7 * ph; loc(o, px + r * math.cos(an) if on else 50, -1.2, pz + r * math.sin(an) - 1.3 * ph * ph); rot(o, y=-math.atan2(math.sin(an) * 1.7 - 2.6 * ph, math.cos(an) * 1.7)); o.scale = (1 - .7 * ph, 1, 1)
        dawn(sh, t, a, b, -5.6); cam(k * .6, .84, .9, 1.2)
    return f
def bill(name, a, b):   # what ignoring it costs: three blocks, each one bigger
    reset(); wall(); s = Sun(-50, 40, 4.6); T = [a + .15, L("oil", 5, 5) - .2, L("oil", 5, 9) - .2]; H = [.75, 2.0, 3.35]; g = []; B0 = -2.55
    slab([(-7, B0), (7, B0), (7, -9), (-7, -9)], -1.6, 4, "sand", .02)
    for i, (w, ic, h, m, sz) in enumerate((("OIL CHECK", "oil", H[0], "clay", .74), ("REBUILD", "gear", H[1], "clay", .74), ("NEW ENGINE", "eng", H[2], "red", .92))):
        q = [box(0, 0, -5, 1.36, 1.3, 5, m, b=.03), flat(ic, 0, -.1, .02, sz, Lamp("red" if i != 1 else "amb", "#A08C74", .4), .26, bv=.01)]; word_ = flat("T " + w, 0, -.655, -.34 if i != 1 else -.38, 1.14, "ink" if i < 2 else "cream", .02, 0, 0); q[1].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin(SAT["red" if i != 1 else "amb"]) + [1]; g.append(group(q + [word_], (-1.46, 0, 1.46)[i], .4, B0))
    sh = Shade(s, 58)
    def f(t):
        for i, o in enumerate(g): x = min(1, max(0, (t - T[i]) / .55)); e = 1 + 2.0 * (x - 1) ** 3 + 1.0 * (x - 1) ** 2; loc(o, z=B0 - 1.3 + (H[i] + 1.3) * e)
        dawn(sh, t, a, b, -6.2); cam(0, .3, .98, 1.1)
    return f
def disc(name, a, b):
    reset(); wall(); s = Sun(-52, 38); slab([(3.9, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "red"); corner(); X, Z = -.1, 1.16
    pr = [cyl(0, 0, 0, 1.4, .14, "steel"), cyl(0, -.12, 0, .7, .34, "ink"), cyl(0, -.3, 0, .2, .3, "steel")]
    for i in range(5): q = i * R(72); pr.append(cyl(.45 * math.cos(q), -.3, .45 * math.sin(q), .07, .16, "steel", b=.01, v=6))
    for i in range(24):
        for r in (.92, 1.2): q = R(15 * i) + (.13 if r > 1 else 0); pr.append(cyl(r * math.cos(q), -.075, r * math.sin(q), .035, .02, "ink", b=0, v=14))
    g = group(pr, X, .4, Z); g.scale = (.8,) * 3; cl = box(.9, .3, 1.38, .5, .55, .92, "bus", b=.08, ry=R(-24)); sh = Shade(s, 58); st = E("brake", 4) - .08; w = 5.2
    def f(t): x = min(1, max(0, (t - st) / .7)); rot(g, y=w * (min(t, st) - a) + w * .7 * (x - x * x / 2)); loc(cl, x=.98 - .1 * ss(t, st - .15, st + .05)); dawn(sh, t, a, b, -5.6); cam()
    return f
def cap(name, a, b):
    reset(); wall(); s = Sun(-52, 38); slab([(3.2, 7), (7, 7), (7, -7), (-.4, -7)], 3.92, 3.98, "amb"); box(0, 1.0, -14, 3.4, 4, 14, "sand"); cyl(0, 0, .22, .62, .44, "steel", "z", .03); pr = [cyl(0, 0, 0, 1.0, .36, "ink", "z", .05), cyl(0, 0, .22, .62, .14, "ink", "z", .04), box(0, 0, .28, 1.7, .26, .2, "ink", b=.06)]
    for i in range(20): q = R(18 * i); pr.append(cyl(1.0 * math.cos(q), 1.0 * math.sin(q), 0, .06, .34, "ink", "z", .01, 12))
    for i in range(5): box(-1.2 + .6 * i, -1.02, -2.3, .3, .1, 1.7, "clay")
    g = group(pr, 0, 0, .62); t1 = L("temp", 4, 3); sh = Shade(s, 58)
    def f(t):
        k = ss(t, t1 - .4, t1 + .6) * (1 - .6 * ss(t, b - .5, b)); loc(g, z=.62 + .035 * k * abs(math.sin(t * 23)), x=.02 * k * math.sin(t * 31)); rot(g, y=R(1.3 * k * math.sin(t * 27)))
        dawn(sh, t, a, b, -5.6); cam()
    return f
# ------------------------------------------------------------ the Kandy road
def vehicle(kind, size):
    if kind == "car":
        r = size / 1394; W = lambda px, py: ((px - 850) * r, (522 - py) * r); o = [flat("car", 0, 0, 0, size, "car", .7, bv=.03, res=3), flat("glass", 0, -.36, 0, size, "glass", .05, bv=.004), flat("cardet", 0, -.375, 0, size, "glass", .01, bv=0), flat("lampf", 0, -.37, 0, size, "white", .05), flat("lampr", 0, -.37, 0, size, "red", .05)]
        wh = [W(380, 424), W(1220, 424)]; R0 = 100 * r
    elif kind == "bus": o = [flat("bus", 0, 0, 0, size, "bus", .9, bv=.03, res=3), flat("busglass", 0, -.47, 0, size, "glass", .04, bv=.004), flat("busband", 0, -.47, 0, size, "cream", .03, bv=0)]; r = size / 1000; wh = [((228 - 500) * r, 62 * r), ((818 - 500) * r, 62 * r)]; R0 = 62 * r
    else: o = [flat("tuk", 0, 0, 0, size, "tuk", .6, bv=.02, res=3), flat("tukwin", 0, -.31, 0, size, "glass", .04, bv=.004)]; r = size / 262; wh = [((63 - 131) * r, 26 * r), ((211 - 131) * r, 26 * r)]; R0 = 26 * r
    ws = []
    for x, z in wh:
        p = [cyl(0, 0, 0, R0, .2, "ink", v=48), cyl(0, -.1, 0, R0 * .62, .05, "cream", v=48)] + [cyl(R0 * .36 * math.cos(R(72 * i)), -.13, R0 * .36 * math.sin(R(72 * i)), R0 * .12, .02, "ink", b=0, v=12) for i in range(5)]
        ws.append(group(p, x, -.3, z))
    g = group(o + ws); g["r"] = R0; return g, ws, o
def road(name, a, b):
    reset(); V = {"road1": (3.0, .10, "late"), "road2": (3.0, .10, "late"), "garage": (3.0, .03, "late"), "family": (1.0, .06, "late"), "climb": (.9, .27, "late"), "pull": (3.0, .08, "late"), "home": (2.4, .10, "dusk")}[name]; sp, k, tod = V
    for n_, c_ in (("sand", "#5E6B52"), ("hill", "#66765F"), ("far", "#7F8E88"), ("tree", "#33433A"), ("row", "#475840"), ("ridge", "#95A2A3"), ("sky", "#8D999D")): M[n_] = mat(n_, c_, .95, .45 if n_ in ("sand", "hill") else .15)
    M["white"] = mat("white", "#FFF1D0", .4, emit=3.0); M["warm"] = mat("warm", "#FFB04A", .6, emit=1.5); wall("sky")
    s = Sun(*{"late": (-40, 52, 1.35, .42, (.80, .89, 1)), "dusk": (-40, 50, .85, .27, (.72, .82, 1))}[tod]); s.l.angle = R(9); s.w[0].default_value = (.72, .82, .92, 1)
    h = lambda x: k * x + (.10 * math.sin(x * .8) + .05 * math.sin(x * 1.7 + 1) if name not in ("garage", "family", "climb") else 0)
    h2 = lambda x: .55 + k * .6 * x + .5 * math.sin(x * .55 + .6) + .2 * math.sin(x * 1.3); h3 = lambda x: 1.75 + .75 * math.sin(x * .5 + 2.2) + .34 * math.sin(x * 1.25 + .4) + .1 * math.sin(x * 3.1); h4 = lambda x: 2.75 + .95 * math.sin(x * .62 + .5) + .35 * math.sin(x * 1.7) + .1 * math.sin(x * 4.3)
    X = [-9 + .2 * i for i in range(190)]; mk = lambda fn, y0, y1, m: slab([(x, fn(x)) for x in X] + [(X[-1], -22), (X[0], -22)], y0, y1, m)
    fr = mk(lambda x: h(x) - .06, -1.3, 1.3, "sand"); rd = slab([(x, h(x)) for x in X] + [(x, h(x) - .1) for x in reversed(X)], -1.12, 1.2, "road"); line = slab([(x, h(x) - .03) for x in X] + [(x, h(x) - .075) for x in reversed(X)], -1.135, -1.1, "cream")
    m2 = mk(h2, 1.7, 2.3, "hill"); m3 = mk(h3, 2.8, 3.1, "far"); m4 = mk(h4, 3.5, 3.7, "ridge"); near, mid, bk = [fr, rd, line], [m2], [m3]
    strip = lambda fn, o, w, y0, y1, m, b=.02: slab([(x, fn(x) - o) for x in X] + [(x, fn(x) - o - w) for x in reversed(X)], y0, y1, m, b)
    mid += [strip(h2, .16 + .2 * i, .1, 1.58, 1.75, "row") for i in range(9)]                                  # tea, planted in rows along the slope
    near += [strip(h, .42 + .42 * i, .24, -1.42, -1.2, "row", .05) for i in range(8)]
    near += [box(-8.5 + .62 * i, 1.12, h(-8.5 + .62 * i) - .05, .3, .1, .17, "cream" if i % 2 else "ink", b=.02) for i in range(58)]   # the painted stones on the outer edge of a hill road
    fogs = [veil([(-9, z0), (9, z0), (9, z1), (-9, z1)], y, c, g) for y, z0, z1, c, g in ((3.35, .4, 4.2, "#A3AEB1", .75), (2.5, -.6, 3.0, "#98A4A6", .7), (1.4, -1.5, 1.5, "#93A0A0", .42))]
    for i in range(16):
        x = -7 + 2.05 * i + .5 * math.sin(i * 2.4)
        if name == "road2" and abs(x - 11.4) < 1.5: continue   # keeps the view of the house clear
        if i % 3: mid += [flat("pine", x + dx, 1.95 + .1 * j, h2(x + dx) - .08, (1.15 + .3 * math.sin(i * 2.1)) * sc_, "tree", .1) for j, (dx, sc_) in enumerate(((0, 1), (.42, .72)))]
        else: r = .3 + .1 * math.sin(i * 1.7); mid += [ball(x, 2.0, h2(x) + r * 1.5, r, "tree", (1, .8, 1.15)), cyl(x, 2.0, h2(x) + r * .3, .04, r * 1.4, "dark", "z", 0, 12)]
    v0 = {"road1": 0, "road2": 6.5}.get(name, 0); dist = sp * (b - a)
    stop = {"garage": E("batt", 3) - .1, "pull": L("oil", 7, 1) + 1.3, "home": L("home", 0) + 2.3}.get(name)
    def D(t):
        if name == "family": return 0
        if stop is None: return v0 + sp * (t - a)
        T0 = 1.3; q = stop - T0; return sp * (min(t, q) - a) + (0 if t < q else sp * T0 / 2 * (1 - (1 - min(1, (t - q) / T0)) ** 2))
    Dend = D(b) if stop else 0; big = {"family": 3.9, "climb": 1.9, "home": 2.1, "garage": 2.1}.get(name, 2.5); cx = {"climb": -.35, "home": -1.15, "garage": -1.2}.get(name, -.1); car, ws, _ = vehicle("car", big); allv = [(car, ws, cx, 1)]
    if name == "road1":
        x = 3.6; near += [box(x, -.85, h(x) - .5, 1.1, .22, 1.72, "cream", b=.05), box(x, -.85, h(x) + 1.2, 1.1, .22, .26, "amb", b=.04), word("KANDY", x, -.975, h(x) + .72, .23, "ink", th=.02), word("8 KM", x, -.975, h(x) + .28, .28, "ink", th=.02)]
    def house(x, y, z, q, m="cream"): return [box(x, y, z - .3, 1.5 * q, .5, .95 * q + .3, m, b=.02), slab([(x - .95 * q, z + .9 * q), (x + .95 * q, z + .9 * q), (x, z + 1.6 * q)], y - .4, y + .35, "red", .02), box(x + .38 * q, y - .27, z + .32 * q, .36 * q, .06, .36 * q, "warm", b=0), box(x - .4 * q, y - .27, z + .32 * q, .36 * q, .06, .36 * q, "warm", b=0), box(x, y - .27, z, .3 * q, .06, .62 * q, "dark", b=0)]
    if name == "road2": x = 11.4; mid += house(x, 2.58, h2(x) - .06, .62)
    if name == "home": x = Dend + 1.28; near += house(x, .55, h(x) + .02, 1.15); near += [flat("pine", x - 1.35, 1.1, h(x), 2.5, "tree", .14)]
    if name == "garage": x = Dend + 1.3; near += [box(x, .6, h(x) - .3, 2.7, .9, 2.0, "cream"), box(x, .1, h(x) - .1, 1.9, .16, 1.3, "dark", b=0), box(x, .05, h(x) + 1.62, 2.9, 1.1, .16, "red"), word("GARAGE", x, .12, h(x) + 1.36, .22, "red", th=.05)]
    bm = veil([(big * .47, -.02 * big), (big * .47 + 1.9, -.16 * big - .1), (big * .47 + 1.9, .34 * big), (big * .47, .125 * big)], -.42, "#FFE9B8", .5, "X", ((0, 1), (.35, .45), (1, 0)), .15, 1.1); bm.parent = car
    haz = None
    if name == "pull": haz = Lamp("amb", "#8A5A20", 1.1); q = [box(big * -.47, -.38, big * .145, .14, .08, .12, haz, b=.02), box(big * .465, -.38, big * .13, .14, .08, .12, haz, b=.02)]; [setattr(o, "parent", car) for o in q]
    if name == "family": f_ = flat("family", 0, -.40, 0, big, "cream", .06, bv=.012); f_.parent = car; la = Lamp("red", "#A08C74", .5); flat("brake", .3, 3.9, 1.95, .85, la, .16)
    if name == "climb":
        for kd, x, z in (("bus", 2.1, 2.7), ("tuk", -1.95, .95)): g, w, _ = vehicle(kd, z); allv.append((g, w, x, .92 if kd == "bus" else 1.06))
    N, Mi, B = group(near), group(mid), group(bk); sh = Shade(s, 50, dist=13)
    def f(t):
        d = D(t); mv = min(1, abs(D(t + .02) - d) / .02 / max(sp, .1)); base = -1.05 if name != "family" else -.95; hz = h(cx + d); loc(N, -d, z=base - hz); loc(Mi, -d * .42, z=base * .3 - k * .5 * d * .42 * .5); loc(B, -d * .16); loc(m4, -d * .07); [loc(q, x=.25 * math.sin(d * .1 + i * 2)) for i, q in enumerate(fogs)]
        for g, w, x, m in allv:
            u = x + (0 if m == 1 else (m - 1) * -.9 * (t - a) * .35); z = base - hz + h(u + d); r = math.atan((h(u + d + .4) - h(u + d - .4)) / .8); loc(g, u, -.25, z + .012 * mv * math.sin(t * 19 + x)); rot(g, y=-r + .006 * mv * math.sin(t * 11 + x)); [rot(q, y=(d + u) / g["r"]) for q in w]
        if haz: haz.set(1 if t > stop - .7 and BLK(t, stop - .7) else 0)
        if name == "family": la.set(1)
        dawn(sh, t, a, b, -9, 14); cam(0, .68, 1, 1.0)
    return f
# ------------------------------------------------------------ part two, and the logo
def nextv(name, a, b):
    reset(); wall(); s = Sun(-58, 36); K = [("abs", 6), ("airbag", 9), ("steer", 12), ("tpms", None), ("hybrid", None), ("gear", None)]; la = []
    for i, (k, ln) in enumerate(K):
        x, z = (-1.08 if i % 2 == 0 else 1.08), 1.5 - 1.72 * (i // 2); m = Lamp("red" if k == "hybrid" else "amb", "#B9AA98", .5); flat(k, x, 3.9, z - .62 * SH[k]["h"], 1.3, m, .24, bv=.01); la.append((m, a + .35 + .22 * i if ln else a + .35 + .22 * 3 + .22 * (i - 3)))
        if k == "abs": flat("T ABS", x, 3.88, z - .2, .56, m, .24, bv=.004)
    sh = Shade(s, 118); c = L("next", 0)
    def f(t): [m.set(out(t, t0, t0 + .3)) for m, t0 in la]; dawn(sh, t, a, b, mix(1.2, -3.5, ss(t, a + .1, a + 1.8))); cam(0, .1, 1, .1)
    return f
def board(name, a, b):   # the five signs in a column: what to do is written beside each one
    reset(); wall(); s = Sun(-58, 36); la = []
    for i, k in enumerate(KEYS): z = 1.92 - .98 * i; m = Lamp("amb" if k == "eng" else "red", "#B9AA98", .5); flat(k, -1.66, 3.95, z - .5 * .92 * SH[k]["h"], .92, m, .08, bv=.008); la.append((m, a + .46 + .22 * i))
    sh = Shade(s, 118)
    def f(t): [m.set(out(t, t0, t0 + .25)) for m, t0 in la]; dawn(sh, t, a, b, -6, 9); cam(0, .1, 1, .1)
    return f
def tag(name, a, b):   # an empty sunlit wall: the logo itself is the real logo file, laid on top in the edit
    reset(); wall(); s = Sun(-52, 38, 5.0, .26); box(0, 1.2, -16, 30, 6, 13.1, "sand", b=.03); slab([(4.6, 7), (7, 7), (7, -7), (1.4, -7)], 3.92, 3.98, "mint"); sh = Shade(s, 58)
    def f(t): sh.at(-6.8 + 11 * (1 - out(t, a - .1, a + 1.1))); cam()
    return f
SETS = {"dash": dash, "road": road, "next": nextv, "board": board, "tag": tag, "hero_eng": hero_eng, "hero_batt": hero_batt, "hero_temp": hero_temp, "hero_oil": hero_oil, "lever": lever, "engine": engine, "bill": bill, "disc": disc, "cap": cap}
def setup():
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "FAST"; c.denoising_quality = opt("--q", "BALANCED"); c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.sample_clamp_indirect = 3; sc.render.use_persistent_data = True
    sc.render.resolution_x = WPX; sc.render.resolution_y = WPX * 16 // 9; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.render.threads_mode = "FIXED"; sc.render.threads = int(opt("--t", 4)); return sc
if __name__ == "__main__":
    at = opt("--at", None); want = A[0].split(",")
    for n, bld, a, b in shots():
        if want != ["all"] and n not in want: continue
        f = SETS[bld](n, a, b); sc = setup(); os.makedirs(f"{OUT}/{n}", exist_ok=True); seen = {}; c = [0, 0]; t0 = time.time()
        fr = [round(float(x) * FPS) for x in at.split(",")] if at and ":" not in at else [round((a + (b - a) * float(x)) * FPS) for x in at[1:].split(",")] if at else range(math.ceil(a * FPS - 1e-6), math.ceil(b * FPS - 1e-6), int(opt("--step", 1)))
        for i in fr:
            KEY.clear(); f(i / FPS); k = tuple(KEY); p = f"{OUT}/{n}/{i:05d}.jpg"
            if os.path.exists(p) and not at: c[1] += 1; continue   # never copy over a finished frame
            if k in seen: shutil.copy(seen[k], p); c[1] += 1
            else: sc.render.filepath = p; bpy.ops.render.render(write_still=True); c[0] += 1
            seen.setdefault(k, p)
        sys.stderr.write(f"{n}: {c[0]} rendered, {c[1]} reused, {time.time()-t0:.0f}s\n"); sys.stderr.flush()
