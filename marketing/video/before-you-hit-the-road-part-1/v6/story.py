"""The story scenes in the house style (clay sets, one hard sun), the look of the warning light reels.
<blender python> v6/story.py <scene> <seconds> <outdir> [--fps 15] [--w 720] [--s 6] [--t 2] [--part i/n] [--at t,t]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../v4")
from looks import *; import looks as K
def pop_(t, a, d=.5):      # drops in, squashes a little past its place and settles
    u = (t - a) / d; return 0 if u <= 0 else 1 if u >= 1 else 1 - math.cos(u * math.pi * 2.5) * (1 - u) ** 2.2
def fall(t, a, h, d=.34):  # falls from h and bounces twice, smaller each time
    u = t - a
    if u < 0: return h
    if u < d: return h * (1 - (u / d) ** 2)
    u -= d
    for k, q in ((.10, .26), (.03, .15)):
        if u < q: return h * k * .35 * 4 * (u / q) * (1 - u / q)
        u -= q
    return 0
rnd = lambda i, q=1: (math.sin(i * 12.9898 * q + 4.1) * 43758.5453) % 1
def pen(pts, r, m):        # a line that can be drawn on
    cu = bpy.data.curves.new("pen", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "SPLINE"; return fin(bpy.data.objects.new("pen", cu), m), cu
def party(D):    # the morning after: 2027 still standing, the balloon sinking, the confetti coming to rest
    M = reset(); P = {"gold": "#E0A32A", "pk": "#C4472F", "bl": "#2F6E86"}; [M.__setitem__(k, mat(k, v, .4, coat=.5)) for k, v in P.items()]; wall(); s = Sun(-50, 36, 4.7, .26); slab([(3.5, 7), (7, 7), (7, -7), (1.0, -7)], 3.92, 3.98, "amb"); G = -1.9; box(0, 0, -14, 30, 7, 14 + G, "sand", b=.03)
    n = flat("T 2027", -.1, .7, G, 3.75, "car", .55, bv=.03); hat = group([slab([(-.42, 0), (.42, 0), (0, 1.05)], -.2, .2, "pk", .03)] + [box(x, -.215, z, w, .03, .07, "gold", b=.01) for x, z, w in ((0, .14, .66), (0, .42, .44), (0, .7, .2))] + [ball(0, 0, 1.08, .13, "gold")], 0, .2, 0); hat.scale = (.8, .8, .8)
    H2 = G + 3.75 * F.SH["T 2027"]["h"]; B = []
    for x, y, c, r in ((-1.55, 1.3, "bl", .52), (1.45, 1.5, "gold", .46), (.95, 1.9, "pk", .40)): g = group([ball(0, 0, 0, r, c, (1, 1, 1.18)), cyl(0, 0, -r * 1.2, .05, .08, c, "z", .01), tube([(0, 0, -r * 1.22), (.07, 0, -r * 1.8), (-.05, 0, -r * 2.5), (.03, 0, -r * 3.1)], .012, "ink")], x, y, 0); B.append((g, x, r))
    C = []
    for i in range(64): x, y = -2.2 + 4.4 * rnd(i), -1.9 + 2.3 * rnd(i, 2); o = box(x, y, G, .15, .07, .018, ("car", "gold", "pk", "bl", "cream")[i % 5], b=0); C.append((o, x, rnd(i, 3) * 4.6, rnd(i, 4) * 6))
    sh = Shade(s, 58)
    def f(t):
        u = ss(t, .1, D); rot(n, y=R(1.5 * math.sin(t * 1.1))); loc(hat, .52 + .62 * ss(t, 1.5, 2.3), z=H2 - .02 - .0 * u); rot(hat, y=R(mix(8, 34, ss(t, 1.5, 2.3)) + 2 * math.sin(t * 9) * max(0, 1 - abs(t - 2.5) * 2)))
        for i, (g, x, r) in enumerate(B): k = out(t, -.3 + .2 * i, D + 1); loc(g, x + .10 * math.sin(t * .9 + i * 2), z=mix(3.0 - .3 * i, 1.15 + .25 * i, k)); rot(g, y=R(6 * math.sin(t * .9 + i * 2))); q = mix(1, .84, k); g.scale = (q, q, q)
        for o, x, h, p in C:
            z = max(0, h - 2.1 * t); loc(o, x + (.16 * math.sin(t * 3 + p) if z > 0 else .16 * math.sin(h / 2.1 * 3 + p)), z=G + z); q = min(t, h / 2.1); rot(o, R(200 * q + p * 40) if z > 0 else 0, R(140 * q) if z > 0 else 0, p)
        sh.at(-6.6 + 1.2 * u); cam(0, mix(.85, .62, u), mix(1.12, 1.0, u))
    return f
def beach(D):    # the calm one: sea, two palms, a hammock
    M = reset(); [M.__setitem__(k, mat(k, v, .95 if k[0] != "w" else .5, .2 if k[0] != "w" else 0)) for k, v in {"sky": "#F0CFA0", "w1": "#2F8F93", "w2": "#3FA39F", "w3": "#66BBAF", "shore": "#E8CFA4", "leaf": "#2F6B45", "trunk": "#7A5A3C", "foam": "#F6EEDF", "isle": "#8FA07C"}.items()]; M["ham"] = mat("ham", "#C4472F", .85, .2); wall("sky"); s = Sun(-46, 34, 4.2, .40, (1, .90, .74)); s.l.angle = R(2); sun = ball(.35, 3.9, 1.55, .62, "warm", (1, .06, 1)); X = [-6 + .1 * i for i in range(121)]
    slab([(x, .55 + .55 * math.exp(-((x + 2.3) / .9) ** 2)) for x in X] + [(6, -14), (-6, -14)], 3.3, 3.5, "isle"); W = [slab([(x, .52 - .38 * i + .05 * math.sin(x * 3.1 + i)) for x in X] + [(6, -14), (-6, -14)], 2.7 - .5 * i, 3.0 - .5 * i, m, .02) for i, m in enumerate(("w1", "w2", "w3"))]
    fo_ = slab([(x, -.62 + .05 * math.sin(x * 2.3)) for x in X] + [(6, -14), (-6, -14)], 1.1, 1.35, "foam", .02); slab([(x, -.80 + .10 * math.sin(x * .8 + 1)) for x in X] + [(6, -14), (-6, -14)], -3, 1.0, "shore", .03); L_ = []
    for x, b_, h in ((-1.72, .22, 3.0), (1.78, -.24, 2.65)):
        tube([(x, 0, -1.3), (x + b_ * .25, 0, -1.3 + h * .45), (x + b_, 0, -1.3 + h)], .085, "trunk"); g = []
        for j in range(7): a = R((-34, -4, 24, 62, 118, 156, 184)[j]); a = R(214) if j == 6 else a; cx, cz = math.cos(a), math.sin(a); wd = .07 * abs(cz) ** 2; g.append(slab([(0, .0), (cx * .55 - wd, cz * .5 + .20), (cx * 1.05, cz * .75 - .12), (cx * .6 + wd, cz * .45 + .02)], -.05 - .02 * j, .03 - .02 * j, "leaf", .01))
        g += [ball(.12 * k, -.14, -.10, .1, "trunk") for k in (-1, 1)]; L_.append(group(g, x + b_, -.05, -1.3 + h))
    hm = group([slab([(x, -.62 * (1 - (x / 1.15) ** 2)) for x in [-1.15 + .1 * i for i in range(24)]] + [(x, -.62 * (1 - (x / 1.15) ** 2) + .10 + .07 * (1 - (x / 1.15) ** 2)) for x in [1.15 - .1 * i for i in range(24)]], -.45, .1, "ham", .02), tube([(-1.15, -.1, .05), (-1.62, -.05, .24)], .02, "cream"), tube([(1.15, -.1, .05), (1.66, -.05, .24)], .02, "cream")], 0, -.25, .2)
    def f(t):
        [loc(o, .22 * math.sin(t * .8 + i * 1.7), z=.035 * math.sin(t * 1.1 + i)) for i, o in enumerate(W)]; loc(fo_, .1 * math.sin(t * .7), z=.09 * math.sin(t * .9 - .6)); [rot(g, y=R(3.2 * math.sin(t * 1.0 + i * 1.4))) for i, g in enumerate(L_)]; rot(hm, R(7 * math.sin(t * 1.25)), y=R(1.0 * math.sin(t * 1.25 + .5))); cam(0, .5, mix(1.0, 1.05, ss(t, -.5, D + .5)), 1.1)
    return f
def cal(D, t1=.9, t2=1.9):    # both long weekends get circled by hand
    K.calendar.__globals__["rbox"] = lambda *a, **k: None if a[6] == "car" else rbox(*a, **k); K.word = lambda s, x, y, z, size, m="sand", **k: word(s, x, y + (.19 if s in ("15", "16", "17", "22", "23", "24") else 0), z, size, "ink" if s in ("15", "16", "17", "22", "23", "24") else m, **k); K.calendar(); K.word = word; M = F.M
    M["pen"] = mat("pen", "#00A86B", .45, coat=.3); cx = lambda c: -1.44 + .48 * c; cz = lambda r: -2.1 + 2.28 - .47 * r; P = []
    for r, t0, e in ((2, t1, .02), (3, t2, -.02)):
        q = [(cx(5) + (.70 + .025 * i / 60) * math.cos(a), 1.06, cz(r) + .085 + (.215 + .025 * i / 60) * math.sin(a) + e * math.cos(a)) for i in range(70) for a in (R(160 - 6.1 * i),)]; o, cu = pen(q, .026, "pen"); o.visible_shadow = False; P.append((cu, t0, q))
    mk = group([cyl(0, 0, .95, .13, 1.5, "pen", "z", .03), cyl(0, 0, .12, .075, .2, "ink", "z", .02), cyl(0, 0, 1.75, .135, .14, "ink", "z", .03)]); mk.rotation_euler = (R(38), R(32), 0); s = bpy.data.objects["sun"]
    def f(t):
        pos = Vector((3.2, .2, -1.2))
        for cu, t0, q in P: u = ss(t, t0, t0 + .62); cu.bevel_factor_end = put(u); 
        q1, q2 = P[0][2], P[1][2]; k1, k2 = ss(t, t1, t1 + .62), ss(t, t2, t2 + .62); at = lambda q, u: Vector(q[min(len(q) - 1, int(u * (len(q) - 1)))])
        if t < t1: pos = pos.lerp(at(q1, 0), out(t, t1 - .6, t1))
        elif t < t2: pos = at(q1, k1).lerp(at(q2, 0), ss(t, t1 + .62, t2)) if t > t1 + .62 else at(q1, k1)
        else: pos = at(q2, k2).lerp(pos, ss(t, t2 + .75, t2 + 1.3))
        mid = t1 + .62 < t < t2; loc(mk, pos[0], pos[1] - .03 - (.25 if mid else 0), pos[2]); cam(.10 * ss(t, .2, 1.6), mix(.68, .35, ss(t, .2, 1.6)), mix(1.0, 1.13, ss(t, .2, 1.6)))
    return f
def bootpack(D, T=(.1, .38, .66, .94, 1.2), shut=1.75):   # everything drops into the boot; the lid comes down and will not shut
    M = reset(); src = open(HERE + "/../v4/looks.py").read(); a = src.index("def boot():"); body = src[a:src.index("def calendar():")]; body = body.replace("M = reset(); ", "M = F.M; ").replace("    case(-.52,", "    I1 = case(-.52,").replace("; case(.42,", "; I2 = case(.42,").replace("; rbox(-.45, -.62, G + 1.82", "; I3 = rbox(-.45, -.62, G + 1.82").replace("; rbox(-.45, -.62, G + 2.17", "; I4 = rbox(-.45, -.62, G + 2.17").replace("    ball(.92,", "    I5 = ball(.92,").replace("; ball(.55, -.55", "; I6 = ball(.55, -.55").rstrip() + "\n    return [[I1], [I2], [I3, I4], [I5, I6], [h, h2, h3]], lid\n"
    ns = dict(K.__dict__); ns["F"] = F; exec(body, ns); I, lid = ns["boot"](); Z = [[o.location.z for o in g] for g in I]; r0 = lid.rotation_euler.x; sc = bpy.context.scene; cz = sc.camera.location.z; lens = sc.camera.data.lens
    def f(t):
        for g, z, t0 in zip(I, Z, T):
            for o, q in zip(g, z): loc(o, z=q + fall(t, t0, 5.0))
        k = (t - shut); u = 0 if k < 0 else math.sin(min(1, k / .34) * math.pi / 2) if k < .34 else 1 - out(k, .34, .62) + .10 * math.sin((k - .34) * 22) * math.exp(-(k - .34) * 6)
        rot(lid, x=r0 + R(34) * u); sc.camera.data.lens = put(lens * mix(1, 1.07, ss(t, 0, D)))
    return f
def oil(D, rise=(.9, 2.3)):   # the tip of the dipstick: the oil climbs to its place between the two marks
    src = open(HERE + "/../v4/looks.py").read(); a = src.index("def dip("); body = src[a:src.index("def coolant():")]; i = body.index("    slab([(x - .345, lv)"); j = body.index("    for i in range(1, 8)"); body = body[:i] + body[j:]; body = body.replace("    box(x - .78, -.05, zmin, .17, .12, zmax - zmin, \"car\", b=.04); cam()", "    bar = box(x - .78, -.05, zmin, .17, .12, zmax - zmin, \"car\", b=.04); return x, G, zmin, zmax, bar")
    ns = dict(K.__dict__); exec(body, ns); x, G, zmin, zmax, bar = ns["dip"](); top = mix(zmin, zmax, .72); n = 70
    me = bpy.data.meshes.new("o"); o = bpy.data.objects.new("o", me); low = [(x - .345, G + .49), (x - .21, G + .10), (x, G - .02), (x + .21, G + .10), (x + .345, G + .49)]; fin(o, "oilc"); dr = ball(x, .05, G - .12, .1, "oilc", (1, 1, 1.4))
    def f(t):
        u = ss(t, *rise); lv = put(mix(G + .62, top, u)); w = .05 * (1 - .6 * u) + .01; e = [(x + .345 - .69 * i / n, lv + w * math.sin(i * .135 + t * 5) * (1 - ss(t, rise[1], rise[1] + .6) * .6)) for i in range(n + 1)]; pts = low + e; put(t if t < rise[1] + .7 else 0); k = len(pts)
        v = [(px, -.035, pz) for px, pz in pts] + [(px, .16, pz) for px, pz in pts]; me.clear_geometry(); me.from_pydata(v, [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]); me.materials.append(F.M["oilc"]); me.update()
        bar.scale = (1, 1, max(.001, put(out(t, rise[1] - .2, rise[1] + .35)))); q = (t * .8) % 1; dr.scale = (q, q, 1.4 * q) if t < rise[0] else (1, 1, 1.4); loc(dr, z=G - .12); cam(.30, mix(.30, .50, ss(t, 0, D)), mix(1.16, 1.0, ss(t, .2, rise[1])))
    return f
ALL = {"party": party, "beach": beach, "cal": cal, "bootpack": bootpack, "oil": oil}
if __name__ == "__main__":
    n, D, od = A[0], float(A[1]), A[2]; fps = int(opt("--fps", 15)); os.makedirs(od, exist_ok=True); f = ALL[n](D); N = math.ceil(D * fps) + 1; at = opt("--at", None); i0, k = [int(q) for q in opt("--part", "0/1").split("/")]
    F.WPX, F.SPP = WPX, SPP; seen = {}; import shutil
    for i in ([float(q) * fps for q in at.split(",")] if at else range(i0, min(N, math.ceil(float(opt("--upto", 999)) * fps)), k)):
        p = f"{od}/{n}_{i/fps:05.2f}.jpg" if at else f"{od}/{i:04d}.jpg"
        if os.path.exists(p) and not at: continue
        F.KEY.clear(); f(i / fps); sc = F.setup(); sc.cycles.transparent_max_bounces = 12; sc.render.filepath = p; q = tuple(F.KEY)
        if q in seen and not at: shutil.copy(seen[q], p); continue
        bpy.ops.render.render(write_still=True); seen[q] = p
