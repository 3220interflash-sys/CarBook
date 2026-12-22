"""Turns the dashboard signs into solid outlines (storyboard/shapes.json) that Blender can extrude."""
import json, math, os, re
from io import StringIO
from svgelements import SVG, Path, Shape
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
src = open('tools/build.py').read(); ns = {}; exec(src[src.index('SIGN = {'):src.index('COL = {k')], ns)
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
for k in ('tpms', 'airbag', 'seatbelt', 'door', 'washer', 'glow', 'fuel'): O[k] = polys(IC[k], 1.9)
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
for s in ("CHECK ENGINE", "BATTERY", "BRAKES", "TEMPERATURE", "OIL PRESSURE"): O["T " + s] = word(s)
json.dump(O, open('storyboard/shapes.json', 'w')); print({k: len(v['p']) for k, v in O.items()})
