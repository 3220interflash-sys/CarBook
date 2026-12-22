"""Builds the HyperFrames compositions for the MotorPal dashboard-lights reel (1080 x 1920), second design.
The whole reel is seen from the driver's seat: Sri Lankan roads through the windscreen, and a detailed
instrument cluster the camera moves in on. Lessons appear on the cluster's own screen, as a real car shows them.

Run: python3 tools/build.py [--no-captions]
- compositions/w1..w5.html : the world outside the windscreen (junction, home lane, hill country, Kandy road, petrol shed)
- compositions/car.html    : the car interior: windscreen frame, mirror, dash, cluster, steering wheel, phone
- compositions/title.html, captions.html, endcard.html, index.html
All times come from the voice-over (tools/timing.py)."""
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import SCHED, TOTAL, VO, WORDS, at, end, dur, P

CAPTIONS = "--no-captions" not in sys.argv
W, H = 1080, 1920
MINT, BRIGHT, OBS, CARBON, HAIR, GREY, WHITE, SOFT = "#00A86B", "#00C47F", "#0A0A0A", "#121413", "#1F2421", "#8A948E", "#FFFFFF", "#C9D1CC"
RED, AMBER, GREEN, BLUE = "#FF4636", "#FFB21A", "#2FD27A", "#3D8BFF"
LOFF = "#141816"          # an unlit symbol is almost invisible, as on a real cluster
NEEDLE = "#FF6A3D"

FONTS = "".join(
    f"@font-face{{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]) + "".join(
    f"@font-face{{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Medium", 500), ("SemiBold", 600), ("Bold", 700)]) + \
    "@font-face{font-family:'IPA Gothic';src:url('assets/fonts/ipa-gothic/ipag.ttf');font-weight:400}\n"

APP = open(os.path.join(P, "..", "..", "..", "app.js")).read()
ICONS = {m.group(1): m.group(2).replace('font-family="sans-serif"', 'font-family="Plus Jakarta Sans"')
         for m in re.finditer(r"\{ code: '(\w+)'.*?icon: '([^']*)' \}", APP)}
ICONS["ready"] = ICONS["ready"].replace('font-size="6"', 'font-size="5.1"')
ICONS["book"] = '<path d="M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5v13c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5z"/><path d="M12 6v13.5"/>'

def svgicon(code, sw=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[code]}</svg>')

def T(sid, local=0.0): return SCHED[sid]["start"] + local
def A(sid, si, w=None): return T(sid, at(sid, si, w))

HELPERS = r"""
const ON = (s, c, t, d) => tl.to(s, {color: c, duration: d || 0.1, ease: "none"}, t);
const OFF = (s, t, d) => tl.to(s, {color: "#141816", duration: d || 0.18, ease: "none"}, t);
const SHOW = (s, t, d) => tl.to(s, {opacity: 1, duration: d || 0.3, ease: "power2.out"}, t);
const HIDE = (s, t, d) => tl.to(s, {opacity: 0, duration: d || 0.25, ease: "power2.in"}, t);
"""

def comp(cid, html, js, css="", dur_=None):
    return f"""<template>
<style>{FONTS}
#root{{position:absolute;inset:0;width:{W}px;height:{H}px;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;color:{WHITE}}}
.cam{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.art{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:visible}}
.mono{{font-family:'JetBrains Mono',monospace}}
{css}</style>
<div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
{html}
</div>
<script>
(function () {{
const tl = gsap.timeline({{paused: true}});
{HELPERS}
{js}
window.__timelines["{cid}"] = tl;
}})();
</script>
</template>
"""

# ================================================================ the camera: one move shared by the car and the world
WIDE, CLOSE = (1.0, 0, 0), (1.4, 0, -570)
PHONE = (2.1, -714, 330)
MOVES = [  # (global start, duration, framing)
    (T("r01", dur("r01") - 1.15), 1.1, CLOSE),
    (T("r06", 0.0), 1.2, WIDE),
    (A("r07", 1) - 0.45, 0.9, CLOSE),
    (T("r08", 0.0), 1.0, WIDE),
    (A("r08", 1) - 0.4, 0.9, CLOSE),
    (T("r11", 0.0), 1.0, PHONE),
]
def frame_at(t):
    f = WIDE
    for t0, d, fr_ in MOVES:
        if t0 + d <= t + 1e-6: f = fr_
    return f
def cam_js(sel, c0, c1):
    """Camera moves for one composition that plays from global c0 to c1."""
    s, x, y = frame_at(c0)
    js = f'tl.set("{sel}", {{scale: {s}, x: {x}, y: {y}, transformOrigin: "540px 1110px"}}, 0);\n'
    for t0, d, (s, x, y) in MOVES:
        if c0 - 1e-6 <= t0 < c1:
            js += f'tl.to("{sel}", {{scale: {s}, x: {x}, y: {y}, duration: {d}, ease: "power2.inOut"}}, {t0 - c0:.3f});\n'
    return js

def glow(id_, cx, cy, r, color, op=0.0, blur=14, extra=""):
    return f'<circle id="{id_}" cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="{op}" filter="url(#bl{blur})" {extra}/>'
def blur_defs(*ns):
    return "".join(f'<filter id="bl{n}" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="{n}"/></filter>' for n in ns)
def lg(id_, stops, x2=0, y2=1):
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"

def quad(q, u0, u1, v0, v1):
    """A patch of a perspective facade. q = near-bottom, far-bottom, far-top, near-top."""
    (nbx, nby), (fbx, fby), (ftx, fty), (ntx, nty) = q
    def pt(u, v):
        bx, by = nbx + (fbx - nbx) * u, nby + (fby - nby) * u
        tx, ty = ntx + (ftx - ntx) * u, nty + (fty - nty) * u
        return bx + (tx - bx) * v, by + (ty - by) * v
    p = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in p) + " Z"

# ---------------------------------------------------------------- vehicles seen from behind
def tuk(x, y, s, pre):
    return f"""<g transform="translate({x} {y}) scale({s})"><g id="{pre}-tuk">
<path d="M8 186 L12 52 C14 20 40 8 85 8 C130 8 156 20 158 52 L162 186 Z" fill="#0B0D0C" stroke="#26302B" stroke-width="2"/>
<path d="M20 30 C40 14 130 14 150 30" fill="none" stroke="#4A5650" stroke-width="3" stroke-linecap="round"/>
<rect x="28" y="44" width="114" height="62" rx="10" fill="#161D1A"/>
<path d="M34 98 C60 90 110 90 136 98" stroke="#2A3530" stroke-width="2" fill="none"/>
<rect x="18" y="130" width="134" height="40" rx="6" fill="#101412"/>
{glow(pre + "-tg1", 30, 146, 22, RED, 0.15, 8)}{glow(pre + "-tg2", 140, 146, 22, RED, 0.15, 8)}
<rect id="{pre}-tl1" x="20" y="140" width="20" height="12" rx="3" fill="#5A1812"/>
<rect id="{pre}-tl2" x="130" y="140" width="20" height="12" rx="3" fill="#5A1812"/>
<rect x="62" y="146" width="46" height="18" rx="2" fill="#C9C2A6" opacity=".55"/>
<rect x="2" y="180" width="20" height="26" rx="4" fill="#050605"/><rect x="148" y="180" width="20" height="26" rx="4" fill="#050605"/>
</g></g>"""

def car_rear(x, y, s, pre, body="#0E1110"):
    return f"""<g transform="translate({x} {y}) scale({s})">
<path d="M0 194 L4 114 C6 89 18 76 40 72 L60 16 C64 6 76 0 92 0 L114 0 C130 0 142 6 146 16 L166 72 C188 76 200 89 202 114 L206 194 Z" fill="{body}" stroke="#2A332E" stroke-width="2"/>
<path d="M70 22 L136 22 L152 64 L54 64 Z" fill="#1A2420"/>
<path d="M62 26 C90 22 116 22 132 26" stroke="#3A4741" stroke-width="2" fill="none"/>
{glow(pre + "-cg1", 26, 102, 30, RED, 0.15, 10)}{glow(pre + "-cg2", 180, 102, 30, RED, 0.15, 10)}
<path id="{pre}-cl1" d="M8 94 L48 88 L48 110 L6 114 Z" fill="#5A1812"/>
<path id="{pre}-cl2" d="M198 94 L158 88 L158 110 L200 114 Z" fill="#5A1812"/>
<path d="M10 160 H196" stroke="#222A26" stroke-width="3"/>
<rect x="76" y="124" width="54" height="22" rx="3" fill="#C9C2A6" opacity=".5"/>
<rect x="8" y="190" width="28" height="24" rx="5" fill="#050605"/><rect x="170" y="190" width="28" height="24" rx="5" fill="#050605"/>
</g>"""

def bike(x, y, s, pre):
    return f"""<g transform="translate({x} {y}) scale({s})">
<rect x="-7" y="80" width="14" height="70" rx="6" fill="#050605"/>
<path d="M-26 30 C-26 10 26 10 26 30 L20 92 L-20 92 Z" fill="#0F1311" stroke="#26302B" stroke-width="2"/>
<circle cx="0" cy="0" r="20" fill="#121715" stroke="#33403A" stroke-width="2"/>
<path d="M-15 -6 C-8 -14 8 -14 15 -6" stroke="#4E5C55" stroke-width="3" fill="none"/>
{glow(pre + "-bg", 0, 100, 16, RED, 0.2, 6)}<rect id="{pre}-bl" x="-8" y="96" width="16" height="9" rx="3" fill="#5A1812"/>
</g>"""

def bus_rear(x, y, s, body, stripe, pre):
    return f"""<g transform="translate({x} {y}) scale({s})">
<rect x="0" y="0" width="240" height="250" rx="16" fill="{body}"/>
<rect x="0" y="150" width="240" height="22" fill="{stripe}"/>
<rect x="20" y="20" width="200" height="104" rx="8" fill="#151A18"/>
<rect x="30" y="28" width="90" height="20" rx="4" fill="#2A322E"/>
{glow(pre + "-bg1", 24, 205, 26, RED, 0.2, 10)}{glow(pre + "-bg2", 216, 205, 26, RED, 0.2, 10)}
<rect id="{pre}-bl1" x="10" y="190" width="28" height="30" rx="5" fill="#6A1C14"/>
<rect id="{pre}-bl2" x="202" y="190" width="28" height="30" rx="5" fill="#6A1C14"/>
<rect x="90" y="196" width="60" height="26" rx="3" fill="#E8E2CC" opacity=".7"/>
<rect x="10" y="244" width="40" height="22" rx="4" fill="#0A0B0A"/><rect x="190" y="244" width="40" height="22" rx="4" fill="#0A0B0A"/>
</g>"""

WORLDS = {}

# ================================================================ w1: a Colombo junction at dusk (r01 to r03)
def facade(side, top_near, top_far, lit_cols):
    if side < 0: q = [(0, 830), (450, 572), (450, 470), (0, top_near)]
    else: q = [(1080, 830), (630, 572), (630, 470), (1080, top_near)]
    q[2] = (q[2][0], top_far)
    out = [f'<path d="{quad(q, 0, 1, 0, 1)}" fill="#0C100E"/>']
    # shopfronts along the pavement, warm and cool, plus upper windows
    us = [0.0, 0.16, 0.3, 0.42, 0.52, 0.61, 0.69, 0.76, 0.82, 0.87, 0.91, 0.95]
    for i in range(len(us) - 1):
        u0, u1 = us[i] + 0.008, us[i + 1] - 0.008
        c = lit_cols[i % len(lit_cols)]
        out.append(f'<path d="{quad(q, u0, u1, 0.02, 0.2)}" fill="{c}" opacity="{0.55 if i % 3 else 0.8}"/>')
        out.append(f'<path d="{quad(q, u0, u1, 0.2, 0.235)}" fill="#050706"/>')
        for j, v in enumerate((0.36, 0.56, 0.76)):
            if (i * 3 + j) % 4 != 1:
                out.append(f'<path d="{quad(q, u0 + 0.02, u1 - 0.02, v, v + 0.1)}" fill="{"#E9B36E" if (i + j) % 3 else "#9DB7AA"}" opacity="{0.16 + 0.1 * ((i + j) % 3)}"/>')
    return "".join(out)

sky = []
bx, k = -10, 0
while bx < 1090:
    w_ = 46 + (k * 37) % 50; h_ = 50 + (k * 53) % 120
    if not (520 < bx < 610):
        sky.append(f'<rect x="{bx}" y="{560 - h_}" width="{w_}" height="{h_ + 4}" fill="#17201C"/>')
        for q_ in range(2):
            if (k + q_) % 3 == 0:
                sky.append(f'<rect x="{bx + 10 + 14 * q_}" y="{560 - h_ + 14 + 20 * q_}" width="6" height="8" fill="#E9B36E" opacity=".5"/>')
    bx += w_ + 4; k += 1
LOTUS = f"""<g>
<g transform="translate(-380 0)"><path d="M934 560 L946 560 L942 292 L938 292 Z" fill="#26332D"/>
<path d="M940 300 C916 286 914 250 940 222 C966 250 964 286 940 300 Z" fill="#2C3A33"/>
{glow("w1-lot", 940, 262, 40, "#F2A86B", 0.75, 12)}
<path d="M928 270 C932 252 936 240 940 230 C944 240 948 252 952 270" stroke="#F6C28F" stroke-width="2" fill="none" opacity=".8"/>
<path d="M940 222 L940 128" stroke="#26332D" stroke-width="4"/>
<circle cx="940" cy="126" r="4" fill="{RED}"/>{glow("w1-lotr", 940, 126, 10, RED, 0.7, 4)}</g></g>"""
CRANE = """<g stroke="#17201C" stroke-width="3" fill="none"><path d="M160 560 V378 M176 560 V378"/>
<path d="M160 540 L176 520 L160 500 L176 480 L160 460 L176 440 L160 420 L176 400 L160 380"/>
<path d="M90 380 H330 M120 380 L168 340 L300 380 M168 340 V378"/><path d="M300 380 V420"/></g>"""
dashes, yy, L_ = [], 572.0, 6.0
while yy < 960:
    dashes.append(f'<path d="M540 {yy:.0f} L540 {yy + L_:.0f}" stroke="#58615C" stroke-width="{1.5 + (yy - 560) / 90:.1f}" stroke-linecap="butt"/>')
    yy += L_ * 2.3; L_ *= 1.3
def rx_(y, s): return 500 - (y - 560) * 500 / 340 if s < 0 else 580 + (y - 560) * 500 / 340
zebra = []
for i in range(10):
    y0, y1 = 612, 632
    f0, f1 = i / 10 + 0.015, (i + 1) / 10 - 0.03
    a0, b0, a1, b1 = rx_(y0, -1), rx_(y0, 1), rx_(y1, -1), rx_(y1, 1)
    zebra.append(f'<path d="M{a0 + (b0 - a0) * f0:.0f} {y0} L{a0 + (b0 - a0) * f1:.0f} {y0} L{a1 + (b1 - a1) * f1:.0f} {y1} L{a1 + (b1 - a1) * f0:.0f} {y1} Z" fill="#8E9590" opacity=".35"/>')
lamps_ = ""
for side in (-1, 1):
    for u, hgt in ((0.05, 300), (0.45, 170), (0.72, 110)):
        bxl = (0 + 450 * u) if side < 0 else (1080 - 450 * u)
        byl = 830 - (830 - 572) * u
        hx = bxl + side * -40 * (1 - u)
        lamps_ += f'<path d="M{bxl:.0f} {byl:.0f} L{bxl:.0f} {byl - hgt:.0f} L{hx:.0f} {byl - hgt:.0f}" stroke="#121815" stroke-width="{6 - 4 * u:.1f}" fill="none"/>'
        lamps_ += glow("", f"{hx:.0f}", f"{byl - hgt + 6:.0f}", f"{34 - 22 * u:.0f}", "#FFB067", 0.55, 10)
        lamps_ += f'<circle cx="{hx:.0f}" cy="{byl - hgt + 4:.0f}" r="{5 - 3 * u:.1f}" fill="#FFE2BE"/>'
SIG = f"""<g><path d="M884 900 L884 420 L770 420" stroke="#101412" stroke-width="10" fill="none"/>
<rect x="742" y="420" width="58" height="168" rx="12" fill="#090B0A" stroke="#28302C" stroke-width="2"/>
""" + "".join(f'{glow(f"w1-sg{i}", 771, 452 + 52 * i, 46, c, 0.0, 14)}<circle id="w1-sl{i}" cx="771" cy="{452 + 52 * i}" r="19" fill="#151917"/>'
              for i, c in enumerate([RED, AMBER, GREEN])) + "</g>"
REFL = "".join(f'<rect id="w1-rf{i}" x="{x0}" y="{y0}" width="{w0}" height="{h0}" fill="url(#w1-refl)" opacity="0" filter="url(#bl6)"/>' for i, (x0, y0, w0, h0) in enumerate([(342, 808, 16, 90), (440, 808, 16, 90), (606, 840, 22, 80), (760, 840, 22, 80)]))
WORLDS["w1"] = ("r01", "r03", f"""<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(4, 6, 8, 10, 14, 24)}
{lg("w1-sky", [(0, "#050807"), (0.5, "#0E1714"), (0.75, "#2A271E"), (0.9, "#6A3D25"), (1, "#B2602F")])}
{lg("w1-road", [(0, "#1A1D1B"), (1, "#0A0C0B")])}
{lg("w1-refl", [(0, "#FF4636"), (1, "#FF463600")])}
</defs>
<rect x="-200" y="-200" width="1480" height="770" fill="url(#w1-sky)"/>
{''.join(sky)}{LOTUS}{CRANE}
{facade(-1, 300, 470, ["#E59A55", "#7FB59A", "#E9C07A", "#D36A4A"])}
{facade(1, 330, 470, ["#E9C07A", "#E59A55", "#7FB59A"])}
<path d="M500 560 L580 560 L1400 1100 L-320 1100 Z" fill="url(#w1-road)"/>
<path d="M500 560 L-320 1100 M580 560 L1400 1100" stroke="#3A423E" stroke-width="3"/>
{''.join(dashes)}{''.join(zebra)}{lamps_}{REFL}
{bus_rear(498, 556, 0.36, "#6C2A20", "#D8C7A0", "w1")}
{tuk(336, 628, 0.98, "w1")}
{bike(548, 670, 0.9, "w1")}
{car_rear(608, 650, 0.92, "w1")}
{SIG}
</svg>""")
w1_js = []
r1 = T("r01")
w1_js.append(f'tl.set("#w1-sl2", {{attr: {{fill: "{GREEN}"}}}}, 0); tl.set("#w1-sg2", {{opacity: 0.75}}, 0);')
w1_js.append(f'tl.to("#w1-sl2", {{attr: {{fill: "#151917"}}, duration: 0.1}}, 1.0); tl.to("#w1-sg2", {{opacity: 0, duration: 0.1}}, 1.0);')
w1_js.append(f'tl.to("#w1-sl1", {{attr: {{fill: "{AMBER}"}}, duration: 0.1}}, 1.03); tl.to("#w1-sg1", {{opacity: 0.75, duration: 0.1}}, 1.03);')
w1_js.append(f'tl.to("#w1-sl1", {{attr: {{fill: "#151917"}}, duration: 0.1}}, 1.95); tl.to("#w1-sg1", {{opacity: 0, duration: 0.1}}, 1.95);')
w1_js.append(f'tl.to("#w1-sl0", {{attr: {{fill: "{RED}"}}, duration: 0.1}}, 1.98); tl.to("#w1-sg0", {{opacity: 0.8, duration: 0.1}}, 1.98);')
w1_js.append('tl.to(["#w1-tl1", "#w1-tl2", "#w1-cl1", "#w1-cl2", "#w1-bl", "#w1-bl1", "#w1-bl2"], {attr: {fill: "' + RED + '"}, duration: 0.15, stagger: 0.07}, 2.1);')
w1_js.append('tl.to(["#w1-tg1", "#w1-tg2", "#w1-cg1", "#w1-cg2", "#w1-bg", "#w1-bg1", "#w1-bg2"], {opacity: 0.85, duration: 0.2, stagger: 0.07}, 2.1);')
w1_js.append('tl.to("[id^=w1-rf]", {opacity: 0.22, duration: 0.3, stagger: 0.07}, 2.15);')
w1_js.append(f'tl.to("#w1-tuk", {{y: 1.6, duration: 0.07, ease: "none", yoyo: true, repeat: {int((T("r04") - r1) / 0.07) - 2}}}, 0);')
WORLDS["w1"] += ("\n".join(w1_js),)

# ================================================================ w2: home lane at night (r04 to r05, seen only at the top in close-up)
WORLDS["w2"] = ("r04", "r05", f"""<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(10, 18)}{lg("w2-sky", [(0, "#040605"), (1, "#0E1512")])}</defs>
<rect x="-200" y="-200" width="1480" height="1200" fill="url(#w2-sky)"/>
<path d="M-200 700 L1280 700 L1280 1000 L-200 1000 Z" fill="#0B0E0D"/>
<rect x="-200" y="640" width="560" height="140" fill="#141A17"/><rect x="700" y="650" width="600" height="130" fill="#131916"/>
<rect x="380" y="610" width="290" height="170" fill="#0C100E" stroke="#26302B" stroke-width="3"/>
{''.join(f'<path d="M{390 + 24 * i} 616 V776" stroke="#26302B" stroke-width="3"/>' for i in range(12))}
<path d="M880 780 V560 L840 560" stroke="#101412" stroke-width="6" fill="none"/>{glow("", 840, 566, 40, "#FFB067", 0.5, 18)}
<path d="M120 640 C140 560 100 520 150 470 C200 520 170 580 200 640" fill="#0D1210"/>
<path d="M0 860 L1080 860 L1080 1000 L0 1000 Z" fill="#090B0A"/>
</svg>""", "")

# ================================================================ w3: a cold morning in Nuwara Eliya (r06)
def tea_rows(y0, y1, n, side):
    out = []
    for r in range(n):
        yy = y0 + (y1 - y0) * r / n
        sc = 0.5 + 1.1 * r / n
        x = -40 if side < 0 else 1120
        k = 0
        while (x < 470 - r * 26) if side < 0 else (x > 610 + r * 26):
            rr = 13 * sc + (k % 3) * 2
            out.append(f'<ellipse cx="{x:.0f}" cy="{yy - (k % 2) * 3:.0f}" rx="{rr * 1.3:.0f}" ry="{rr * 0.8:.0f}" fill="{["#2E5A43", "#356A4E", "#2A523D"][(k + r) % 3]}"/>')
            out.append(f'<ellipse cx="{x - rr * 0.3:.0f}" cy="{yy - rr * 0.45 - (k % 2) * 3:.0f}" rx="{rr * 0.6:.0f}" ry="{rr * 0.25:.0f}" fill="#5D8F6E" opacity=".45"/>')
            x += side * -1 * (rr * 2.1); k += 1
    return "".join(out)
def oak(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})" opacity=".85"><path d="M0 0 L2 -150 M1 -90 L-16 -120 M1 -110 L18 -140" stroke="#4E5F56" stroke-width="4" fill="none"/>'
            f'<ellipse cx="-14" cy="-128" rx="16" ry="9" fill="#55695E"/><ellipse cx="16" cy="-146" rx="18" ry="10" fill="#55695E"/><ellipse cx="2" cy="-158" rx="14" ry="8" fill="#5E7268"/></g>')
mist = "".join(f'<div id="w3-m{k}" style="position:absolute;left:-300px;top:{430 + 95 * k}px;width:1700px;height:{90 + 30 * k}px;border-radius:50%;filter:blur(26px);'
               f'background:linear-gradient(90deg,rgba(232,236,232,0) 0%,rgba(232,236,232,.55) 30%,rgba(232,236,232,.25) 55%,rgba(232,236,232,.6) 80%,rgba(232,236,232,0) 100%)"></div>' for k in range(3))
WORLDS["w3"] = ("r06", "r06", f"""<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(6, 30)}{lg("w3-sky", [(0, "#7F8C86"), (0.6, "#B9C2BB"), (1, "#D6DBD4")])}{lg("w3-road", [(0, "#8E958F"), (1, "#3E4441")])}</defs>
<rect x="-200" y="-200" width="1480" height="1200" fill="url(#w3-sky)"/>
<circle cx="760" cy="330" r="70" fill="#F4F2EA" opacity=".55" filter="url(#bl30)"/><circle cx="760" cy="330" r="34" fill="#F7F5EE" opacity=".7"/>
<path d="M-200 520 C80 420 260 430 420 470 C600 520 760 400 1280 450 L1280 1000 L-200 1000 Z" fill="#8A9892"/>
<g transform="translate(150 450)"><path d="M0 40 L170 34 L170 0 L0 6 Z" fill="#E7E6DE"/><path d="M-6 8 L176 2 L168 -12 L4 -6 Z" fill="#8A6F5A"/>
{''.join(f'<rect x="{12 + 20 * i}" y="{14 - i * 0.6:.1f}" width="9" height="12" fill="#5B6A63"/>' for i in range(8))}</g>
<path d="M-200 590 C100 520 300 540 500 575 C700 610 880 520 1280 560 L1280 1000 L-200 1000 Z" fill="#62766C"/>
{oak(820, 575, 0.8)}{oak(900, 570, 0.7)}{oak(90, 585, 0.9)}{oak(330, 560, 0.6)}
<path d="M-200 690 C150 610 380 640 520 600 C700 640 900 600 1280 650 L1280 1000 L-200 1000 Z" fill="#3B5546"/>
{tea_rows(660, 900, 7, -1)}{tea_rows(660, 900, 7, 1)}
<path d="M560 600 C540 640 470 680 430 740 C400 790 380 860 330 1000 L760 1000 C700 880 660 800 640 740 C620 690 590 650 575 600 Z" fill="url(#w3-road)"/>
<path d="M567 610 C556 660 520 720 530 800 C540 860 545 920 548 1000" stroke="#E8E6DA" stroke-width="3" stroke-dasharray="14 18" fill="none" opacity=".55"/>
</svg>{mist}
<div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 40% at 0% 95%,rgba(230,236,232,.55),rgba(230,236,232,0) 70%),radial-gradient(ellipse 60% 35% at 100% 95%,rgba(230,236,232,.5),rgba(230,236,232,0) 70%);filter:blur(10px)"></div>""",
    "\n".join(f'tl.fromTo("#w3-m{k}", {{x: {-90 + 60 * k}}}, {{x: {110 - 70 * k}, duration: {dur("r06"):.3f}, ease: "none"}}, 0);' for k in range(3)))

# ================================================================ w4: crawling up the Kandy road on a hot afternoon (r07)
def palm(x, y, s, lean=1):
    fr = "".join(f'<path d="M0 -200 C{lean * 10 + 40 * math.cos(a):.0f} {-200 - 30 * math.sin(a) - 20:.0f} {90 * math.cos(a):.0f} {-200 - 50 * math.sin(a) + 40:.0f} {120 * math.cos(a):.0f} {-200 - 40 * math.sin(a) + 90:.0f}" stroke="#2E4A2A" stroke-width="7" fill="none" stroke-linecap="round"/>' for a in [0.3, 0.9, 1.6, 2.2, 2.8, -0.2, 3.4])
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 C{lean * 12} -70 {lean * -8} -140 0 -200" stroke="#4A3E30" stroke-width="10" fill="none"/>{fr}</g>'
kerb = "".join(f'<path d="M{760 + 25 * i - i * i * 0.9:.0f} {960 - 34 * i:.0f} l14 -2 l-3 -26 l-14 2 Z" fill="{"#F2F0E8" if i % 2 else "#141614"}"/>' for i in range(11))
jungle = "".join(f'<ellipse cx="{820 + (i * 97) % 300}" cy="{380 + (i * 53) % 260}" rx="{60 + (i * 31) % 50}" ry="{44 + (i * 17) % 30}" fill="{["#2F4A2B", "#3A5733", "#263F24", "#44623A"][i % 4]}"/>' for i in range(18))
WORLDS["w4"] = ("r07", "r07", f"""<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(10, 40)}{lg("w4-sky", [(0, "#E9DFC9"), (1, "#D5C6A4")])}{lg("w4-road", [(0, "#77746C"), (1, "#3B3A36")])}{lg("w4-rf", [(0, "#FF4636"), (1, "#FF463600")])}</defs>
<rect x="-200" y="-200" width="1480" height="1200" fill="url(#w4-sky)"/>
<circle cx="900" cy="220" r="150" fill="#FFF8E6" opacity=".8" filter="url(#bl40)"/>
<path d="M-200 470 C100 400 400 380 640 420 C800 450 1000 380 1280 410 L1280 1000 L-200 1000 Z" fill="#8C9A7B" opacity=".7"/>
{jungle}
{palm(990, 640, 1.1, -1)}{palm(870, 600, 0.8, 1)}
<path d="M-200 300 L120 320 L260 420 L340 560 L380 700 L300 1000 L-200 1000 Z" fill="#7A6652"/>
{''.join(f'<path d="M-200 {340 + 60 * i} C0 {350 + 60 * i} 150 {380 + 62 * i} {270 + 14 * i} {440 + 58 * i}" stroke="#5E4D3C" stroke-width="{3 + i % 3}" fill="none"/>' for i in range(9))}
<path d="M-200 300 C-60 250 60 240 140 280 C200 300 240 340 260 420" fill="#3E5A34"/>
<path d="M330 1000 C420 800 520 640 640 520 C680 480 720 470 760 476 L800 480 C760 520 720 600 760 700 C790 780 860 880 980 1000 Z" fill="url(#w4-road)"/>
<path d="M560 1000 C590 820 650 640 740 500" stroke="#E8E3D2" stroke-width="4" stroke-dasharray="20 22" fill="none" opacity=".6"/>
{kerb}
<rect x="520" y="820" width="70" height="120" fill="url(#w4-rf)" opacity=".25"/>
{bus_rear(560, 440, 0.62, "#8E2A22", "#E2D6B4", "w4")}
{car_rear(420, 640, 1.0, "w4", "#3A4040")}
{tuk(730, 640, 0.95, "w4")}
</svg>""", f"""tl.set(["#w4-bl1", "#w4-bl2", "#w4-cl1", "#w4-cl2", "#w4-tl1", "#w4-tl2"], {{attr: {{fill: "{RED}"}}}}, 0);
tl.set(["#w4-bg1", "#w4-bg2", "#w4-cg1", "#w4-cg2", "#w4-tg1", "#w4-tg2"], {{opacity: 0.8}}, 0);
tl.to("#w4-tuk", {{y: 1.5, duration: 0.07, ease: "none", yoyo: true, repeat: {int(dur("r07") / 0.07) - 2}}}, 0);""")

# ================================================================ w5: a petrol shed at night (r08 to r11)
WORLDS["w5"] = ("r08", "r11", f"""<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(8, 14, 30)}{lg("w5-gnd", [(0, "#4C524E"), (1, "#1E2220")])}{lg("w5-can", [(0, "#D9DDD8"), (1, "#9CA29D")])}</defs>
<rect x="-200" y="-200" width="1480" height="1200" fill="#060807"/>
<rect x="-200" y="430" width="1480" height="120" fill="#0C100E"/>
{''.join(glow("", 60 + 140 * i, 470 + (i % 2) * 10, 18, "#FFB067" if i % 3 else "#E9EFEA", 0.4, 8) for i in range(9))}
<path d="M-200 540 L1280 540 L1280 1000 L-200 1000 Z" fill="url(#w5-gnd)"/>
<path d="M-200 140 L1280 140 L1280 330 L-200 330 Z" fill="url(#w5-can)"/>
{''.join(f'<rect x="{80 + 240 * i}" y="{196}" width="160" height="14" rx="7" fill="#FFFFFF"/>{glow("", 160 + 240 * i, 203, 70, "#FFFFFF", 0.55, 30)}' for i in range(4))}
<rect x="-200" y="330" width="1480" height="64" fill="#161A18"/>
<text x="540" y="372" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="28" letter-spacing="6" fill="#DADFDB">PETROL 92 · PETROL 95 · DIESEL</text>
<rect x="120" y="394" width="22" height="300" fill="#C8CDC9"/><rect x="938" y="394" width="22" height="300" fill="#C8CDC9"/>
<g transform="translate(60 470)"><rect x="0" y="0" width="200" height="330" rx="10" fill="#DDE1DE"/><rect x="0" y="0" width="200" height="56" rx="10" fill="#2A302D"/>
<rect x="26" y="80" width="148" height="70" rx="6" fill="#0B0F0D"/><text x="100" y="128" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="34" fill="#7CE0A8">--.--</text>
<rect x="26" y="168" width="148" height="10" rx="5" fill="#B6BCB8"/><path d="M200 120 C250 130 250 230 236 290" stroke="#1A1E1C" stroke-width="8" fill="none"/>
<rect x="196" y="100" width="22" height="50" rx="5" fill="#2A302D"/></g>
<rect x="40" y="800" width="240" height="30" fill="#A9AFAB"/>
{car_rear(610, 540, 1.05, "w5", "#D8DBD8")}
</svg>""", f"""tl.set(["#w5-cl1", "#w5-cl2"], {{attr: {{fill: "#8A2A20"}}}}, 0);""")

# ================================================================ car interior (the whole reel)
CX_L, CX_R, CY = 300, 780, 1110
def gauge_svg(cx, labels, unit, red_from=None):
    out = [f'<circle cx="{cx}" cy="{CY}" r="124" fill="url(#cg-face)"/>',
           f'<circle cx="{cx}" cy="{CY}" r="124" fill="none" stroke="url(#cg-chrome)" stroke-width="6"/>',
           f'<circle cx="{cx}" cy="{CY}" r="108" fill="none" stroke="{MINT}" stroke-width="1.5" opacity=".35"/>']
    n = len(labels)
    steps = (n - 1) * 4
    for k in range(steps + 1):
        a = math.radians(135 + 270 * k / steps)
        major = k % 4 == 0
        r0 = 100 if major else 106
        col = "#E9EDEB" if major else "#6E7772"
        if red_from is not None and k / steps >= red_from: col = RED
        out.append(f'<line x1="{cx + r0 * math.cos(a):.1f}" y1="{CY + r0 * math.sin(a):.1f}" x2="{cx + 116 * math.cos(a):.1f}" y2="{CY + 116 * math.sin(a):.1f}" stroke="{col}" stroke-width="{3 if major else 1.6}"/>')
    for k, lab in enumerate(labels):
        a = math.radians(135 + 270 * k / (n - 1))
        out.append(f'<text x="{cx + 82 * math.cos(a):.1f}" y="{CY + 82 * math.sin(a) + 6:.1f}" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="600" font-size="17" fill="#E9EDEB">{lab}</text>')
    out.append(f'<text x="{cx}" y="{CY - 34}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="13" letter-spacing="1.5" fill="#8A948E">{unit}</text>')
    return "".join(out)

CLAMPS = {"seatbelt": (214, 1012), "airbag": (258, 992), "indicators": (540, 986), "brake": (822, 992), "highbeam": (866, 1012),
          "oil": (270, 1190), "battery": (300, 1196), "temp": (330, 1190), "engine": (750, 1190), "abs": (780, 1196), "tpms": (810, 1190)}
CCOL = {"seatbelt": RED, "airbag": RED, "indicators": GREEN, "brake": RED, "highbeam": BLUE, "oil": RED, "battery": RED,
        "temp": RED, "engine": AMBER, "abs": AMBER, "tpms": AMBER}
def clamp(code, size=None):
    size = size or (28 if CLAMPS[code][1] > 1100 else 32)
    x, y = CLAMPS[code]
    return f'<div id="cl-{code}" class="lamp" style="left:{x - size / 2}px;top:{y - size / 2}px;width:{size}px;height:{size}px">{svgicon(code, 2)}</div>'

def needle(id_, cx, rot):
    return (f'<div id="{id_}" class="ndl" style="left:{cx - 3}px;top:{CY - 104}px;transform:rotate({rot}deg)"></div>'
            f'<div class="hub" style="left:{cx - 13}px;top:{CY - 13}px"></div>')

def tft(id_, inner, op=0):
    return f'<div id="{id_}" class="tftp" style="opacity:{op}">{inner}</div>'
def seg_bar(pre):
    return ('<div class="segs"><span class="mono" style="color:#9DB4FF">C</span>' +
            "".join(f'<i id="{pre}-s{i}"></i>' for i in range(8)) + '<span class="mono" style="color:#FF8A7E">H</span></div>')
TFT = "".join([
    tft("t-odo", '<div class="mono tsm" style="display:flex;justify-content:space-between;width:180px"><span>6:40 PM</span><span>31°C</span></div>'
                 '<div class="mono" style="font-size:38px;font-weight:700;margin-top:18px">64,210</div><div class="mono tsm" style="margin-top:2px">KM</div>', 1),
    tft("t-red", f'<div class="ti" style="color:{RED}">{svgicon("oil", 2)}</div><div class="tt" style="color:#FF8A7E">STOP<br>SAFELY</div>'),
    tft("t-amb", f'<div class="ti" style="color:{AMBER}">{svgicon("engine", 2)}</div><div class="tt" style="color:#FFD166">CHECK<br>SOON</div>'),
    tft("t-inf", f'<div style="display:flex;gap:14px"><div class="ti" style="color:{BLUE}">{svgicon("highbeam", 2)}</div><div class="ti" style="color:{GREEN}">{svgicon("indicators", 2)}</div></div><div class="tt" style="color:#7CE0A8">INFO<br>ONLY</div>'),
    tft("t-chk", '<div class="tt" style="font-size:22px">SYSTEM<br>CHECK</div><div class="bar"><i id="t-chkb"></i></div>'),
    tft("t-eng", f'<div class="ti" style="color:{AMBER}">{svgicon("engine", 2)}</div><div class="tt" style="color:#FFD166;font-size:22px">CHECK<br>ENGINE</div>'),
    tft("t-rdy", f'<div class="ti" style="color:{GREEN};width:150px;height:150px;margin:-20px 0 -24px">{svgicon("ready", 1.6)}</div><div class="mono tsm" style="color:#7CE0A8">HYBRID SYSTEM ON</div>'),
    tft("t-cold", f'<div class="ti" style="color:{BLUE}">{svgicon("temp", 2)}</div><div class="tt" style="color:#9DB4FF;font-size:22px">ENGINE<br>COLD</div>{seg_bar("tc")}'),
    tft("t-hot", f'<div class="ti" style="color:{RED}">{svgicon("temp", 2)}</div><div class="tt" style="color:#FF8A7E;font-size:22px">ENGINE<br>HOT</div>{seg_bar("th")}'),
    tft("t-st1", '<div class="mono tnum">1</div><div class="tt">PULL<br>OVER</div>'),
    tft("t-st2", '<div class="mono tnum">2</div><div class="tt">SWITCH<br>OFF</div>'),
    tft("t-st3", f'<div class="mono tnum" style="background:{RED}">3</div><div class="tt" style="color:#FF8A7E;font-size:22px">DON’T OPEN<br>THE CAP</div>'),
    tft("t-ce", f'<div class="ti" style="color:{AMBER}">{svgicon("engine", 2)}</div><div class="tt" style="color:#FFD166;font-size:22px">CHECK<br>ENGINE</div>'),
    tft("t-dp", '<div class="tt" style="font-size:24px">DON’T<br>PANIC</div>'),
    tft("t-bk", '<div class="tt" style="font-size:24px">BOOK A<br>CHECK</div>'),
    tft("t-ask", '<div class="tt" style="font-size:22px">ASK WHAT<br>IT MEANS</div>'),
    tft("t-jp", f'<div class="ti" style="color:{AMBER}">{svgicon("engine", 2)}</div><div style="font-family:\'IPA Gothic\';font-size:27px;margin-top:8px">エンジン警告灯</div><div style="font-family:\'IPA Gothic\';font-size:17px;color:#9AA39E;margin-top:6px">点検してください</div>'),
    tft("t-man", f'<div class="ti" style="color:#E9EDEB">{svgicon("book", 1.8)}</div><div class="tt" style="font-size:20px">SEE OWNER’S<br>MANUAL</div>'),
])

HYB = f"""<div id="c-hyb" style="position:absolute;left:{CX_R - 120}px;top:{CY - 120}px;width:240px;height:240px;border-radius:50%;background:#070A09;opacity:0">
<svg viewBox="0 0 240 240" width="240" height="240">
<path d="M{120 + 100 * math.cos(math.radians(135)):.1f} {120 + 100 * math.sin(math.radians(135)):.1f} A100 100 0 0 1 {120 + 100 * math.cos(math.radians(200)):.1f} {120 + 100 * math.sin(math.radians(200)):.1f}" stroke="#5AA7C9" stroke-width="10" fill="none" opacity=".8"/>
<path d="M{120 + 100 * math.cos(math.radians(206)):.1f} {120 + 100 * math.sin(math.radians(206)):.1f} A100 100 0 0 1 {120 + 100 * math.cos(math.radians(318)):.1f} {120 + 100 * math.sin(math.radians(318)):.1f}" stroke="{GREEN}" stroke-width="10" fill="none" opacity=".85"/>
<path d="M{120 + 100 * math.cos(math.radians(324)):.1f} {120 + 100 * math.sin(math.radians(324)):.1f} A100 100 0 0 1 {120 + 100 * math.cos(math.radians(405)):.1f} {120 + 100 * math.sin(math.radians(405)):.1f}" stroke="#E9EDEB" stroke-width="10" fill="none" opacity=".7"/>
<text x="46" y="182" font-family="JetBrains Mono" font-weight="700" font-size="16" fill="#8BC4DE">CHG</text>
<text x="120" y="60" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="16" fill="#7CE0A8">ECO</text>
<text x="194" y="182" text-anchor="end" font-family="JetBrains Mono" font-weight="700" font-size="16" fill="#E9EDEB">PWR</text>
</svg></div>"""

PH_X, PH_Y, PH_W, PH_H = 770, 520, 220, 440
TILES = [("oil", RED), ("temp", RED), ("battery", RED), ("engine", AMBER), ("abs", AMBER), ("tpms", AMBER), ("highbeam", BLUE), ("ready", GREEN), ("indicators", GREEN)]
tiles = "".join(f'<div id="ph-t{i}" style="position:absolute;left:{12 + (i % 3) * 62}px;top:{150 + (i // 3) * 70}px;width:58px;height:64px;border-radius:5px;background:{CARBON};border:1px solid {HAIR}">'
                f'<div class="lamp lit" style="left:13px;top:9px;width:32px;height:32px;color:{c}">{svgicon(code, 2)}</div>'
                f'<div class="mono" style="position:absolute;left:0;width:58px;top:46px;text-align:center;font-size:6px;color:{GREY}">{"STOP SAFELY" if c == RED else "CHECK SOON" if c == AMBER else "INFORMATION"}</div></div>' for i, (code, c) in enumerate(TILES))
PHONE_HTML = f"""<div id="ph" style="position:absolute;left:{PH_X}px;top:{PH_Y}px;width:{PH_W}px;height:{PH_H}px;opacity:0">
<div style="position:absolute;left:-14px;top:{PH_H - 60}px;width:{PH_W + 28}px;height:40px;border-radius:8px;background:#121513;border:1.5px solid #262C29"></div>
<div style="position:absolute;inset:0;border-radius:28px;background:#050605;border:4px solid #2A302D"></div>
<div style="position:absolute;left:10px;top:10px;width:{PH_W - 20}px;height:{PH_H - 20}px;border-radius:20px;background:{OBS};overflow:hidden">
<div style="position:absolute;left:12px;top:24px;font-size:17px;font-weight:700;letter-spacing:-.02em">Dashboard lights</div>
<div style="position:absolute;left:12px;top:48px;width:176px;font-size:8.5px;line-height:1.35;color:{GREY}">Tap the light you see to find out what it means and what to do.</div>
<div style="position:absolute;left:12px;top:80px;width:176px;height:26px;border-radius:5px;background:{CARBON};border:1px solid {HAIR};display:flex;align-items:center;padding:0 8px;gap:6px">
<svg viewBox="0 0 24 24" width="11" height="11" fill="none" stroke="{GREY}" stroke-width="2.4"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/></svg>
<span id="ph-q" style="font-size:9.5px;color:{GREY}">Search, e.g. oil, battery, tyre</span></div>
<div style="position:absolute;left:12px;top:116px;display:flex;gap:4px">{''.join(f'<span class="mono" style="font-size:7.5px;font-weight:600;padding:3px 6px;border-radius:4px;{"background:rgba(0,168,107,.14);color:#34D38B;border:1px solid " + MINT if j == 0 else "color:" + GREY + ";border:1px solid " + HAIR}">{w}</span>' for j, w in enumerate(["All", "Red", "Amber", "Info"]))}</div>
{tiles}
<div id="ph-sel" style="position:absolute;left:{12 + 62 - 2}px;top:{150 - 2}px;width:62px;height:68px;border-radius:7px;border:2px solid {MINT};opacity:0"></div>
</div></div>"""

car_html = f"""<div id="car-cam" class="cam">
<svg class="art" viewBox="0 0 {W} {H}">
<defs>{blur_defs(6, 18)}
{lg("cg-face", [(0, "#0C100E"), (1, "#050706")])}
{lg("cg-chrome", [(0, "#5A625D"), (0.45, "#1A1E1C"), (0.55, "#2A302C"), (1, "#6E7772")], 0, 1)}
{lg("c-head", [(0, "#050606"), (1, "#0C0F0D")])}
{lg("c-dash", [(0, "#1C201E"), (0.25, "#111412"), (1, "#070807")])}
{lg("c-hood", [(0, "#1E2321"), (1, "#0D100E")])}
{lg("c-rim", [(0, "#3A403C"), (0.12, "#191C1A"), (1, "#0A0C0B")])}
{lg("c-mir", [(0, "#1C2420"), (1, "#0B0F0D")])}
</defs>
<path d="M-400 -400 H1480 V170 C1100 128 -20 128 -400 170 Z" fill="url(#c-head)"/>
<path d="M-400 160 C-60 140 40 136 96 136 L-400 760 Z" fill="#0A0C0B"/><path d="M1480 160 C1140 140 1040 136 984 136 L1480 760 Z" fill="#0A0C0B"/>
<path d="M96 136 L-400 760" stroke="#1A1F1C" stroke-width="3"/><path d="M984 136 L1480 760" stroke="#1A1F1C" stroke-width="3"/>
<path d="M540 120 V170" stroke="#0E110F" stroke-width="16"/>
<rect x="390" y="164" width="300" height="74" rx="34" fill="#0E1110" stroke="#262C29" stroke-width="2"/>
<rect x="402" y="174" width="276" height="54" rx="26" fill="url(#c-mir)"/>
<circle cx="508" cy="204" r="5" fill="#FFF1D6" opacity=".7"/><circle cx="572" cy="204" r="5" fill="#FFF1D6" opacity=".7"/>
{glow("", 508, 204, 12, "#FFF1D6", 0.35, 6)}{glow("", 572, 204, 12, "#FFF1D6", 0.35, 6)}
<path d="M-400 940 C200 896 880 896 1480 940 L1480 2400 L-400 2400 Z" fill="url(#c-dash)"/>
<path d="M-400 940 C200 896 880 896 1480 940" stroke="#323935" stroke-width="2.5" fill="none"/>
<path d="M120 922 C400 908 680 908 960 922" stroke="#060706" stroke-width="5" stroke-dasharray="40 8" fill="none" opacity=".8"/>
<path d="M112 1010 C124 918 320 900 540 900 C760 900 956 918 968 1010 L984 1262 L96 1262 Z" fill="url(#c-hood)"/>
<path d="M112 1010 C124 918 320 900 540 900 C760 900 956 918 968 1010" stroke="#363D39" stroke-width="2" fill="none"/>
<rect x="150" y="958" width="780" height="300" rx="64" fill="#040504"/>
{gauge_svg(CX_L, [0, 20, 40, 60, 80, 100, 120, 140, 160, 180], "KM/H")}
{gauge_svg(CX_R, [0, 1, 2, 3, 4, 5, 6, 7, 8], "X1000 R/MIN", red_from=0.82)}
<path d="M-100 1880 L380 1830 L700 1830 L1180 1880 L1180 1960 L-100 1960 Z" fill="#0B0D0C"/>
<rect x="370" y="1740" width="340" height="250" rx="70" fill="#0F1211" stroke="#222825" stroke-width="2"/>
<circle cx="540" cy="1924" r="642" fill="none" stroke="url(#c-rim)" stroke-width="84"/>
<circle cx="540" cy="1924" r="664" fill="none" stroke="#3A413D" stroke-width="2" opacity=".8"/>
<circle cx="540" cy="1924" r="642" fill="none" stroke="#1F2421" stroke-width="2" stroke-dasharray="6 7"/>
</svg>
{needle("n-spd", CX_L, -135)}{needle("n-rpm", CX_R, -135)}
{HYB}
<div id="n-hyb" class="ndl" style="left:{CX_R - 3}px;top:{CY - 104}px;transform:rotate(-30deg);opacity:0"></div>
{''.join(clamp(c) for c in CLAMPS)}
<div id="c-ring" style="position:absolute;left:{CLAMPS['engine'][0] - 26}px;top:{CLAMPS['engine'][1] - 26}px;width:52px;height:52px;border-radius:10px;border:2.5px solid {AMBER};opacity:0"></div>
<div id="c-tft" style="position:absolute;left:426px;top:1008px;width:228px;height:206px;border-radius:14px;background:linear-gradient(180deg,#0B0F0D,#060807);border:1.5px solid #1C221F;overflow:hidden">{TFT}</div>
<div id="c-scan" style="position:absolute;left:150px;top:958px;width:6px;height:300px;background:{MINT};box-shadow:0 0 24px 6px rgba(0,168,107,.6);opacity:0"></div>
{PHONE_HTML}
</div>
<div style="position:absolute;inset:0;pointer-events:none;background:linear-gradient(118deg,rgba(255,255,255,0) 32%,rgba(255,255,255,.035) 42%,rgba(255,255,255,0) 52%)"></div>"""
car_css = f""".lamp{{position:absolute;color:{LOFF}}}
.lamp svg{{width:100%;height:100%;overflow:visible;filter:drop-shadow(0 0 5px currentColor)}}
.ndl{{position:absolute;width:6px;height:104px;border-radius:3px;background:linear-gradient(0deg,{NEEDLE} 0%,#FFB49A 100%);box-shadow:0 0 10px rgba(255,106,61,.55);transform-origin:50% 100%}}
.hub{{position:absolute;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#3A403C,#0E110F);border:1.5px solid #2A302C}}
.tftp{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.tsm{{font-size:13px;font-weight:600;letter-spacing:.12em;color:#7E8883}}
.tt{{font-weight:800;font-size:26px;line-height:1.08;letter-spacing:.01em;margin-top:10px}}
.ti{{width:64px;height:64px}} .ti svg{{width:100%;height:100%;filter:drop-shadow(0 0 6px currentColor)}}
.tnum{{width:46px;height:46px;border-radius:6px;background:{MINT};color:#051B10;font-size:28px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.segs{{display:flex;align-items:center;gap:4px;margin-top:14px}} .segs span{{font-size:14px;font-weight:700;margin:0 4px}}
.segs i{{width:14px;height:12px;border-radius:2px;background:#1A201D}}
.bar{{width:150px;height:6px;border-radius:3px;background:#1A201D;margin-top:16px;overflow:hidden}} .bar i{{display:block;width:100%;height:100%;background:{MINT};transform-origin:0 50%;transform:scaleX(0)}}
"""

# ---------------------------------------------------------------- what the car does, scene by scene (global times)
CJ = []
def J(s): CJ.append(s)
def tft_to(new, t, old=None):
    if old: J(f'HIDE("#{old}", {t:.3f}, 0.18);')
    J(f'SHOW("#{new}", {t + 0.12:.3f}, 0.25);')
def lamps(codes, col, t, d=0.1, st=0.0):
    for i, c in enumerate(codes):
        J(f'ON("#cl-{c}", "{col if col else CCOL[c]}", {t + st * i:.3f}, {d});')
def off(codes, t, st=0.0):
    for i, c in enumerate(codes): J(f'OFF("#cl-{c}", {t + st * i:.3f});')
def needle_to(id_, frac, t, d=0.8, ease="power2.inOut"):
    J(f'tl.to("#{id_}", {{rotation: {-135 + 270 * frac:.1f}, duration: {d}, ease: "{ease}"}}, {t:.3f});')
ALL = list(CLAMPS)
REDS, AMBS, INFOS = ["oil", "battery", "temp", "brake", "seatbelt", "airbag"], ["engine", "abs", "tpms"], ["highbeam", "indicators"]
# r01: idling at the junction, engine on
J(f'tl.set("#n-rpm", {{rotation: {-135 + 270 * 0.8 / 8:.1f}}}, 0);')
J(f'tl.to("#n-rpm", {{rotation: {-135 + 270 * 0.85 / 8:.1f}, duration: 0.5, yoyo: true, repeat: 9, ease: "sine.inOut"}}, 0.2);')
# r02: the dashboard answers in the same colours
t = A("r02", 0, "same")
lamps(["oil", "battery", "brake"], RED, t - 0.15, st=0.05); lamps(AMBS, AMBER, t + 0.2, st=0.05)
lamps(["highbeam"], BLUE, t + 0.45); lamps(["indicators"], GREEN, t + 0.55)
off(ALL, T("r03") - 0.05)
# r03: the colour code
t0, t1, t2 = A("r03", 0) - 0.15, A("r03", 1) - 0.15, A("r03", 2) - 0.15
tft_to("t-red", t0, "t-odo"); lamps(REDS, RED, t0 + 0.1, st=0.05)
off(REDS, t1); tft_to("t-amb", t1, "t-red"); lamps(AMBS, AMBER, t1 + 0.1, st=0.06)
off(AMBS, t2); tft_to("t-inf", t2, "t-amb"); lamps(["highbeam"], BLUE, t2 + 0.1); lamps(["indicators"], GREEN, t2 + 0.2)
off(INFOS, T("r04") - 0.1); J(f'HIDE("#t-inf", {T("r04") - 0.1:.3f}, 0.15);')
# r04: switched off, then the start-up check
J(f'tl.to("#n-rpm", {{rotation: -135, duration: 0.4}}, {T("r04") - 0.1:.3f});')
J(f'tl.to(["#n-spd", "#n-rpm"], {{opacity: 0.25, duration: 0.3}}, {T("r04"):.3f});')
ts = A("r04", 0, "almost")
J(f'tl.to(["#n-spd", "#n-rpm"], {{opacity: 1, duration: 0.2}}, {ts - 0.1:.3f});')
lamps(ALL, None, ts, d=0.05, st=0.02)
tft_to("t-chk", ts - 0.05)
J(f'tl.to("#t-chkb", {{scaleX: 1, duration: {A("r04", 2, "go") - ts:.3f}, ease: "none"}}, {ts:.3f});')
J(f'tl.to(["#n-spd", "#n-rpm"], {{rotation: 135, duration: 0.7, ease: "power2.inOut", yoyo: true, repeat: 1}}, {ts + 0.05:.3f});')
J(f'tl.fromTo("#c-scan", {{opacity: 0, x: 0}}, {{opacity: 1, x: 774, duration: 0.95, ease: "power1.inOut"}}, {A("r04", 1):.3f});')
J(f'tl.to("#c-scan", {{opacity: 0, duration: 0.2}}, {A("r04", 1) + 1.0:.3f});')
tg = A("r04", 2, "go")
off([c for c in ["temp", "seatbelt", "abs", "oil", "highbeam", "airbag", "tpms", "battery", "indicators", "brake"]], tg, st=0.08)
needle_to("n-rpm", 0.8 / 8, tg, 0.6, "back.out(2)")
tft_to("t-eng", A("r04", 3) - 0.2, "t-chk")
J(f'tl.fromTo("#c-ring", {{opacity: 0, scale: 1.4}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power2.out"}}, {A("r04", 3, "stays") - 0.1:.3f});')
J(f'tl.to("#c-ring", {{scale: 1.15, duration: 0.35, yoyo: true, repeat: 5, ease: "sine.inOut"}}, {A("r04", 3, "stays") + 0.35:.3f});')
J(f'HIDE("#c-ring", {T("r05") - 0.2:.3f}, 0.2);')
# r05: a hybrid, ready and silent
off(["engine"], T("r05") - 0.1); J(f'HIDE("#t-eng", {T("r05") - 0.1:.3f}, 0.15);')
J(f'HIDE(["#n-rpm"], {T("r05"):.3f}, 0.2); SHOW(["#c-hyb", "#n-hyb"], {T("r05") + 0.1:.3f}, 0.4);')
J(f'tl.to("#n-hyb", {{rotation: -8, duration: 1.2, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T("r05") + 0.6:.3f});')
tft_to("t-rdy", A("r05", 1, "READY") - 0.15)
J(f'tl.fromTo("#t-rdy .ti", {{scale: 0.8}}, {{scale: 1, duration: 0.6, ease: "back.out(2.4)"}}, {A("r05", 1, "READY") - 0.05:.3f});')
J(f'HIDE(["#c-hyb", "#n-hyb", "#t-rdy"], {T("r06") - 0.15:.3f}, 0.2); SHOW("#n-rpm", {T("r06"):.3f}, 0.3);')
# r06: a cold morning in the hills, driving gently
needle_to("n-rpm", 1.6 / 8, T("r06") + 0.1, 0.8); needle_to("n-spd", 30 / 180, T("r06") + 0.1, 1.2)
J(f'tl.to("#n-spd", {{rotation: {-135 + 270 * 34 / 180:.1f}, duration: 1.4, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T("r06") + 1.3:.3f});')
tb = A("r06", 0, "blue")
lamps(["temp"], BLUE, tb - 0.05); tft_to("t-cold", tb - 0.1)
J(f'tl.to("#tc-s0", {{backgroundColor: "{BLUE}", duration: 0.2}}, {tb:.3f});')
J("".join(f'tl.to("#tc-s{i}", {{backgroundColor: "{MINT}", duration: 0.2}}, {A("r06", 1) + 0.5 * i:.3f});' for i in range(1, 5)))
J(f'tl.to("#tc-s0", {{backgroundColor: "{MINT}", duration: 0.3}}, {end("r06", 1) + T("r06"):.3f});')
off(["temp"], T("r06", end("r06", 1)) + 0.05)
J(f'HIDE("#t-cold", {T("r07") - 0.1:.3f}, 0.15);')
# r07: overheating in traffic on the climb
needle_to("n-spd", 8 / 180, T("r07"), 1.0); needle_to("n-rpm", 1.1 / 8, T("r07"), 1.0)
J(f'SHOW("#t-hot", {T("r07") + 0.1:.3f}, 0.3);')
J("".join(f'tl.to("#th-s{i}", {{backgroundColor: "{MINT if i < 4 else AMBER if i < 6 else RED}", duration: 0.15}}, {T("r07") + 0.1 + (0 if i < 4 else (A("r07", 0) - T("r07") - 0.1) + 0.35 * (i - 4)):.3f});' for i in range(8)))
lamps(["temp"], RED, A("r07", 0, "red") - 0.05)
J(f'tl.to("#cl-temp", {{scale: 1.25, duration: 0.25, yoyo: true, repeat: 3}}, {A("r07", 0, "red"):.3f});')
tft_to("t-st1", A("r07", 1, "Pull") - 0.2, "t-hot")
tft_to("t-st2", A("r07", 1, "switch") - 0.2, "t-st1")
tft_to("t-st3", A("r07", 1, "never") - 0.2, "t-st2")
J(f'HIDE("#t-st3", {T("r08") - 0.1:.3f}, 0.15);'); off(["temp"], T("r08") - 0.1)
# r08: at the petrol shed, the amber engine light
needle_to("n-spd", 0, T("r08"), 0.8); needle_to("n-rpm", 0.8 / 8, T("r08"), 0.8)
J(f'SHOW("#t-odo", {T("r08") + 0.1:.3f}, 0.3);')
ta = A("r08", 0, "amber")
lamps(["engine"], AMBER, ta - 0.05)
J(f'tl.fromTo("#cl-engine", {{scale: 1.5}}, {{scale: 1, duration: 0.5, ease: "back.out(2)"}}, {ta - 0.05:.3f});')
tft_to("t-ce", ta - 0.1, "t-odo")
tft_to("t-dp", A("r08", 1) - 0.1, "t-ce")
tft_to("t-bk", A("r08", 2, "Book") - 0.15, "t-dp")
tft_to("t-ask", A("r08", 2, "ask") - 0.15, "t-bk")
# r09: a reconditioned car from Japan
tft_to("t-jp", A("r09", 0, "screens") - 0.3, "t-ask")
tc = A("r09", 1, "colours")
lamps(["oil", "battery", "brake"], RED, tc - 0.1, st=0.04); off(["oil", "battery", "brake"], tc + 0.7)
lamps(["highbeam"], BLUE, tc + 0.6); lamps(["indicators"], GREEN, tc + 0.6); off(INFOS, tc + 1.4)
# r10: the owner's manual
tft_to("t-man", T("r10") + 0.2, "t-jp")
# r11: the phone in its holder
J(f'tl.fromTo("#ph", {{opacity: 0, y: 120}}, {{opacity: 1, y: 0, duration: 0.7, ease: "power3.out"}}, {T("r11") - 0.1:.3f});')
J(f'tl.fromTo("#ph [id^=ph-t]", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.3, stagger: 0.04, ease: "back.out(2)"}}, {T("r11") + 0.5:.3f});')
J(f'tl.fromTo("#ph-sel", {{opacity: 0, scale: 1.3}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "power2.out"}}, {A("r11", 0, "MotorPal") - 0.2:.3f});')

CAR_END = T("r12") + 1.2
car_js = cam_js("#car-cam", 0.0, CAR_END) + "\n".join(CJ)
open(f"{P}/compositions/car.html", "w").write(comp("car", car_html, car_js, car_css))

# ---------------------------------------------------------------- the worlds
for wid, spec in WORLDS.items():
    s0, s1, art, js = spec[0], spec[1], spec[2], spec[3]
    c0, c1 = T(s0), T(s1) + dur(s1)
    html = f'<div id="{wid}-cam" class="cam">{art}</div>'
    open(f"{P}/compositions/{wid}.html", "w").write(comp(wid, html, cam_js(f"#{wid}-cam", c0, c1) + js))

# ---------------------------------------------------------------- opening title (the hook)
title_html = f"""<div id="tt1" style="position:absolute;left:90px;top:300px;font-size:92px;font-weight:800;letter-spacing:-.035em;line-height:1">The junction code</div>
<div id="tt2" style="position:absolute;left:94px;top:410px;font-size:32px;font-weight:500;color:{SOFT};letter-spacing:-.005em">Dashboard lights, for Sri Lankan roads</div>"""
title_js = """tl.fromTo("#tt1", {opacity: 0, y: 24}, {opacity: 1, y: 0, duration: 0.8, ease: "expo.out"}, 0.15);
tl.fromTo("#tt2", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.8, ease: "expo.out"}, 0.45);
tl.to(["#tt1", "#tt2"], {opacity: 0, y: -12, duration: 0.5, ease: "power2.in"}, 3.3);"""
open(f"{P}/compositions/title.html", "w").write(comp("title", title_html, title_js, "#tt1,#tt2{text-shadow:0 2px 18px rgba(0,0,0,.6)}"))

# ---------------------------------------------------------------- end card: the logo, then the tagline
SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', open(f"{P}/assets/logo/motorpal-logo-dark.svg").read())
segs = "".join(f'<path d="{dd}" fill="{MINT}"/>' for dd in SEG)
t_tag = at("r12", 0); t_name = t_tag - 0.95; T0 = t_name - 1.6
TW = ["Know", "your", "vehicle", "better."]
tag_spans = "".join(f'<span id="e-w{i}" style="display:inline-block;margin-right:{0 if i == 3 else 16}px;{"color:" + BRIGHT if i == 3 else ""}">{w}</span>' for i, w in enumerate(TW))
end_html = f"""<div id="e-bg" style="position:absolute;inset:0;background:{OBS};opacity:0"></div>
<div id="e-logo" style="position:absolute;left:90px;top:700px;width:900px;height:265px">
<svg viewBox="0 0 1360 400" width="900" height="265" style="overflow:visible">
<defs><clipPath id="e-clip"><rect id="e-cr" x="380" y="0" width="0" height="400"/></clipPath></defs>
<g transform="translate(40 40) scale(0.625)">
<mask id="e-m" maskUnits="userSpaceOnUse" x="0" y="0" width="520" height="520"><path id="e-wedge" d="M256 282 Z" fill="#fff"/></mask>
<g mask="url(#e-m)">{segs}</g>
<path id="e-needle" d="M256 282 L172 345" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none" opacity="0"/>
<circle id="e-hub" cx="256" cy="282" r="0" fill="#FFFFFF"/></g>
<g clip-path="url(#e-clip)"><text x="410" y="262" font-family="Plus Jakarta Sans" font-weight="700" font-size="190" letter-spacing="-7.6"><tspan fill="#FFFFFF">Motor</tspan><tspan fill="{MINT}">Pal</tspan></text></g>
</svg></div>
<svg viewBox="0 0 900 80" width="900" height="80" style="position:absolute;left:90px;top:960px;overflow:visible">
<path id="e-pl" d="M0 40 H380 L404 40 L420 8 L442 72 L462 22 L478 40 H900" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>
<div id="e-tag" style="position:absolute;left:0;width:{W}px;top:1064px;text-align:center;font-weight:700;font-size:68px;letter-spacing:-.02em;white-space:nowrap">{tag_spans}</div>"""
end_js = r"""
const DC = [256, 282], DR = 200, NL = Math.hypot(96, 50), NEND = Math.atan2(-50, 96) * 180 / Math.PI + 360;
function wedge(a) {
  const r = Math.PI / 180, x0 = DC[0] + DR * Math.cos(135 * r), y0 = DC[1] + DR * Math.sin(135 * r);
  const x1 = DC[0] + DR * Math.cos(a * r), y1 = DC[1] + DR * Math.sin(a * r);
  return a <= 135.01 ? "M256 282 Z" : `M256 282 L${x0.toFixed(2)} ${y0.toFixed(2)} A${DR} ${DR} 0 ${a - 135 > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)} Z`;
}
function needle(a) { const r = a * Math.PI / 180; return `M256 282 L${(256 + NL * Math.cos(r)).toFixed(2)} ${(282 + NL * Math.sin(r)).toFixed(2)}`; }
const sw = {a: 135}, nd = {a: 135};
tl.to("#e-bg", {opacity: 1, duration: 0.6, ease: "power2.inOut"}, 0);
""" + f"""tl.to(sw, {{a: 406, duration: 1.1, ease: "power2.inOut", onUpdate: () => document.querySelector("#e-wedge").setAttribute("d", wedge(sw.a))}}, {T0:.3f});
tl.to("#e-hub", {{attr: {{r: 30}}, duration: 0.45, ease: "back.out(2.4)"}}, {T0 + 0.45:.3f});
tl.to("#e-needle", {{opacity: 1, duration: 0.2}}, {T0 + 0.55:.3f});
tl.fromTo(nd, {{a: 135}}, {{a: NEND, duration: 1.3, ease: "back.out(1.4)", immediateRender: true, onUpdate: () => document.querySelector("#e-needle").setAttribute("d", needle(nd.a))}}, {T0 + 0.55:.3f});
tl.to("#e-cr", {{attr: {{width: 1000}}, duration: 1.1, ease: "expo.out"}}, {t_name - 0.25:.3f});
tl.to("#e-logo", {{y: -40, duration: 1.3, ease: "power3.inOut"}}, {t_name + 0.5:.3f});
tl.to("#e-pl", {{strokeDashoffset: 0, duration: 1.5, ease: "power2.inOut"}}, {t_name + 0.7:.3f});
""" + "".join(f'tl.fromTo("#e-w{i}", {{opacity: 0, y: 22}}, {{opacity: 1, y: 0, duration: 0.6, ease: "expo.out"}}, {w:.3f});\n' for i, w in enumerate([t_tag, t_tag + 0.22, t_tag + 0.45, t_tag + 0.82]))
open(f"{P}/compositions/endcard.html", "w").write(comp("endcard", end_html, end_js))

# ---------------------------------------------------------------- captions: plain subtitles, a phrase at a time
groups = []
for sid, si, a, b, w in WORDS:
    if sid == "r12": continue
    g = groups[-1] if groups else None
    txt = " ".join(x[4] for x in g["w"]) if g else ""
    if not g or g["key"] != (sid, si) or len(txt) + len(w) > 30 or re.search(r"[,:.?]$", g["w"][-1][4]):
        groups.append({"key": (sid, si), "w": []}); g = groups[-1]
    g["w"].append((sid, si, a, b, w))
cap_html, cap_js = "", ""
for gi, g in enumerate(groups):
    a0, b1 = g["w"][0][2], g["w"][-1][3]
    nxt = groups[gi + 1]["w"][0][2] if gi + 1 < len(groups) else b1 + 1
    out_t = min(b1 + 0.4, nxt - 0.22)
    top = 1170 if g["key"][0] == "r11" else 846
    cap_html += f'<div id="cg{gi}" class="cg" style="top:{top}px">{" ".join(w[4] for w in g["w"])}</div>\n'
    cap_js += f'tl.fromTo("#cg{gi}", {{opacity: 0}}, {{opacity: 1, duration: 0.12, ease: "none"}}, {max(a0 - 0.05, 0):.3f}); tl.to("#cg{gi}", {{opacity: 0, duration: 0.1, ease: "none"}}, {out_t:.3f});\n'
open(f"{P}/compositions/captions.html", "w").write(f"""<template>
<style>{FONTS}
#root{{position:absolute;inset:0;width:{W}px;height:{H}px}}
.cg{{position:absolute;left:90px;width:900px;text-align:center;opacity:0;font-family:'Plus Jakarta Sans',sans-serif;font-weight:700;font-size:46px;
  line-height:1.2;letter-spacing:-.01em;color:#FFFFFF;text-shadow:0 2px 4px rgba(0,0,0,.9),0 0 22px rgba(0,0,0,.75)}}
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

# ---------------------------------------------------------------- index
def host(cid, start, d, track, z, kind="graphics"):
    return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start:.4f}" '
            f'data-duration="{d:.4f}" data-track-index="{track}" data-track-kind="{kind}" data-width="{W}" data-height="{H}" style="z-index:{z}"></div>\n')
hosts = "".join(host(wid, T(sp[0]), T(sp[1]) + dur(sp[1]) - T(sp[0]), 1, 1) for wid, sp in WORLDS.items())
hosts += host("car", 0, CAR_END, 2, 3) + host("title", 0, 4.0, 3, 4) + host("endcard", T("r12"), dur("r12"), 3, 6)
hosts += host("captions", 0, TOTAL, 4, 7, "captions") if CAPTIONS else ""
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
#vig{{position:absolute;inset:0;z-index:8;pointer-events:none;background:radial-gradient(ellipse 85% 75% at 50% 45%,rgba(0,0,0,0) 60%,rgba(0,0,0,.55) 100%)}}
#grain{{position:absolute;inset:0;z-index:9;pointer-events:none;opacity:.05;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23n)'/></svg>");background-size:320px 320px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}<div id="vig" data-layout-ignore></div>
<div id="grain" data-layout-ignore></div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
</div>
</body>
</html>
""")
print("built: worlds", list(WORLDS), "car, title, endcard,", len(groups), "caption groups; total", TOTAL)
