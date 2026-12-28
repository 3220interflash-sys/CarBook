"""The 3D plates for "Five more lights" (Part 2 of "Ten more minutes"): every shot of the film as a sculpted plaster set, lit by one hard sun.
python film.py <shot|all> [--w 720] [--s 6] [--at t1,t2] [--part i/n]      frames go to $PLATES/<shot>/<frame>.jpg
A frame in which nothing has moved since the last one is copied, not rendered again."""
import bpy, json, math, os, sys, time, shutil, warnings
from mathutils import Vector
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
from timing import S, L, E, FLASH, shots, TOTAL, FPS  # noqa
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
def word(s, x, y, z, size, m="sand", rz=0, th=.07, tilt=0): o = flat("T " + s, x, y, z, size * SH["T " + s]["ratio"], m, th, rz, 0, tilt); o.visible_shadow = False; return o   # letters throw no shadow, so they stay crisp on a phone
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
KEYS = ["tpms", "abs", "airbag", "esc", "steer"]; ONE = ["eng", "batt", "brake", "temp", "oil"]; LX = [-1.76 + .88 * i for i in range(5)]
KIND = lambda k: "amb" if k in ("eng", "tpms", "abs", "esc") else "red"
def sign(k, x, y, z, size, la, depth, rz=0, bv=.012):   # one warning sign; ABS carries its letters
    o = [flat(k, x, y, z, size, la, depth, rz, bv)]
    if k == "abs": w = .40 * size; o.append(flat("T ABS", x, y, z + size * SH[k]["h"] / 2 - w * SH["T ABS"]["h"] / 2, w, la, depth, rz, bv * .4))
    return o
BLK = lambda t, t0: (t - t0) % .74 < .37
def dash(name, a, b):
    reset(); wall(); s = Sun(-46, 40, 1.15, .1, (.70, .83, 1)); s.w[0].default_value = (.55, .68, .85, 1); n = 40; HK = name.startswith("hook"); KS = KEYS
    gl = bpy.data.lights.new("glow", "AREA"); gl.color = (1, .10, .05); gl.shape = "RECTANGLE"; gl.size, gl.size_y = 5, 1; go = bpy.data.objects.new("glow", gl); go.location = (0, -3.2, 1.6); go.rotation_euler = (R(90), 0, 0); bpy.context.collection.objects.link(go)
    top = [(4.6 * math.cos(math.pi * i / n) * 1.0, 1.35 + 1.05 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    slab(top + [(-4.6, -9), (4.6, -9)], 0, 4, "sand", .03)
    brow = top + [(x * .985, z - .2) for x, z in reversed(top)]; slab(brow, -.95, .02, "sand", .03)
    box(0, .0, .98, 4.5, .1, .86, "panel", b=.05)
    lamps = {k: Lamp(KIND(k), "#6B6157", 1.7) for k in KS}
    for x, k in zip(LX, KS): sign(k, x, -.09, 1.41 - SH[k]["h"] * .3, .6, lamps[k], .07, bv=.008)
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
    foc = {"d_" + k: i for i, k in enumerate(KEYS)}.get(name)
    def f(t):
        if name == "hook":     # all five beat together in red light, a little over twice a second, and the needle is falling
            u = (t % .4) / .4; bt = max(.12, 1 - ss(u, .42, .62)) * (1 if t < .1 else .35 + .65 * ss(u, -.1, .06)); gl.energy = put(170 * bt); [lamps[k].set(bt) for k in KS]
            rot(nd, y=R(-120 + 240 * mix(72, 52, ss(t, 0, b)) / 160 + 1.6 * math.sin(t * 41))); rot(n1, y=R(-110 + 150 * .5)); sh.at(-3.4 + 4 * (1 - out(t, -.4, .5))); return cam(0, .45, mix(1.0, 1.10, ss(t, a, b)), 1.0)
        if name == "hook3":    # which one? the light runs along the row, slows down, and gives nothing away
            gl.energy = put(26); rot(nd, y=R(-120)); rot(n1, y=R(-110 + 150 * .5)); sh.at(-3.4); T_ = [a + .1 + q for q in (0, .2, .4, .6, .8, 1.02, 1.26, 1.52)]; al = a + 1.62; i = sum(t >= q for q in T_) - 1; at_ = [0, 1, 2, 3, 4, 3, 2, 1]
            for j, k in enumerate(KS): lamps[k].set(max(.06, bl(t, al)) if t >= al else (1 if i >= 0 and at_[i] == j else .06))
            return cam(0, .72, mix(1.0, 1.05, ss(t, a, b)))
        gl.energy = put(0); spd = {"d_tpms": 46, "d_abs": 18, "d_airbag": 0, "d_esc": 44, "d_steer": 34}[name]; rot(nd, y=R(-120 + 240 * spd / 160)); rot(n1, y=R(-110 + 150 * .45))
        dawn(sh, t, a, b, -3.4, 7); X = max(-1.1, min(1.1, LX[foc]))
        if name == "d_airbag":   # the start-up check: all of them light, four go out, one does not
            u = ss(t, a + 1.0, a + 2.1)
            for i, k in enumerate(KS): lamps[k].set(bl(t, a + .3) if i == foc else bl(t, a + .3) * (1 - ss(t, a + 1.35, a + 1.47)))
            return cam(X * u, mix(.72, 1.62, u), mix(1.0, 1.7, u), mix(1.68, 1.2, u))
        t0 = a + .45
        for i, k in enumerate(KS): lamps[k].set(0 if i != foc else bl(t, t0) if name != "d_esc" else (bl(t, t0) if t < FLASH() else 1 if BLK(t, FLASH()) else .04))
        cam(X, 1.62, 1.7, 1.2)
    return f
# ------------------------------------------------------------ the five signs on their blocks
HERO = {"tpms": (-.1, .3, .02, 2.3, 14, "corner", 1), "abs": (0, -.3, .02, 2.75, -12, "block", -1), "airbag": (-.2, .15, .02, 2.15, 0, "corner", 1), "esc": (0, -.3, .02, 2.2, 12, "block", -1), "steer": (-.1, .3, .02, 2.75, 14, "corner", 1)}
def hero(name, a, b):
    reset(); wall(); x, y, z, sz, rz, base, sd = HERO[name]; s = Sun(-52, 38); c = KIND(name)
    slab([(3.9, 7), (7, 7), (7, -7), (.2, -7)] if sd > 0 else [(-7, 7), (-3.6, 7), (-.1, -7), (-7, -7)], 3.92, 3.98, c); corner() if base == "corner" else box(0, 1.2, -14, 3.9, 4, 14, "sand")
    la = Lamp(c, "#A08C74", .5 if c == "amb" else .32); sign(name, x, y, z, sz, la, .42, R(rz)); sh = Shade(s, 58)
    def f(t): la.set(1 if name != "esc" or BLK(t, FLASH()) else .04); dawn(sh, t, a, b, -5.6); cam()
    return f
# ------------------------------------------------------------ tyre, sticker, skid test, bends, steering wheel
def tyre(name, a, b):   # one tyre going soft: the rubber sags onto the ground, the gauge drops
    reset(); wall(); s = Sun(-50, 40, 4.6); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "amb"); GZ = -1.62; box(0, -1.4, -14, 30, 6, 14 + GZ, "sand", b=.03); CX, CZ, R0, R1 = -.35, .02, .98, 1.64
    n = 216; v, f_ = [], []
    for i in range(n):
        q = 2 * math.pi * i / n; r = R1 - (.022 if i % 6 < 1 else 0)
        for rr, yy in ((R0, .12), (R0 + .08, 0), (r - .16, -.02), (r, .16), (r, .8), (R0, .8)): v.append((rr * math.cos(q), yy, rr * math.sin(q)))
    for i in range(n):
        j = (i + 1) % n
        for e in range(6): f_.append((6 * i + e, 6 * j + e, 6 * j + (e + 1) % 6, 6 * i + (e + 1) % 6))
    me = bpy.data.meshes.new("ty"); me.from_pydata(v, [], f_); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ty = fin(bpy.data.objects.new("ty", me), "ink")
    ty.shape_key_add(name="b"); K = ty.shape_key_add(name="flat"); DR = .40
    for i, (x, y, z) in enumerate(v):
        g = GZ - CZ + DR; d = max(0, g - z)   # everything below the ground line is pressed up, and pushed out sideways
        K.data[i].co = (x + (.20 * math.copysign(1, x) * math.exp(-((z - g - .12) / .34) ** 2) if math.hypot(x, z) > R0 + .1 else 0), y - (.16 if yy_ok(y) else 0) * math.exp(-((z - g - .15) / .4) ** 2) * (math.hypot(x, z) > R0 + .1), max(z, g) if math.hypot(x, z) > R0 + .02 else z)
    M["arm"] = mat("arm", "#C6C1B8", .35, metal=.35); rim = group([ring(0, .1, 0, .84, 1.0, "arm", .5), cyl(0, .16, 0, .24, .2, "arm"), cyl(0, .34, 0, .95, .1, "panel", b=0)] + [box(.55 * math.cos(R(90 + 72 * i)), .16, .55 * math.sin(R(90 + 72 * i)), .72, .14, .2, "arm", ry=-R(90 + 72 * i), org=(0, 0, -.1)) for i in range(5)])
    GX, GY = 1.42, 1.28; PU = name == "pump"; cyl(GX, .3, GY, .52, .2, "panel"); ring(GX, .16, GY, .50, .60, "clay", .3); [box(GX + .38 * math.cos(R(210 - 40 * i)), .18, GY + .38 * math.sin(R(210 - 40 * i)), .03, .04, .11, "cream", b=0, ry=R(90) - R(210 - 40 * i), org=(0, 0, -.05)) for i in range(7)]; nd = box(GX, .12, GY, .045, .04, .36, "white", b=.01); cyl(GX, .1, GY, .06, .06, "white"); word("PSI", GX, .18, GY - .33, .1, "cream", th=.03)
    sh = Shade(s, 58); t0 = L("tpms", 2, 4) - .1; la = None
    if PU:   # the right pressure is a green band on the gauge; an air hose runs from the valve
        ring(GX, .17, GY, .40, .49, "car", .02, 48, 84, b=0); la = Lamp("amb", "#A79C8D", .5); flat("tpms", -2.12, 3.7, 1.98, .8, la, .2, bv=.01)
        vx, vz = .52, -.52; vb = cyl(vx, -.02, vz, .055, .3, "steel"); vb.parent = rim; cu = bpy.data.curves.new("hose", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .062; cu.bevel_resolution = 6; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for p, (x, y, z, hx, hz) in zip(sp.bezier_points, ((vx, -.2, vz, .0, -.35), (vx + .75, -.75, -1.25, .5, -.12), (vx + 3.2, -.9, -1.0, .8, .3))): p.co = (x, y, z); p.handle_left = (x - hx, y, z - hz); p.handle_right = (x + hx, y, z + hz)
        ho = fin(bpy.data.objects.new("hose", cu), "red"); ho.parent = rim; nz = cyl(vx, -.2, vz, .1, .16, "ink"); nz.parent = rim
        t0 = a + .35
    def f(t):
        if PU: u = 1 - (ss(t, t0, t0 + .5) + ss(t, t0 + .5, t0 + 1.0) + ss(t, t0 + 1.0, t0 + 1.5)) / 3; la.set(1 - ss(t, t0 + 1.72, t0 + 1.84))   # three pushes of air; the light goes out by itself
        else: u = ss(t, t0, t0 + 1.5)
        K.value = put(u); loc(ty, CX, 0, CZ - DR * u); loc(rim, CX, 0, CZ - DR * u); rot(nd, y=R(-105 + 210 * mix(.62, .16, u))); dawn(sh, t, a, b, -5.6); cam()
    return f
yy_ok = lambda y: y < .3
def topcar(s, y=0, m="car"):
    o = [flat("top", 0, 0, -s / 2, s, m, .16, bv=.03, res=3), flat("topglass", 0, -.12, -s / 2, s, "glass", .03, bv=.004), flat("toplamp", 0, -.12, -s / 2, s, "white", .03, bv=0), flat("toptail", 0, -.12, -s / 2, s, "red", .03, bv=0)]; return group(o, 0, y, 0)
def sticker(name, a, b):   # the driver's door swings open, and there it is on the pillar: a plain printed label, no raised letters
    reset(); wall(); s = Sun(-50, 36, 3.9, .34); M["door"] = mat("door", "#00935B", .4, coat=.5); M["door2"] = mat("door2", "#00794B", .5, coat=.3); M["paper"] = mat("paper", "#F6F0E4", .8); PX = -1.22
    box(.9, 3.0, -9, 8, .5, 12.0, "dark", b=0); box(1.5, 1.6, -2.9, 1.7, 1.0, 2.5, "panel", b=.3); box(.95, 1.8, -.7, .55, .9, 2.4, "panel", b=.22, ry=R(-8)); box(.80, 1.8, 1.55, .5, .7, .62, "panel", b=.18, ry=R(-8))      # a dark cabin with a seat in it
    box(0, 1.28, 2.35, 9, 2.4, 6, "door", b=.06); box(PX, .7, -9, 1.75, 1.2, 12, "door2", b=.06); box(-3.46, .86, -9, 2.7, 1.6, 12, "door", b=.06); box(1.6, .5, -9, 7, 1.6, 5.4, "door", b=.10)      # roof, pillar, rear wing, sill
    D_ = [box(0, 0, 0, 1, 1, 1, "door", b=0)]; bpy.data.objects.remove(D_.pop(), do_unlink=True); HX = 3.3; W = 5.35; o = lambda x: x - HX   # built round its hinge
    D_ += [box(o(HX - W / 2), 0, -3.45, W, .34, 3.75, "door", b=.10), box(o(HX - W + .13), 0, .2, .26, .3, 2.1, "door", b=.05), box(o(HX - W / 2), 0, 2.12, W, .3, .22, "door", b=.05), box(o(HX - W / 2), .06, .25, W - .4, .05, 1.95, "glass", b=0), box(o(HX - W + .72), -.24, -.38, .82, .16, .17, "cream", b=.06), box(o(HX - W / 2), -.19, -1.75, W - .3, .05, .07, "door2", b=.02)]
    g = group(D_, HX, -.42, 0); SW, SH_, SZ = 1.42, 1.86, -.72; y = .07; pl = box(PX, y, SZ, SW, .03, SH_, "paper", b=0); ZT = SZ + SH_; P_ = [pl]
    P_ += [word("TYRE PRESSURE", PX, y - .03, ZT - .25, .128, "ink", th=.01), box(PX, y - .03, ZT - .335, SW - .2, .01, .014, "ink", b=0)]
    c = topcar(1.02, y - .04); c.scale = (1, .1, 1); c.location = (PX + .27, y - .05, SZ + .72); T = []; q0 = a + 1.05; P_ += list(c.children)
    for i, (sx, z) in enumerate(((-1, .33), (1, .33), (-1, -.33), (1, -.33))): m = Lamp("mint", "#C4130B", .35); P_.append(box(PX + .27 + sx * .31, y - .04, SZ + .72 + z - .14, .13, .02, .28, m, b=0)); T.append((m, q0 + .3 * i))
    P_ += [word("FRONT", PX - .42, y - .03, SZ + 1.00, .11, "ink", th=.01), word("REAR", PX - .42, y - .03, SZ + .34, .11, "ink", th=.01)]
    for q in P_: q.visible_shadow = False
    def f(t):
        u = ss(t, a + .05, a + .95); rot(g, z=R(80 * u)); v = ss(t, a + .45, a + 1.45); Z = mix(1.0, 2.25, v); cam(mix(0, PX, v), mix(.68, SZ + .93 + .50 / 2.25, v), Z, mix(1.2, .3, v)); [m.set(out(t, q, q + .22)) for m, q in T]
    return f
def ribbon(fn, z0, z1, w, y0, y1, m, off=0, st=.12, side=False):   # side: keep the strip level with the road instead of square to it, so rows never fold over themselves
    # a strip that follows x = fn(z)
    Z = [z0 + st * i for i in range(int((z1 - z0) / st) + 1)]; nx = lambda z: (lambda d: (1 / math.hypot(1, d), -d / math.hypot(1, d)))((fn(z + .01) - fn(z - .01)) / .02); P = lambda z, o: (fn(z) + o, z) if side else (fn(z) + nx(z)[0] * o, z + nx(z)[1] * o)
    n = len(Z); A_, B_ = [P(z, off - w / 2) for z in Z], [P(z, off + w / 2) for z in Z]; v = [(x, y0, z) for x, z in A_ + B_] + [(x, y1, z) for x, z in A_ + B_]; f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(i, i + 1, 2 * n + i + 1, 2 * n + i) for i in range(n - 1)] + [(n + i, n + i + 1, 3 * n + i + 1, 3 * n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new("rb"); me.from_pydata(v, [], f); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return fin(bpy.data.objects.new("rb", me), m)
def swerve(name, a, b):   # seen from above: locked wheels slide straight on, wheels that keep turning can steer round
    reset(); wall(); s = Sun(-50, 42, 4.4); t1 = L("abs", 1, 5) - .1; t2 = t1 + 1.25; W = 1.84; BZ = 1.12; ln = 1.16
    for cx in (-1.0, 1.0):
        box(cx, 3.8, -9, W, .3, 18, "road", b=.03); [box(cx, 3.63, -8.6 + .8 * i, .05, .03, .42, "cream", b=0) for i in range(20) if -8.6 + .8 * i < 1.5]
        box(cx - .44, 3.5, BZ, .72, .3, .2, "cream", b=.03); [box(cx - .44 - .27 + .18 * i, 3.34, BZ + .02, .08, .02, .16, "red", b=0, ry=R(0)) for i in range(4)]
    word("LOCKED", -1.0, 3.62, 2.06, .22, "cream", th=.03); word("ABS", 1.0, 3.62, 2.06, .22, "cream", th=.03)
    c1, c2 = topcar(ln, 3.48), topcar(ln, 3.48); zs = BZ - .02 - ln / 2; v0 = 2 * (zs + 1.62) / 1.25; D = lambda t: -1.62 + (v0 * (t - t1) if t < t1 else (lambda u: (zs + 1.62) * (1 - (1 - u) ** 2))(min(1, (t - t1) / (t2 - t1)))) if t < t1 or True else 0
    sk = [box(0, 3.635, 0, .075, .02, 1, "ink", b=0) for _ in range(2)]; [setattr(o, "location", (-1.44 + sx * .19, 3.635, -1.62 - ln * .38)) for o, sx in zip(sk, (-1, 1))]
    t3 = t2 + .55; X2 = lambda t: mix(.56, 1.44, ss(D2(t), -1.35, .25)); D2 = lambda t: -1.62 + v0 * (t - t1) if t < t1 else -1.62 + 2.72 * (1 - (1 - min(1, (t - t1) / (t3 - t1 + .5))) ** 2); sh = Shade(s, 58)
    def f(t):
        z = D(t); k = math.sin((t - t2) * 40) * .012 * math.exp(-(t - t2) * 7) if t > t2 else 0; loc(c1, x=-1.44 + k, z=z); z2 = D2(t); x2 = X2(t); d = (X2(t + .02) - x2) / max(.004, D2(t + .02) - z2) if D2(t + .02) - z2 > .003 else 0; loc(c2, x=x2, z=z2); rot(c2, y=math.atan(d) * .85)
        for o in sk: o.scale = (1, 1, put(max(.001, z + 1.62)))
        dawn(sh, t, a, b, -6.4); cam()
    return f
def green():
    for n_, c_ in (("sand", "#6F7C5E"), ("row", "#475840"), ("tree", "#33433A"), ("road", "#4C4845")): M[n_] = mat(n_, c_, .95, .35 if n_ == "sand" else .15)
def bends(name, a, b):   # the hill road from above: the tail starts to step out, and is caught
    reset(); green(); wall(); s = Sun(-46, 40, 1.7, .32, (.84, .90, 1)); fn = lambda z: .72 * math.sin(z * 1.02 + .4) + .22 * math.sin(z * .47 + 1); z0, z1 = -7, 17
    o = [ribbon(fn, z0, z1, 1.0, 3.72, 4.05, "road"), ribbon(fn, z0, z1, .05, 3.70, 3.72, "cream", -.44), ribbon(fn, z0, z1, .05, 3.70, 3.72, "cream", .44)] + [ribbon(fn, z0, z1, .16, 3.70, 4.05, "row", sd * .74, side=True) for sd in (-1, 1)]
    M["tile"] = mat("tile", "#8A3A2A", .85, .2); M["tile2"] = mat("tile2", "#A8957C", .85, .2)
    def roof(x, z, w, d, m, ry):   # a hipped roof seen from above
        i_ = min(w, d) * .32; v = [(-w / 2, 0, -d / 2), (w / 2, 0, -d / 2), (w / 2, 0, d / 2), (-w / 2, 0, d / 2), (0, -.42, -d / 2 + i_ + .12), (0, -.42, d / 2 - i_ - .12)]; me = bpy.data.meshes.new("rf"); me.from_pydata(v, [], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]); me.update(); q = bpy.data.objects.new("rf", me); q.location = (x, 3.45, z); q.rotation_euler = (0, ry, 0); return fin(q, m)
    for i in range(34):
        z = z0 + .72 * i; sd = 1 if i % 2 else -1; tl = -math.atan((fn(z + .01) - fn(z - .01)) / .02) * -1
        if i % 4 < 2: q = roof(fn(z) + sd * 1.68, z, 1.02, 1.24, "tile" if i % 3 else "tile2", tl); o += [q, box(fn(z) + sd * 1.68, 3.72, z, .94, .5, 1.14, "cream", b=0, ry=tl, org=(0, 0, -.57))]
        for j in range(3): r = .17 + .06 * math.sin(i * 1.7 + j * 2); zz = z + .3 * j - .2; o.append(ball(fn(zz) + sd * ((1.2 if i % 4 >= 2 else 2.45) + .42 * j + .1 * math.sin(i * 2.3 + j)), 3.72, zz, r, "tree"))
    for i in range(60): z = z0 + .4 * i; o += [box(fn(z), 3.70, z, .035, .02, .2, "cream", b=0, ry=math.atan((fn(z + .01) - fn(z - .01)) / .02))]
    g = group(o); c = topcar(1.05, 3.52); ZC = -.35; V = 2.0; ts = (b - .75) if name == "bends" else L("esc", 1, 3) + .35; s0 = 0 if name == "bends" else 4.2; sh = Shade(s, 58)
    def f(t):
        q = s0 + (V * (t - a) if name == "bends" else V * (t - a) - .5 * .22 * (t - a) ** 2); z = ZC + q; loc(g, z=-q); h = math.atan((fn(z + .01) - fn(z - .01)) / .02); w = (t - ts); k = math.sin(w * 5.2) * math.exp(-w * 1.5) * .5 if w > 0 else 0
        loc(c, x=fn(z) - .24 - .10 * k, z=ZC); rot(c, y=h + k); dawn(sh, t, a, b, -9, 12); cam()
    return f
def swheel(r=1.4):   # a steering wheel, face on, with its airbag cover in the middle
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.15, major_segments=160, minor_segments=24, location=(0, 0, 0), rotation=(R(90), 0, 0)); t_ = fin(bpy.context.object, "ink"); bpy.ops.object.shade_smooth(); M["arm"] = mat("arm", "#C6C1B8", .35, metal=.35)
    hub = ball(0, -.02, 0, .56, "panel", (1.12, .42, .86)); return [t_, hub, box(-.86, .06, -.13, .9, .16, .26, "arm", b=.05), box(.86, .06, -.13, .9, .16, .26, "arm", b=.05), box(0, .06, -1.3, .3, .16, .95, "arm", b=.05), ring(0, -.27, 0, .10, .14, "arm", .06)]
def bag(name, a, b):   # where the cushion should be, there is only an outline
    reset(); wall(); s = Sun(-50, 40, 4.4); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "red"); g = group(swheel(1.5), 0, 0, .15); la = []; cyl(0, 2.2, .15, .5, 3.6, "dark")
    for i in range(24): q = R(90 - 15 * i); m = Lamp("red", "#7A6F63", .7); o = box(1.02 * math.cos(q), -.62, .15 + 1.02 * math.sin(q), .17, .05, .06, m, b=.015, ry=R(90) - q, org=(0, 0, -.03)); la.append(m)
    sh = Shade(s, 58); t0 = L("srs", 2, 3) - .1
    if name == "hook2":   # the opening: red light, and the view thrown forward at the wheel
        s.l.energy = 1.2; s.w[1].default_value = .10; gl = bpy.data.lights.new("glow", "AREA"); gl.color = (1, .10, .05); gl.shape = "RECTANGLE"; gl.size, gl.size_y = 5, 1.5; go = bpy.data.objects.new("glow", gl); go.location = (0, -3.6, 2.6); go.rotation_euler = (R(70), 0, 0); bpy.context.collection.objects.link(go); hit = L("hook", 0, 12) + .1
        def h(t):
            u = (t % .4) / .4; bt = max(.2, 1 - ss(u, .42, .62)) * (.4 + .6 * ss(u, -.1, .06)); gl.energy = put(230 * bt); [m.set(bt) for m in la]; sh.at(-3.0); w = min(1, max(0, (t - (hit - .75)) / .75)); k = math.exp(-(t - hit) * 7) * math.sin((t - hit) * 38) if t > hit else 0
            cam(.05 * k, .68 + .05 * w ** 3, 1.0 + .03 * (t - a) + .42 * w ** 3 + .05 * k)   # stops short of the words above
        return h
    def f(t): [m.set(ss(t, t0 + .03 * i, t0 + .03 * i + .12) * (1 if t < t0 + 1.0 else .62 + .38 * math.cos((t - t0 - 1.0) * 2 * math.pi / .9))) for i, m in enumerate(la)]; dawn(sh, t, a, b, -5.6); cam()
    return f
def wheel(name, a, b):   # it still turns, but it has to be hauled round
    reset(); wall(); s = Sun(-50, 40, 4.6); slab([(-7, 7), (-3.8, 7), (-.1, -7), (-7, -7)], 3.92, 3.98, "red"); g = group(swheel(1.5), 0, 0, .15); cyl(0, 2.2, .15, .5, 3.6, "dark"); sh = Shade(s, 58); t0 = a + .35
    def f(t):   # stick and slip: three short pulls
        an = sum(d * ss(t, t0 + q, t0 + q + .5) for d, q in ((15, 0), (19, .8), (24, 1.65))) + .5 * math.sin(t * 43) * (t > t0) * (1 - ss(t, t0 + 2.2, t0 + 2.5)); rot(g, y=R(an)); dawn(sh, t, a, b, -5.6); cam()
    return f
def escoff(name, a, b):   # steady light: perhaps someone pressed the button, perhaps it needs a check
    reset(); wall(); s = Sun(-52, 38, 4.6); slab([(3.9, 7), (7, 7), (7, -7), (.2, -7)], 3.92, 3.98, "amb"); la = Lamp("amb", "#A08C74", .5); sign("esc", 0, 3.72, .12, 1.95, la, .3); box(0, 3.6, -1.72, 2.5, .5, 1.12, "dark", b=.08); bt = group([box(0, 0, -.38, 2.05, .36, .76, "panel", b=.07), word("ESC OFF", 0, -.2, -.13, .27, "cream", th=.03)], 0, 3.2, -1.16); q = L("esc", 3, 8) - .1; sh = Shade(s, 58)
    def f(t): la.set(1); loc(bt, y=3.2 + .2 * (ss(t, q, q + .12) - .55 * ss(t, q + .28, q + .45))); dawn(sh, t, a, b, -5.6); cam()
    return f
def disc(name, a, b):
    reset(); wall(); s = Sun(-52, 38); slab([(3.9, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "red"); corner(); X, Z = -.1, 1.16
    pr = [cyl(0, 0, 0, 1.4, .14, "steel"), cyl(0, -.12, 0, .7, .34, "ink"), cyl(0, -.3, 0, .2, .3, "steel")]
    for i in range(5): q = i * R(72); pr.append(cyl(.45 * math.cos(q), -.3, .45 * math.sin(q), .07, .16, "steel", b=.01, v=6))
    for i in range(24):
        for r in (.92, 1.2): q = R(15 * i) + (.13 if r > 1 else 0); pr.append(cyl(r * math.cos(q), -.075, r * math.sin(q), .035, .02, "ink", b=0, v=14))
    g = group(pr, X, .4, Z); g.scale = (.8,) * 3; cl = box(.9, .3, 1.38, .5, .55, .92, "bus", b=.08, ry=R(-24)); sh = Shade(s, 58); st = L("abs", 2, 6) - .25; w = 5.2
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
    reset(); V = {"t_road": (3.0, "gold"), "a_road": (.9, "eve"), "gap": (1.1, "eve"), "dinner": (2.4, "dusk"), "garage": (3.0, "dusk"), "home_rd": (2.8, "night"), "pull": (2.8, "night")}[name]; sp, tod = V; k = 0
    PAL = {"gold": ("#8E8674", "#C9AE8C", "#C2A98D", "#5E6A4C", "#CBB596", "#E3C7A0"), "eve": ("#7D7A70", "#A9998A", "#9C9793", "#4C5A48", "#A3A09E", "#BDB4AB"), "dusk": ("#66676A", "#8C8586", "#7F8189", "#3C4A42", "#838994", "#98A0AB"), "night": ("#55595F", "#73727A", "#666B77", "#303C39", "#69717F", "#75808F")}[tod]
    for n_, c_ in zip(("sand", "hill", "far", "tree", "ridge", "sky"), PAL): M[n_] = mat(n_, c_, .95, .3 if n_ in ("sand", "hill") else .12)
    M["hill2"] = mat("hill2", "#" + "".join("%02X" % int(int(PAL[1][i:i+2], 16) * q) for i, q in ((1, .92), (3, .86), (5, .80))), .95, .3); M["tile"] = mat("tile", "#7E3528", .85, .2); M["row"] = mat("row", PAL[3], .95, .3); M["road"] = mat("road", "#47433F", .95, .25)
    lit = {"gold": .25, "eve": .9, "dusk": 1.5, "night": 1.9}[tod]; M["white"] = mat("white", "#FFF1D0", .4, emit=3.0); M["warm"] = mat("warm", "#FFB04A", .6, emit=lit); M["win"] = mat("win", "#6A655F", .5); wall("sky")
    s = Sun(*{"gold": (-52, 34, 2.7, .36, (1, .86, .68)), "eve": (-44, 44, 1.7, .40, (.96, .92, .90)), "dusk": (-40, 50, 1.05, .32, (.78, .84, 1)), "night": (-40, 50, .7, .25, (.70, .80, 1))}[tod]); s.l.angle = R(6); s.w[0].default_value = (.74, .82, .92, 1)
    h = lambda x: .025 * math.sin(x * .7); X = [-9 + .2 * i for i in range(190)]; mk = lambda fn, y0, y1, m: slab([(x, fn(x)) for x in X] + [(X[-1], -22), (X[0], -22)], y0, y1, m)
    fr = mk(lambda x: h(x) - .06, -1.3, 1.6, "sand"); rd = slab([(x, h(x)) for x in X] + [(x, h(x) - .1) for x in reversed(X)], -1.12, 1.2, "road"); line = slab([(x, h(x) - .03) for x in X] + [(x, h(x) - .075) for x in reversed(X)], -1.135, -1.1, "cream")
    near, mid, bk, m4o = [fr, rd, line], [mk(lambda x: .1, 1.75, 2.6, "sand")], [mk(lambda x: .9, 2.95, 3.2, "far")], [mk(lambda x: 1.5, 3.6, 3.8, "ridge")]
    near += [box(-8.8 + .5 * i, -1.36, h(-8.8 + .5 * i) - .36, .47, .16, .24, "cream" if i % 2 else "ink", b=.02) for i in range(72)] + [box(X[0] + 19, -1.33, -.56, 38, .1, .1, "row", b=.03)] + [box(-8.6 + 1.5 * i, -1.34, -22, .06, .1, 21.3, "hill2", b=.01) for i in range(24)] + [box(X[0] + 19, -1.36, -1.95, 38, .14, .12, "hill2", b=.03)]      # painted kerb and a plastered wall below it
    near += [box(-8.5 + .5 * i, 1.35, h(0) - .05, .46, .12, .16, "cream" if i % 2 else "ink", b=.02) for i in range(72)]
    for i in range(8): x = -6.6 + 3.7 * i; near += [cyl(x, 1.45, 1.35, .035, 2.8, "win", "z", 0, 16), box(x + .24, 1.45, 2.72, .55, .06, .05, "win", b=.01), box(x + .46, 1.45, 2.66, .3, .12, .06, "warm", b=.02)]
    rs = lambda i, q=1: (math.sin(i * 12.9898 * q + 4.1) * 43758.5453) % 1; x = -7.2; i = 0
    while x < 14:      # the street: shops and flats, some with tiled roofs, windows lit here and there
        w = 1.05 + .75 * rs(i); H_ = 1.25 + 1.55 * rs(i, 2); y = 1.95 + .15 * rs(i, 3); m = ("hill", "hill2", "cream")[i % 3] if tod in ("gold", "eve") else ("hill", "hill2")[i % 2]; mid.append(box(x + w / 2, y + .3, 0, w, .7, H_, m, b=.02)); f0 = y - .06
        if i % 3 == 1: mid.append(slab([(x - .12, H_ - .02), (x + w + .12, H_ - .02), (x + w - .2, H_ + .42), (x + .2, H_ + .42)], y - .14, y + .6, "tile", .02))
        else: mid.append(box(x + w / 2, y + .26, H_, w + .08, .8, .09, "hill2", b=.02))
        nx = max(2, int(w / .42)); nz = max(1, int((H_ - .75) / .5))
        for a_ in range(nx):
            for c_ in range(nz): mid.append(box(x + w * (a_ + .5) / nx, f0 + .02, .82 + .5 * c_, .2, .05, .28, "warm" if rs(i * 7 + a_ * 3 + c_, 5) < {"gold": .15, "eve": .45, "dusk": .6, "night": .62}[tod] else "win", b=0))
        mid += [box(x + w / 2, f0, .05, w * .78, .06, .48, "warm" if i % 2 == 0 else "win", b=0), slab([(x + w * .06, .56), (x + w * .94, .56), (x + w * .94, .66), (x + w * .06, .66)], y - .4, y, ("tile", "row", "hill2")[i % 3], .01)]
        if i % 2: mid += [flat("palm", x + w + .14, 1.72, .02, 1.5 + .5 * rs(i, 4), "tree", .1)]
        x += w + (.10 if i % 2 == 0 else .42); i += 1
    for i in range(15): x = -6 + 1.25 * i; H_ = 1.7 + 1.3 * rs(i, 6); bk.append(box(x, 3.0, .5, .8 + .4 * rs(i, 7), .3, H_, "far", b=.02)); bk += [box(x - .2 + .2 * a_, 2.8, .5 + H_ - .35 - .3 * c_, .08, .04, .13, "warm" if tod != "gold" else "ridge", b=0) for a_ in range(3) for c_ in range(4) if rs(i * 11 + a_ + c_ * 5, 8) < .35]
    LX_ = {"t_road": 1.3, "a_road": -1.5, "gap": 1.75, "home_rd": .7}.get(name)
    for i in range(9): m4o.append(box(-6 + 1.75 * i, 3.65, 1.2, .5 + .3 * rs(i, 9), .2, 1.6 + 1.0 * rs(i, 10), "ridge", b=.02))
    if LX_ is not None: m4o += [box(LX_, 3.45, 1.2, .13, .16, 2.05, "ridge", b=.02), slab([(LX_ - .09, 3.1), (LX_ + .09, 3.1), (LX_ + .27, 3.36), (LX_ + .22, 3.5), (LX_ + .09, 3.62), (LX_ - .09, 3.62), (LX_ - .22, 3.5), (LX_ - .27, 3.36)], 3.36, 3.6, "ridge", .03), box(LX_, 3.45, 3.6, .035, .05, .55, "ridge", b=0)]      # the Lotus Tower on the skyline
    m4 = group(m4o); fogs = [veil([(-9, z0), (9, z0), (9, z1), (-9, z1)], y, c, g) for y, z0, z1, c, g in ((3.35, .2, 4.0, PAL[5], .34), (2.7, -.6, 2.6, PAL[5], .32))]
    v0 = {"a_road": 5.2, "gap": 3.0, "home_rd": 4.0}.get(name, 0); dist = sp * (b - a)
    stop = {"garage": L("srs", 3, 6) + .1, "dinner": L("srs", 0, 3) + .3, "pull": L("eps", 3, 1) + 1.0}.get(name)
    def D(t):
        if stop is None: return v0 + sp * (t - a)
        T0 = 1.3; q = stop - T0; return sp * (min(t, q) - a) + (0 if t < q else sp * T0 / 2 * (1 - (1 - min(1, (t - q) / T0)) ** 2))
    Dend = D(b) if stop else 0; big = {"gap": 1.9, "a_road": 1.75, "dinner": 2.1, "garage": 2.1}.get(name, 2.5); cx = {"gap": -1.05, "a_road": -.55, "dinner": -1.15, "garage": -1.2}.get(name, -.1); car, ws, _ = vehicle("car", big); allv = [(car, ws, cx, 1)]
    def house(x, y, z, q, m="cream"): return [box(x, y, z - .3, 1.5 * q, .5, .95 * q + .3, m, b=.02), slab([(x - .95 * q, z + .9 * q), (x + .95 * q, z + .9 * q), (x, z + 1.6 * q)], y - .4, y + .35, "red", .02), box(x + .38 * q, y - .27, z + .32 * q, .36 * q, .06, .36 * q, "warm", b=0), box(x - .4 * q, y - .27, z + .32 * q, .36 * q, .06, .36 * q, "warm", b=0), box(x, y - .27, z, .3 * q, .06, .62 * q, "dark", b=0)]
    if name == "dinner":   # a kottu shop, lit up for the evening
        x = Dend + 1.0; M["glow"] = mat("glow", "#FFC46A", .6, emit=1.7); near += [box(x, .75, -.05, 2.5, .8, 2.0, "cream"), box(x, .33, .08, 2.2, .06, 1.02, "glow", b=0), box(x, .2, .08, 2.24, .14, .42, "bus", b=.02), box(x, .12, .5, 2.36, .3, .07, "dark", b=.01), box(x, .28, 1.32, 2.6, .16, .62, "bus", b=.04), word("KOTTU", x, .17, 1.46, .36, "cream", th=.02)]
        near += [slab([(x - 1.3 + .433 * j, 1.30), (x - 1.3 + .433 * (j + 1), 1.30), (x - 1.3 + .433 * (j + 1), 1.10), (x - 1.3 + .433 * j, 1.10)], -.12, .34, "cream" if j % 2 else "tile", .01) for j in range(6)] + [box(x - .55, .27, .57, .3, .1, .34, "steel", b=.03), cyl(x - .02, .27, .70, .17, .1, "dark", "y", .01), box(x + .5, .27, .57, .42, .1, .2, "dark", b=.03)]
    if name == "garage": x = Dend + 1.3; near += [box(x, .6, h(x) - .3, 2.7, .9, 2.0, "cream"), box(x, .1, h(x) - .1, 1.9, .16, 1.3, "dark", b=0), box(x, .05, h(x) + 1.62, 2.9, 1.1, .16, "red"), box(x, .16, h(x) + 1.24, 1.9, .1, .36, "red", b=.02), word("GARAGE", x, .08, h(x) + 1.31, .25, "cream", th=.02)]
    bm = veil([(big * .47, -.02 * big), (big * .47 + 1.9, -.16 * big - .1), (big * .47 + 1.9, .34 * big), (big * .47, .125 * big)], -.42, "#FFE9B8", .5, "X", ((0, 1), (.35, .45), (1, 0)), .15, 1.1); bm.parent = car
    haz = None
    if name == "pull": haz = Lamp("amb", "#8A5A20", 1.1); q = [box(big * -.47, -.38, big * .145, .14, .08, .12, haz, b=.02), box(big * .465, -.38, big * .13, .14, .08, .12, haz, b=.02)]; [setattr(o, "parent", car) for o in q]
    if name == "gap": g, w, _ = vehicle("bus", 2.6); allv.append((g, w, 1.75, .15))
    if name == "a_road":   # nose to tail: a bus in front, a three-wheeler behind
        g, w, _ = vehicle("bus", 2.7); allv.append((g, w, 1.95, .02)); g, w, _ = vehicle("tuk", .92); allv.append((g, w, -2.05, .02))
    N, Mi, B = group(near), group(mid), group(bk); sh = Shade(s, 50, dist=13)
    def f(t):
        d = D(t); mv = min(1, abs(D(t + .02) - d) / .02 / max(sp, .1)); base = -1.05; hz = h(cx + d); loc(N, -d, z=base - hz); loc(Mi, -d * .5, z=base); loc(B, -d * .2, z=base); loc(m4, -d * .07, z=base); [loc(q, x=.25 * math.sin(d * .1 + i * 2)) for i, q in enumerate(fogs)]
        for g, w, x, m in allv:
            u = x + (0 if m == 1 else (m - 1) * -.9 * (t - a) * .35); z = base - hz + h(u + d); r = math.atan((h(u + d + .4) - h(u + d - .4)) / .8); loc(g, u, -.25, z + .012 * mv * math.sin(t * 19 + x)); rot(g, y=-r + .006 * mv * math.sin(t * 11 + x)); [rot(q, y=(d + u) / g["r"]) for q in w]
        if haz: haz.set(1 if t > stop - .7 and BLK(t, stop - .7) else 0)
        dawn(sh, t, a, b, -9, 14); cam(0, .68, 1, 1.0)
    return f
# ------------------------------------------------------------ part two, and the logo
def board(name, a, b):   # the five signs in a column: what to do is written beside each one
    reset(); wall(); s = Sun(-58, 36); la = []
    for i, k in enumerate(KEYS): z = 1.92 - .98 * i; m = Lamp(KIND(k), "#B9AA98", .5); q = {"tpms": .80, "airbag": .84, "esc": .80}.get(k, .92); sign(k, -1.66, 3.95, z - .5 * q * SH[k]["h"], q, m, .08, bv=.008); la.append((m, a + .46 + .22 * i))
    sh = Shade(s, 118)
    def f(t): [m.set(out(t, t0, t0 + .25)) for m, t0 in la]; dawn(sh, t, a, b, -6, 9); cam(0, .1, 1, .1)
    return f
def tag(name, a, b):   # an empty sunlit wall: the logo itself is the real logo file, laid on top in the edit
    reset(); wall(); s = Sun(-52, 38, 5.0, .26); box(0, 1.2, -16, 30, 6, 13.1, "sand", b=.03); slab([(4.6, 7), (7, 7), (7, -7), (1.4, -7)], 3.92, 3.98, "mint"); sh = Shade(s, 58)
    def f(t): sh.at(-6.8 + 11 * (1 - out(t, a - .1, a + 1.1))); cam()
    return f
SETS = {"dash": dash, "road": road, "hero": hero, "tyre": tyre, "sticker": sticker, "swerve": swerve, "disc": disc, "bends": bends, "bag": bag, "wheel": wheel, "escoff": escoff, "board": board, "tag": tag}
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
