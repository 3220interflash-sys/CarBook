"""Shared parts for the 2D drawings of 'Behind the Service' v2 (ported from v1's tools/lib.py).
Everything here is drawn in code (no stock art): the car, the components,
the three service tags and the timing schedule taken from the voice-over."""
import json, math, os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30

def fr(x):
    return round(round(x * FPS) / FPS, 4)

# ---------------------------------------------------------------- schedule (shared with the overlays)
from timing import SCHED, TOTAL, VO, at, G, fr
T = VO

# ---------------------------------------------------------------- colours
MINT, DEEP, BRIGHT, DEEP2 = "#00A86B", "#006E47", "#00C47F", "#007A51"
OBS, CARBON, HAIR, GREY, WHITE = "#0A0A0A", "#121413", "#1F2421", "#8A948E", "#FFFFFF"

FONTS = """
@font-face{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-Regular.ttf');font-weight:400}
@font-face{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-Medium.ttf');font-weight:500}
@font-face{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-SemiBold.ttf');font-weight:600}
@font-face{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-Bold.ttf');font-weight:700}
@font-face{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-ExtraBold.ttf');font-weight:800}
@font-face{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-Regular.ttf');font-weight:400}
@font-face{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-Medium.ttf');font-weight:500}
@font-face{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-SemiBold.ttf');font-weight:600}
@font-face{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-Bold.ttf');font-weight:700}
"""

BASE_CSS = f"""
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;color:{WHITE}}}
.cam{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.full{{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible}}
.ld{{fill:none;stroke:{MINT};stroke-width:1.5;stroke-dasharray:100 120;stroke-dashoffset:110}}
.ldot{{fill:{MINT};opacity:0}}
.drw{{stroke-dasharray:100 120;stroke-dashoffset:110}}
.lb{{position:absolute;display:flex;flex-direction:column;align-items:flex-start;gap:10px;white-space:nowrap}}
.lb.r{{align-items:flex-end}}
.lt{{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:30px;letter-spacing:.08em;color:{WHITE};opacity:0}}
.tg{{display:inline-flex;align-items:center;gap:8px;font-family:'JetBrains Mono',monospace;font-weight:600;font-size:26px;letter-spacing:.06em;padding:7px 12px 7px 10px;border-radius:6px;opacity:0;line-height:1}}
.tg svg{{width:22px;height:22px;flex:none}}
.tg.chk{{border:1.5px solid {MINT};color:#34D38B}}
.tg.rep{{background:{MINT};color:#051B10;border:1.5px solid {MINT}}}
.tg.sep{{border:1.5px dashed {GREY};color:#C9D1CC}}
.tg.inf{{border:1.5px solid #3a443e;color:#C9D1CC}}
.chap{{position:absolute;left:120px;top:96px;display:flex;flex-direction:column;gap:14px}}
.chap .k{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:22px;letter-spacing:.14em;color:{MINT};opacity:0}}
.chap .t{{font-weight:700;font-size:76px;letter-spacing:-.02em;line-height:1;display:flex;gap:20px}}
.chap .t span{{opacity:0}}
.h{{opacity:0}}
.mono{{font-family:'JetBrains Mono',monospace}}
"""

ICON_TICK = f'<svg viewBox="0 0 18 18"><path d="M3.5 9.5l3.5 3.5 7.5-8" fill="none" stroke="#34D38B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_SWAP = '<svg viewBox="0 0 18 18"><path d="M3 6h10l-3-3M15 12H5l3 3" fill="none" stroke="#051B10" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_PLUS = f'<svg viewBox="0 0 18 18"><path d="M9 3.5v11M3.5 9h11" fill="none" stroke="{GREY}" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 2.2"/></svg>'

def tag(kind, text=None):
    if kind == "chk":
        return f'<span class="tg chk">{ICON_TICK}{text or "CHECKED"}</span>'
    if kind == "rep":
        return f'<span class="tg rep">{ICON_SWAP}{text or "REPLACED WHEN DUE"}</span>'
    if kind == "inf":
        return f'<span class="tg inf">{text}</span>'
    return f'<span class="tg sep">{ICON_PLUS}{text or "SEPARATE JOB"}</span>'

def lab(id, x, y, text, tags=(), right=False):
    """A label with any number of tags: tags = [(kind, text), ...]."""
    t = "".join(tag(k, tx) for k, tx in tags)
    style = f"right:{1920 - x}px;top:{y}px" if right else f"left:{x}px;top:{y}px"
    tt = f'<span class="lt">{text}</span>' if text else ""
    return f'<div id="{id}" class="lb{" r" if right else ""}" style="{style}">{tt}{t}</div>'

def rnd(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) & 0x7fffffff
        yield x / 0x7fffffff

def poly(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"

def ring_sector(cx, cy, r1, r2, a1, a2):
    a1, a2 = math.radians(a1), math.radians(a2)
    p = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    x1, y1 = p(r2, a1); x2, y2 = p(r2, a2); x3, y3 = p(r1, a2); x4, y4 = p(r1, a1)
    large = 1 if (a2 - a1) > math.pi else 0
    return (f"M{x1:.1f} {y1:.1f} A{r2} {r2} 0 {large} 1 {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} "
            f"A{r1} {r1} 0 {large} 0 {x4:.1f} {y4:.1f} Z")

def tank(id, x, y, w, h, lvl, color=None, rx=10, marks=True):
    """A translucent reservoir with MIN/MAX marks and a liquid level (0..1)."""
    color = color or MINT
    lh = h * lvl
    m = ""
    if marks:
        m = (f'<line x1="{x-8}" y1="{y+h*0.2:.0f}" x2="{x+6}" y2="{y+h*0.2:.0f}" stroke="#fff" stroke-width="2"/>'
             f'<line x1="{x-8}" y1="{y+h*0.7:.0f}" x2="{x+6}" y2="{y+h*0.7:.0f}" stroke="#fff" stroke-width="2"/>'
             f'<text x="{x-14}" y="{y+h*0.2+7:.0f}" text-anchor="end" font-family="JetBrains Mono" font-size="20" fill="#8A948E">MAX</text>'
             f'<text x="{x-14}" y="{y+h*0.7+7:.0f}" text-anchor="end" font-family="JetBrains Mono" font-size="20" fill="#8A948E">MIN</text>')
    return (f'<g id="{id}"><clipPath id="{id}-c"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#0f1513"/>'
            f'<g clip-path="url(#{id}-c)"><rect id="{id}-l" x="{x}" y="{y + h - lh:.0f}" width="{w}" height="{lh + 4:.0f}" fill="{color}" opacity=".4"/></g>'
            f'<rect id="{id}-o" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="#8A948E" stroke-width="2"/>'
            f'<rect x="{x + w/2 - 18:.0f}" y="{y - 16}" width="36" height="18" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>{m}</g>')

def label(id, x, y, text, kind=None, tagtext=None, right=False):
    t = tag(kind, tagtext) if kind else ""
    style = f"right:{1920 - x}px;top:{y}px" if right else f"left:{x}px;top:{y}px"
    return f'<div id="{id}" class="lb{" r" if right else ""}" style="{style}"><span class="lt">{text}</span>{t}</div>'

def leader(id, pts):
    """Leader line from the part (first point) to the label (last point)."""
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    x0, y0 = pts[0]
    return (f'<path id="{id}-ld" class="ld" pathLength="100" d="{d}"/>'
            f'<circle id="{id}-dot" class="ldot" cx="{x0}" cy="{y0}" r="5"/>')

def chap(prefix, kicker, words):
    sp = "".join(f'<span>{w}</span>' for w in words.split())
    return f'<div id="{prefix}-chap" class="chap"><div class="k">{kicker}</div><div class="t">{sp}</div></div>'

# ---------------------------------------------------------------- JS helpers (inlined per scene)
JS_HELPERS = """
const tl = gsap.timeline({ paused: true });
const $ = (s) => document.querySelectorAll(s);
function D(sel, t, d, e){ tl.to(sel, {strokeDashoffset: 0, duration: d || 0.6, ease: e || "power2.inOut"}, t); }
function UND(sel, t, d){ tl.to(sel, {strokeDashoffset: 110, duration: d || 0.3, ease: "power2.in"}, t); }
function IN(sel, t, d){ tl.fromTo(sel, {opacity: 0, filter: "blur(8px)"}, {opacity: 1, filter: "blur(0px)", duration: d || 0.25, ease: "power4.out"}, t); }
function OUT(sel, t, d){ tl.to(sel, {opacity: 0, filter: "blur(6px)", duration: d || 0.2, ease: "power2.in"}, t); }
function FADE(sel, t, o, d){ tl.to(sel, {opacity: o, duration: d || 0.4, ease: "power2.inOut"}, t); }
function LB(id, t){
  if (document.getElementById(id + "-ld")) {
  D("#" + id + "-ld", t, 0.35, "power3.out");
  tl.fromTo("#" + id + "-dot", {opacity: 0, scale: 0.2, transformOrigin: "50% 50%"}, {opacity: 1, scale: 1, duration: 0.2, ease: "expo.out"}, t);
  }
  if ($("#" + id + " .lt").length) tl.fromTo("#" + id + " .lt", {opacity: 0, filter: "blur(6px)"}, {opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "power4.out"}, t + 0.22);
  if ($("#" + id + " .tg").length) tl.fromTo("#" + id + " .tg", {opacity: 0, x: -12}, {opacity: 1, x: 0, duration: 0.35, ease: "expo.out"}, t + 0.42);
}
function LBOUT(id, t){
  const parts = $("#" + id + " .lt, #" + id + " .tg");
  if (parts.length) tl.to(parts, {opacity: 0, duration: 0.2, ease: "power2.in"}, t);
  if (document.getElementById(id + "-ld")) {
  tl.to("#" + id + "-dot", {opacity: 0, duration: 0.2, ease: "power2.in"}, t);
  tl.to("#" + id + "-ld", {strokeDashoffset: -100, duration: 0.25, ease: "power2.in"}, t);
  }
}
function SPIN(sel, ox, oy, deg, t0, dur, ease){
  tl.fromTo(sel, {rotation: 0, svgOrigin: ox + " " + oy}, {rotation: deg, svgOrigin: ox + " " + oy, duration: dur, ease: ease || "none"}, t0);
}
function FLOW(sel, t0, dur, dist){ tl.fromTo(sel, {strokeDashoffset: 0}, {strokeDashoffset: -dist, duration: dur, ease: "none"}, t0); }
function CHAP(p, t, hold){
  tl.fromTo("#" + p + "-chap .k", {opacity: 0}, {opacity: 1, duration: 0.3, ease: "power2.out"}, t);
  tl.fromTo("#" + p + "-chap .t span", {opacity: 0, filter: "blur(6px)"}, {opacity: 1, filter: "blur(0px)", duration: 0.14, stagger: 0.07, ease: "power4.out"}, t + 0.1);
  tl.to(["#" + p + "-chap .k", "#" + p + "-chap .t span"], {opacity: 0, filter: "blur(6px)", duration: 0.22, stagger: 0.03, ease: "power2.in"}, t + hold);
}
"""

def scene(sid, css, html, js):
    cid = "d" + sid[1:]
    from timing import TK, ROOM
    if sid in ROOM:  # make room for the takeaway card at the top, then come back for the exit move
        a, b = TK[sid]; ry, rs, ro = ROOM[sid]
        html = f'<div id="{sid}-room" style="position:absolute;inset:0">{html}</div>'
        js += (f'\ntl.to("#{sid}-room", {{y: {ry}, scale: {rs}, transformOrigin: "{ro}", duration: 0.9, ease: "power2.inOut"}}, {a - 0.4:.3f});'
               f'\ntl.to("#{sid}-room", {{y: 0, scale: 1, duration: 0.8, ease: "power2.inOut"}}, {b:.3f});\n')
    return f"""<template>
<style>{FONTS}{BASE_CSS}{css}</style>
<div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-layout-allow-overflow data-layout-allow-overlap>
{html}
</div>
<script>
{JS_HELPERS}
{js}
window.__timelines["{cid}"] = tl;
</script>
</template>
"""

# ---------------------------------------------------------------- the car (side profile, faces right)
# drawn in a 1700 x 620 box; ground y = 590, wheels at x 380 and 1220, r 118
CAR_W, CAR_H = 1700, 620
WHEELS = [(380, 470), (1220, 470)]
BODY = ("M160 410 L259 410 A135 135 0 0 1 501 410 L1099 410 A135 135 0 0 1 1341 410 L1520 410 "
        "C1541 408 1549 396 1547 372 L1541 330 C1537 305 1521 293 1491 287 L1196 252 "
        "C1118 199 1058 160 998 150 L662 146 C601 150 561 171 503 210 L470 238 L232 262 "
        "C191 268 166 285 159 315 L153 380 C153 398 156 408 160 410 Z")
GLASS = "M548 236 C590 196 626 172 674 168 L840 166 L840 246 Z M862 166 L990 168 C1040 175 1088 206 1140 247 L862 247 Z"
DETAIL = ("M560 262 L560 404 M850 255 L850 404 M1092 258 L1092 404 "        # door cuts
          "M232 300 C500 292 1100 290 1500 306 "                            # character line
          "M1035 236 L1100 236 L1108 252 L1040 254 Z "                      # mirror
          "M650 330 L700 330 M935 330 L985 330")                            # handles
LAMP_F = "M1468 296 L1530 305 C1537 312 1538 322 1534 330 L1490 326 Z"
LAMP_R = "M164 300 L205 294 L200 326 L158 330 Z"

def wheel(p, cx, cy, spokes=True, scale=1.0, rim_cls=""):
    r1, r2, r3 = 112 * scale, 80 * scale, 22 * scale
    s = [f'<g id="{p}"><circle cx="{cx}" cy="{cy}" r="{r1}" fill="#0d0f0e" stroke="#2a312d" stroke-width="2"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r1-10*scale}" fill="none" stroke="#1b201d" stroke-width="{6*scale}"/>',
         f'<g id="{p}-rim" class="{rim_cls}"><circle cx="{cx}" cy="{cy}" r="{r2}" fill="#121413" stroke="#8A948E" stroke-width="2"/>']
    if spokes:
        for i in range(5):
            a = math.radians(i * 72 - 90)
            b1, b2 = a - 0.17, a + 0.17
            pts = [(cx + r3 * 1.3 * math.cos(b1), cy + r3 * 1.3 * math.sin(b1)),
                   (cx + (r2 - 6) * math.cos(a - 0.30), cy + (r2 - 6) * math.sin(a - 0.30)),
                   (cx + (r2 - 6) * math.cos(a + 0.30), cy + (r2 - 6) * math.sin(a + 0.30)),
                   (cx + r3 * 1.3 * math.cos(b2), cy + r3 * 1.3 * math.sin(b2))]
            s.append('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + 'Z" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r3}" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/></g></g>')
    return "".join(s)

def car(p, stroke=WHITE, sw=2.2, wheels=True, extra=""):
    """Car group in its own 1700x620 coordinates."""
    w = "".join(wheel(f"{p}-w{i}", x, y) for i, (x, y) in enumerate(WHEELS)) if wheels else ""
    return (f'<g id="{p}">'
            f'<path id="{p}-body" d="{BODY}" fill="#101311" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" pathLength="100" class="drw"/>'
            f'<path id="{p}-glass" d="{GLASS}" fill="#0c100e" stroke="#3a443e" stroke-width="1.5"/>'
            f'<path id="{p}-det" d="{DETAIL}" fill="none" stroke="#3a443e" stroke-width="1.5"/>'
            f'<path id="{p}-lf" d="{LAMP_F}" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/>'
            f'<path id="{p}-lr" d="{LAMP_R}" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/>'
            f'{extra}{w}</g>')

# ---------------------------------------------------------------- six system icons (100 x 100 box)
def icon(kind, stroke=MINT, sw=3):
    a = f'fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "engine":
        return (f'<path {a} d="M18 38 H72 V74 H18 Z M26 38 V28 H64 V38 M72 50 H84 V62 H72 M18 50 H10 V62 H18"/>'
                f'<circle {a} cx="45" cy="58" r="9"/>')
    if kind == "tyre":
        ticks = "".join(f'M{50+40*math.cos(math.radians(i*30)):.1f} {50+40*math.sin(math.radians(i*30)):.1f} L{50+46*math.cos(math.radians(i*30)):.1f} {50+46*math.sin(math.radians(i*30)):.1f} ' for i in range(12))
        return f'<circle {a} cx="50" cy="50" r="40"/><circle {a} cx="50" cy="50" r="22"/><circle {a} cx="50" cy="50" r="5"/><path {a} d="{ticks}"/>'
    if kind == "brakes":
        return (f'<circle {a} cx="46" cy="54" r="36"/><circle {a} cx="46" cy="54" r="14"/>'
                f'<path {a} d="M64 16 C84 22 94 40 92 58 L80 58 C80 44 74 32 60 26 Z"/>')
    if kind == "battery":
        return (f'<rect {a} x="12" y="30" width="76" height="50" rx="5"/><path {a} d="M24 30 V22 H36 V30 M64 30 V22 H76 V30"/>'
                f'<path {a} d="M24 55 H36 M30 49 V61 M64 55 H76"/>')
    if kind == "fluids":
        return (f'<path {a} d="M50 12 C50 12 22 46 22 62 A28 28 0 0 0 78 62 C78 46 50 12 50 12 Z"/>'
                f'<path {a} d="M32 64 C40 58 46 70 54 64 S66 60 68 64"/>')
    if kind == "suspension":
        z = "M30 26 " + " ".join(f"L{70 if i % 2 == 0 else 30} {30 + i*7}" for i in range(1, 9)) + " L70 88"
        return f'<path {a} d="M20 18 H80 M20 94 H80"/><path {a} d="{z}"/><path {a} d="M50 18 V94" stroke-dasharray="4 5"/>'
    return ""

SYSTEMS = [("engine", "ENGINE"), ("tyre", "TYRES"), ("brakes", "BRAKES"),
           ("battery", "ELECTRICAL"), ("fluids", "FLUIDS"), ("suspension", "SUSPENSION")]

# ---------------------------------------------------------------- belt around pulleys (outer tangent hull)
def belt_path(circles):
    """circles listed clockwise (screen coords); returns a closed path hugging their outside."""
    n = len(circles)
    segs = []
    for i in range(n):
        (x1, y1, r1), (x2, y2, r2) = circles[i], circles[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        off = math.acos((r1 - r2) / d)
        # for clockwise travel the outer tangent sits on the left-hand normal
        a1 = ang - off
        p1 = (x1 + r1 * math.cos(a1), y1 + r1 * math.sin(a1))
        p2 = (x2 + r2 * math.cos(a1), y2 + r2 * math.sin(a1))
        segs.append((p1, p2))
    d = f"M{segs[0][0][0]:.1f} {segs[0][0][1]:.1f} "
    for i in range(n):
        p1, p2 = segs[i]
        d += f"L{p2[0]:.1f} {p2[1]:.1f} "
        nxt = segs[(i + 1) % n][0]
        r = circles[(i + 1) % n][2]
        d += f"A{r} {r} 0 0 1 {nxt[0]:.1f} {nxt[1]:.1f} "
    return d + "Z"
