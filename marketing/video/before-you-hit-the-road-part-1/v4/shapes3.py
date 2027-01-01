"""Adds this film's drawings and words to the outlines carried over from the warning light reels: v4/shapes.json"""
import os, json; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R1 = H + "/../dashboard-lights-reel/v4/shapes.py"; src = open(R1).read(); g = {"__file__": R1}
exec(src[:src.index("O = {k: polys(v + ")], g); exec(src[src.index("from fontTools.ttLib"):src.index('for s in ("CHECK ENGINE"')], g); polys, word = g["polys"], g["word"]; os.chdir(H)
from shapely.ops import polygonize, unary_union
from shapely.geometry import LineString
def word(t, track=130):   # each letter is filled the way a font is meant to be, so the 4 keeps its hole
    GS, CM, x, done = g["GS"], g["CM"], 0, []
    for ch in t:
        pen = g["SVGPathPen"](GS); GS[CM[ord(ch)]].draw(pen); d = pen.getCommands(); R_ = []
        for sub in (g["Path"](d).as_subpaths() if d else []): sp = g["Path"](sub); n = max(8, int(sp.length() / 12)); r = [(q.x + x, -q.y) for q in (sp.point(i / n) for i in range(n))]; R_.append(r + r[:1])
        def wind(X, Y): return sum((1 if b[1] > a[1] else -1) for r in R_ for a, b in zip(r, r[1:]) if (a[1] > Y) != (b[1] > Y) and X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1]) + a[0])
        if R_: done += [f for f in polygonize(unary_union([LineString(r) for r in R_])) if f.area > 1 and wind(*f.representative_point().coords[0])]
        x += GS[CM[ord(ch)]].width + track
    m = unary_union(done); b = m.bounds; w = b[2] - b[0]
    return {"p": [[[((u - (b[0] + b[2]) / 2) / w, (b[3] - v) / w) for u, v in r.coords][:-1] for r in (q.exterior, *q.interiors)] for q in (m.geoms if hasattr(m, "geoms") else [m])], "w": 1, "h": (b[3] - b[1]) / w, "ratio": w / 1000}
O = json.load(open("../dashboard-lights-part-2/v4/shapes.json"))
O["washer"] = polys('<path d="M-70 30Q0 -14 70 30L54 78Q0 50 -54 78Z"/><path d="M0 20V-20M0 -20Q-8 -52 -40 -44M0 -20Q8 -52 40 -44M-48 -22V-20M48 -22V-20"/>', 10)
for s in ["JANUARY", "2027", "MIN", "MAX", "M", "T", "W", "F", "S", "NORMAL LOAD", "FULL LOAD", "WASHER", "COOLANT"] + [str(i) for i in range(1, 32)]: O["T " + s] = word(s)
json.dump(O, open("v4/shapes.json", "w")); print(len(O))
