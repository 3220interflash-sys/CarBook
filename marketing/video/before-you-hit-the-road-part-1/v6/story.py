"""The story scenes in the house style (clay sets, one hard sun), the look of the warning light reels.
<blender python> v6/story.py <scene> <seconds> <outdir> [--fps 15] [--w 720] [--s 6] [--t 2] [--part i/n] [--at t,t]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../v4")
from looks import *; import looks as K, timeline as TL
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
def bootpack(D, T=(.15, .55, .95, 1.35, 1.75), shut=2.75):   # everything drops into the boot; the lid comes down and will not shut
    M = reset(); src = open(HERE + "/../v4/looks.py").read(); a = src.index("def boot():"); body = src[a:src.index("def calendar():")]; body = body.replace("M = reset(); ", "M = F.M; ").replace("    case(-.52,", "    I1 = case(-.52,").replace("; case(.42,", "; I2 = case(.42,").replace("; rbox(-.45, -.62, G + 1.82", "; I3 = rbox(-.45, -.62, G + 1.82").replace("; rbox(-.45, -.62, G + 2.17", "; I4 = rbox(-.45, -.62, G + 2.17").replace("    ball(.92,", "    I5 = ball(.92,").replace("; ball(.55, -.55", "; I6 = ball(.55, -.55").rstrip() + "\n    return [[I1], [I2], [I3, I4], [I5, I6], [h, h2, h3]], lid\n"
    ns = dict(K.__dict__); ns["F"] = F; exec(body, ns); I, lid = ns["boot"](); Z = [[o.location.z for o in g] for g in I]; r0 = lid.rotation_euler.x; sc = bpy.context.scene; cz = sc.camera.location.z; lens = sc.camera.data.lens
    def f(t):
        for g, z, t0 in zip(I, Z, T):
            for o, q in zip(g, z): loc(o, z=q + fall(t, t0, 5.0))
        k = (t - shut); u = 0 if k < 0 else math.sin(min(1, k / .34) * math.pi / 2) if k < .34 else 1 - out(k, .34, .62) + .10 * math.sin((k - .34) * 22) * math.exp(-(k - .34) * 6)
        rot(lid, x=r0 + R(34) * u); sc.camera.data.lens = put(lens * mix(1, 1.07, ss(t, 0, D)))
    return f
def nye(D, last=2.9):   # New Year's Eve: fireworks over Colombo, and a string of red crackers going off from the bottom up
    M = reset(); q = {"nsky": "#27324A", "n1": "#3A4560", "n2": "#2C364D", "n3": "#1F2738", "ground": "#3B3A44", "rope": "#C9B48A", "crk": "#D0281C", "crk2": "#F0B429"}; [M.__setitem__(k, mat(k, v, .9, .2 if k in ("nsky", "ground") else .1)) for k, v in q.items()]; M["lit"] = mat("lit", "#FFC061", .6, emit=1.5); M["sign"] = mat("sign", "#FFD27A", .5, emit=1.6); wall("nsky"); s = Sun(-40, 46, .85, .30, (.72, .80, 1)); s.l.angle = R(4); s.w[0].default_value = (.60, .70, .95, 1)
    box(0, 3.3, -14, 30, .2, 13.4, "n1", b=0); lx = .15; [box(-5 + .62 * i, 3.1, -.8, .5 + .12 * rnd(i), .25, .55 + .95 * rnd(i, 2), "n1", b=.02) for i in range(17)]                       # far roofs
    for k, c, e in (("stem", "#2E8B57", .55), ("pet1", "#8E2A86", .55), ("pet2", "#C23E9C", .75), ("pet3", "#F07AC0", .95), ("cup", "#3FA36B", .7)): M[k] = mat(k, c, .55, emit=e)
    Y = 2.72; zb = 1.42      # a green stem, a cup, then a lotus bud of pink and purple petals, and the mast
    def petal(x0, z0, x1, z1, w, y, m, k=1.0):      # a pointed petal from its foot to its tip, fattest a third of the way up
        q = [(0, .30), (.16, .72), (.34, 1.0), (.55, .92), (.76, .56), (.92, .20), (1, 0)]; L_ = [(mix(x0, x1, u ** k) - w * v, mix(z0, z1, u)) for u, v in q]; R_ = [(mix(x0, x1, u ** k) + w * v, mix(z0, z1, u)) for u, v in q[:-1]]; return slab([(lx + p, z) for p, z in L_ + R_[::-1]], y, y + .07, m, .02)
    slab([(lx - .10, -.8), (lx + .10, -.8), (lx + .075, zb + .1), (lx - .075, zb + .1)], Y, Y + .2, "stem", .04)
    slab([(lx - .09, zb - .06), (lx + .09, zb - .06), (lx + .30, zb + .17), (lx - .30, zb + .17)], Y - .04, Y + .2, "cup", .03)
    for j, (d, h, w, m, k) in enumerate(((-.40, .80, .15, "pet1", .55), (.40, .80, .15, "pet1", .55), (-.13, 1.0, .17, "pet1", .9), (.13, 1.0, .17, "pet1", .9), (-.27, .90, .17, "pet2", .6), (.27, .90, .17, "pet2", .6), (-.13, .80, .15, "pet3", .8), (.13, .80, .15, "pet3", .8), (0, .92, .15, "pet2", 1), (0, .60, .15, "pet3", 1))): petal(d * .62, zb + .10, d, zb + .10 + h, w, Y - .05 - .035 * j, m, k)
    [box(lx - .24 + .08 * i, Y - .42, zb + .135, .045, .03, .035, "lit", b=0) for i in range(7)]; cyl(lx, Y + .05, zb + 1.24, .028, .7, "sign", "z", 0, 16); cyl(lx, Y + .05, zb + 1.02, .07, .25, "pet3", "z", .02, 20); ball(lx, Y + .05, zb + 1.60, .035, "crk")
    x = -3.4; i = 0
    while x < 3.6:
        w = .62 + .5 * rnd(i, 3); h = .62 + 1.0 * rnd(i, 4) * (.30 if abs(x + w / 2 - lx) < .62 else 1); box(x + w / 2, 2.2, -1.3, w, .5, h + .5, "n3" if i % 2 else "n2", b=.02)
        for a in range(int(w / .2)):
            for c in range(int(h / .26)):
                if rnd(i * 7 + a * 3 + c, 5) < .5: box(x + .14 + .2 * a, 1.93, -.72 + .26 * c, .08, .04, .13, "lit", b=0)
        x += w + .05; i += 1
    w_ = flat("T 2027", -1.22, 1.7, .62, 1.45, "sign", .06); [box(-1.28 + k * .45, 1.8, -.2, .04, .04, .85, "n3", b=0) for k in (-1, 1)]; box(0, -.2, -15.2, 30, 4, 14, "ground", b=.03)
    X0, Z1 = 1.28, 2.45; cyl(X0 + .75, -.4, Z1, .05, 2.9, "rope", "x"); n = 22; ST = (Z1 - .1 + .85) / n; C = []; BT = []; t_ = .25
    for k in range(n): BT.append(t_); t_ += (last - .25) / n * (.35 + 1.3 * rnd(k, 6))
    BT = [.25 + (b - .25) * (last - .25) / (BT[-1] - .25) for b in BT]; rope = box(X0, -.4, -.85, .025, .025, Z1 + .85, "rope", b=0, org=(0, 0, 0)); rope.location.z = Z1; rope.scale = (1, 1, -1)
    fl = bpy.data.lights.new("fl", "POINT"); fl.color = (1, .78, .45); fl.shadow_soft_size = .3; fo = bpy.data.objects.new("fl", fl); bpy.context.collection.objects.link(fo); M["hotw"] = mat("hotw", "#FFF0C0", .5, emit=6)
    for k in range(n):
        z = -.72 + ST * k; g = group([cyl(0, 0, -.19, .062, .36, "crk", "z", .012, 20), cyl(0, 0, -.36, .065, .05, "crk2", "z", .005, 20)]); g2 = group([cyl(0, 0, -.19, .062, .36, "crk", "z", .012, 20), cyl(0, 0, -.36, .065, .05, "crk2", "z", .005, 20)])
        for e, sd in ((g, -1), (g2, 1)): e.location = (X0, -.42, z + .1); e.rotation_euler = (0, R(sd * -(46 + 8 * rnd(k, 7))), R(8 * sd))
        a = [(6.283 * m / 8 + k) for m in range(8)]; st = [box(0, 0, 0, .05, .05, .42 + .2 * rnd(k * 9 + m), "hotw", b=0, ry=q_) for m, q_ in enumerate(a)] + [ball(0, 0, 0, .15, "hotw")]; sg = group(st, X0, -.75, z - .05); C.append((g, g2, sg, z))
    P = []
    for k in range(n):
        for m in range(5): o = box(0, 0, 0, .09, .05, .015, "crk" if m else "crk2", b=0); P.append((o, k, 1.5 * (rnd(k * 5 + m, 8) - .5), 1.2 * rnd(k * 5 + m, 9) + .2, rnd(k * 5 + m, 10), -1.2 - .9 * rnd(k * 5 + m, 11)))
    COL = (("fg", "#FFC24A"), ("fr", "#FF5A3C"), ("fm", "#39E59B"), ("fw", "#FFF3D6")); [M.__setitem__(k, mat(k, v, .5, emit=3.2)) for k, v in COL]; B = []
    for x, z, t0, c, r in ((-1.10, 2.10, -.28, "fg", 1.18), (.30, 2.25, .45, "fm", .92), (-1.35, 2.05, 1.05, "fr", 1.05), (-.05, 2.15, 1.60, "fg", 1.15), (-1.30, 2.20, 2.20, "fm", 1.0), (.05, 2.00, 2.60, "fr", .95)):
        B.append((t0, x, z, r, [(box(0, 0, 0, .035 if j else .03, .035, .20 if j else .12, c if j else "fw", b=0), 6.283 * m / k_ + j * .1, rr) for j, (k_, rr) in enumerate(((8, .36), (15, .68), (24, 1.0))) for m in range(k_)], [ball(0, 0, 0, .03, "fw")][0]))
    def f(t):
        live = 0; lz = 0
        for k, (g, g2, sg, z) in enumerate(C):
            u = t - BT[k]; on = u < 0; [setattr(e, "hide_render", not on) for e in (*g.children, *g2.children)]; v = 0 < u + .001 < .10; [setattr(e, "hide_render", not v) for e in sg.children]; sg.scale = (put(1.25 - 5 * max(0, u)) if v else 1,) * 3
            if v: live = 1 - u / .12; lz = z
        put(live); fl.energy = 190 * live; fo.location = (X0 - .2, -1.3, lz); low = next((z for k, (_, _, _, z) in enumerate(C) if t < BT[k]), Z1); rope.scale = (1, 1, -max(.001, (Z1 - low + .05) / (Z1 + .85)))
        for o, k, vx, vz, sp, y in P:
            u = t - BT[k]; z0 = C[k][3]; 
            if u < 0: o.hide_render = True; continue
            o.hide_render = False; z = z0 + vz * 2 * u - 3.4 * u * u; zl = -1.18; tl = (vz * 2 + math.sqrt(4 * vz * vz + 13.6 * (z0 - zl))) / 6.8; uu = min(u, tl); loc(o, X0 + vx * uu * 1.3, y, max(zl, z) if u < tl else zl); rot(o, R(400 * sp * uu) if u < tl else 0, R(300 * uu) if u < tl else 0, sp * 6)
        for t0, x, z, r, sp, tr in B:
            u = (t - t0) / 1.25; rise = -.5 < u < 0; tr.hide_render = not rise
            if rise: loc(tr, x, 3.45, mix(z, -.5, -u * 2))
            for o, a, rr in sp:
                o.hide_render = not 0 <= u < 1
                if 0 <= u < 1: e = 1 - (1 - u) ** 3; d = r * rr * (.10 + .90 * e); loc(o, x + d * math.sin(a), 3.45, z + d * math.cos(a) - .45 * u * u); rot(o, y=a); w = max(.02, 1 - max(0, u - .35) / .65); o.scale = (w, w, w * (1.5 - .9 * u))
        cam(0, mix(1.10, 1.0, ss(t, 0, D)), mix(1.06, 1.02, ss(t, 0, D)))
    return f
def go(D):   # at home, packed and ready: the green car outside the house
    M = reset(); [M.__setitem__(k, mat(k, v, .95, .25)) for k, v in {"sky": "#E9CFA6", "lawn": "#7F9A68", "drive": "#CDBBA3", "roof": "#A5402C", "hw": "#F0E4CF", "trim": "#FFF7E8", "door": "#7A4B2C", "pane": "#4C6B72", "leaf": "#2F6B45", "trunk": "#7A5A3C"}.items()]; wall("sky"); s = Sun(-50, 36, 4.3, .34, (1, .93, .80)); G = -1.2
    box(0, 0, -14, 30, 7.5, 14 + G, "drive", b=.03); box(0, 2.0, G, 30, 3, .07, "lawn", b=.02); hx = -.1; box(hx, 2.1, G, 3.3, 1.0, 1.75, "hw", b=.02); slab([(hx - 1.95, G + 1.68), (hx + 1.95, G + 1.68), (hx + 1.25, G + 2.75), (hx - 1.25, G + 2.75)], 1.35, 2.7, "roof", .03); [box(hx, 1.33 - .0, G + 1.72 + .17 * i, 3.75 - .24 * i, .05, .03, "door", b=0) for i in range(6)]
    for x in (-1.05, .95): box(hx + x, 1.58, G + .62, .74, .08, .68, "trim", b=.02); box(hx + x, 1.53, G + .68, .60, .08, .56, "pane", b=0); box(hx + x, 1.48, G + .68, .035, .05, .56, "trim", b=0)
    box(hx - .02, 1.58, G, .60, .08, 1.22, "trim", b=.02); box(hx - .02, 1.53, G, .48, .08, 1.14, "door", b=.01); ball(hx + .14, 1.46, G + .55, .035, "tuk")
    L_ = []
    for x, h, b_ in ((-2.05, 2.9, .2), (2.15, 2.4, -.18)):
        tube([(x, 1.1, G), (x + b_ * .3, 1.1, G + h * .5), (x + b_, 1.1, G + h)], .07, "trunk"); g = []
        for j in range(7): a = R((-34, -4, 24, 62, 118, 156, 184)[j]); a = R(214) if j == 6 else a; cx, cz = math.cos(a), math.sin(a); wd = .06 * abs(cz) ** 2; g.append(slab([(0, 0), (cx * .48 - wd, cz * .42 + .17), (cx * .9, cz * .62 - .10), (cx * .5 + wd, cz * .38 + .02)], -.02 * j, .06 - .02 * j, "leaf", .01))
        L_.append(group(g, x + b_, 1.05, G + h))
    for x, r in ((-1.55, .26), (1.72, .30), (1.3, .2)): ball(x, 1.35, G + r * .7, r, "leaf")
    g, ws, o = vehicle("car", 3.15); g.location = (.05, -.6, G + .02)
    def f(t): [rot(q, y=R(2.5 * math.sin(t * 1.1 + i))) for i, q in enumerate(L_)]; k = max(0, t - .5); rot(g, y=R(.9 * math.sin(k * 15) * math.exp(-k * 3.2))); loc(g, z=G + .02 + .05 * abs(math.sin(k * 7.5)) * math.exp(-k * 3.0)); cam(0, .68, mix(1.08, 1.16, ss(t, 0, D)), 1.1)
    return f
def body_of(name, nxt): src = open(HERE + "/../v4/looks.py").read(); a = src.index("def " + name + "("); return src[a:src.index("def " + nxt + "(", a)].rstrip()
def built(body, name, *a): ns = dict(K.__dict__); exec(body, ns); return ns[name](*a)
def press(D, hit=3.9):   # first too low, the needle hanging in the red; then it is put right and climbs to the green
    b = body_of("pressure", "tread").replace('    box(gx, -.79, gz, .05, .03, .5, "red", b=.01, ry=R(90 - 76));', '    ring(gx, -.76, gz, .47, .58, "red", .02, 150, 215, b=0); nd = box(gx, -.79, gz, .05, .03, .5, "ink", b=.01, ry=0);') + "\n    return nd\n"; nd = built(b, "pressure")
    def f(t): a = -125 + 42 * out(t, .5, 1.3) + 4 * math.sin(t * 5) * (t > 1.2) * (1 - ss(t, hit - .2, hit)); u = out(t, hit, hit + .9); rot(nd, y=R(mix(a, 14, u) + 7 * math.sin((t - hit) * 13) * math.exp(-max(0, t - hit - .35) * 4) * (t > hit + .35))); cam(.05 * ss(t, 0, D), .68, mix(1.0, 1.08, ss(t, 0, D)))
    return f
def tint(m, u, c0, c1, e0=0, e1=0): i = F.M[m].node_tree.nodes["Principled BSDF"].inputs; u = put(round(u, 3)); c = [mix(a, b, u) for a, b in zip(F.lin(c0), F.lin(c1))] + [1]; i["Base Color"].default_value = c; i["Emission Color"].default_value = c; i["Emission Strength"].default_value = mix(e0, e1, u)
def real_tyre(S=2.0, N=42):   # a whole tyre: four ribs of tread blocks, three deep grooves with wear bars in them, side walls and a wheel. A shape key wears it down to the bars
    R0, h, hb, GC, gw = 1.0, .085, .030, (-.20, 0, .20), .036; e = .0025; W = [-.40]
    for g_ in GC: W += [g_ - gw - e, g_ - gw + e, g_, g_ + gw - e, g_ + gw + e, (g_ + .10) if g_ < .2 else .30]
    W[-1:] = [.30, .40]; W = sorted(set([-.30] + W)); rib = lambda w: 0 if w < GC[0] else 1 if w < GC[1] else 2 if w < GC[2] else 3
    ing = lambda w: any(abs(w - g_) < gw for g_ in GC); base = lambda w: R0 - h - .045 * (w / .40) ** 4; SL = (0, .02, .15, .17, .45, .73); rows = [(p, q) for p in range(N) for q in SL]
    side = [(.425, -.035), (.445, -.085), (.462, -.15), (.465, -.20), (.452, -.235), (.455, -.245), (.452, -.255), (.44, -.30), (.41, -.345), (.37, -.37)]       # width, radius under the tread
    V, V2, cols = [], [], [(-w, r_, 1) for w, r_ in side[::-1]] + [(w, 0, 0) for w in W] + [(w, r_, 1) for w, r_ in side]; nc = len(cols)
    for p, q in rows:
        for w, dr, k in cols:
            if k: r1 = r2 = R0 - .045 + dr; sh = .5 * .40 / .2
            else:
                slot = .01 < q < .16 and not ing(w); dp = 1 if rib(w) in (0, 3) else .55; bar = p % 7 == 3 and q >= .15; t_ = (hb if bar else 0) if ing(w) else h * (1 - dp) if slot else h; r1 = base(w) + t_; r2 = base(w) + min(t_, hb); sh = .5 * abs(w) / .2
            an = 2 * math.pi * (p + q + sh) / N; [L_.append((w * S, -r_ * S * math.sin(an), r_ * S * math.cos(an))) for L_, r_ in ((V, r1), (V2, r2))]
    n = len(rows); Q = [(i * nc + j, i * nc + j + 1, ((i + 1) % n) * nc + j + 1, ((i + 1) % n) * nc + j) for i in range(n) for j in range(nc - 1)]; me = bpy.data.meshes.new("ty"); me.from_pydata(V, [], Q); me.update(); o = fin(bpy.data.objects.new("ty", me), "rub"); me.materials.append(F.M["bar"])
    for i, p_ in enumerate(me.polygons):
        r_, c = divmod(i, nc - 1); w = (cols[c][0] + cols[c + 1][0]) / 2; p_.use_smooth = bool(cols[c][2] or cols[c + 1][2]); p_.material_index = 1 if not (cols[c][2] or cols[c + 1][2]) and ing(w) and rows[r_][0] % 7 == 3 and rows[r_][1] >= .15 else 0
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o.shape_key_add(name="new"); k = o.shape_key_add(name="worn"); [setattr(k.data[i], "co", v) for i, v in enumerate(V2)]
    F.M["arm"] = mat("arm", "#C6C1B8", .32, metal=.4); c_ = .60; rm = [ring(0, .0, 0, .55 * S, .64 * S, "arm", .5, b=.03), cyl(0, .30, 0, .60 * S, .1, "panel", b=0), cyl(0, .06, 0, .15 * S, .22, "arm", b=.03)]
    for i in range(5): q = R(90 + 72 * i); rm += [box(.34 * S * math.cos(q) + d * math.sin(q), .08, .34 * S * math.sin(q) - d * math.cos(q), .47 * S, .14, .15, "arm", ry=-q, org=(0, 0, -.075), b=.03) for d in (-.13, .13)] + [cyl(.085 * S * math.cos(q + .6), -.06, .085 * S * math.sin(q + .6), .04, .04, "ink", v=6, b=0)]
    wh = group(rm, .39 * S, 0, 0); wh.rotation_euler = (0, 0, R(90)); spin = group([o, wh]); return spin, group([spin]), k, (GC, gw, base, h)
def grooves(D, dry=3.4, worn=4.5):   # a tyre rolling in the rain, its grooves carrying the water off; then it stops, and wears down to its bars
    M = reset(); M["rub"] = mat("rub", "#2D2A28", .72); M["bar"] = mat("bar", "#4A4541", .6); M["water"] = mat("water", "#4FA9D0", .10, coat=1, emit=.12); M["wet"] = mat("wet", "#4A4D50", .18, coat=1); wall(); Sun(-46, 40, 5.0, .34); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "mint"); G = -2.12; S = 2.0; box(0, 0, -14, 30, 7, 14 + G - .03, "road", b=.03); box(0, 0, G - .05, 30, 6.96, .05, "wet", b=.01)
    spin, yaw, key, (GC, gw, base, h) = real_tyre(S); yaw.location = (-.28, .6, G + S - .03); yaw.rotation_euler = (0, 0, R(-36)); STR = []
    for g_ in GC:      # water held in each groove where the tyre meets the road
        L_ = []; n = 30
        for i in range(n + 1): a = math.pi - .05 - 1.35 * i / n; f_ = (1 - (i / n) ** 3); r_ = (base(g_) + h * .78 * f_) * S; L_ += [((g_ + s_ * gw * .96) * S, -r_ * math.sin(a), r_ * math.cos(a)) for s_ in (-1, 1)]
        me = bpy.data.meshes.new("w"); me.from_pydata(L_, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); me.update(); STR.append(fin(bpy.data.objects.new("w", me), "water"))
    hold = group(STR); hold.parent = yaw; SP = [(ball(0, 0, 0, .05 + .035 * rnd(i, 3), "water", (1, 1, 1.25)), rnd(i), rnd(i, 2), rnd(i, 4), rnd(i, 5)) for i in range(54)]; RN = [(cyl(0, 0, 0, .013, .34, "water", "z", 0, 8), rnd(i, 6), rnd(i, 7), rnd(i, 8)) for i in range(46)]; cy, sy = math.cos(R(-36)), math.sin(R(-36))
    RG = [ring(0, 0, 0, .96, 1.0, "water", .02, b=0) for _ in range(7)]; [setattr(r_, "rotation_euler", (R(90), 0, 0)) for r_ in RG]
    def f(t):
        w0 = 2.6; T0 = dry + .1; a = w0 * min(t, T0 - .8) + (w0 * .8 / 2 * (1 - (1 - min(1, max(0, (t - T0 + .8) / .8))) ** 2)); end = w0 * (T0 - .8) + w0 * .4; ph = 2 * math.pi / 6; rot(spin, x=a + (R(66) - end % ph) * ss(t, 0, T0)); wet = ss(t, .1, .7) * (1 - ss(t, dry - .5, dry + .2)); hold.scale = (1, 1, 1); put(wet)
        for o in STR: o.hide_render = wet < .25
        for o, p, q, s_, v in SP:      # thrown out from under the tyre, to both sides and ahead
            per = .55 + .25 * s_; u = ((t + p * per) % per) / per; on = .35 < t < dry - .15; o.hide_render = not on
            if on: k = -1 if q < .5 else 1; wx = k * (.55 + 1.5 * v * u); wy = -.55 - (.3 + 1.3 * s_) * u; X_, Y_ = wx * cy - wy * sy, wx * sy + wy * cy; loc(o, -.28 + X_, .6 + Y_, G + .04 + (.9 + 1.5 * s_) * 4 * u * (1 - u) * .62)
        for o, p, q, v in RN:
            u = (t * 1.9 + p) % 1; on = t < dry - .2 - .5 * v; o.hide_render = not on
            if on: loc(o, -2.9 + 5.8 * q + .10 * u, -1.6 + 3.2 * v, mix(4.6, G + .15, u))
        for i, o in enumerate(RG):
            per = .8; u = ((t + i * .117) % per) / per; n_ = int((t + i * .117) / per); on = t < dry - .1; o.hide_render = not on
            if on: loc(o, -2.5 + 5 * rnd(n_ * 7 + i, 12), -2.2 + 1.2 * rnd(n_ * 7 + i, 13), G + .015); q = put(.05 + .32 * u); o.scale = (q, q, .3 * (1 - u) + .01)
        w = ss(t, worn, worn + 1.3); key.value = put(w); yaw.location.z = G + S - .03 - (h - .030) * S * w; tint("bar", out(t, worn + .7, worn + 1.2), "#4A4541", "#F28C1A", 0, .9); z_ = ss(t, dry, worn + .5); cam(mix(0, -.42, z_), mix(.62, .58, z_), mix(.95, 1.38, z_) * (1 + .02 * t / D))
    return f
def engine(D, low=3.4):   # what the oil is for: everything in here slides on it; too little, and it runs hot and seizes
    b = body_of("cutaway", "dip"); i = b.index("    dx = 1.98;"); b = b[:i]; b = b.replace("half([(-1.62, .58), (-1.31, .18), (1.01, .18), (1.32, .58)], -.42, 2.4, \"oilc\", .02)", "pan = half([(-1.62, .58), (-1.31, .18), (1.01, .18), (1.32, .58)], -.42, 2.4, \"oilc\", .02)").replace('M["oilc"] = mat("oilc", "#9A5206", .12, coat=1)', 'M["oilc"] = mat("oilc", "#C77A14", .12, coat=1); M["pst"] = mat("pst", "#B9B4AC", .35); PP = []')
    i = b.index("    for x, u in ((-.95"); j = b.index("    box(-.15, .42"); b = b[:i] + '''    for x, ph in ((-.95, 0), (.0, math.pi), (.90, 0)):
        [box(x + s * .41, .2, G + 1.95, .05, .5, 1.45, "alu", b=.01) for s in (-1, 1)]; z = G + 2.52; cz = G + 1.28; k = [rbox(x, .2, z, .74, .5, .46, "pst", .04)] + [box(x, -.065, z + .3 + .07 * i, .75, .02, .025, "ink", b=0) for i in range(2)] + [slab([(x - .1, cz), (x + .1, cz), (x + .07, z + .15), (x - .07, z + .15)], .05, .2, "pst", .01), cyl(x, .1, cz, .2, .2, "pst", b=.02)]; w = rbox(x, .35, G + 1.0, .42, .2, .62, "alu", .08); PP.append((group(k), group([w]), ph))
''' + b[j:] + "    return PP, pan, G\n"; PP, pan, G = built(b, "cutaway"); F.M["film"] = mat("film", "#F0A52A", .1, coat=1, emit=.35); BD = [ball(0, 0, 0, .05, "film", (1, 1, 1.5)) for _ in range(18)]; ph0 = 0
    def f(t):
        a = 7.5 * min(t, low + .4) + (7.5 * 1.1 * (1 - math.exp(-max(0, t - low - .4) / 1.1))); hot = ss(t, low + .2, low + 1.8); jit = .012 * math.sin(t * 61) * hot * (t < low + 2.6)
        for g, w, p in PP: z = .25 * math.cos(a + p); loc(g, z=z + jit); loc(w, z=-.18 * math.cos(a + p))
        tint("pst", hot, "#B9B4AC", "#D8331C", 0, .9); k = put(mix(1, .16, ss(t, low - .2, low + 1.0))); pan.scale = (1, 1, k); loc(pan, z=(G + .18) * (1 - k))
        for i, o in enumerate(BD):      # oil thrown up onto the moving parts and running back
            u = (t * .9 + rnd(i)) % 1; x = (-.95, 0, .90)[i % 3] + (-.34 if i % 2 else .34) * (.9 + .15 * rnd(i, 4)); o.hide_render = t > low + .1 + .5 * rnd(i, 5); loc(o, x, -.16, mix(G + .6, G + 2.1 + .5 * rnd(i, 6), math.sin(math.pi * u) ** .8))
        cam(-.15, mix(.62, .45, ss(t, 0, D)), mix(1.04, 1.14, ss(t, 0, D)))
    return f
def flow_(K_, t):   # a smooth path through timed points that never overshoots
    if t <= K_[0][0]: return K_[0][1]
    if t >= K_[-1][0]: return K_[-1][1]
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(K_, K_[1:])]; m = [0] + [0 if p * q <= 0 else 2 * p * q / (p + q) for p, q in zip(d, d[1:])] + [0]; i = max(k for k in range(len(K_) - 1) if t >= K_[k][0]); (a, p), (b, q) = K_[i], K_[i + 1]; l = b - a; u = (t - a) / l
    return (2 * u ** 3 - 3 * u * u + 1) * p + (u ** 3 - 2 * u * u + u) * l * m[i] + (3 * u * u - 2 * u ** 3) * q + (u ** 3 - u * u) * l * m[i + 1]
def wipe(D, T=(.6, 2.05, 2.45, 3.5, 4.0, 5.1)):   # out, wipe, all the way back in, out again, and only then look
    b = body_of("dip", "coolant"); i = b.index("    slab([(x - .345, lv)"); j = b.index("    for i in range(1, 8)"); k = b.index("    for z, w in ((zmin"); b = b[:i] + b[j:k] + "    return x, G, zmin, zmax\n"; x, G, zmin, zmax = built(thin(b), "dip"); M = F.M; M["eng"] = mat("eng", "#3A3531", .6, .1); M["tb"] = mat("tb", "#8E8880", .4, metal=.4)
    for z in (zmin, zmax): box(x, -.05, z, .35, .03, .04, "ink", b=0)
    parts = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and abs(o.location.y) < 2 and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in ("blade", "tuk", "ink")]
    me = bpy.data.meshes.new("o"); ol = bpy.data.objects.new("o", me); tip = [(x - .17, G + .49), (x - .11, G + .10), (x, G - .02), (x + .11, G + .10), (x + .17, G + .49)]; fin(ol, "oilc"); g = group(parts + [ol]); TZ = -2.72; n = 40
    cyl(x, .07, TZ - 1.6, .30, 3.2, "tb", "z", .03); cyl(x, .07, TZ - .06, .38, .2, "tb", "z", .03); cyl(x, .07, TZ + .045, .26, .02, "ink", "z", 0); rbox(0, 1.1, TZ - 5, 9, 2.4, 4.3, "eng", .12); [rbox(-2.4 + 1.6 * q, .2, TZ - 1.05, .5, .3, .28, "eng", .05) for q in range(4)]
    M["towel"] = mat("towel", "#F7F2E8", .95); cw, ch, nx, nz_ = 1.55, .98, 64, 40; GR = [(c_ / nx - .5, r_ / nz_ - .5) for r_ in range(nz_ + 1) for c_ in range(nx + 1)]; Q = [(r_ * (nx + 1) + c_, r_ * (nx + 1) + c_ + 1, (r_ + 1) * (nx + 1) + c_ + 1, (r_ + 1) * (nx + 1) + c_) for r_ in range(nz_) for c_ in range(nx)]
    mc = bpy.data.meshes.new("cl"); mc.from_pydata([(u_, 0, w_) for u_, w_ in GR], [], Q); mc.update(); co = fin(bpy.data.objects.new("cl", mc), "towel"); [setattr(p_, "use_smooth", True) for p_ in mc.polygons]; sd = co.modifiers.new("s", "SOLIDIFY"); sd.thickness = .035; sd.offset = 1
    t1, t2, t3, t4, t5, t6 = T; top, bot = .24, -3.45; z0, z1 = zmax + .62 + top, G - .42 + top; KX = [(-.35, x + 3.9), (t1, x), (t2, x), (t2 + .75, x + 4.0)]; KZ = [(-.35, z0 + .55), (t1, z0), (t2, z1), (t2 + .75, z1 - .10)]; KY = [(0, -.10), (t2 - .45, -.10), (t2 - .05, -.62), (t2 + 1, -.62)]
    def f(t):
        z = mix(mix(top, bot, ss(t, t3, t4)), top, ss(t, t5, t6)); loc(g, z=z); cx, cy, cz = (flow_(k_, t) for k_ in (KX, KY, KZ)); co.hide_render = t > t2 + .8
        if not co.hide_render:      # soft cloth: the loose ends trail behind the hand-hold, the folds drift
            vx, vz = ((flow_(k_, t - .03) - flow_(k_, t - .11)) / .08 for k_ in (KX, KZ)); put(t); grip = ss(t, t1 - .35, t1) * (1 - ss(t, t2 - .05, t2 + .35))
            for v_, (u_, w_) in zip(mc.vertices, GR):
                e_ = abs(2 * u_) ** 1.6; fx_ = u_ * cw * (1 - .13 * grip * (.5 - w_)); v_.co = (cx + fx_ - .035 * vx * (.5 - w_), cy - .10 - .10 * math.exp(-(fx_ / .24) ** 2) * grip - .045 * math.sin(u_ * 17 + w_ * 2.4 + .9 * math.sin(t * 2.1)) * (.35 + .65 * e_) - .018 * math.sin(w_ * 8 + u_ * 4 + t * 1.7), cz + w_ * ch * (1 - .05 * grip * (1 - e_)) - .085 * vz * e_ - .13 * e_ + .035 * math.sin(u_ * 7 + .6 + t * 1.3))
            mc.update()
        if t < t4: lv = min(zmax + .30, cz - top + .1); w = .05
        else: lv = mix(zmin, zmax, .72); w = .012
        put(lv); vis = lv > G + .55; ol.hide_render = not vis
        if vis:
            e = [(x + .17 - .34 * q / n, lv + w * (math.sin(q * .32) + .6 * math.sin(q * .8 + 1))) for q in range(n + 1)]; pts = tip + e; k_ = len(pts); v = [(px, -.035, pz) for px, pz in pts] + [(px, .16, pz) for px, pz in pts]; me.clear_geometry(); me.from_pydata(v, [], [tuple(range(k_)), tuple(range(2 * k_ - 1, k_ - 1, -1))] + [(q, k_ + q, k_ + (q + 1) % k_, (q + 1) % k_) for q in range(k_)]); me.materials.append(M["oilc"]); me.update()
        cam(0, .55, mix(1.0, 1.04, ss(t, 0, D)))
    return f
def hue(D):   # the oil changes colour; what that means is for another video
    f0 = oil(D + 9, rise=(-3, -2), low=99); C = ("#D08A1E", "#9A560A", "#4A2606", "#1D120B")
    def f(t): f0(t + 1); u = 3 * ss(t, .3, 2.9); k = min(2, int(u)); tint("oilc", u - k, C[k], C[k + 1]); cam(.30, .50, mix(1.02, 1.08, ss(t, 0, D)))
    return f
def heat(D, low=3.7):   # the coolant goes round: hot out of the engine, cooled at the front of the car, back again
    M = reset(); M["eng"] = mat("eng", "#A9A39A", .5); M["rad"] = mat("rad", "#3A3531", .6, .1); M["fin"] = mat("fin", "#8E8880", .4, metal=.4); M["hose"] = mat("hose", "#2B2825", .5); M["hotb"] = mat("hotb", "#FF7A2E", .3, emit=1.0); M["colb"] = mat("colb", "#19C98A", .3, emit=.7); M["pl"] = mat("pl", "#2B2825", .6, .06); wall(); Sun(-50, 38, 4.7, .30); slab([(3.7, 7), (7, 7), (7, -7), (0, -7)], 3.92, 3.98, "mint"); G = -2.2; box(0, 0, -14, 30, 8, 14 + G, "sand", b=.03)
    ex = -1.05; rbox(ex, .9, G, 1.95, 1.7, .55, "pl", .10); rbox(ex, .9, G + .5, 2.15, 1.8, 1.9, "eng", .10); rbox(ex, .9, G + 2.36, 1.95, 1.6, .5, "pl", .12); [rbox(ex - .66 + .44 * i, -.03, G + .75, .26, .12, 1.35, "eng", .05) for i in range(4)]; [cyl(ex - .66 + .44 * i, .5, G + 2.92, .09, .2, "fin", "z", .02, 24) for i in range(4)]
    rx = 1.62; rbox(rx, .8, G + .15, 1.25, .5, 2.9, "rad", .08); [box(rx, .53, G + .50 + .135 * i, 1.02, .04, .05, "fin", b=0) for i in range(17)]; rbox(rx, .8, G + 2.95, 1.35, .6, .28, "pl", .08); rbox(rx, .8, G + .02, 1.35, .6, .28, "pl", .08)
    HT = [(ex + .55, -.1, G + 2.05), (ex + 1.05, -.45, G + 2.75), (.75, -.5, G + 3.45), (rx - .1, -.2, G + 3.35), (rx + .05, .3, G + 3.05)]; HB_ = [(rx - .1, .3, G + .22), (rx - .55, -.35, G + .30), (.45, -.5, G + .55), (ex + 1.05, -.35, G + .75), (ex + .62, -.05, G + .85)]
    for P in (HT, HB_): tube([(x, y + .12, z) for x, y, z in P], .17, "hose")
    def along(P, u): u = max(0, min(.9999, u)) * (len(P) - 1); k = int(u); q = u - k; a = [P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]]; return [.5 * (2 * a[1][c] + (a[2][c] - a[0][c]) * q + (2 * a[0][c] - 5 * a[1][c] + 4 * a[2][c] - a[3][c]) * q * q + (3 * a[1][c] - a[0][c] - 3 * a[2][c] + a[3][c]) * q ** 3) for c in range(3)]
    BD = [(ball(0, 0, 0, .105, m), P, i / 6) for P, m in ((HT, "hotb"), (HB_, "colb")) for i in range(6)]
    def f(t):
        h = ss(t, low + .3, low + 2.0); tint("eng", h, "#A9A39A", "#E0371A", 0, .8); run = .55 * min(t, low) + .55 * .6 * (1 - math.exp(-max(0, t - low) / .6))
        for i, (o, P, p) in enumerate(BD): u = (run + p) % 1; x, y, z = along(P, u); gone = ss(t, low + .15 * (i % 6) * .8, low + .5 + .15 * (i % 6) * .8); s_ = put(max(.001, min(1, u * 9, (1 - u) * 9) * (1 - gone))); loc(o, x, y - .08, z); o.scale = (s_,) * 3; o.hide_render = s_ < .02
        cam(.12, mix(.72, .62, ss(t, 0, D)), mix(.90, .95, ss(t, 0, D)))
    return f
def hood(D, a=.35, b=1.35):   # the bonnet lifts off the engine
    K.bay("all"); h = [o for o in bpy.data.objects if o.type == "EMPTY" and abs(o.location.y - 2.36) < .01][0]; rod = [o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x - 1.86) < .01 and abs(o.location.y - .3) < .01][0]; sc = bpy.context.scene; c0 = sc.camera.data.lens; st = [o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x + .33) < .04 and o.location.z > .1]
    def f(t): u = ss(t, a, b); k = max(0, t - b); rot(h, x=R(mix(88.5, -14, u) + 1.8 * math.sin(k * 16) * math.exp(-k * 6))); rod.hide_render = u < .98; [setattr(o, "hide_render", u < .10) for o in st]; sc.camera.data.lens = put(c0 * mix(.97, 1.10, ss(t, 0, D)))
    return f
def thin(b):
    for p, q in (("x - .33", "x - .16"), ("x + .33", "x + .16"), ("(x - .2, G + .12)", "(x - .10, G + .12)"), ("(x + .2, G + .12)", "(x + .10, G + .12)"), ("rbox(x, .07, 1.2, .5, .36, .42", "rbox(x, .07, 1.24, .34, .30, .36"), ("ring(x, -.06, 1.92, .22, .42, \"tuk\", .26, b=.07)", "ring(x, -.03, 1.84, .18, .31, \"tuk\", .20, b=.05)"), ("z, .03, .03, \"ink\", b=0, v=20) for dx in (-.11, .11)", "z, .018, .03, \"ink\", b=0, v=20) for dx in (-.055, .055)"), ("box(x, -.05, z, .68", "box(x, -.05, z, .35"), ("box(x + .78, -.02, z, .7", "box(x + .64, -.02, z, .8"), ("x + 1.62", "x + 1.56"), ("box(x - .78", "box(x - .50")): b = b.replace(p, q)
    return b
def oil(D, rise=(.5, 1.7), low=4.1):   # the tip of the dipstick: the oil climbs to its place between the marks; later, what too little looks like
    b = body_of("dip", "coolant"); i = b.index("    slab([(x - .345, lv)"); j = b.index("    for i in range(1, 8)"); b = b[:i] + b[j:]; b = b.replace('    box(x - .78, -.05, zmin, .17, .12, zmax - zmin, "car", b=.04); cam()', '    bar = box(x - .78, -.05, zmin, .17, .12, zmax - zmin, "car", b=.04); return x, G, zmin, zmax, bar')
    x, G, zmin, zmax, bar = built(thin(b), "dip"); top = mix(zmin, zmax, .72); lo = zmin - .30; n = 70; F.M["warn"] = mat("warn", "#E07A12", .5, emit=.25); wb = box(x - .50, -.05, zmin - .12, .17, .12, .62, "warn", b=.04, org=(0, 0, -.62))
    me = bpy.data.meshes.new("o"); o = bpy.data.objects.new("o", me); tip = [(x - .17, G + .49), (x - .11, G + .10), (x, G - .02), (x + .11, G + .10), (x + .17, G + .49)]; fin(o, "oilc"); dr = ball(x, .05, G - .09, .07, "oilc", (1, 1, 1.4))
    def f(t):
        u = ss(t, *rise); d = ss(t, low, low + .8); lv = put(mix(mix(G + .62, top, u), lo, d)); mv = max((1 - ss(t, rise[1], rise[1] + .6)) if t < low else 0, math.sin(math.pi * d)); w = .012 + .045 * mv; e = [(x + .17 - .34 * i / n, lv + w * math.sin(i * .135 + t * 5) * max(.0, mv)) for i in range(n + 1)]; pts = tip + e; put(t if mv > .01 else 0); k = len(pts)
        v = [(px, -.035, pz) for px, pz in pts] + [(px, .16, pz) for px, pz in pts]; me.clear_geometry(); me.from_pydata(v, [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]); me.materials.append(F.M["oilc"]); me.update()
        bar.scale = (1, 1, max(.001, put(out(t, rise[1] - .2, rise[1] + .35) * (1 - ss(t, low, low + .35))))); wb.scale = (1, 1, max(.001, put(out(t, low + .55, low + 1.0)))); loc(dr, z=G - .09); cam(.30, mix(.30, .50, ss(t, 0, rise[1])), mix(1.16, 1.0, ss(t, .1, rise[1])) * mix(1, 1.06, ss(t, low, D)))
    return f
def cut(D):   # where the stick goes: the light runs down it into the oil
    K.cutaway(); F.M["run"] = mat("run", "#DFFFF0", .4, emit=3.5); tr = [ball(0, 0, 0, .085, "run") for _ in range(1)]; G = -2.35; dx = 1.98; P = [Vector(p) for p in ((dx, -.80, G + 3.95), (dx, -.80, G + 2.6), (1.2, -.78, G + 1.35), (.72, -.76, G + .62), (.60, -.74, G + .30))]
    def f(t):
        u = ((t - .5) / 1.3) % 1.25; on = t > .5 and u < 1; tr[0].hide_render = not on; u = min(1, u); u = u * u * (3 - 2 * u); k = min(3, int(u * 4)); q = u * 4 - k; a = [P[max(0, k - 1)], P[k], P[k + 1], P[min(4, k + 2)]]; p = .5 * (2 * a[1] + (a[2] - a[0]) * q + (2 * a[0] - 5 * a[1] + 4 * a[2] - a[3]) * q * q + (3 * a[1] - a[0] - 3 * a[2] + a[3]) * q ** 3); loc(tr[0], *p); cam(.1 * ss(t, 0, D), mix(.72, .50, ss(t, 0, D)), mix(1.0, 1.10, ss(t, 0, D)))
    return f
def away(D):   # off at last, bags on the roof
    b = body_of("hills", "xx") if False else None; src = open(HERE + "/../v4/looks.py").read(); i = src.index("def hills():"); b = src[i:src.index("LOOKS = {")].rstrip() + "\n    return g, ws, h\n"; g, ws, h = built(b, "hills"); sc = bpy.context.scene
    def f(t): u = min(1, t / D); x = -3.9 + 4.1 * (1 - (1 - u) ** 1.7); loc(g, x, z=h(x) + .02 + .012 * math.sin(t * 17)); rot(g, y=R(-5.7 + .5 * math.sin(t * 9))); [rot(q, y=x / g["r"]) for q in ws]; cam(mix(-.25, .15, ss(t, 0, D)), .68, mix(1.05, 1.0, ss(t, 0, D)), 1.0)
    return f
def save(D):   # four signs on a cream wall, nothing else
    M = reset(); wall(); s = Sun(-58, 36); la = []
    for i, k in enumerate(("tpms", "tyre", "oil", "temp")):
        z = 1.42 - 1.18 * i; m = Lamp("mint", "#B9AA98", .35); la.append((m, .45 + .28 * i)); x = -1.42
        if k == "tyre": [ring(x, 3.88, z, a, b_, m, .08, b=.01) for a, b_ in ((.27, .40), (.0, .09))]; [box(x + .18 * math.cos(R(90 + 72 * j)), 3.92, z + .18 * math.sin(R(90 + 72 * j)), .22, .06, .055, m, ry=-R(90 + 72 * j), org=(0, 0, -.027), b=0) for j in range(5)]; continue
        q = {"tpms": .78, "oil": .95, "temp": .80}[k]; flat(k, x, 3.95, z - .5 * q * SH[k]["h"], q, m, .08, 0, .008)
    sh = Shade(s, 118)
    def f(t): [m.set(out(t, t0, t0 + .25)) for m, t0 in la]; dawn(sh, t, 0, D, -6, 9); cam(0, .1, 1, .1)
    return f
def cover(D):   # the packed boot with room for the cover's words and footer
    f0 = bootpack(5.9)
    def f(t): f0(TL.warp("bootpack", 3.467)); c = bpy.context.scene.camera.data; c.lens = put(c.lens * .86); c.shift_y = put(c.shift_y - .057)
    return f
ALL = {"cover": cover, "grooves": grooves, "engine": engine, "wipe": wipe, "hue": hue, "heat": heat, "nye": nye, "go": go, "press": press, "hood": hood, "cut": cut, "away": away, "save": save, "party": party, "party": party, "beach": beach, "cal": cal, "bootpack": bootpack, "oil": oil}
if __name__ == "__main__":
    n, D, od = A[0], float(A[1]), A[2]; tw = lambda u: TL.warp(n, u) if n in TL.WK else u; fps = int(opt("--fps", 15)); os.makedirs(od, exist_ok=True); f = ALL[n](tw(D)); N = math.ceil(D * fps) + 1; at = opt("--at", None); i0, k = [int(q) for q in opt("--part", "0/1").split("/")]
    F.WPX, F.SPP = WPX, SPP; seen = {}; import shutil
    for i in ([float(q) * fps for q in at.split(",")] if at else range(i0, min(N, math.ceil(float(opt("--upto", 999)) * fps)), k)):
        p = f"{od}/{n}_{i/fps:05.2f}.jpg" if at else f"{od}/{i:04d}.jpg"
        if os.path.exists(p) and not at: continue
        F.KEY.clear(); f(tw(i / fps)); sc = F.setup(); sc.cycles.transparent_max_bounces = 12; sc.render.filepath = p; q = tuple(F.KEY)
        if q in seen and not at: shutil.copy(seen[q], p); continue
        bpy.ops.render.render(write_still=True); seen[q] = p
