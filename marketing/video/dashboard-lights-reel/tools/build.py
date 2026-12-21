"""Builds the HyperFrames compositions for the MotorPal dashboard-lights reel (1080 x 1920).
Run: python3 tools/build.py [--no-captions]
- compositions/rNN.html : one scene each (line drawings, the app's own light symbols)
- compositions/captions.html : burned-in word-by-word captions (Instagram takes no SRT files)
- index.html
All times come from the voice-over (tools/timing.py)."""
import os, re, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import SCHED, TOTAL, VO, WORDS, at, end, dur, P, fr

CAPTIONS = "--no-captions" not in sys.argv
W, H = 1080, 1920
MINT, DEEP, BRIGHT = "#00A86B", "#006E47", "#00C47F"
OBS, CARBON, HAIR, GREY, WHITE, SOFT = "#0A0A0A", "#121413", "#1F2421", "#8A948E", "#FFFFFF", "#C9D1CC"
# lamp colours: what the symbols really glow on a dashboard
RED, AMBER, GREEN, BLUE = "#FF4B3E", "#FFB21A", "#2FD27A", "#3D8BFF"
RED_T, AMBER_T, GREEN_T = "#F87171", "#FACC15", "#34D38B"
OFFC = "#232925"

FONTS = "".join(
    f"@font-face{{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]) + "".join(
    f"@font-face{{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Medium", 500), ("SemiBold", 600), ("Bold", 700)]) + \
    "@font-face{font-family:'IPA Gothic';src:url('assets/fonts/ipa-gothic/ipag.ttf');font-weight:400}\n"

# ---------------------------------------------------------------- the app's own light symbols (app.js LIGHTS)
APP = open(os.path.join(P, "..", "..", "..", "app.js")).read()
ICONS = {m.group(1): m.group(2).replace('font-family="sans-serif"', 'font-family="Plus Jakarta Sans"')
         for m in re.finditer(r"\{ code: '(\w+)'.*?icon: '([^']*)' \}", APP)}
ICONS["ready"] = ICONS["ready"].replace('font-size="6"', 'font-size="5.1"')
for c in ["oil", "temp", "battery", "brake", "seatbelt", "engine", "abs", "airbag", "tpms", "steering",
          "highbeam", "indicators", "lowbeam", "cruise", "ready"]:
    assert c in ICONS, c

def svgicon(code, sw=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[code]}</svg>')

def lamp(id_, code, x, y, size, color=OFFC, cls=""):
    return (f'<div id="{id_}" class="lamp {cls}" style="left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;'
            f'width:{size}px;height:{size}px;color:{color}">{svgicon(code)}</div>')

def dr(d, cls="ln", extra=""):
    """A path that draws itself on (DRAW)."""
    return f'<path class="{cls} dr" d="{d}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" {extra}/>'

def ln(d, cls="ln", extra=""):
    return f'<path class="{cls}" d="{d}" {extra}/>'

def chip(id_, text, top=300, left=70, dot=MINT):
    return (f'<div id="{id_}" class="chip" style="top:{top}px;left:{left}px"><i style="background:{dot}"></i>{text}</div>')

BASE_CSS = f"""
#root{{position:absolute;inset:0;width:{W}px;height:{H}px;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;color:{WHITE}}}
.fit{{position:absolute;inset:0;transform:scale(.86);transform-origin:540px 270px}}
.all,.cam,.push{{position:absolute;inset:0;width:{W}px;height:{H}px}}
.art{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:visible}}
.ln{{fill:none;stroke:{SOFT};stroke-width:3;stroke-linecap:round;stroke-linejoin:round}}
.ln2{{fill:none;stroke:#3A443E;stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}}
.lnm{{fill:none;stroke:{MINT};stroke-width:3;stroke-linecap:round;stroke-linejoin:round}}
.fillo{{fill:{OBS}}}
.lamp{{position:absolute}}
.lamp svg{{width:100%;height:100%;overflow:visible;filter:drop-shadow(0 0 7px currentColor)}}
.chip{{position:absolute;display:flex;align-items:center;gap:14px;font-family:'JetBrains Mono',monospace;font-weight:600;
  font-size:28px;letter-spacing:.1em;color:{SOFT};padding:12px 18px;border:1.5px solid #2C3530;border-radius:8px;background:rgba(10,10,10,.72);white-space:nowrap}}
.chip i{{width:12px;height:12px;border-radius:2px;flex:none}}
.ttl{{position:absolute;left:70px;font-weight:800;letter-spacing:-.03em;line-height:1;white-space:nowrap}}
.card{{position:absolute;background:{CARBON};border:1.5px solid {HAIR};border-radius:8px}}
.mono{{font-family:'JetBrains Mono',monospace}}
"""

HELPERS = r"""
const OFFC = "#232925";
const ON = (s, c, t, d) => tl.to(s, {color: c, duration: d || 0.12, ease: "none"}, t);
const OFF = (s, t, d) => tl.to(s, {color: OFFC, duration: d || 0.18, ease: "none"}, t);
const UP = (s, t, d, y) => tl.fromTo(s, {opacity: 0, y: (y === undefined ? 36 : y)}, {opacity: 1, y: 0, duration: d || 0.55, ease: "expo.out"}, t);
const POP = (s, t, d) => tl.fromTo(s, {opacity: 0, scale: 0.55}, {opacity: 1, scale: 1, duration: d || 0.5, ease: "back.out(2.2)"}, t);
const IN = (s, t, d) => tl.fromTo(s, {opacity: 0}, {opacity: 1, duration: d || 0.4, ease: "power2.out"}, t);
const OUT = (s, t, d) => tl.to(s, {opacity: 0, duration: d || 0.35, ease: "power2.in"}, t);
const DRAW = (s, t, d, st) => tl.fromTo(s, {strokeDashoffset: 1.1}, {strokeDashoffset: 0, duration: d || 1, ease: "power2.inOut", stagger: st || 0}, t);
const TO = (s, v, t) => tl.to(s, v, t);
const FT = (s, a, b, t) => tl.fromTo(s, a, b, t);
"""

def scene(sid, html, js, css="", ending=True):
    d = dur(sid)
    tail = f'OUT("#{sid}-all", {d - 0.32:.3f}, 0.3);\n' if ending else ""
    return f"""<template>
<style>{FONTS}{BASE_CSS}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
<div id="{sid}-all" class="all"><div class="fit"><div id="{sid}-push" class="push"><div id="{sid}-cam" class="cam">
{html}
</div></div></div></div>
</div>
<script>
(function () {{
const tl = gsap.timeline({{paused: true}});
{HELPERS}
{js}
{tail}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""

def js_t(x): return f"{x:.3f}"
def kb(sid, origin="540px 960px", s=1.05):
    """A slow camera drift through the whole scene, so nothing ever sits still."""
    return f'FT("#{sid}-cam", {{scale: 1}}, {{scale: {s}, duration: {dur(sid):.3f}, ease: "none", transformOrigin: "{origin}"}}, 0);\n'

OV = {}

# ================================================================ shared: the instrument cluster
CL_LAMPS = [("engine", AMBER), ("oil", RED), ("battery", RED), ("temp", RED), ("brake", RED), ("seatbelt", RED),
            ("airbag", RED), ("abs", AMBER), ("tpms", AMBER), ("steering", AMBER), ("highbeam", BLUE), ("indicators", GREEN)]
def cl_pos(i): return 150 + (i % 6) * 156, 1010 + (i // 6) * 84

def gauge(cx, cy, r, labels, unit, pre):
    out = [f'<circle class="ln2" cx="{cx}" cy="{cy}" r="{r}"/>', f'<circle class="ln2" cx="{cx}" cy="{cy}" r="{r - 58}" style="stroke:#262D29"/>']
    n = len(labels)
    for k in range(n * 2 - 1):
        a = math.radians(135 + 270 * k / (2 * (n - 1)))
        r0 = r - (24 if k % 2 == 0 else 14)
        out.append(f'<line x1="{cx + r0 * math.cos(a):.1f}" y1="{cy + r0 * math.sin(a):.1f}" x2="{cx + (r - 6) * math.cos(a):.1f}" y2="{cy + (r - 6) * math.sin(a):.1f}" class="{"ln" if k % 2 == 0 else "ln2"}" style="stroke-width:{3 if k % 2 == 0 else 2}"/>')
    for k, lab in enumerate(labels):
        a = math.radians(135 + 270 * k / (n - 1))
        out.append(f'<text x="{cx + (r - 46) * math.cos(a):.1f}" y="{cy + (r - 46) * math.sin(a) + 8:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-weight="500" font-size="21" fill="{GREY}">{lab}</text>')
    out.append(f'<text x="{cx}" y="{cy + 92}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="20" letter-spacing="2" fill="#56605A">{unit}</text>')
    return "".join(out)

def cluster(pre):
    svg = f"""<svg class="art" viewBox="0 0 {W} {H}">
<path class="ln" d="M70 1150 L70 720 C70 590 250 545 540 545 C830 545 1010 590 1010 720 L1010 1150 Q1010 1172 988 1172 L92 1172 Q70 1172 70 1150 Z" style="stroke:#3A443E"/>
{gauge(300, 770, 175, [0, 40, 80, 120, 160, 200], "KM/H", pre)}
{gauge(780, 770, 175, [0, 2, 4, 6, 8], "X1000 R/MIN", pre)}
<line x1="110" y1="962" x2="970" y2="962" class="ln2" style="stroke:#1F2421"/>
<text x="540" y="640" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="22" fill="#56605A">64,210 km</text>
</svg>"""
    nd = "".join(f'<div id="{pre}-n{i}" style="position:absolute;left:{cx - 4}px;top:{770 - 138}px;width:8px;height:138px;border-radius:4px;background:{WHITE};transform-origin:50% 100%;transform:rotate(-135deg)"></div>'
                 f'<div style="position:absolute;left:{cx - 16}px;top:{770 - 16}px;width:32px;height:32px;border-radius:50%;background:{WHITE}"></div>'
                 for i, cx in enumerate([300, 780]))
    lamps = "".join(lamp(f"{pre}-l{i}", c, *cl_pos(i), 58) for i, (c, _) in enumerate(CL_LAMPS))
    return svg + nd + lamps

# ================================================================ r01 the Colombo junction at dusk (the hook)
sid = "r01"
bld, x = [], -160
heights = [150, 210, 120, 260, 180, 300, 140, 230, 170, 120, 280, 160, 210, 130]
ws_ = [70, 60, 80, 54, 74, 58, 66, 70, 60, 78, 56, 72, 64, 80]
k = 0
while x < 1240:
    w_, h_ = ws_[k % len(ws_)], heights[k % len(heights)]
    if 250 < x + w_ and x < 350: x = 352; continue
    bld.append((x, w_, h_)); x += w_ + 6; k += 1
sky = "".join(f'<rect x="{bx}" y="{900 - bh}" width="{bw}" height="{bh}" class="ln2" style="fill:{OBS}"/>' for bx, bw, bh in bld)
wins = []
for j, (bx, bw, bh) in enumerate(bld):
    for q in range(3):
        if (j * 7 + q * 3) % 4 == 0:
            wx, wy = bx + 12 + (q * 17) % max(bw - 24, 1), 900 - bh + 24 + q * 38
            if wy < 880:
                wins.append(f'<rect x="{wx}" y="{wy}" width="10" height="14" fill="{AMBER if (j + q) % 3 else SOFT}" opacity=".55"/>')
tower = """<path class="ln" d="M291 900 L297 568 M309 900 L303 568"/>
<path class="lnm" d="M300 572 C276 556 272 520 300 486 C328 520 324 556 300 572 Z"/>
<path class="lnm" d="M300 572 C290 548 290 516 300 486 M300 572 C310 548 310 516 300 486" style="stroke-width:2"/>
<path class="ln" d="M300 486 L300 370"/>
<path class="ln2" d="M286 640 H314 M288 720 H312 M290 800 H310"/>"""
dash = []
yy, L_ = 910.0, 10.0
while yy < 2400:
    dash.append(f'<path class="ln" d="M540 {yy:.0f} L540 {yy + L_:.0f}" style="stroke-width:{2 + (yy - 900) / 260:.1f};stroke:#59625C"/>')
    yy += L_ * 2.2; L_ *= 1.32
def road_x(y, side): return (470 - (y - 900) * 590 / 1020) if side < 0 else (610 + (y - 900) * 590 / 1020)
zebra = []
for i in range(9):
    for y0, y1 in [(998, 1026)]:
        f0, f1 = i / 9 + 0.012, (i + 1) / 9 - 0.03
        xa0, xb0 = road_x(y0, -1), road_x(y0, 1)
        xa1, xb1 = road_x(y1, -1), road_x(y1, 1)
        p = [(xa0 + (xb0 - xa0) * f0, y0), (xa0 + (xb0 - xa0) * f1, y0), (xa1 + (xb1 - xa1) * f1, y1), (xa1 + (xb1 - xa1) * f0, y1)]
        zebra.append('<path d="M' + " L".join(f"{a:.0f} {b:.0f}" for a, b in p) + f' Z" fill="#3A443E"/>')
tuk = f"""<g id="r01-tuk">
<path class="ln fillo" d="M305 1226 L310 1080 C312 1045 330 1035 390 1035 C450 1035 468 1045 470 1080 L475 1226 Z"/>
<rect class="ln2" x="326" y="1064" width="128" height="66" rx="10"/>
<path class="ln2" d="M314 1160 H466"/>
<rect id="r01-tl1" x="318" y="1172" width="24" height="15" rx="3" fill="#3A1512"/>
<rect id="r01-tl2" x="438" y="1172" width="24" height="15" rx="3" fill="#3A1512"/>
<rect class="ln2" x="362" y="1180" width="56" height="22" rx="3"/>
<rect x="300" y="1222" width="24" height="30" rx="5" fill="#2A302C"/><rect x="456" y="1222" width="24" height="30" rx="5" fill="#2A302C"/>
</g>"""
car = f"""<g id="r01-car">
<path class="ln fillo" d="M592 1230 L596 1150 C598 1125 610 1112 632 1108 L652 1052 C656 1042 668 1036 684 1036 L706 1036 C722 1036 734 1042 738 1052 L758 1108 C780 1112 792 1125 794 1150 L798 1230 Z"/>
<path class="ln2" d="M662 1058 L728 1058 L744 1100 L646 1100 Z"/>
<path id="r01-tl3" d="M600 1130 L640 1124 L640 1146 L598 1150 Z" fill="#3A1512"/>
<path id="r01-tl4" d="M790 1130 L750 1124 L750 1146 L792 1150 Z" fill="#3A1512"/>
<path class="ln2" d="M600 1196 H790"/><rect class="ln2" x="668" y="1160" width="54" height="22" rx="3"/>
<rect x="600" y="1226" width="28" height="26" rx="5" fill="#2A302C"/><rect x="762" y="1226" width="28" height="26" rx="5" fill="#2A302C"/>
</g>"""
bus = """<g><rect class="ln2" x="505" y="906" width="70" height="62" rx="6" style="fill:#0A0A0A"/><path class="ln2" d="M512 920 H568 M512 944 H568"/>
<rect x="510" y="956" width="9" height="6" fill="#7A2A22"/><rect x="561" y="956" width="9" height="6" fill="#7A2A22"/></g>"""
html = f"""
<div style="position:absolute;left:-300px;top:-400px;width:1680px;height:1300px;background:linear-gradient(180deg,{OBS} 0%,#0C1612 62%,#122019 100%)"></div>
<svg class="art" viewBox="0 0 {W} {H}">
{sky}{''.join(wins)}{tower}
<path d="M470 900 L-700 2400 L1780 2400 L610 900 Z" fill="#0D100E"/>
<path class="ln" d="M470 900 L-700 2400 M610 900 L1780 2400" style="stroke:#59625C"/>
<path class="ln2" d="M-300 900 H470 M610 900 H1380"/>
{''.join(dash)}{''.join(zebra)}{bus}{tuk}{car}
<path class="ln" d="M930 1250 L930 690" style="stroke-width:10;stroke:#3A443E"/>
<rect class="ln fillo" x="876" y="378" width="108" height="306" rx="18" style="stroke:#59625C"/>
</svg>
<div id="r01-L0" class="tlamp" style="left:892px;top:394px"></div>
<div id="r01-L1" class="tlamp" style="left:892px;top:492px"></div>
<div id="r01-L2" class="tlamp" style="left:892px;top:590px"></div>
"""
css = f""".tlamp{{position:absolute;width:76px;height:76px;border-radius:50%;background:#171B19;border:2px solid #2A302C}}
#r01-wash{{position:absolute;inset:-600px;background:radial-gradient(circle at 50% 50%,#FF6A50 0%,{RED} 45%,#B3261C 100%);opacity:0}}"""
over = f"""{chip("r01-chip", "COLOMBO · 6:40 PM")}
<div id="r01-t1" class="ttl" style="top:372px;font-size:104px">THE JUNCTION</div>
<div id="r01-t2" class="ttl" style="top:480px;font-size:104px;color:{MINT}">CODE</div>"""
d = dur(sid)
glow = lambda c: f'0 0 46px 14px {c}88, 0 0 120px 40px {c}33'
js = kb(sid, "930px 432px", 1.06) + f"""
tl.set("#r01-L2", {{backgroundColor: "{GREEN}", boxShadow: "{glow(GREEN)}"}}, 0);
IN("#r01-chip", 0.1, 0.4); UP("#r01-t1", 0.2, 0.6, 50); UP("#r01-t2", 0.42, 0.6, 50);
tl.to("#r01-L2", {{backgroundColor: "#171B19", boxShadow: "0 0 0 0 #0000", duration: 0.12}}, 1.05);
tl.to("#r01-L1", {{backgroundColor: "{AMBER}", boxShadow: "{glow(AMBER)}", duration: 0.12}}, 1.08);
tl.to("#r01-L1", {{backgroundColor: "#171B19", boxShadow: "0 0 0 0 #0000", duration: 0.12}}, 1.9);
tl.to("#r01-L0", {{backgroundColor: "{RED}", boxShadow: "{glow(RED)}", duration: 0.12}}, 1.93);
tl.to(["#r01-tl1", "#r01-tl2", "#r01-tl3", "#r01-tl4"], {{fill: "{RED}", duration: 0.15, stagger: 0.06}}, 2.05);
tl.to("#r01-tuk", {{y: 1.6, duration: 0.07, ease: "none", yoyo: true, repeat: {int(d / 0.07) - 2}}}, 0);
OUT(["#r01-t1", "#r01-t2", "#r01-chip"], {d - 1.25:.3f}, 0.3);
tl.to("#r01-push", {{scale: 15, transformOrigin: "930px 432px", duration: 1.05, ease: "power3.in"}}, {d - 1.05:.3f});
tl.to("#r01-wash", {{opacity: 1, duration: 0.45, ease: "power2.in"}}, {d - 0.45:.3f});
"""
OV[sid] = scene(sid, html, js, css, ending=False).replace("</div></div></div>\n</div>", f"</div></div>{over}<div id=\"r01-wash\"></div></div>\n</div>")

# ================================================================ r02 the dashboard speaks the same language
sid = "r02"; d = dur(sid)
html = chip("r02-chip", "YOUR DASHBOARD") + cluster("r02") + f'<div id="r02-wash" style="position:absolute;inset:-600px;background:radial-gradient(circle at 50% 50%,#FF6A50 0%,{RED} 45%,#B3261C 100%)"></div>'
js = kb(sid, "540px 860px", 1.04) + f"""
tl.to("#r02-wash", {{opacity: 0, duration: 0.75, ease: "power2.out"}}, 0.0);
IN("#r02-chip", 0.5, 0.4);
""" + "".join(f'ON("#r02-l{i}", "{RED}", 0.0, 0.01);\n' for i, (c, col) in enumerate(CL_LAMPS) if col == RED) + \
    "".join(f'ON("#r02-l{i}", "{col}", {at(sid, 0, "same") + 0.07 * j:.3f});\n' for j, (i, col) in enumerate([(i, col) for i, (c, col) in enumerate(CL_LAMPS) if col != RED]))
OV[sid] = scene(sid, html, js)

# ================================================================ r03 the colour code
sid = "r03"; d = dur(sid)
ROWS = [("RED", RED, RED_T, "Stop when it’s safe. Get help.", ["oil", "temp", "battery", "brake"], [RED] * 4),
        ("AMBER", AMBER, AMBER_T, "Get it checked soon.", ["engine", "abs", "tpms", "steering"], [AMBER] * 4),
        ("GREEN / BLUE", GREEN, GREEN_T, "Information: something is on.", ["lowbeam", "indicators", "highbeam", "cruise"], [GREEN, GREEN, BLUE, GREEN])]
html = f'<div id="r03-ttl" class="ttl" style="top:300px;font-size:78px">THE COLOUR CODE</div>'
for i, (name, col, tcol, sub, icons, icol) in enumerate(ROWS):
    top = 400 + i * 262
    disc = (f"background:conic-gradient({GREEN} 0 50%,{BLUE} 50% 100%)" if i == 2 else f"background:{col}")
    ic = "".join(lamp(f"r03-i{i}{j}", c, 776 + (j % 2) * 112, 62 + (j // 2) * 104, 62) for j, c in enumerate(icons))
    html += f"""<div id="r03-c{i}" class="card" style="left:70px;top:{top}px;width:940px;height:228px">
<div id="r03-d{i}" style="position:absolute;left:34px;top:54px;width:120px;height:120px;border-radius:50%;{disc};box-shadow:0 0 50px 6px {col}66;opacity:.18"></div>
<div style="position:absolute;left:190px;top:46px;font-size:62px;font-weight:800;letter-spacing:-.02em;color:{tcol}">{name}</div>
<div style="position:absolute;left:192px;top:128px;width:520px;font-size:31px;font-weight:600;line-height:1.25;color:{WHITE}">{sub}</div>
{ic}</div>"""
js = kb(sid) + 'UP("#r03-ttl", 0.0, 0.6);\n'
for i, (name, col, tcol, sub, icons, icol) in enumerate(ROWS):
    t0 = at(sid, i) - 0.25
    js += f'UP("#r03-c{i}", {t0:.3f}, 0.6, 60); tl.to("#r03-d{i}", {{opacity: 1, duration: 0.2}}, {t0 + 0.3:.3f});\n'
    js += "".join(f'ON("#r03-i{i}{j}", "{c}", {t0 + 0.45 + 0.09 * j:.3f});\n' for j, c in enumerate(icol))
OV[sid] = scene(sid, html, js)

# ================================================================ r04 the start-up check
sid = "r04"; d = dur(sid)
ENG = cl_pos(0)
html = f"""<div id="r04-ttl" class="ttl" style="top:300px;font-size:78px">THE START-UP</div>
<div id="r04-ttl2" class="ttl" style="top:386px;font-size:78px;color:{MINT}">CHECK</div>
<div id="r04-btn" style="position:absolute;left:800px;top:300px;width:150px;height:150px;border-radius:50%;border:3px solid #3A443E;background:{CARBON};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px">
<div class="mono" style="font-size:19px;font-weight:600;letter-spacing:.1em;color:{GREY}">ENGINE</div>
<div style="font-size:30px;font-weight:800;letter-spacing:.02em">START</div>
<div class="mono" style="font-size:19px;font-weight:600;letter-spacing:.1em;color:{GREY}">STOP</div></div>
<div id="r04-ring" style="position:absolute;left:794px;top:294px;width:162px;height:162px;border-radius:50%;border:4px solid {MINT};opacity:0"></div>
{cluster("r04")}
<div id="r04-scan" style="position:absolute;left:70px;top:548px;width:10px;height:622px;background:{MINT};box-shadow:0 0 30px 8px {MINT}88;opacity:0"></div>
{chip("r04-k1", "SELF-CHECK", 480)}{chip("r04-k2", "RUNNING", 480, dot=GREEN)}
<div id="r04-hl" style="position:absolute;left:{ENG[0] - 50}px;top:{ENG[1] - 50}px;width:100px;height:100px;border-radius:12px;border:4px solid {AMBER};opacity:0"></div>
<div id="r04-tag" style="position:absolute;left:300px;top:{ENG[1] - 60}px;opacity:0">
<div style="font-size:54px;font-weight:800;letter-spacing:-.02em;color:{AMBER_T};white-space:nowrap">THE ONE TO READ</div></div>"""
t_on = at(sid, 0, "almost")
t_go = at(sid, 2, "go")
js = f"""UP("#r04-ttl", 0.0, 0.6); UP("#r04-ttl2", 0.12, 0.6); IN("#r04-btn", 0.1, 0.4);
tl.to("#r04-btn", {{scale: 0.9, duration: 0.12, yoyo: true, repeat: 1}}, {at(sid, 0) + 0.05:.3f});
FT("#r04-ring", {{opacity: 1, scale: 1}}, {{opacity: 0, scale: 1.5, duration: 0.8, ease: "power2.out"}}, {at(sid, 0) + 0.1:.3f});
""" + "".join(f'ON("#r04-l{i}", "{col}", {t_on + 0.025 * i:.3f}, 0.05);\n' for i, (c, col) in enumerate(CL_LAMPS)) + f"""
tl.to("#r04-n0", {{rotation: 135, duration: 0.7, ease: "power2.inOut", yoyo: true, repeat: 1}}, {t_on:.3f});
tl.to("#r04-n1", {{rotation: 135, duration: 0.7, ease: "power2.inOut", yoyo: true, repeat: 1}}, {t_on:.3f});
IN("#r04-k1", {at(sid, 1) - 0.1:.3f}, 0.3);
tl.fromTo("#r04-scan", {{opacity: 0, x: 0}}, {{opacity: 1, x: 930, duration: 1.1, ease: "power1.inOut"}}, {at(sid, 1):.3f});
tl.to("#r04-scan", {{opacity: 0, duration: 0.2}}, {at(sid, 1) + 1.15:.3f});
OUT("#r04-k1", {t_go - 0.3:.3f}, 0.2); IN("#r04-k2", {t_go - 0.1:.3f}, 0.3);
""" + "".join(f'OFF("#r04-l{i}", {t_go + 0.07 * j:.3f});\n' for j, i in enumerate([3, 9, 1, 6, 11, 4, 8, 2, 10, 5, 7])) + f"""
tl.to("#r04-n1", {{rotation: -135 + 270 * 0.8 / 8, duration: 0.6, ease: "back.out(2)"}}, {t_go:.3f});
OUT(["#r04-k2", "#r04-btn", "#r04-ttl", "#r04-ttl2"], {at(sid, 3) - 0.35:.3f}, 0.3);
tl.to("#r04-cam", {{x: {400 - 1.7 * ENG[0]:.1f}, y: {560 - 1.7 * ENG[1]:.1f}, scale: 1.7, transformOrigin: "0px 0px", duration: 1.1, ease: "power3.inOut"}}, {at(sid, 3) - 0.3:.3f});
tl.to("#r04-hl", {{opacity: 1, duration: 0.25}}, {at(sid, 3) + 0.5:.3f});
tl.to("#r04-hl", {{scale: 1.12, duration: 0.4, yoyo: true, repeat: 5, ease: "sine.inOut"}}, {at(sid, 3) + 0.6:.3f});
"""
# the tag sits outside the camera so it stays sharp and in place
OV[sid] = scene(sid, html.replace(f'<div id="r04-tag"', '<!--tag-->'), js + f'UP("#r04-tag", {at(sid, 3, "one") + 0.7:.3f}, 0.5);\n')
tagdiv = f"""<div id="r04-tag" style="position:absolute;left:70px;top:1000px;width:940px;text-align:center;opacity:0">
<span style="font-size:58px;font-weight:800;letter-spacing:-.02em;color:{AMBER_T}">THE ONE TO READ</span></div>"""
OV[sid] = re.sub(r'<!--tag-->.*?</div></div>', '', OV[sid], flags=re.S)
OV[sid] = OV[sid].replace("</div></div></div>\n</div>", f"</div></div>{tagdiv}</div>\n</div>")

# ================================================================ shared: a hatchback / hybrid side profile
CAR_BODY = ("M120 985 L120 930 C120 905 135 890 165 882 L340 840 C400 790 470 760 590 756 C700 754 790 790 860 845 "
            "L930 868 C960 878 975 900 975 930 L975 985 H870 A70 70 0 0 0 730 985 H360 A70 70 0 0 0 220 985 H120 Z")
def car_side(pre, draw=True, glass=True):
    f = dr if draw else ln
    parts = [f(CAR_BODY, "ln", 'style="fill:none"'),
             f("M375 846 C430 805 490 785 580 782 L586 846 Z", "ln2"),
             f("M612 782 C700 784 760 808 815 846 L612 846 Z", "ln2"),
             f("M600 846 L604 975 M345 862 H900", "ln2"),
             f("M932 880 L966 893", "lnm"), f("M128 904 L152 898", "ln", f'style="stroke:{RED}"'),
             f("M60 1052 H1020", "ln2")]
    for cx in (290, 800):
        parts += [f(f"M{cx + 62} 990 A62 62 0 1 1 {cx - 62} 990 A62 62 0 1 1 {cx + 62} 990", "ln"),
                  f(f"M{cx + 34} 990 A34 34 0 1 1 {cx - 34} 990 A34 34 0 1 1 {cx + 34} 990", "ln2")]
    return "".join(parts)

# ================================================================ r05 hybrids: READY
sid = "r05"; d = dur(sid)
html = f"""{chip("r05-chip", "HYBRIDS & ELECTRIC CARS")}
<div id="r05-pan" class="card" style="left:260px;top:370px;width:560px;height:220px"></div>
{lamp("r05-ready", "ready", 540, 480, 260)}
<div id="r05-k" style="position:absolute;left:0;width:{W}px;top:618px;text-align:center;opacity:0"><span style="font-size:44px;font-weight:800;color:{GREEN_T}">ON</span><span style="font-size:44px;font-weight:700"> and ready to move</span></div>
<svg class="art" viewBox="0 0 {W} {H}" style="top:-60px">{car_side("r05")}</svg>
<div id="r05-snd" style="position:absolute;left:0;width:{W}px;top:606px;display:flex;justify-content:center;align-items:center;gap:22px;opacity:0">
<svg viewBox="0 0 120 80" width="132" height="88"><path d="M10 30 H28 L50 12 V68 L28 50 H10 Z" fill="none" stroke="{SOFT}" stroke-width="4" stroke-linejoin="round"/>
<path id="r05-w" d="M66 28 C74 36 74 44 66 52 M80 18 C94 32 94 48 80 62" fill="none" stroke="{SOFT}" stroke-width="4" stroke-linecap="round"/>
<path id="r05-x" d="M62 10 L112 70" fill="none" stroke="{RED_T}" stroke-width="5" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>
<div style="font-size:46px;font-weight:800;letter-spacing:-.01em">SILENT <span style="color:{GREY}">is not</span> OFF</div></div>"""
js = kb(sid, "540px 900px", 1.04) + f"""IN("#r05-chip", 0.0, 0.4); UP("#r05-pan", 0.1, 0.6);
DRAW("#r05-cam .dr", 0.2, 1.3, 0.03);
ON("#r05-ready", "{GREEN}", {at(sid, 1, "READY") - 0.05:.3f}, 0.15);
FT("#r05-ready", {{scale: 0.9}}, {{scale: 1, duration: 0.6, ease: "back.out(2.5)"}}, {at(sid, 1, "READY") - 0.05:.3f});
UP("#r05-k", {at(sid, 1, "means"):.3f}, 0.5);
OUT("#r05-k", {at(sid, 1, "even") - 0.25:.3f}, 0.2); UP("#r05-snd", {at(sid, 1, "even") - 0.05:.3f}, 0.5);
DRAW("#r05-x", {at(sid, 1, "silent") - 0.1:.3f}, 0.35);
"""
OV[sid] = scene(sid, html, js)

# ================================================================ shared: a temperature gauge (C to H)
def tgauge(pre, cx=770, cy=520, r=150):
    return f"""<svg class="art" viewBox="0 0 {W} {H}">
<path class="ln2" d="M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r} {cy}"/>
<path d="M{cx + r * math.cos(math.radians(-30)):.1f} {cy + r * math.sin(math.radians(-30)):.1f} A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="{RED}" stroke-width="8" stroke-linecap="round" opacity=".8"/>
<path d="M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r * math.cos(math.radians(-150)):.1f} {cy + r * math.sin(math.radians(-150)):.1f}" fill="none" stroke="{BLUE}" stroke-width="8" stroke-linecap="round" opacity=".8"/>
{"".join(f'<line class="ln" x1="{cx + (r - 26) * math.cos(math.radians(a)):.1f}" y1="{cy + (r - 26) * math.sin(math.radians(a)):.1f}" x2="{cx + (r - 8) * math.cos(math.radians(a)):.1f}" y2="{cy + (r - 8) * math.sin(math.radians(a)):.1f}"/>' for a in (-180, -135, -90, -45, 0))}
<text x="{cx - r - 6}" y="{cy + 48}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="34" fill="{SOFT}">C</text>
<text x="{cx + r + 6}" y="{cy + 48}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="34" fill="{SOFT}">H</text>
</svg>
<div id="{pre}-gn" style="position:absolute;left:{cx - 4}px;top:{cy - r + 22}px;width:8px;height:{r - 22}px;border-radius:4px;background:{WHITE};transform-origin:50% 100%;transform:rotate(-86deg)"></div>
<div style="position:absolute;left:{cx - 15}px;top:{cy - 15}px;width:30px;height:30px;border-radius:50%;background:{WHITE}"></div>"""

# ================================================================ r06 a cold hill-country morning: the blue thermometer
sid = "r06"; d = dur(sid)
tea = "".join(f'<path class="tea" d="M-20 {1100 + 30 * k} C300 {1000 + 34 * k} 700 {1020 + 32 * k} 1100 {1080 + 26 * k}" fill="none" stroke="#24533F" stroke-width="10" stroke-linecap="round" stroke-dasharray="16 12"/>' for k in range(4))
mist = "".join(f'<div id="r06-m{k}" style="position:absolute;left:-200px;top:{790 + 110 * k}px;width:1480px;height:{120 + 20 * k}px;background:linear-gradient(90deg,rgba(201,209,204,0) 0%,rgba(201,209,204,.07) 30%,rgba(201,209,204,.025) 60%,rgba(201,209,204,.08) 80%,rgba(201,209,204,0) 100%);border-radius:50%;filter:blur(22px)"></div>' for k in range(3))
html = f"""{chip("r06-chip", "NUWARA ELIYA · 6:30 AM")}
{lamp("r06-l", "temp", 290, 470, 190)}
<div id="r06-g">{tgauge("r06")}</div>
<svg class="art" viewBox="0 0 {W} {H}">
{dr("M860 720 A70 70 0 1 1 720 720 A70 70 0 1 1 860 720", "ln2")}
<path d="M-20 1220 L-20 820 C200 700 380 690 560 760 C740 830 900 700 1100 720 L1100 1220 Z" fill="{OBS}"/>
{dr("M-20 820 C200 700 380 690 560 760 C740 830 900 700 1100 720", "ln2")}
<path d="M-20 1220 L-20 940 C250 850 500 870 700 905 C860 935 960 865 1100 880 L1100 1220 Z" fill="#0B0E0C"/>
{dr("M-20 940 C250 850 500 870 700 905 C860 935 960 865 1100 880", "ln")}
<path d="M-20 1230 L-20 1070 C300 960 700 980 1100 1040 L1100 1230 Z" fill="#0C110E"/>
{dr("M-20 1070 C300 960 700 980 1100 1040", "lnm")}
{tea}</svg>{mist}
<div id="r06-k1" class="chip" style="top:640px;left:120px;color:#9CC2FF;border-color:#24406B"><i style="background:{BLUE}"></i>COLD ENGINE</div>
<div id="r06-k2" class="chip" style="top:640px;left:560px;color:{GREEN_T};border-color:#1E4A35"><i style="background:{MINT}"></i>GO EASY</div>"""
js = kb(sid, "540px 1000px", 1.05) + f"""IN("#r06-chip", 0.0, 0.4); IN("#r06-g", 0.1, 0.5);
DRAW("#r06-cam .dr", 0.0, 1.6, 0.08); tl.fromTo("#r06-cam .tea", {{opacity: 0}}, {{opacity: 1, duration: 0.5, stagger: 0.12}}, 0.9);
""" + "".join(f'FT("#r06-m{k}", {{x: {-80 + 50 * k}}}, {{x: {120 - 60 * k}, duration: {d:.3f}, ease: "none"}}, 0);\n' for k in range(3)) + f"""
ON("#r06-l", "{BLUE}", {at(sid, 0, "blue") - 0.05:.3f}, 0.15); POP("#r06-l", {at(sid, 0, "blue") - 0.1:.3f}, 0.5);
UP("#r06-k1", {at(sid, 0, "engine"):.3f}, 0.5);
UP("#r06-k2", {at(sid, 1) - 0.05:.3f}, 0.5);
tl.to("#r06-gn", {{rotation: -2, duration: {end(sid, 1) - at(sid, 1) + 0.3:.3f}, ease: "power1.inOut"}}, {at(sid, 1):.3f});
OFF("#r06-l", {end(sid, 1) + 0.05:.3f}, 0.3);
OUT("#r06-k1", {end(sid, 1) + 0.05:.3f}, 0.3);
"""
OV[sid] = scene(sid, html, js)

# ================================================================ r07 crawling up the Kandy road: the red thermometer
sid = "r07"; d = dur(sid)
ROAD = "M80 1190 C420 1190 940 1170 940 1080 C940 990 260 1010 240 920 C220 830 860 860 860 770 C860 700 560 700 470 640"
NC = 9
cars = "".join(f'<g id="r07-car{k}"><rect x="-21" y="-12" width="42" height="24" rx="6" fill="{OBS}" stroke="{SOFT}" stroke-width="2.5"/>'
               f'<circle cx="-21" cy="-7" r="3.6" fill="{RED}"/><circle cx="-21" cy="7" r="3.6" fill="{RED}"/></g>' for k in range(NC))
STEPS = [("1", "Pull over safely", WHITE, "Pull"), ("2", "Switch off the engine", WHITE, "switch"), ("3", "Never open a hot radiator cap", RED_T, "never")]
steps = "".join(f"""<div id="r07-s{i}" class="card" style="left:70px;top:{660 + i * 170}px;width:940px;height:146px;{'border-color:#5A2420' if i == 2 else ''}">
<div class="mono" style="position:absolute;left:30px;top:33px;width:80px;height:80px;border-radius:6px;background:{MINT if i < 2 else RED};color:#051B10;font-size:46px;font-weight:700;display:flex;align-items:center;justify-content:center">{n}</div>
<div style="position:absolute;left:140px;top:0;height:146px;display:flex;align-items:center;font-size:{44 if i < 2 else 40}px;font-weight:800;letter-spacing:-.015em;color:{c};white-space:nowrap">{t}</div></div>""" for i, (n, t, c, w) in enumerate(STEPS))
html = f"""{chip("r07-chip", "KANDY ROAD · TRAFFIC · AC ON")}
{lamp("r07-l", "temp", 290, 470, 190)}
<div id="r07-g">{tgauge("r07")}</div>
<div id="r07-scene"><svg class="art" viewBox="0 0 {W} {H}">
{dr("M-20 760 C180 620 380 580 540 620 C700 660 880 580 1100 650", "ln2")}
<path d="{ROAD}" fill="none" stroke="#2A322D" stroke-width="64" stroke-linecap="round" stroke-linejoin="round"/>
<path id="r07-road" d="{ROAD}" fill="none" stroke="#0F1311" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{ROAD}" fill="none" stroke="#4A544E" stroke-width="3" stroke-dasharray="16 16"/>
{cars}</svg></div>
<div id="r07-dim" style="position:absolute;left:0;top:620px;width:{W}px;height:620px;background:{OBS};opacity:0"></div>
{steps}"""
road_js = r"""
const road = document.querySelector("#r07-road"), RL = road.getTotalLength(), prog = {p: 0};
const F = [0.04, 0.13, 0.22, 0.33, 0.44, 0.55, 0.66, 0.76, 0.86];
function placeCars() {
  F.forEach((f, k) => {
    const dd = Math.min(f + prog.p, 0.985) * RL, a = road.getPointAtLength(dd), b = road.getPointAtLength(dd + 3);
    const ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
    document.querySelector("#r07-car" + k).setAttribute("transform", `translate(${a.x.toFixed(1)} ${a.y.toFixed(1)}) rotate(${ang.toFixed(1)})`);
  });
}
placeCars();
"""
js = road_js + f'tl.fromTo(prog, {{p: 0}}, {{p: 0.035, duration: {d:.3f}, ease: "none", immediateRender: true, onUpdate: placeCars}}, 0);\n' + \
    'tl.set("#r07-gn", {rotation: -4}, 0);\n' + f"""IN("#r07-chip", 0.0, 0.4); IN("#r07-g", 0.05, 0.4); IN("#r07-scene", 0.0, 0.4);
DRAW("#r07-cam .dr", 0.0, 1.2);
tl.to("#r07-gn", {{rotation: 78, duration: 2.2, ease: "power2.in"}}, {at(sid, 0) + 0.1:.3f});
tl.to("#r07-gn", {{rotation: 74, duration: 0.12, yoyo: true, repeat: 9, ease: "sine.inOut"}}, {at(sid, 0) + 2.3:.3f});
ON("#r07-l", "{RED}", {at(sid, 0, "red") - 0.05:.3f}, 0.15); POP("#r07-l", {at(sid, 0, "red") - 0.1:.3f}, 0.5);
tl.to("#r07-dim", {{opacity: 0.82, duration: 0.5}}, {at(sid, 1) - 0.35:.3f});
""" + "".join(f'UP("#r07-s{i}", {at(sid, 1, w) - 0.15:.3f}, 0.5, 50);\n' for i, (n, t, c, w) in enumerate(STEPS))
OV[sid] = scene(sid, html, js)

# ================================================================ r08 at the petrol shed: the amber engine light
sid = "r08"; d = dur(sid)
CHIPS = [("Don’t panic", "chk", "Don't"), ("Book a check", "chk", "Book"), ("Ask what it means", "chk", "ask"), ("Not just “switch it off”", "x", "not")]
chk_svg = f'<svg viewBox="0 0 24 24" width="34" height="34"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="{GREEN_T}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
x_svg = f'<svg viewBox="0 0 24 24" width="34" height="34"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="{RED_T}" stroke-width="3" stroke-linecap="round"/></svg>'
chips = "".join(f"""<div id="r08-c{i}" style="position:absolute;left:70px;top:{935 + i * 76}px;height:64px;display:flex;align-items:center;gap:16px;padding:0 24px 0 18px;border-radius:8px;
{'background:' + CARBON + ';border:1.5px solid ' + HAIR if k == 'chk' else 'border:1.5px dashed #59625C'};font-size:36px;font-weight:{800 if k == 'chk' else 600};color:{WHITE if k == 'chk' else GREY};white-space:nowrap">
{chk_svg if k == 'chk' else x_svg}{t}</div>""" for i, (t, k, w) in enumerate(CHIPS))
html = f"""{chip("r08-chip", "AT THE PETROL SHED")}
<svg class="art" viewBox="0 0 {W} {H}">
{dr("M70 380 H1010 V450 H70 Z", "ln")}
{dr("M200 450 V880 M880 450 V880", "ln", 'style="stroke-width:6"')}
{dr("M250 640 H370 V880 H250 Z M268 664 H352 V720 H268 Z M370 700 C420 700 420 760 430 800 L450 820", "ln")}
<g transform="translate(364 322.5) scale(.55)" style="vector-effect:non-scaling-stroke">{car_side("r08").replace('class="ln', 'vector-effect="non-scaling-stroke" class="ln')}</g>
{dr("M40 880 H1040", "ln2")}
</svg>
<div id="r08-sign" class="mono" style="position:absolute;left:70px;top:380px;width:940px;height:70px;display:flex;align-items:center;justify-content:center;gap:28px;font-size:26px;font-weight:700;letter-spacing:.12em;color:{SOFT}">PETROL 92<span style="color:#3A443E">|</span>PETROL 95<span style="color:#3A443E">|</span>DIESEL</div>
<div id="r08-b" class="card" style="left:600px;top:480px;width:300px;height:190px;border-color:#5A4512"></div>
{lamp("r08-l", "engine", 750, 575, 140)}
{chips}"""
js = kb(sid, "540px 700px", 1.04) + f"""IN("#r08-chip", 0.0, 0.4); DRAW("#r08-cam .dr", 0.0, 1.3, 0.04); IN("#r08-sign", 0.6, 0.4);
POP("#r08-b", {at(sid, 0, "amber") - 0.25:.3f}, 0.45);
ON("#r08-l", "{AMBER}", {at(sid, 0, "amber"):.3f}, 0.15); POP("#r08-l", {at(sid, 0, "amber") - 0.15:.3f}, 0.5);
""" + "".join(f'UP("#r08-c{i}", {at(sid, 1 if i == 0 else 2, w) - 0.12:.3f}, 0.45, 30);\n' for i, (t, k, w) in enumerate(CHIPS))
OV[sid] = scene(sid, html, js)

# ================================================================ r09 many of our cars came from Japan
sid = "r09"; d = dur(sid)
ARC = "M850 455 Q560 250 248 640"
html = f"""{chip("r09-chip", "RECONDITIONED CARS")}
<svg class="art" viewBox="0 0 {W} {H}">
{dr("M838 520 C852 488 868 462 892 442 C918 420 936 392 944 360 M948 346 C952 330 956 318 962 306 M824 538 C812 552 798 560 786 566 M880 470 C872 480 866 490 860 500", "ln", 'style="stroke-width:6"')}
{dr("M248 652 C268 662 280 700 273 730 C266 756 243 766 230 750 C218 730 222 690 248 652 Z", "lnm", 'style="fill:#0F241A"')}
<path id="r09-arc" d="{ARC}" fill="none" stroke="{MINT}" stroke-width="3" stroke-dasharray="10 12" opacity=".9"/>
<g id="r09-ship"><path d="M-30 -2 H30 L20 14 H-20 Z M-12 -2 V-14 H12 V-2" fill="{OBS}" stroke="{WHITE}" stroke-width="3" stroke-linejoin="round"/></g>
<text id="r09-jp" x="900" y="600" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="28" letter-spacing="3" fill="{SOFT}">JAPAN</text>
<text id="r09-sl" x="250" y="820" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="28" letter-spacing="3" fill="{GREEN_T}">SRI LANKA</text>
</svg>
<div id="r09-scr" class="card" style="left:70px;top:880px;width:940px;height:320px">
<div style="position:absolute;inset:14px;border:1.5px solid #262D29;border-radius:6px"></div>
<div id="r09-ja" style="position:absolute;left:220px;top:56px;font-family:'IPA Gothic';font-size:66px;color:{WHITE};white-space:nowrap">エンジン警告灯</div>
<div id="r09-en" class="mono" style="position:absolute;left:224px;top:146px;font-size:28px;font-weight:600;letter-spacing:.1em;color:{GREY}">“ENGINE WARNING LIGHT”</div>
<div id="r09-same" style="position:absolute;left:52px;top:222px;display:flex;align-items:center;gap:16px">
<i style="width:30px;height:30px;border-radius:50%;background:{RED};box-shadow:0 0 18px {RED}"></i><i style="width:30px;height:30px;border-radius:50%;background:{AMBER};box-shadow:0 0 18px {AMBER}"></i><i style="width:30px;height:30px;border-radius:50%;background:{GREEN};box-shadow:0 0 18px {GREEN}"></i>
<span style="margin-left:12px;font-size:38px;font-weight:800;letter-spacing:-.01em">Same colours. Same meaning.</span></div>
</div>
{lamp("r09-l", "engine", 140, 990, 120)}"""
ship_js = r"""
const arc = document.querySelector("#r09-arc"), AL = arc.getTotalLength(), sp = {p: 0};
function placeShip() {
  const a = arc.getPointAtLength(sp.p * AL), b = arc.getPointAtLength(Math.min(sp.p * AL + 3, AL));
  const ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
  document.querySelector("#r09-ship").setAttribute("transform", `translate(${a.x.toFixed(1)} ${a.y.toFixed(1)}) rotate(${(Math.abs(ang) > 90 ? ang + 180 : ang).toFixed(1)}) ${Math.abs(ang) > 90 ? "scale(-1 1)" : ""}`);
}
placeShip();
"""
js = kb(sid, "540px 700px", 1.04) + ship_js + f"""IN("#r09-chip", 0.0, 0.4);
DRAW("#r09-cam .dr", 0.0, 1.0, 0.2); IN("#r09-jp", 0.3, 0.4); IN("#r09-sl", 0.6, 0.4);
FT("#r09-arc", {{strokeDashoffset: 300}}, {{strokeDashoffset: 0, duration: {d:.3f}, ease: "none"}}, 0);
IN("#r09-arc", 0.2, 0.5);
tl.fromTo(sp, {{p: 0}}, {{p: 1, duration: {at(sid, 0, "so") - 0.2:.3f}, ease: "power1.inOut", immediateRender: true, onUpdate: placeShip}}, 0.4);
IN("#r09-ship", 0.35, 0.3);
UP("#r09-scr", {at(sid, 0, "screens") - 0.3:.3f}, 0.55, 50);
ON("#r09-l", "{AMBER}", {at(sid, 0, "screens"):.3f}, 0.15); IN("#r09-l", {at(sid, 0, "screens") - 0.3:.3f}, 0.4);
IN("#r09-ja", {at(sid, 0, "Japanese") - 0.1:.3f}, 0.3); IN("#r09-en", {at(sid, 0, "Japanese") + 0.5:.3f}, 0.4);
UP("#r09-same", {at(sid, 1, "colours") - 0.1:.3f}, 0.5, 20);
"""
OV[sid] = scene(sid, html, js)

# ================================================================ r10 keep your owner's manual handy
sid = "r10"; d = dur(sid)
pg = ""
for side, codes in [(0, ["oil", "battery", "temp"]), (1, ["engine", "abs", "tpms"])]:
    for j, c in enumerate(codes):
        x0 = 210 if side == 0 else 630
        pg += lamp(f"r10-i{side}{j}", c, x0, 720 + j * 130, 70, GREY)
        pg += f'<div class="r10-tx" style="position:absolute;left:{x0 + 56}px;top:{702 + j * 130}px;width:190px;height:10px;border-radius:3px;background:#2A302C"></div><div class="r10-tx" style="position:absolute;left:{x0 + 56}px;top:{726 + j * 130}px;width:130px;height:10px;border-radius:3px;background:#202622"></div>'
html = f"""{chip("r10-chip", "OWNER’S MANUAL")}
<div id="r10-t1" class="ttl" style="top:360px;font-size:76px">SYMBOLS DIFFER</div>
<div id="r10-t2" class="ttl" style="top:444px;font-size:76px;color:{GREY}">BETWEEN MODELS</div>
<svg class="art" viewBox="0 0 {W} {H}">
{dr("M540 600 C440 570 260 560 140 580 L140 1080 C260 1060 440 1070 540 1100 Z", "ln", 'style="fill:#0E110F"')}
{dr("M540 600 C640 570 820 560 940 580 L940 1080 C820 1060 640 1070 540 1100 Z", "ln", 'style="fill:#0E110F"')}
{dr("M540 600 L540 1100", "ln2")}
</svg>{pg}"""
js = kb(sid, "540px 840px", 1.05) + f"""IN("#r10-chip", 0.0, 0.3); UP("#r10-t1", 0.05, 0.5); UP("#r10-t2", {at(sid, 0, "between") - 0.2:.3f}, 0.5);
DRAW("#r10-cam .dr", 0.0, 0.9, 0.08);
tl.fromTo(".r10-tx", {{opacity: 0}}, {{opacity: 1, duration: 0.3, stagger: 0.05}}, 0.6);
""" + "".join(f'IN("#r10-i{s}{j}", {0.55 + 0.08 * (s * 3 + j):.3f}, 0.3);\n' for s in range(2) for j in range(3)) + f"""
ON("#r10-i10", "{AMBER}", {at(sid, 0, "manual") - 0.1:.3f}, 0.2); ON("#r10-i02", "{RED}", {at(sid, 0, "manual") + 0.1:.3f}, 0.2);
"""
OV[sid] = scene(sid, html, js)

# ================================================================ r11 look up any light in MotorPal
sid = "r11"; d = dur(sid)
TILES = [("oil", RED, "Stop safely"), ("temp", RED, "Stop safely"), ("battery", RED, "Stop safely"),
         ("engine", AMBER, "Check soon"), ("abs", AMBER, "Check soon"), ("tpms", AMBER, "Check soon"),
         ("highbeam", BLUE, "Information"), ("ready", GREEN, "Information"), ("indicators", GREEN, "Information")]
tiles = ""
for i, (c, col, lv) in enumerate(TILES):
    tx, ty = 326 + (i % 3) * 146, 640 + (i // 3) * 158
    tiles += f"""<div id="r11-t{i}" style="position:absolute;left:{tx}px;top:{ty}px;width:136px;height:146px;border-radius:8px;background:{CARBON};border:1.5px solid {HAIR}">
<div class="lamp" style="left:34px;top:22px;width:68px;height:68px;color:{col}">{svgicon(c)}</div>
<div class="mono" style="position:absolute;left:0;width:136px;top:104px;text-align:center;font-size:14px;font-weight:600;letter-spacing:.04em;color:{GREY}">{lv}</div></div>"""
html = f"""<div id="r11-ph" style="position:absolute;left:290px;top:300px;width:500px;height:930px;border-radius:56px;border:3px solid #3A443E;background:{OBS}">
<div style="position:absolute;left:200px;top:18px;width:100px;height:26px;border-radius:13px;background:#1A1F1C"></div></div>
<div id="r11-ui">
<div style="position:absolute;left:326px;top:372px;font-size:38px;font-weight:700;letter-spacing:-.02em">Dashboard lights</div>
<div style="position:absolute;left:326px;top:424px;width:430px;font-size:18px;line-height:1.35;color:{GREY}">Tap the light you see to find out what it means and what to do.</div>
<div style="position:absolute;left:326px;top:492px;width:428px;height:56px;border-radius:6px;background:{CARBON};border:1.5px solid {HAIR};display:flex;align-items:center;padding:0 16px;gap:10px">
<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="{GREY}" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/></svg>
<span id="r11-q" style="font-size:20px;color:{GREY}">Search, e.g. oil, battery, tyre</span></div>
<div style="position:absolute;left:326px;top:568px;display:flex;gap:8px">{''.join(f'<span class="mono" style="font-size:15px;font-weight:600;padding:7px 12px;border-radius:6px;{"background:rgba(0,168,107,.12);color:" + GREEN_T + ";border:1.5px solid " + MINT if j == 0 else "color:" + GREY + ";border:1.5px solid " + HAIR}">{w}</span>' for j, w in enumerate(["All", "Red", "Amber", "Info"]))}</div>
{tiles}
<div id="r11-sel" style="position:absolute;left:{326 + 146 - 4}px;top:{640 - 4}px;width:144px;height:154px;border-radius:10px;border:3px solid {MINT};opacity:0"></div>
</div>"""
js = f"""FT("#r11-ph", {{y: 260, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.7, ease: "expo.out"}}, 0);
FT("#r11-ui", {{y: 260, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.7, ease: "expo.out"}}, 0);
tl.fromTo("#r11-ui [id^=r11-t]", {{opacity: 0, scale: 0.85}}, {{opacity: 1, scale: 1, duration: 0.35, stagger: 0.05, ease: "back.out(2)"}}, 0.35);
POP("#r11-sel", {at(sid, 0, "MotorPal") - 0.2:.3f}, 0.4);
tl.to(["#r11-ph", "#r11-ui"], {{scale: 0.82, opacity: 0, y: -60, duration: 0.5, ease: "power2.in", transformOrigin: "540px 760px"}}, {d - 0.5:.3f});
"""
OV[sid] = scene(sid, html, js, ending=False)

# ================================================================ r12 the logo, then the tagline
sid = "r12"; d = dur(sid)
SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', open(f"{P}/assets/logo/motorpal-logo-dark.svg").read())
segs = "".join(f'<path class="seg" d="{dd}" fill="{MINT}"/>' for dd in SEG)
t_tag = at(sid, 0)
t_name = t_tag - 0.95
TW = ["Know", "your", "vehicle", "better."]
tag_spans = "".join(f'<span id="r12-w{i}" style="display:inline-block;margin-right:{0 if i == 3 else 16}px;{"color:" + BRIGHT if i == 3 else ""}">{w}</span>' for i, w in enumerate(TW))
html = f"""<div style="position:absolute;inset:-600px;background:{OBS}"></div>
<div id="r12-logo" style="position:absolute;left:90px;top:700px;width:900px;height:265px">
<svg viewBox="0 0 1360 400" width="900" height="265" style="overflow:visible">
<defs><clipPath id="r12-clip"><rect id="r12-cr" x="380" y="0" width="0" height="400"/></clipPath></defs>
<g transform="translate(40 40) scale(0.625)">
<mask id="r12-m" maskUnits="userSpaceOnUse" x="0" y="0" width="520" height="520"><path id="r12-wedge" d="M256 282 Z" fill="#fff"/></mask>
<g mask="url(#r12-m)">{segs}</g>
<path id="r12-needle" d="M256 282 L172 345" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none" opacity="0"/>
<circle id="r12-hub" cx="256" cy="282" r="0" fill="#FFFFFF"/>
</g>
<g clip-path="url(#r12-clip)"><text x="410" y="262" font-family="Plus Jakarta Sans" font-weight="700" font-size="190" letter-spacing="-7.6"><tspan fill="#FFFFFF">Motor</tspan><tspan fill="{MINT}">Pal</tspan></text></g>
</svg></div>
<svg viewBox="0 0 900 80" width="900" height="80" style="position:absolute;left:90px;top:960px;overflow:visible">
<path id="r12-pl" d="M0 40 H380 L404 40 L420 8 L442 72 L462 22 L478 40 H900" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>
</svg>
<div id="r12-tag" style="position:absolute;left:0;width:{W}px;top:1064px;text-align:center;font-weight:700;font-size:68px;letter-spacing:-.02em;white-space:nowrap">{tag_spans}</div>
<div id="r12-cta" class="mono" style="position:absolute;left:0;width:{W}px;top:1180px;text-align:center;font-size:28px;font-weight:600;letter-spacing:.12em;color:{GREY}">DASHBOARD LIGHTS GUIDE · IN THE APP</div>"""
LOGO_JS = r"""
const DC = [256, 282], DR = 200, NL = Math.hypot(96, 50), NEND = Math.atan2(-50, 96) * 180 / Math.PI + 360;
function wedge(a) {
  const r = Math.PI / 180, x0 = DC[0] + DR * Math.cos(135 * r), y0 = DC[1] + DR * Math.sin(135 * r);
  const x1 = DC[0] + DR * Math.cos(a * r), y1 = DC[1] + DR * Math.sin(a * r);
  return a <= 135.01 ? "M256 282 Z" : `M256 282 L${x0.toFixed(2)} ${y0.toFixed(2)} A${DR} ${DR} 0 ${a - 135 > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)} Z`;
}
function needle(a) {
  const r = a * Math.PI / 180;
  return `M256 282 L${(256 + NL * Math.cos(r)).toFixed(2)} ${(282 + NL * Math.sin(r)).toFixed(2)}`;
}
const sw = {a: 135}, nd = {a: 135};
"""
T0 = t_name - 1.6
js = LOGO_JS + f"""tl.to(sw, {{a: 406, duration: 1.1, ease: "power2.inOut", onUpdate: () => document.querySelector("#r12-wedge").setAttribute("d", wedge(sw.a))}}, {T0:.3f});
tl.to("#r12-hub", {{attr: {{r: 30}}, duration: 0.45, ease: "back.out(2.4)"}}, {T0 + 0.45:.3f});
tl.to("#r12-needle", {{opacity: 1, duration: 0.2}}, {T0 + 0.55:.3f});
tl.fromTo(nd, {{a: 135}}, {{a: NEND, duration: 1.3, ease: "back.out(1.4)", immediateRender: true, onUpdate: () => document.querySelector("#r12-needle").setAttribute("d", needle(nd.a))}}, {T0 + 0.55:.3f});
tl.to("#r12-cr", {{attr: {{width: 1000}}, duration: 1.1, ease: "expo.out"}}, {t_name - 0.25:.3f});
tl.to("#r12-logo", {{y: -40, duration: 1.3, ease: "power3.inOut"}}, {t_name + 0.5:.3f});
tl.to("#r12-pl", {{strokeDashoffset: 0, duration: 1.5, ease: "power2.inOut"}}, {t_name + 0.7:.3f});
""" + "".join(f'tl.fromTo("#r12-w{i}", {{opacity: 0, y: 22}}, {{opacity: 1, y: 0, duration: 0.6, ease: "expo.out"}}, {w:.3f});\n'
              for i, w in enumerate([t_tag + 0.0, t_tag + 0.22, t_tag + 0.45, t_tag + 0.82])) + \
    f'UP("#r12-cta", {t_tag + 1.9:.3f}, 0.6, 16);\n'
OV[sid] = scene(sid, html, js, ending=False)

os.makedirs(f"{P}/compositions", exist_ok=True)
for k, h in OV.items():
    open(f"{P}/compositions/{k}.html", "w").write(h)

# ================================================================ captions: big, word by word, inside the Reels safe area
groups = []
for sid, si, a, b, w in WORDS:
    if sid == "r12": continue   # the tagline is on screen already
    g = groups[-1] if groups else None
    txt = " ".join(x[4] for x in g["w"]) if g else ""
    if not g or g["key"] != (sid, si) or len(g["w"]) >= 4 or len(txt) + len(w) > 22 or re.search(r"[,:.?]$", g["w"][-1][4]):
        groups.append({"key": (sid, si), "w": []}); g = groups[-1]
    g["w"].append((sid, si, a, b, w))
cap_html, cap_js = "", ""
for gi, g in enumerate(groups):
    a0, b1 = g["w"][0][2], g["w"][-1][3]
    nxt = groups[gi + 1]["w"][0][2] if gi + 1 < len(groups) else b1 + 1
    out_t = min(b1 + 0.35, nxt - 0.16)
    spans = " ".join(f'<span id="cw{gi}_{k}">{w[4]}</span>' for k, w in enumerate(g["w"]))
    cap_html += f'<div id="cg{gi}" class="cg"><span class="bx">{spans}</span></div>\n'
    cap_js += f'tl.fromTo("#cg{gi}", {{opacity: 0, y: 14, scale: 0.96}}, {{opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "power2.out"}}, {max(a0 - 0.06, 0):.3f});\n'
    cap_js += f'tl.to("#cg{gi}", {{opacity: 0, duration: 0.08}}, {out_t:.3f});\n'
    for k, w in enumerate(g["w"]):
        cap_js += f'tl.to("#cw{gi}_{k}", {{color: "{BRIGHT}", duration: 0.05}}, {w[2]:.3f}); tl.to("#cw{gi}_{k}", {{color: "{WHITE}", duration: 0.1}}, {w[3]:.3f});\n'
open(f"{P}/compositions/captions.html", "w").write(f"""<template>
<style>{FONTS}
#root{{position:absolute;inset:0;width:{W}px;height:{H}px}}
.cg{{position:absolute;left:90px;width:900px;top:1112px;text-align:center;opacity:0}}
.bx{{display:inline;font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:58px;line-height:1.24;letter-spacing:-.015em;color:rgba(255,255,255,.62);
  background:rgba(10,10,10,.78);padding:4px 20px;border-radius:8px;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
</style>
<div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{cap_html}</div>
<script>
(function () {{
const tl = gsap.timeline({{paused: true}});
{cap_js}
window.__timelines["captions"] = tl;
}})();
</script>
</template>
""")

# ================================================================ index
hosts = "".join(f'<div id="{k}" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{SCHED[k]["start"]}" data-duration="{SCHED[k]["dur"]}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>\n' for k in OV)
cap_host = (f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:7"></div>\n' if CAPTIONS else "")
open(f"{P}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-composition-variables='[]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>MotorPal | The junction code (dashboard lights reel)</title>
<script src="assets/js/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{OBS}}}
#bg{{position:absolute;inset:0;background-color:{OBS};
  background-image:linear-gradient(#111312 1px,transparent 1px),linear-gradient(90deg,#111312 1px,transparent 1px);
  background-size:48px 48px;background-position:-1px -1px;z-index:0}}
#vig{{position:absolute;inset:0;z-index:8;pointer-events:none;background:radial-gradient(ellipse 80% 70% at 50% 45%,rgba(10,10,10,0) 55%,rgba(10,10,10,.7) 100%)}}
#grain{{position:absolute;inset:0;z-index:9;pointer-events:none;opacity:.035;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23n)'/></svg>");background-size:320px 320px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="bg" data-layout-ignore></div>
{hosts}{cap_host}<div id="vig" data-layout-ignore></div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
<div id="grain" data-layout-ignore></div>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
</div>
</body>
</html>
""")
print("built", len(OV), "scenes,", len(groups), "caption groups, total", TOTAL)
