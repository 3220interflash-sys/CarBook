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
    box(0, 3.3, -14, 30, .2, 13.4, "n1", b=0); lx = .15; [box(-5 + .62 * i, 3.2, -.8, .5 + .12 * rnd(i), .25, .55 + .95 * rnd(i, 2), "n1", b=.02) for i in range(17)]                       # far roofs
    box(lx, 3.0, -.8, .17, .2, 2.5, "n2", b=.03); slab([(lx - .12, 1.66), (lx + .12, 1.66), (lx + .36, 1.98), (lx + .30, 2.16), (lx + .12, 2.32), (lx - .12, 2.32), (lx - .30, 2.16), (lx - .36, 1.98)], 2.85, 3.15, "n2", .04); box(lx, 3.0, 2.3, .045, .06, .62, "n2", b=0); [box(lx - .2 + .1 * i, 2.83, 2.02, .05, .03, .05, "lit", b=0) for i in range(5)]       # the Lotus Tower
    x = -3.4; i = 0
    while x < 3.6:
        w = .62 + .5 * rnd(i, 3); h = .62 + 1.0 * rnd(i, 4) * (.55 if abs(x + w / 2 - lx) < .7 else 1); box(x + w / 2, 2.2, -1.3, w, .5, h + .5, "n3" if i % 2 else "n2", b=.02)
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
            if rise: loc(tr, x, 2.6, mix(z, -.5, -u * 2))
            for o, a, rr in sp:
                o.hide_render = not 0 <= u < 1
                if 0 <= u < 1: e = 1 - (1 - u) ** 3; d = r * rr * (.10 + .90 * e); loc(o, x + d * math.sin(a), 2.5, z + d * math.cos(a) - .45 * u * u); rot(o, y=a); w = max(.02, 1 - max(0, u - .35) / .65); o.scale = (w, w, w * (1.5 - .9 * u))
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
def press(D, hit=1.1):   # the gauge goes on, the needle climbs to the green
    b = body_of("pressure", "tread").replace('    box(gx, -.79, gz, .05, .03, .5, "red", b=.01, ry=R(90 - 76));', '    nd = box(gx, -.79, gz, .05, .03, .5, "red", b=.01, ry=0);') + "\n    return nd\n"; nd = built(b, "pressure")
    def f(t): u = out(t, hit, hit + .9); rot(nd, y=R(mix(-125, 14, u) + 7 * math.sin((t - hit) * 13) * math.exp(-max(0, t - hit - .35) * 4) * (t > hit + .35))); cam(.05 * ss(t, 0, D), .68, mix(1.0, 1.08, ss(t, 0, D)))
    return f
def hood(D, a=.35, b=1.35):   # the bonnet lifts off the engine
    K.bay("all"); h = [o for o in bpy.data.objects if o.type == "EMPTY" and abs(o.location.y - 2.36) < .01][0]; rod = [o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x - 1.86) < .01 and abs(o.location.y - .3) < .01][0]; sc = bpy.context.scene; c0 = sc.camera.data.lens; st = [o for o in bpy.data.objects if o.type == "MESH" and abs(o.location.x + .33) < .04 and o.location.z > .1]
    def f(t): u = ss(t, a, b); k = max(0, t - b); rot(h, x=R(mix(88.5, -14, u) + 1.8 * math.sin(k * 16) * math.exp(-k * 6))); rod.hide_render = u < .98; [setattr(o, "hide_render", u < .10) for o in st]; sc.camera.data.lens = put(c0 * mix(.97, 1.10, ss(t, 0, D)))
    return f
def oil(D, rise=(.5, 1.7), low=3.5):   # the tip of the dipstick: the oil climbs to its place between the marks; later, what too little looks like
    b = body_of("dip", "coolant"); i = b.index("    slab([(x - .345, lv)"); j = b.index("    for i in range(1, 8)"); b = b[:i] + b[j:]; b = b.replace('    box(x - .78, -.05, zmin, .17, .12, zmax - zmin, "car", b=.04); cam()', '    bar = box(x - .78, -.05, zmin, .17, .12, zmax - zmin, "car", b=.04); return x, G, zmin, zmax, bar')
    x, G, zmin, zmax, bar = built(b, "dip"); top = mix(zmin, zmax, .72); lo = zmin - .30; n = 70; F.M["warn"] = mat("warn", "#E07A12", .5, emit=.25); wb = box(x - .78, -.05, zmin - .12, .17, .12, .62, "warn", b=.04, org=(0, 0, -.62))
    me = bpy.data.meshes.new("o"); o = bpy.data.objects.new("o", me); tip = [(x - .345, G + .49), (x - .21, G + .10), (x, G - .02), (x + .21, G + .10), (x + .345, G + .49)]; fin(o, "oilc"); dr = ball(x, .05, G - .12, .1, "oilc", (1, 1, 1.4))
    def f(t):
        u = ss(t, *rise); d = ss(t, low, low + .8); lv = put(mix(mix(G + .62, top, u), lo, d)); mv = max((1 - ss(t, rise[1], rise[1] + .6)) if t < low else 0, math.sin(math.pi * d)); w = .012 + .045 * mv; e = [(x + .345 - .69 * i / n, lv + w * math.sin(i * .135 + t * 5) * max(.0, mv)) for i in range(n + 1)]; pts = tip + e; put(t if mv > .01 else 0); k = len(pts)
        v = [(px, -.035, pz) for px, pz in pts] + [(px, .16, pz) for px, pz in pts]; me.clear_geometry(); me.from_pydata(v, [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]); me.materials.append(F.M["oilc"]); me.update()
        bar.scale = (1, 1, max(.001, put(out(t, rise[1] - .2, rise[1] + .35) * (1 - ss(t, low, low + .35))))); wb.scale = (1, 1, max(.001, put(out(t, low + .55, low + 1.0)))); loc(dr, z=G - .12); cam(.30, mix(.30, .50, ss(t, 0, rise[1])), mix(1.16, 1.0, ss(t, .1, rise[1])) * mix(1, 1.06, ss(t, low, D)))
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
def save(D):   # the cream wall list, as in the warning light reels
    M = reset(); wall(); s = Sun(-58, 36); la = []; M["rubb"] = mat("rubb", "#2A2725", .8)
    for i, k in enumerate(("tpms", "tyre", "oil", "temp")):
        z = 1.62 - 1.12 * i
        if k == "tyre": o = [ring(0, 0, 0, .27, .45, "rubb", .10, b=.02), ring(0, .01, 0, .19, .27, "steel", .07, b=.01), cyl(0, .05, 0, .07, .06, "steel")] + [box(.14 * math.cos(R(90 + 72 * j)), .04, .14 * math.sin(R(90 + 72 * j)), .17, .05, .045, "steel", ry=-R(90 + 72 * j), org=(0, 0, -.022), b=0) for j in range(5)] + [box(.45 * math.cos(R(15 * j)), .05, .45 * math.sin(R(15 * j)), .05, .10, .07, "rubb", ry=-R(15 * j), org=(0, 0, -.035), b=.01) for j in range(24)]; g = group(o, -1.66, 3.88, z); la.append((g, .45 + .22 * i)); continue
        m = Lamp("mint", "#B9AA98", .35); q = {"tpms": .80, "oil": 1.0, "temp": .88}[k]; flat(k, -1.66, 3.95, z - .5 * q * SH[k]["h"], q, m, .08, 0, .008); la.append((m, .45 + .22 * i))
    sh = Shade(s, 118)
    def f(t):
        for m, t0 in la:
            if isinstance(m, Lamp): m.set(out(t, t0, t0 + .25))
            else: q = max(.001, put(mix(.7, 1, out(t, t0, t0 + .25)))); m.scale = (q, q, q)
        dawn(sh, t, 0, D, -6, 9); cam(0, .1, 1, .1)
    return f
ALL = {"nye": nye, "go": go, "press": press, "hood": hood, "cut": cut, "away": away, "save": save, "party": party, "party": party, "beach": beach, "cal": cal, "bootpack": bootpack, "oil": oil}
if __name__ == "__main__":
    n, D, od = A[0], float(A[1]), A[2]; fps = int(opt("--fps", 15)); os.makedirs(od, exist_ok=True); f = ALL[n](D); N = math.ceil(D * fps) + 1; at = opt("--at", None); i0, k = [int(q) for q in opt("--part", "0/1").split("/")]
    F.WPX, F.SPP = WPX, SPP; seen = {}; import shutil
    for i in ([float(q) * fps for q in at.split(",")] if at else range(i0, min(N, math.ceil(float(opt("--upto", 999)) * fps)), k)):
        p = f"{od}/{n}_{i/fps:05.2f}.jpg" if at else f"{od}/{i:04d}.jpg"
        if os.path.exists(p) and not at: continue
        F.KEY.clear(); f(i / fps); sc = F.setup(); sc.cycles.transparent_max_bounces = 12; sc.render.filepath = p; q = tuple(F.KEY)
        if q in seen and not at: shutil.copy(seen[q], p); continue
        bpy.ops.render.render(write_still=True); seen[q] = p
