"""Blender key frames for the storyboard. blender -b -P scene.py -- <frame ids> [--w 540] [--s 48]"""
import bpy, json, math, os, sys, time
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SH = json.load(open(f"{HERE}/shapes.json"))
A = sys.argv[sys.argv.index("--") + 1:]; opt = lambda k, d: int(A[A.index(k) + 1]) if k in A else d
WPX, SPP = opt("--w", 540), opt("--s", 48); IDS = [a for i, a in enumerate(A) if not a.startswith("--") and (i == 0 or not A[i - 1].startswith("--"))]
def lin(h): return [((int(h[i:i+2], 16) / 255) / 12.92 if int(h[i:i+2], 16) / 255 <= .04045 else ((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4) for i in (1, 3, 5)] + [1]
SAND, DARK, RED, AMB, MINT, INK = "#D9C8B4", "#3E3732", "#93170F", "#D07A08", "#007A51", "#1C1A18"
def mat(name, col, rough=.9, bump=.0, emit=0, metal=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = emit
    if bump:
        tc = N.new("ShaderNodeTexCoord"); big, fine = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
        big.inputs["Scale"].default_value = 1.1; big.inputs["Detail"].default_value = 9; big.inputs["Roughness"].default_value = .62; fine.inputs["Scale"].default_value = 26; fine.inputs["Detail"].default_value = 8
        geo = N.new("ShaderNodeNewGeometry"); [L.new(geo.outputs["Position"], x.inputs["Vector"]) for x in (big, fine)]
        r = N.new("ShaderNodeValToRGB"); c = lin(col); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
        r.color_ramp.elements[0].color = [v * .86 for v in c[:3]] + [1]; r.color_ramp.elements[1].color = [min(1, v * 1.06) for v in c[:3]] + [1]
        L.new(big.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
        mx = N.new("ShaderNodeMath"); mx.operation = "ADD"; L.new(big.outputs["Fac"], mx.inputs[0]); sc = N.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = .35; L.new(fine.outputs["Fac"], sc.inputs[0]); L.new(sc.outputs[0], mx.inputs[1])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .05; L.new(mx.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True); global M
    M = {"sand": mat("sand", SAND, .95, .55), "dark": mat("dark", DARK, .95, .35), "red": mat("red", RED, .8, .22), "amb": mat("amb", AMB, .8, .22), "mint": mat("mint", MINT, .8, .22),
         "Sred": mat("Sred", "#B5120B", .3, 0, .12, 0, .5), "Samb": mat("Samb", "#EE8C06", .3, 0, .12, 0, .5), "Smint": mat("Smint", "#00A86B", .32, 0, .08, 0, .5), "Swhite": mat("Sw", "#F4EFE8", .4), "ink": mat("ink", INK, .45, 0, 0, 0, .3),
         "steel": mat("steel", "#A7A39C", .28, 0, 0, 1), "off": mat("off", "#B9AA98", .9, .2), "oil": mat("oil", "#2A1505", .06, 0, 0, 0, 1)}
def add(o, m): bpy.context.collection.objects.link(o) if o.name not in bpy.context.collection.objects else None; o.data.materials.clear(); o.data.materials.append(M[m]); return o
def box(x, y, z, sx, sy, sz, m, rz=0, bev=.02, ry=0):   # x,y,z = centre of the base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2)); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False); o.rotation_euler = (0, ry, rz)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    return add(o, m)
def cyl(x, y, z, r, d, m, axis="y", bev=.015, v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=(x, y, z)); o = bpy.context.object
    if axis == "y": o.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == "x": o.rotation_euler = (0, math.pi / 2, 0)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; b.limit_method = "ANGLE"
    return add(o, m)
def sign(k, x, y, z, size, m, depth=.32, rz=0, bev=.012, lie=False, parts=None):
    c = bpy.data.curves.new(k, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = 2
    for i, rings in enumerate(SH[k]["p"]):
        if parts is not None and i not in parts: continue
        for r in rings:
            s = c.splines.new("POLY"); s.points.add(len(r) - 1); s.use_cyclic_u = True
            for p, (px, py) in zip(s.points, r): p.co = (px * size, py * size, 0, 1)
    o = bpy.data.objects.new(k, c); o.location = (x, y, z); o.rotation_euler = (0 if lie else math.pi / 2, 0, rz); return add(o, m)
def quad(pts, y, m, th=.06):   # a painted slab on the wall, points in x,z
    v = [(x, y, z) for x, z in pts] + [(x, y - th, z) for x, z in pts]; n = len(pts); f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new("q"); me.from_pydata(v, [], f); me.update(); return add(bpy.data.objects.new("q", me), m)
def wall(m="sand", y=4.0): return box(0, y + .5, -20, 40, 1, 40, m, bev=0)
def corner(m="sand", z=0, front=-1.6, side=9, rz=math.radians(45), x=0):   # a block whose edge points at us
    h = side / math.sqrt(2); return box(x, front + h, z - 14, side, side, 14, m, rz, .025)
def carve(s, d=1.7, z=-1.15, size=.36, rz=-45, front=-1.6, at=None):   # raised letters on the face of a block (outlines from shapes.py)
    w = SH["T " + s]["w"]; a = math.radians(rz); L = size * SH["T " + s]["ratio"]
    x, y, zz = at or (-d * math.cos(a), front - d * math.sin(a), z); return sign("T " + s, x, y, zz, L, "sand", .07, a, 0)
def light(az=-52, el=38, energy=4.9, ang=.8, amb=.22, col=(1, .95, .89)):
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    l = bpy.data.lights.new("sun", "SUN"); l.energy = energy; l.angle = math.radians(ang); l.color = col; o = bpy.data.objects.new("sun", l); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.95, .9, .84, 1); w.node_tree.nodes["Background"].inputs[1].default_value = amb; bpy.context.scene.world = w; return d
def gobo(sun, pts, y=3.9, dist=14):   # shadow with corners at wall points (x,z): a card held up between the sun and the wall
    v = [Vector((x, y, z)) + sun * dist for x, z in pts]; me = bpy.data.meshes.new("g"); me.from_pydata([tuple(a) for a in v], [], [tuple(range(len(v)))]); o = bpy.data.objects.new("gobo", me); bpy.context.collection.objects.link(o)
    o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False; return o
def cam(horizon=.58, z=-1.0, dist=20, lens=85, x=0):   # horizon = how far down the frame z=0 sits
    c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.lens = lens; o = bpy.data.objects.new("c", c); o.location = (x, -dist, z); o.rotation_euler = (math.pi / 2, 0, 0)
    H = dist * 36 / lens; c.shift_y = (H * (horizon - .5) - z * 1.0) / H; bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
F = {}
def f1():   # hook: one huge sign cut into the wall, half in sunlight
    wall(); s = light(-58, 34); quad([(3.5, 6), (7, 6), (7, -7), (.75, -7)], 3.98, "amb"); sign("eng", -.15, 3.75, -.95, 3.5, "Samb", .5); gobo(s, [(-9, 1.2), (-9, -9), (4.5, -9), (-1.6, -2.3)]); cam(.5, 0)
def f2():   # five signs on five steps
    wall(); s = light(-50, 40); zs = [-1.5, -.75, 0, .75, 1.5]
    for i, k in enumerate(["eng", "batt", "brake", "temp", "oil"]): box(-1.72 + .86 * i + (-1 if i == 0 else 1 if i == 4 else 0), .3, zs[i] - 12, .86 + (2 if i in (0, 4) else 0), 2.6, 12, "sand", bev=.008); sign(k, -1.72 + .86 * i, -.55, zs[i] + .02, .66, "Samb" if i == 0 else "Sred", .16)
    quad([(-6, 4.2), (-6, -1), (-1.2, 7), (-4, 7)], 3.98, "red"); cam(.62, -.4)
def f3():   # check engine on the corner block
    wall(); s = light(-55, 36); quad([(4.0, 7), (7, 7), (7, -7), (-.3, -7)], 3.98, "amb"); corner(); sign("eng", -.1, .3, .02, 2.5, "Samb", .42, math.radians(14)); carve("CHECK ENGINE", 1.62, size=.29); gobo(s, [(-9, .6), (-9, -9), (-.6, -9)]); cam()
def f4():   # battery: slots of light in the plinth run down
    wall(); s = light(-48, 40); quad([(-7, 7), (-3.4, 7), (.2, -7), (-7, -7)], 3.98, "red"); box(0, 1.2, -14, 3.9, 4, 14, "sand"); sign("batt", 0, -.3, .02, 2.2, "Sred", .42, math.radians(-12))
    for i in range(6): box(-1.38 + .552 * i, -.83, -1.75, .36, .1, 1.1, "Sred" if i < 2 else "off", bev=.02)
    carve("BATTERY", size=.36, rz=0, at=(-.55, -.8, -2.5)); gobo(s, [(-3.2, -9), (9, -9), (9, 1.2), (-3.2, -4.6)], -.8); cam(.55, -.5)
def f5():   # brakes: sign and a real disc
    wall("sand"); s = light(-54, 38); quad([(-.3, -1), (3.6, 3.4), (7, 7), (7, -7), (-.3, -7)], 3.98, "dark"); corner(); sign("brake", -.98, .5, .02, 1.6, "Sred", .3, 0)
    cyl(1.12, .5, .88, .86, .12, "steel"); cyl(1.12, .42, .88, .44, .3, "ink"); cyl(1.12, .3, .88, .13, .3, "steel")
    for a in range(5): cyl(1.12 + .28 * math.cos(a * 1.2566 + .3), .26, .88 + .28 * math.sin(a * 1.2566 + .3), .045, .12, "steel", bev=.005)
    for a in range(26):
        for r in (.58, .74): t = a * math.tau / 26 + (.12 if r > .6 else 0); cyl(1.12 + r * math.cos(t), .435, .88 + r * math.sin(t), .02, .02, "ink", bev=0, v=16)
    carve("BRAKES", 1.55, size=.4); box(1.79, .42, 1.02, .42, .5, .72, "Sred", bev=.07, ry=math.radians(-24)); gobo(s, [(-9, 1.4), (-9, -9), (0, -9)]); cam()
def f6():   # temperature: the climb
    wall(); s = light(-60, 30, 4.4, .8, .17, (1, .84, .66)); cyl(1.75, 3.95, 2.05, .72, .16, "amb", v=160)
    v = [(-4, -1.6, -14), (4, -1.6, -14), (4, -1.6, 1.15), (-4, -1.6, -1.15), (-4, 4, -14), (4, 4, -14), (4, 4, 1.15), (-4, 4, -1.15)]
    me = bpy.data.meshes.new("ramp"); me.from_pydata(v, [], [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)]); me.update(); add(bpy.data.objects.new("ramp", me), "sand"); gobo(s, [(-9, -9), (9, -9), (9, .4), (-9, -4.6)], -1.6)
    carve("TEMPERATURE", size=.36, rz=0, at=(-.2, -1.6, -1.05)).rotation_euler = (math.pi / 2, -math.atan(2.3 / 8), 0); o = sign("temp", -.5, -.6, -.12, 1.95, "Sred", .4); o.rotation_euler = (math.pi / 2, -math.atan(2.3 / 8), 0)
    cam(.6, -.8)
def f7():   # oil: the drop runs down the block
    wall(); s = light(-50, 40); quad([(3.5, 7), (7, 7), (7, -7), (.2, -7)], 3.98, "red"); corner(); sign("oil", -.25, .15, .02, 2.3, "Sred", .42)
    c = bpy.data.curves.new("drip", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = 10; c.use_fill_caps = True; sp = c.splines.new("NURBS")
    pt = [(x - .26, y - .26, z, q) for x, y, z, q in [(1.02, -.35, .03, .05), (1.02, -.5, .04, .1), (1.0, -.62, .03, .12), (1.0, -.72, -.08, .1), (1.0, -.71, -.4, .075), (1.0, -.7, -1.0, .06), (1.0, -.7, -1.5, .065), (1.0, -.71, -1.75, .11), (1.0, -.71, -1.9, .13), (1.0, -.7, -2.02, .05)]]
    sp.points.add(len(pt) - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 16
    for q, (x, y, z, rr) in zip(sp.points, pt): q.co = (x, y, z, 1); q.radius = rr
    add(bpy.data.objects.new("drip", c), "oil")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(.76, -.62, .02)); o = bpy.context.object; o.scale = (.15, .16, .035); bpy.ops.object.shade_smooth(); add(o, "oil"); carve("OIL PRESSURE", 1.62, size=.31); gobo(s, [(-9, 2.2), (-9, -9), (1.5, -9)]); cam()
def f8():   # more signs waiting in the shade
    wall(); s = light(-58, 36); K = ["tpms", "airbag", "seatbelt", "glow", "washer", "fuel"]
    for i, k in enumerate(K): x, z = (-1.05 if i % 2 == 0 else 1.05), 1.55 - 1.75 * (i // 2); sign(k, x, 3.95, z - .55, 1.12, "Samb" if i == 0 else "off", .22, bev=.01)
    gobo(s, [(-9, -9), (9, -9), (9, 5.2), (1.3, 1.9), (-1.0, -2.6), (-9, -3.3)]); cam(.52, 0)
def f9():   # the five become the gauge
    wall(); s = light(-52, 38); quad([(3.6, 7), (7, 7), (7, -7), (-1.4, -7)], 3.98, "mint"); corner(); sign("gauge", 0, -.35, .02, 2.1, "Smint", .42)
    sign("needle", 0, -.5, .02, 2.1, "Swhite", .3); sign("hub", 0, -.55, .02, 2.1, "Swhite", .34); gobo(s, [(-9, .6), (-9, -9), (-.6, -9)]); cam()
for i in IDS:
    t = time.time(); new(); globals()["f" + i](); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5; sc.render.resolution_x = WPX; sc.render.resolution_y = WPX * 16 // 9
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = f"{HERE}/frames/{i}.png"; bpy.ops.render.render(write_still=True); print(f"FRAME {i} {time.time()-t:.1f}s", flush=True)
