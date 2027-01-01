"""Look frames for "Before You Hit the Road", Part 1. Built on the warning light reels' plaster toolkit.
<blender python> v4/looks.py <name,name|all> --out DIR [--w 720] [--s 24] [--t 2]"""
import sys, os, math, json
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P2 = H + "/../dashboard-lights-part-2"; sys.path.insert(0, P2 + "/v4"); sys.path.insert(0, P2 + "/tools")
import bpy, film as F
from film import *
from mathutils import Vector
F.SH.update(json.load(open(H + "/v4/shapes.json"))); mat = F.mat
def reset(): F.reset(); return F.M
def look(pos, tgt, lens=85, sx=0, sy=0):
    cam(); o = bpy.context.scene.camera; o.location = pos; o.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o.data.lens = lens; o.data.shift_x, o.data.shift_y = sx, sy
def area(p, tgt, sx, sy, e, c=(1, .95, .88)):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = e; l.color = c; o = bpy.data.objects.new("a", l); o.location = p; o.rotation_euler = (Vector(tgt) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); bpy.context.collection.objects.link(o); o.visible_camera = False
def tube(pts, r, m, res=8):   # a smooth hose through the points
    cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; s = cu.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for q, p in zip(s.bezier_points, pts): q.co = p; q.handle_left_type = q.handle_right_type = "AUTO"
    return fin(bpy.data.objects.new("h", cu), m)
def rbox(x, y, z, sx, sy, sz, m, b=.08, **k): o = box(x, y, z, sx, sy, sz, m, b=b, **k); o.modifiers["b"].segments = 6; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def clear(name, col, a, rough=.25):   # milky plastic you can see the level through
    m = mat(name, col, rough, coat=.4); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a; F.M[name] = m
def glow(name, col, e): F.M[name] = mat(name, col, .4, emit=e)
def up(s, x, y, z, size, m, th=.02, rx=R(90), rz=0): o = word(s, x, y, z, size, m, th=th); o.rotation_euler = (rx, 0, rz); return o   # words that lie on a tilted face
def case(x, y, z, w, d, h, m, trim="dark", rz=0, ry=0):   # a suitcase
    k = [rbox(0, 0, 0, w, d, h, m, .07)] + [box(-w * .28 + w * .28 * i, -d / 2 - .012, .1, .05, .03, h - .2, trim, b=.01) for i in range(3)] + [box(0, 0, h, w * .34, .06, .09, trim, b=.02)]
    g = group(k, x, y, z); g.rotation_euler = (0, ry, rz); return g

def boot():   # the opening: everything is packed except one thing, the boot won't shut
    M = reset(); M["car2"] = mat("car2", "#00794B", .5, coat=.3); M["case1"] = mat("case1", "#D2781A", .55, .1); M["case2"] = mat("case2", "#2F5D73", .5, .1); M["case3"] = mat("case3", "#B5281C", .5, .1); M["straw"] = mat("straw", "#DDB770", .9, .4); M["cloth"] = mat("cloth", "#EFE3CF", .95, .5); M["lens"] = mat("lens", "#B3140C", .2, coat=1); M["plate"] = mat("plate", "#F1C21B", .5); M["cool"] = mat("cool", "#3E8FA3", .5)
    wall(); Sun(-50, 36, 4.7, .26); slab([(3.5, 7), (7, 7), (7, -7), (1.0, -7)], 3.92, 3.98, "mint"); G = -2.35; box(0, 0, -14, 30, 9, 14 + G, "sand", b=.03)
    body = [(-1.72, .30), (-1.78, .75), (-1.70, 1.30), (-1.52, 1.52), (1.52, 1.52), (1.70, 1.30), (1.78, .75), (1.72, .30)]
    B = [slab([(x, z + G) for x, z in body], -.4, 2.4, "car", .09), slab([(x, z + G) for x, z in [(-1.46, 1.50), (-1.12, 2.42), (-.98, 2.5), (.98, 2.5), (1.12, 2.42), (1.46, 1.50)]], .55, 2.2, "car", .07), slab([(x, z + G) for x, z in [(-1.26, 1.58), (-1.0, 2.34), (1.0, 2.34), (1.26, 1.58)]], .5, .6, "glass", .02)]
    rbox(0, -.45, G + .28, 3.5, .34, .42, "car2", .1); [rbox(s * 1.28, .1, G, .46, .9, .72, "ink", .1) for s in (-1, 1)]
    box(0, -.43, G + .95, 2.3, .1, .62, "dark", b=.03)                                       # the boot opening
    for s in (-1, 1): rbox(s * 1.46, -.42, G + .98, .42, .14, .36, "lens", .05); rbox(s * 1.46, -.45, G + 1.03, .2, .12, .1, "cream", .03)
    rbox(0, -.66, G + .38, .86, .05, .2, "plate", .02)
    case(-.52, -.52, G + .98, .95, .6, .78, "case1", ry=R(-5)); case(.42, -.58, G + .98, .78, .6, .98, "case2", ry=R(4)); rbox(-.45, -.62, G + 1.82, .98, .55, .36, "cool", .07, ry=R(4)); rbox(-.45, -.62, G + 2.17, 1.0, .57, .09, "cream", .04, ry=R(4))
    ball(.92, -.7, G + 1.2, .27, "cloth", (.8, .8, 1.15)); ball(.55, -.55, G + 2.06, .36, "cloth", (1.15, .8, .42))                # pillow and a soft bag
    h = cyl(.55, -.62, G + 2.22, .46, .05, "straw", "z", .02); h2 = ball(.55, -.62, G + 2.24, .24, "straw", (1, 1, .8)); h3 = cyl(.55, -.62, G + 2.29, .245, .07, "case3", "z", 0)
    lid = group([rbox(0, 0, 0, 2.86, .12, 1.22, "car", .1), rbox(0, -.08, .1, 2.5, .05, .98, "car2", .06), rbox(0, -.11, .16, 2.2, .05, .1, "car", .03), rbox(0, -.11, .92, 2.2, .05, .1, "car", .03), rbox(0, -.12, 1.03, .3, .07, .1, "steel", .02)], 0, .12, G + 1.5); lid.rotation_euler = (R(8), 0, 0)
    for s in (-1, 1): tube([(s * 1.2, -.3, G + 1.45), (s * 1.24, -.28, G + 1.75), (s * 1.16, .0, G + 2.1)], .035, "ink")
    case(-1.42, -2.3, G, .70, .42, 1.06, "case3", rz=R(14)); ball(1.52, -2.3, G + .27, .27, "case1")
    for s in (0, 1): ball(1.52, -2.3, G + .27, .272, "cream", (1, .25, 1) if s else (.25, 1, 1))
    look((0, -20, 1.6), (0, 0, .42), 92)

def calendar():
    M = reset(); M["paper"] = mat("paper", "#F6F0E4", .85, .08); wall(); s = Sun(-52, 38); slab([(3.9, 7), (7, 7), (7, -7), (.2, -7)], 3.92, 3.98, "mint"); box(0, 1.5, -14, 4.5, 4, 11.9, "sand")
    Y = 1.0; W_ = 3.5; Z0 = -2.1; box(0, Y + .25, Z0, W_, .34, 3.75, "paper", b=.03); box(0, Y + .2, Z0 + 3.05, W_, .46, .72, "car", b=.03); [ring(-1.2 + .6 * i, Y - .05, Z0 + 3.78, .07, .11, "steel", .05) for i in range(5)]
    f = Y + .07; word("JANUARY", -.62, Y - .05, Z0 + 3.30, .30, "cream", th=.03); word("2027", 1.16, Y - .05, Z0 + 3.31, .28, "cream", th=.03); cx = lambda c: -1.44 + .48 * c; cz = lambda r: Z0 + 2.28 - .47 * r
    for c, d in enumerate("MTWTFSS"): word(d, cx(c), f, Z0 + 2.72, .15, "clay", th=.02)
    for d in range(1, 32):
        c, r = (d + 3) % 7, (d + 3) // 7; on = d in (15, 16, 17, 22, 23, 24)
        word(str(d), cx(c), f - (.19 if on else 0), cz(r), .19, "cream" if on else "ink", th=.03)
    for r in (2, 3): rbox(cx(5), f - .05, cz(r) - .13, 1.42, .18, .40, "car", .07)
    cam()

def sticker():
    M = reset(); M["door"] = mat("door", "#00935B", .4, coat=.5); M["door2"] = mat("door2", "#00794B", .5, coat=.3); M["paper"] = mat("paper", "#F6F0E4", .8); Sun(-50, 36, 3.9, .34); PX = -.55
    box(2.9, 2.6, -9, 5, .5, 18, "dark", b=0); rbox(3.1, 1.4, -4, 1.8, 1, 4.6, "panel", .3); box(PX, .7, -9, 3.1, 1.2, 18, "door2", b=.08); box(-3.6, .5, -9, 3.0, 1.6, 18, "door", b=.10); cyl(1.02, .5, -.35, .09, .9, "ink", "z", .02); box(1.02, .4, -2.6, .16, .6, .9, "steel", b=.03); [cyl(1.02, .08, z, .06, .06, "ink") for z in (-2.35, -1.95)]
    y = .07; SW, SZ, HH = 2.5, -1.75, 3.1; P_ = [box(PX, y, SZ, SW, .03, HH, "paper", b=0)]; T = SZ + HH; t = y - .03
    P_ += [word("TYRE PRESSURE", PX, t, T - .42, .225, "ink", th=.01), box(PX, t, T - .58, SW - .3, .01, .02, "ink", b=0)]
    for z, lab, m in ((T - 1.52, "NORMAL LOAD", "clay"), (T - 2.72, "FULL LOAD", "car")):
        on = m == "car"; P_ += [box(PX, y - .02, z - .18, SW - .24, .02, 1.02, "car" if on else "cream", b=0), (lambda w: (setattr(w, "location", (PX - 1.0 + w.dimensions.x / 2 if False else PX - 1.02 + .155 * F.SH["T " + lab]["ratio"] / 2, t - .02, z + .52)), w)[1])(word(lab, 0, 0, 0, .155, "cream" if on else "ink", th=.01))]
        for i in range(2): P_ += [box(PX - .74 + .74 * i, t - .02, z - .06, .56, .01, .17, "cream" if on else "clay", b=.0), word(("FRONT", "REAR")[i], PX - .74 + .74 * i, t - .02, z + .2, .085, "cream" if on else "ink", th=.01)]
        c = topcar(.86, y - .05); c.scale = (1, .1, 1); c.location = (PX + .82, y - .06, z + .33); P_ += list(c.children)
    for q in P_: q.visible_shadow = False
    cam(0, .68, 1, .4)

def sidewall(bump=None):   # one smooth rubber face from the rim to the shoulder; a bulge grows out of it
    n, k = 240, 28; v, f = [], []
    for i in range(n):
        q = 2 * math.pi * i / n
        for j in range(k):
            u = j / (k - 1); rr = 1.0 + .59 * u; y = .06 - .15 * math.sin(math.pi * min(1, u * 1.05)) ** .8 + (.10 * max(0, u - .88) / .12)
            y -= .018 * (math.exp(-((u - .30) / .03) ** 2) + math.exp(-((u - .80) / .03) ** 2))
            if bump is not None: d = (q - bump + math.pi) % (2 * math.pi) - math.pi; y -= .27 * math.exp(-(d / .20) ** 2 - ((u - .52) / .25) ** 2)
            v.append((rr * math.cos(q), y, rr * math.sin(q)))
    for i in range(n):
        for j in range(k - 1): a_, b_ = i * k + j, ((i + 1) % n) * k + j; f.append((a_, a_ + 1, b_ + 1, b_))
    me = bpy.data.meshes.new("sw"); me.from_pydata(v, [], f); me.update(); [setattr(q, "use_smooth", True) for q in me.polygons]; return fin(bpy.data.objects.new("sw", me), "rub")
def tyre3(x, y, z, sc=1, bump=None):   # a real-looking wheel: grooved rubber, side wall ribs, five spokes
    F.M["rub"] = mat("rub", "#211F1D", .75, .12); F.M["arm"] = mat("arm", "#C6C1B8", .32, metal=.4); o = [ring(0, .07, 0, 1.0, 1.60, "rub", .83, b=.06), sidewall(bump), ring(0, .08, 0, .86, 1.03, "arm", .6, b=.03), cyl(0, .46, 0, .95, .1, "panel", b=0), cyl(0, .16, 0, .25, .24, "arm", b=.03)]
    for i in range(5): q = R(90 + 72 * i); o += [box(.55 * math.cos(q) + d * math.sin(q), .18, .55 * math.sin(q) - d * math.cos(q), .74, .14, .13, "arm", ry=-q, org=(0, 0, -.065), b=.03) for d in (-.11, .11)] + [cyl(.13 * math.cos(q + .6), .03, .13 * math.sin(q + .6), .03, .04, "ink", v=6, b=0)]
    for i in range(120): q = R(3 * i); o.append(box(1.592 * math.cos(q), .45, 1.592 * math.sin(q), .03, .80, .066, "rub", ry=-q, org=(0, 0, -.033), b=.008))
    g = group(o, x, y, z); g.scale = (sc,) * 3; return g
def pressure():
    M = reset(); wall(); Sun(-50, 40, 4.6); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "mint"); G = -2.3; box(0, -1.4, -14, 30, 8, 14 + G, "sand", b=.03); g = tyre3(-.55, .2, G + 1.52, .95)
    vx, vz = -.55 + .66, G + 1.52 - .66; a = R(-52); ux, uz = math.cos(a), math.sin(a); cyl(vx, .02, vz, .05, .5, "steel"); gx, gz = .98, .92; rbox(vx, -.36, vz - .12, .24, .3, .24, "ink", .05)
    tube([(vx, -.45, vz), (vx + .35, -1.0, vz - .25), (1.35, -1.1, -.9), (gx + .05, -.75, gz - .62)], .055, "ink")
    cyl(gx, -.6, gz, .74, .26, "ink", b=.05); ring(gx, -.78, gz, .66, .75, "steel", .1, b=.02); cyl(gx, -.735, gz, .66, .02, "white", b=0); ring(gx, -.76, gz, .47, .58, "car", .02, 50, 100, b=0)
    for i in range(11): q = R(215 - 25 * i); box(gx + .53 * math.cos(q), -.76, gz + .53 * math.sin(q), .03 if i % 2 else .04, .02, .09 if i % 2 else .13, "ink", b=0, ry=R(90) - q, org=(0, 0, -.05))
    box(gx, -.79, gz, .05, .03, .5, "red", b=.01, ry=R(90 - 76)); cyl(gx, -.8, gz, .07, .05, "ink"); up("PSI", gx, -.76, gz - .36, .15, "ink"); cam()

def tread():   # the tyre seen head on: even on one side, worn smooth on the other, and a nail
    M = reset(); M["rub"] = mat("rub", "#2A2725", .8, .15); M["rub2"] = mat("rub2", "#3A3633", .55, .1); wall(); Sun(-38, 30, 5.6, .30); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "amb"); RR = 3.1; CZ = -2.3; W = 3.1
    def strip(x, w, r, m, b=.03): o = cyl(x, 0, CZ, r, w, m, "x", b, 200); return o
    strip(0, W - .1, RR - .17, "rub", .2)
    for i, (x, w_, hh, m) in enumerate(((-1.16, .68, 0, "rub"), (-.38, .70, 0, "rub"), (.40, .70, 0, "rub"), (1.16, .68, .115, "rub2"))):
        for j in range(72):
            q = R(j * 5 + (2.5 if i % 2 else 0)); o = box(x, 0, 0, w_, .225 if i < 3 else .262, .2, m, b=.03, org=(0, 0, RR - .2 - hh)); o.rotation_euler = (q, 0, 0); o.location = (x, 0, CZ)
            if i < 3 and j % 1 == 0: k = box(x + (.17 if j % 2 else -.17), 0, 0, .24, .018, .01, "ink", b=0, org=(0, 0, RR - .004)); k.rotation_euler = (q, 0, 0); k.location = (x + (.17 if j % 2 else -.17), 0, CZ)
    n = R(38); d = Vector((0, -math.cos(n), math.sin(n))); p = Vector((-.38, 0, CZ)) + d * (RR + .03); h = cyl(*p, .13, .05, "steel", "z", .012, 24); h.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    cam(0, .68)

def bulge():
    M = reset(); wall(); Sun(-66, 24, 5.2, .18); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "red"); q = R(52); tyre3(-1.55, .3, -2.35, 1.75, q); rr = 1.31 * 1.75; x, z = -1.55 + rr * math.cos(q), -2.35 + rr * math.sin(q); F.M["ringm"] = mat("ringm", "#E2231A", .5, emit=.5); r = ring(x, -.25, z, .80, .86, "ringm", .05, b=.01); r.visible_shadow = False; cam()

def bay(mode="all"):   # the engine bay of a made-up small petrol car, bonnet up, seen from the front
    M = reset(); M["car2"] = mat("car2", "#006E47", .55, coat=.2); M["alu"] = mat("alu", "#A9A49B", .5, .12, metal=.35); M["pl"] = mat("pl", "#2B2825", .6, .06); M["pl2"] = mat("pl2", "#3A3632", .7, .08); M["bl"] = mat("bl", "#8E8A84", .6, .15); M["floor"] = mat("floor", "#191715", .9); clear("milk", "#EFE6D2", .55); M["fluid"] = mat("fluid", "#2F9E8F", .2, coat=.5)
    on = {"dip": mode == "dip", "cool": mode == "cool"}; glow("hot", "#00C47F", .55)
    Sun(-40, 50, 3.9, .34); area((1, -7, 7), (0, 0, 0), 5, 3, 260)
    box(0, .2, -2.2, 6.6, 5.4, .2, "floor"); M["sky"] = mat("sky", SAND, .95, .3); box(0, 9, -14, 60, 1, 40, "sky", b=0)
    for s in (-1, 1): rbox(s * 2.78, .2, -2, .95, 4.9, 2.36, "car", .22); rbox(s * 2.22, .2, -1.9, .3, 4.5, 2.02, "car2", .06)      # wings and inner wings
    rbox(0, -2.35, -2, 5.9, .55, 2.08, "car", .2); rbox(0, -2.0, -.2, 4.3, .42, .22, "car2", .06); box(0, -2.66, -1.3, 2.9, .1, .62, "ink"); [rbox(s * 2.25, -2.6, -.85, 1.0, .3, .5, "white", .12) for s in (-1, 1)]
    rbox(0, 2.15, -1.6, 4.9, .5, 1.95, "pl2", .08); [box(-1.9 + .2 * i, 1.95, .36, .1, .3, .03, "ink", b=0) for i in range(20)]                                   # the panel under the windscreen
    hood = group([rbox(0, 0, 0, 5.3, .16, 4.5, "car", .1), rbox(0, -.11, .15, 4.9, .1, 4.15, "car2", .06)] + [rbox(x, -.2, .4, .26, .12, 3.6, "car", .05) for x in (-2.25, 2.25)] + [rbox(0, -.2, z, 4.7, .12, .24, "car", .05) for z in (.5,)], 0, 2.36, .30); hood.rotation_euler = (R(-14), 0, 0); cyl(1.86, .3, 1.5, .035, 4.1, "steel", "z").rotation_euler = (R(-22), 0, 0)
    for s in (-1, 1): cyl(s * 1.95, 1.15, -.1, .36, .5, "car2", "z", .06); cyl(s * 1.95, 1.15, .18, .17, .08, "steel", "z", .02)
    # engine, sideways on: block, cam cover with its bolts, filler cap, coils, intake pipes
    rbox(.12, .35, -2, 2.5, 1.5, 1.45, "alu", .08); rbox(.12, .35, -.55, 2.42, 1.15, .42, "bl", .1); rbox(.12, .42, -.15, 2.16, .74, .24, "pl", .09)
    for i in range(4): x = -.62 + .42 * i; rbox(x, .42, .08, .25, .36, .12, "pl2", .04); tube([(x, .68, .1), (x + .05, 1.0, .12), (.9, 1.25, .1)], .022, "ink")
    for x in (-.98, -.3, .5, 1.22): [cyl(x, y, -.1, .045, .06, "steel", "z", .008, 6) for y in (-.14, .84)]
    cyl(1.0, .4, .16, .2, .14, "pl", "z", .03); rbox(1.0, .4, .22, .34, .08, .08, "pl2", .02)
    for i in range(4): x = -.75 + .46 * i; tube([(x, -.2, -.35), (x, -.62, -.28), (x, -.82, -.62), (x, -.8, -1.1)], .12, "pl2")
    rbox(-.05, -.82, -1.45, 2.0, .34, .5, "pl2", .1); cyl(1.55, .3, -.85, .42, .16, "ink", "x", .03); cyl(1.55, -.35, -1.15, .26, .16, "ink", "x", .03)
    # air box and its pipe, battery, fuse box, brake fluid
    rbox(-1.62, -.15, -1.5, .78, 1.15, 1.34, "pl", .1); rbox(-1.62, -.15, -.18, .84, 1.2, .12, "pl2", .05); tube([(-1.62, -.1, -.02), (-1.55, .55, .22), (-1.1, 1.12, .2), (-.4, 1.2, .02)], .17, "pl")
    rbox(1.72, .2, -1.6, .7, .98, 1.38, "pl", .05); rbox(1.72, .2, -.22, .74, 1.02, .1, "ink", .03); M["rd"] = mat("rd", "#B5170F", .5); rbox(1.72, -.16, -.13, .24, .22, .13, "rd", .03); rbox(1.72, .52, -.13, .2, .2, .1, "pl2", .03); tube([(1.72, -.16, -.03), (1.5, -.5, .0), (1.2, -.75, -.4)], .045, "rd")
    rbox(-1.55, 1.62, -.4, .62, .42, .62, "pl", .05); rbox(1.12, 1.66, -.15, .42, .36, .42, "milk", .06); cyl(1.12, 1.66, .32, .15, .1, "pl", "z", .02)
    # radiator with its cap, top hose, fan
    rbox(0, -1.62, -2, 3.5, .26, 1.82, "pl2", .05); rbox(0, -1.62, -.22, 3.4, .32, .2, "pl", .06); cyl(-.95, -1.62, .02, .16, .1, "steel", "z", .02); tube([(.95, -1.6, -.1), (1.05, -1.2, .06), (1.12, -.7, -.02), (1.1, -.25, -.25)], .12, "ink")
    # coolant tank: milky, level lines, hose to the radiator; washer filler: its own neck and a windscreen sign
    X, Y, Z = 1.60, -1.12, -.80; rbox(X, Y, Z, .72, .78, .98, "milk", .12); rbox(X, Y, Z + .05, .6, .66, .48, "fluid", .08); cyl(X, Y, Z + 1.05, .2, .17, "hot" if on["cool"] else "pl", "z", .03); tube([(X - .25, Y - .25, Z + .9), (1.1, -1.5, .22), (.2, -1.62, .2), (-.8, -1.62, .08)], .04, "hot" if on["cool"] else "ink"); [box(X, Y - .4, Z + z, .4, .02, .025, "ink", b=0) for z in (.32, .72)]
    if on["cool"]: [tube([(X + a * .37, Y - .4, Z + .02), (X + a * .37, Y - .4, Z + .98)], .022, "hot") for a in (-1, 1)]; [tube([(X - .37, Y - .4, Z + z), (X + .37, Y - .4, Z + z)], .022, "hot") for z in (.02, .98)]
    cyl(-1.60, -1.2, -.55, .13, .9, "milk", "z", .02); cyl(-1.60, -1.2, -.02, .29, .12, "pl", "z", .04); w = flat("washer", -1.60, -1.32, .05, .36, "cream", .01, bv=0); w.rotation_euler = (0, 0, 0)
    # dipstick: a tube up the front of the block, ending in a loop
    dm = "hot" if on["dip"] else "tuk"; dx = -.30; tube([(dx, -.42, -1.9), (dx, -.46, -.9), (dx - .02, -.52, -.1), (dx - .03, -.56, .12)], .045, "steel"); cyl(dx - .03, -.57, .17, .075, .14, dm, "z", .015); l = ring(dx - .03, -.60, .42, .11, .19, dm, .07, b=.02); l.rotation_euler = (R(-20), 0, 0)
    if mode != "all":
        for k, v in {"alu": "#8F867A", "pl": "#6A6259", "pl2": "#736B61", "bl": "#857C70", "ink": "#5E574F", "rd": "#857C70", "steel": "#9A9186", "tuk": "#9A9186", "white": "#B9AFA2", "cream": "#B9AFA2"}.items(): n = M[k].node_tree; q = n.nodes["Principled BSDF"].inputs; [n.links.remove(l) for l in list(q["Base Color"].links)]; q["Base Color"].default_value = lin(v) + [1]; q["Metallic"].default_value = 0; q["Roughness"].default_value = .8; q["Coat Weight"].default_value = 0
    look((0, -13.5, 10.6), (0, .30, .52), 79)

def cutaway():   # where the dipstick goes: down through the block into the oil
    M = reset(); M["alu"] = mat("alu", "#B5AFA5", .55, .15, metal=.25); M["in"] = mat("in", "#5B544C", .9, .2); M["pl"] = mat("pl", "#2B2825", .6, .06); M["oilc"] = mat("oilc", "#9A5206", .12, coat=1); wall("dark"); Sun(-48, 40, 4.0, .30); glow("hot", "#00C47F", .7); G = -2.35
    def half(pts, y0, y1, m, b=.05): return slab([(x, z + G) for x, z in pts], y0, y1, m, b)
    half([(-1.75, .55), (-1.75, 3.3), (1.45, 3.3), (1.45, .55), (1.1, 0), (-1.4, 0)], .6, 2.6, "in"); wl = .2
    half([(-1.95, .6), (-1.95, 3.4), (-1.7, 3.4), (-1.7, .6)], -.5, 2.6, "alu"); half([(1.4, .6), (1.4, 3.4), (1.65, 3.4), (1.65, .6)], -.5, 2.6, "alu")
    half([(-1.95, .66), (-1.7, .66), (-1.33, .16), (1.03, .16), (1.4, .66), (1.65, .66), (1.18, -.06), (-1.48, -.06)], -.5, 2.6, "pl")                      # the oil pan
    half([(-1.62, .58), (-1.31, .18), (1.01, .18), (1.32, .58)], -.42, 2.4, "oilc", .02); half([(-2.05, 3.4), (-2.05, 3.62), (1.75, 3.62), (1.75, 3.4)], -.5, 2.6, "alu"); half([(-1.75, 3.62), (-1.62, 4.0), (1.32, 4.0), (1.45, 3.62)], -.3, 2.4, "pl", .1)
    for x, u in ((-.95, .5), (.0, 0), (.95 - .05, .5)):    # pistons, rods and the crank
        z = G + 2.25 + .55 * u; [box(x + s * .41, .2, G + 1.95, .05, .5, 1.45, "alu", b=.01) for s in (-1, 1)]; rbox(x, .2, z, .74, .5, .46, "steel", .04); [box(x, -.065, z + .3 + .07 * i, .75, .02, .025, "ink", b=0) for i in range(2)]; cz = G + 1.28 + (.3 if u else -.3) * .8; r = slab([(x - .1, cz), (x + .1, cz), (x + .07, z + .15), (x - .07, z + .15)], .05, .2, "steel", .01); cyl(x, .1, cz, .2, .2, "steel", b=.02); rbox(x, .35, G + .98 if u else G + 1.05, .42, .2, .62, "alu", .08)
    box(-.15, .42, G + 1.2, 3.1, .18, .18, "steel", b=.04)
    dx = 1.98; tube([(dx + .0, -.75, G + 3.95), (dx - .0, -.75, G + 2.6), (1.2, -.72, G + 1.35), (.72, -.7, G + .62)], .055, "hot"); tube([(.72, -.7, G + .62), (.60, -.68, G + .28)], .03, "steel"); ring(dx, -.79, G + 4.22, .13, .22, "hot", .08, b=.02); cyl(dx, -.75, G + 3.95, .09, .16, "hot", "z", .02)
    cam(0, .62)

def dip(low=False):   # the tip of the stick, very close
    M = reset(); M["blade"] = mat("blade", "#BDB8AF", .32, .04, metal=.75); M["oilc"] = mat("oilc", "#9A560A", .08, coat=1); M["cloth"] = mat("cloth", "#EFE8DC", .98, .7); wall(); Sun(-52, 38, 4.6, .3); slab([(3.7, 7), (7, 7), (7, -7), (2.2, -7)], 3.92, 3.98, "mint"); G = -2.5
    x = -.35; slab([(x - .33, 1.35), (x - .33, G + .5), (x - .2, G + .12), (x, G), (x + .2, G + .12), (x + .33, G + .5), (x + .33, 1.35)], .0, .14, "blade", .03); rbox(x, .07, 1.2, .5, .36, .42, "tuk", .1); ring(x, -.06, 1.92, .22, .42, "tuk", .26, b=.07)
    zmin, zmax = G + 1.15, G + 2.95; lv = mix(zmin, zmax, .72)
    slab([(x - .345, lv), (x - .345, G + .49), (x - .21, G + .10), (x, G - .02), (x + .21, G + .10), (x + .345, G + .49), (x + .345, lv), (x + .2, lv + .05), (x, lv + .02), (x - .2, lv + .06)], -.035, .16, "oilc", .03); ball(x, .05, G - .12, .1, "oilc", (1, 1, 1.4))
    for i in range(1, 8): z = zmin + (zmax - zmin) * i / 8; [cyl(x + dx, -.04, z, .03, .03, "ink", b=0, v=20) for dx in (-.11, .11)]
    for z, w in ((zmin, "MIN"), (zmax, "MAX")): box(x, -.05, z, .68, .03, .04, "ink", b=0); box(x + .78, -.02, z, .7, .05, .03, "ink", b=0); word(w, x + 1.62, -.05, z - .09, .27, "ink", th=.05)
    box(x - .78, -.05, zmin, .17, .12, zmax - zmin, "car", b=.04); cam()

def coolant():
    M = reset(); clear("milk", "#F3EBDA", .42); M["fluid"] = mat("fluid", "#1FA08A", .15, coat=.6); M["pl"] = mat("pl", "#2B2825", .55, .05); M["grey"] = mat("grey", "#B9AFA2", .7, .1); wall(); Sun(-52, 38, 4.5, .32); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "mint"); G = -2.15; box(0, 1.5, -14, 30, 8, 14 + G, "sand", b=.03); X = -.72
    rbox(X, .4, G + .05, 2.3, 1.3, 2.55, "milk", .3); rbox(X, .4, G + .13, 2.1, 1.1, 1.42, "fluid", .22); rbox(X - .3, .4, G + 2.5, 1.0, .9, .32, "milk", .1); cyl(X - .3, .4, G + 2.96, .44, .36, "pl", "z", .05); [cyl(X - .3 + .44 * math.cos(R(20 * i)), .4 + .44 * math.sin(R(20 * i)), G + 2.96, .035, .32, "pl", "z", .01, 10) for i in range(18)]
    tube([(X + .85, .4, G + 2.35), (X + 1.45, .3, G + 2.62), (X + 2.3, .2, G + 2.3), (X + 4, .1, G + 2.4)], .11, "ink"); cyl(X + .98, .4, G + 2.4, .13, .3, "milk", "x", .02)
    for z, w in ((G + .88, "MIN"), (G + 1.98, "MAX")): box(X + .45, -.275, z, .95, .03, .04, "ink", b=0); word(w, X - .42, -.28, z - .075, .235, "ink", th=.03)
    box(X + 1.02, -.29, G + .88, .12, .06, 1.14, "car", b=.03)
    wx = 1.62; rbox(wx, 1.9, G + .05, 1.15, .9, 1.35, "grey", .18); cyl(wx, 1.9, G + 1.5, .36, .22, "grey", "z", .04); flat("washer", wx, 1.42, G + .45, .6, "panel", .03, bv=0); cam()

def hills():   # away at last: morning in the hill country, bags on the roof
    M = reset(); P = {"sky": "#E9CFA6", "f3": "#B9B493", "f2": "#8FA07C", "f1": "#64835D", "tea": "#3F6B45", "tea2": "#4F7F50", "tree": "#2F5138", "road": "#57504A"}
    for k, v in P.items(): M[k] = mat(k, v, .95, .25)
    M["case1"] = mat("case1", "#D2781A", .55, .1); M["case2"] = mat("case2", "#2F5D73", .5, .1); M["case3"] = mat("case3", "#B5281C", .5, .1); wall("sky"); s = Sun(-48, 30, 4.1, .38, (1, .88, .70)); s.l.angle = R(3)
    ball(-1.25, 3.95, 1.75, .5, "warm", (1, .06, 1)); X = [-6 + .1 * i for i in range(121)]; hl = lambda fn, y0, y1, m: slab([(x, fn(x)) for x in X] + [(6, -14), (-6, -14)], y0, y1, m)
    hl(lambda x: 1.25 + .75 * math.exp(-((x - 1.3) / .9) ** 2) + .5 * math.exp(-((x + 2.2) / 1.1) ** 2), 3.5, 3.8, "f3"); hl(lambda x: .5 + .85 * math.exp(-((x + 1.1) / 1.2) ** 2) + .2 * math.sin(x * 1.3), 2.6, 3.0, "f2"); hl(lambda x: -.15 + .8 * math.exp(-((x - 2.0) / 1.5) ** 2), 1.7, 2.2, "f1")
    veil([(-9, -.3), (9, -.3), (9, 2.4), (-9, 2.4)], 2.4, "#FFEBCB", .45); h = lambda x: -1.15 + .10 * x
    for i in range(9): hl(lambda x, i=i: h(x) - .42 - .36 * i - .03 * i * math.sin(x * .8 + i) + .035 * abs(math.sin(x * 9 + i * 2)), -1.3 - .32 * i, -.9 - .32 * i, "tea" if i % 2 else "tea2")
    hl(lambda x: h(x), -1.1, 1.0, "road"); [box(-5 + .8 * i, -1.13, h(-5 + .8 * i) - .09, .42, .03, .045, "cream", b=0, ry=R(-5.7)) for i in range(14)]; hl(lambda x: h(x) + .25 + .05 * abs(math.sin(x * 5)), 1.05, 1.4, "tree")
    g, ws, o = vehicle("car", 2.95); RZ = 1.18; rr = [box(0, 0, RZ * .665, .95, .5, .035, "ink", b=.01)] + [case(-.26, 0, RZ * .70, .46, .44, .22, "case1"), case(.22, 0, RZ * .70, .42, .44, .28, "case3"), case(-.20, 0, RZ * .70 + .24, .5, .4, .17, "case2")]
    for q in rr: q.parent = g
    g.location = (-.1, -.25, h(-.15) + .02); g.rotation_euler = (0, R(-5.7), 0)
    for x, z, sz in ((-2.0, .15, 1.0), (1.95, .35, 1.25), (2.5, .35, .9)): flat("pine", x, 1.5, h(x) + .1, sz, "tree", .2, bv=.02)
    cam(0, .68, 1, 1.0)
LOOKS = {"boot": boot, "calendar": calendar, "sticker": sticker, "pressure": pressure, "tread": tread, "bulge": bulge, "bay": bay, "baydip": lambda: bay("dip"), "baycool": lambda: bay("cool"), "cutaway": cutaway, "dip": dip, "coolant": coolant, "hills": hills}
if __name__ == "__main__":
    import time; D = opt("--out", "/tmp/claude-0/s/491817284118/scratchpad/looks"); os.makedirs(D, exist_ok=True)
    for k in (LOOKS if A[0] == "all" else A[0].split(",")):
        t0 = time.time()
        try: LOOKS[k](); sc = F.setup(); sc.cycles.transparent_max_bounces = 12; sc.render.filepath = f"{D}/{k}.jpg"; bpy.ops.render.render(write_still=True); sys.stderr.write(f"{k} {time.time()-t0:.0f}s\n")
        except Exception as e: import traceback; traceback.print_exc()
