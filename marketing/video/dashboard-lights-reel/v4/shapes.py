"""Turns every flat drawing in the film (signs, car, bus, three-wheeler, words) into outlines Blender can extrude: v4/shapes.json"""
import json, math, os, re
from io import StringIO
from svgelements import SVG, Path, Shape
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open('tools/build_v3.py').read(); ns = {}; exec(src[src.index('SIGN = {'):src.index('COL = {k')], ns)
IC = {m.group(1): m.group(2) for m in re.finditer(r"\{ code: '(\w+)'.*?icon: '([^']*)' \}", open('../../../app.js').read())}
def polys(inner, sw, ref=None):
    out = []; svg = SVG.parse(StringIO(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600"><g fill="none">{inner}</g></svg>'))
    for e in svg.elements():
        if not isinstance(e, Shape): continue
        fill = e.values.get('fill') not in (None, 'none')
        for sub in Path(e).as_subpaths():
            sp = Path(sub); ln = sp.length()
            if ln < 1e-3: p = sp.first_point; out.append(Point(p.x, p.y).buffer(sw / 2)); continue
            n = max(2, int(ln / max(sw * .12, .2))); pts = [(p.x, p.y) for p in (sp.point(i / n) for i in range(n + 1))]
            if 'Z' in sp.d().upper(): pts.append(pts[0])
            out.append(LineString(pts).buffer(sw / 2, quad_segs=8))
            if fill and len(pts) > 3: out.append(Polygon(pts).buffer(0))
    g = unary_union(out).simplify(sw * .012); b = ref or g.bounds; k = 1 / max(b[2] - b[0], b[3] - b[1]); cx = (b[0] + b[2]) / 2
    P = [[[((x - cx) * k, (b[3] - y) * k) for x, y in r.coords][:-1] for r in (q.exterior, *q.interiors)] for q in (g.geoms if hasattr(g, 'geoms') else [g])]
    return {"p": P, "w": (b[2] - b[0]) * k, "h": (b[3] - b[1]) * k, "b": b}
O = {k: polys(v + (f'<path d="{ns["DROP"]}" transform="translate(84 36) scale(.8)" fill="#000"/>' if k == 'oil' else ''), 11) for k, v in ns['SIGN'].items()}
PAR = '<path d="M-60 -52A80 80 0 0 0 -60 52M60 -52A80 80 0 0 1 60 52"/>'; BANG = lambda x, y, s=1: f'<path d="M{x} {y-24*s}V{y+6*s}M{x} {y+23*s}V{y+24*s}"/>'
NEW = {"abs": '<circle r="50"/>' + PAR,
 "airbag": '<circle cx="-30" cy="-64" r="13" fill="#000"/><circle cx="36" cy="-6" r="33"/><path d="M-44 -36L-52 34H2L30 78"/><path d="M-26 -34L-6 -8"/>',
 "steer": '<circle cx="-22" r="54"/><circle cx="-22" r="13" fill="#000"/><path d="M-74 -8H-34M-10 -8H30M-22 12V52"/>' + BANG(66, 0, 1.5),
 "tpms": '<path d="M-52 -60C-84 -18 -78 28 -48 48H48C78 28 84 -18 52 -60"/><path d="M-48 66H-34M-16 66H-2M16 66H30M46 66H48"/>' + BANG(0, -8, 1.3),
 "hybrid": '<path d="M-82 44V10L-58 -2L-36 -38H26L52 -4L82 6V44H62M-62 44H-82M-26 44H26"/><circle cx="-44" cy="46" r="15"/><circle cx="44" cy="46" r="15"/>' + BANG(0, 4, .8),
 "gear": '<circle r="42"/>' + "".join(f'<path d="M{42*math.cos(a):.1f} {42*math.sin(a):.1f}L{64*math.cos(a):.1f} {64*math.sin(a):.1f}"/>' for a in [i*math.pi/4 for i in range(8)]) + BANG(0, 0, .95)}
for k, v in NEW.items(): O[k] = polys(v, 11)
V2 = open('../behind-the-service-v2/tools/lib2d.py').read(); q = {}; exec(V2[V2.index('BODY = ('):V2.index('def wheel(')], {}, q)
F1 = lambda d: f'<path d="{d}" fill="#000"/>'
REF = (153, 146, 1547, 522)
O["car"] = polys(F1(q["BODY"]), 1, REF); O["glass"] = polys(F1(q["GLASS"]), 1, REF); O["lampf"] = polys(F1(q["LAMP_F"]), 1, REF); O["lampr"] = polys(F1(q["LAMP_R"]), 1, REF)
O["cardet"] = polys('<path d="M850 255V400M560 262V330M1092 258V400M650 330H700M935 330H985"/>', 7, REF)
O["family"] = polys("".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#000"/><path d="M{x-r*1.7} 246Q{x-r*1.6} {y+r*1.2} {x} {y+r*1.15}Q{x+r*1.6} {y+r*1.2} {x+r*1.7} 246Z" fill="#000"/>' for x, y, r in ((655, 208, 17), (752, 214, 15), (935, 200, 20))), 1, REF)
B = (0, 0, 1000, 430)
O["bus"] = polys(F1("M20 30Q22 6 46 6H950Q984 6 988 40L998 250V366H890A72 72 0 0 0 746 366H300A72 72 0 0 0 156 366H10V60Z"), 1, B)
O["busglass"] = polys("".join(f'<rect x="{60+118*i}" y="62" width="98" height="104" rx="10" fill="#000"/>' for i in range(7)) + '<path d="M896 62H966L978 196H896Z" fill="#000"/>', 1, B)
O["busband"] = polys(F1("M12 214H995L997 262H11Z"), 1, B)
U = (0, 0, 262, 190)
O["tuk"] = polys(F1("M8 152V84Q10 26 40 14L176 8Q196 10 206 40L218 84Q250 90 256 128V140H238A30 30 0 0 0 184 152H92A30 30 0 0 0 34 152Z"), 1, U)
O["tukwin"] = polys(F1("M46 32H112V92H46ZM124 30H176Q186 34 190 48L200 86L182 118H150V96H124Z"), 1, U)
O["pine"] = polys(F1("M0 -150L26 -96H12L40 -46H18L54 10H8V40H-8V10H-54L-18 -46H-40L-12 -96H-26Z"), 1)
O["palm"] = polys('<path d="M0 100Q-8 40 6 -20"/><path d="M6 -20Q-30 -46 -58 -14M6 -20Q-22 -20 -40 14M6 -20Q36 -48 62 -18M6 -20Q34 -22 46 12M6 -20Q4 -48 -14 -58M6 -20Q14 -46 34 -56"/>', 9)

seg = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', open('assets/logo/motorpal-logo-dark.svg').read())
O['gauge'] = polys(''.join(f'<path d="{d}" fill="#000"/>' for d in seg), 1)
O['needle'] = polys('<path d="M256 282L352 232"/>', 28, O['gauge']['b']); h = polys('<circle cx="256" cy="282" r="30" fill="#000"/>', 1, O['gauge']['b']); O['hub'] = h
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
F = TTFont('assets/fonts/plus-jakarta-sans/PlusJakartaSans-Bold.ttf'); GS, CM = F.getGlyphSet(), F.getBestCmap()
def word(s, track=130):   # overlapping strokes inside a letter are merged, counters are cut out
    x, solid, holes = 0, [], []
    for ch in s:
        pen = SVGPathPen(GS); GS[CM[ord(ch)]].draw(pen); d = pen.getCommands()
        for sub in (Path(d).as_subpaths() if d else []):
            sp = Path(sub); n = max(8, int(sp.length() / 12)); pts = [(q.x + x, -q.y) for q in (sp.point(i / n) for i in range(n))]; q = Polygon(pts); ccw = q.exterior.is_ccw
            (solid if ccw else holes).append(q.buffer(0))
        x += GS[CM[ord(ch)]].width + track
    g = unary_union(solid).difference(unary_union(holes)) if holes else unary_union(solid); b = g.bounds; w = b[2] - b[0]
    return {"p": [[[((u - (b[0] + b[2]) / 2) / w, (b[3] - v) / w) for u, v in r.coords][:-1] for r in (q.exterior, *q.interiors)] for q in (g.geoms if hasattr(g, 'geoms') else [g])], "w": 1, "h": (b[3] - b[1]) / w, "ratio": w / 1000}
for s in ("CHECK ENGINE", "BATTERY", "BRAKES", "TEMPERATURE", "OIL PRESSURE", "ABS", "KANDY", "8 KM", "GARAGE", "0", "40", "80", "120", "160", "KM/H", "C", "H", "E", "F", "ON", "OFF", "OIL TOP UP", "OIL CHECK", "REBUILD", "NEW ENGINE"): O["T " + s] = word(s)
json.dump(O, open('v4/shapes.json', 'w')); print({k: len(v['p']) for k, v in O.items()})
