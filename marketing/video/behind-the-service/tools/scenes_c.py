"""Scenes 06 (fluids), 07 (underbody), 08 (questions), 09 (close)."""
import math
from lib import *
from scenes_b import rnd, poly

def tank(id, x, y, w, h, lvl, color=MINT, rx=10, marks=True):
    """A translucent reservoir with MIN/MAX marks and a liquid level (0..1)."""
    lh = h * lvl
    m = ""
    if marks:
        m = (f'<line x1="{x-8}" y1="{y+h*0.2:.0f}" x2="{x+6}" y2="{y+h*0.2:.0f}" stroke="#fff" stroke-width="2"/>'
             f'<line x1="{x-8}" y1="{y+h*0.7:.0f}" x2="{x+6}" y2="{y+h*0.7:.0f}" stroke="#fff" stroke-width="2"/>'
             f'<text x="{x-14}" y="{y+h*0.2+6:.0f}" text-anchor="end" font-family="JetBrains Mono" font-size="15" fill="#8A948E">MAX</text>'
             f'<text x="{x-14}" y="{y+h*0.7+6:.0f}" text-anchor="end" font-family="JetBrains Mono" font-size="15" fill="#8A948E">MIN</text>')
    return (f'<g id="{id}"><clipPath id="{id}-c"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#0f1513"/>'
            f'<g clip-path="url(#{id}-c)"><rect id="{id}-l" x="{x}" y="{y + h - lh:.0f}" width="{w}" height="{lh + 4:.0f}" fill="{color}" opacity=".4"/></g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="#8A948E" stroke-width="2"/>'
            f'<rect x="{x + w/2 - 18:.0f}" y="{y - 16}" width="36" height="18" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>{m}</g>')

# ------------------------------------------------------------------ 06 FLUIDS
def s06():
    sid = "s06"
    up = "M900 440 C1000 440 1080 326 1190 326"
    lo = "M1190 812 C1080 812 1000 720 900 720"
    jacket = "M900 720 L540 720 L540 440 L900 440"
    fins = "".join(f'<line x1="1204" y1="{y}" x2="1376" y2="{y}" stroke="#1f2622" stroke-width="2"/>' for y in range(352, 790, 13))
    rflow = "".join(f'<line class="{sid}-rf" x1="{x}" y1="345" x2="{x}" y2="795" stroke="{BRIGHT}" stroke-width="3" stroke-dasharray="10 22" opacity="0"/>' for x in range(1225, 1370, 36))
    stages = [("LEVEL CHECK", "chk", "COMMONLY DONE"), ("TOP-UP", "chk", "WHERE NEEDED"),
              ("FLUID REPLACEMENT", "sep", None), ("SYSTEM FLUSH", "sep", None)]
    SX = [190, 620, 1050, 1480]
    st_svg, st_html = "", ""
    for i, (n, k, tt) in enumerate(stages):
        x = SX[i]
        if i < 3:
            st_svg += f'<g id="{sid}-si{i}" opacity="0">{tank(f"{sid}-sk{i}", x, 778, 60, 96, 0.55 if i != 1 else 0.3, BRIGHT, 8, marks=False)}</g>'
        else:
            st_svg += (f'<g id="{sid}-si{i}" opacity="0"><circle cx="{x+30}" cy="826" r="44" fill="none" stroke="#3a443e" stroke-width="10"/>'
                       f'<circle id="{sid}-fl" cx="{x+30}" cy="826" r="44" fill="none" stroke="{BRIGHT}" stroke-width="5" stroke-dasharray="12 14"/></g>')
        st_html += label(f"{sid}-st{i}", x + 92, 790, n, k, tt)
    st_svg += f'<line id="{sid}-ck" x1="{SX[0]-6}" y1="831" x2="{SX[0]+66}" y2="831" stroke="#fff" stroke-width="2.5" opacity="0"/>'
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><linearGradient id="{sid}-m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a201c" stop-opacity=".55"/><stop offset="1" stop-color="#0e110f" stop-opacity=".55"/></linearGradient></defs>
  <!-- transparent engine and radiator -->
  <g id="{sid}-eng" opacity="0">
   <path d="M470 400 L930 400 L916 780 L484 780 Z" fill="url(#{sid}-m)" stroke="#8A948E" stroke-width="2" stroke-dasharray="10 6"/>
   <rect x="450" y="330" width="500" height="72" rx="12" fill="none" stroke="#8A948E" stroke-width="2" stroke-dasharray="10 6"/>
  </g>
  <g id="{sid}-rad" opacity="0">
   <rect x="1190" y="310" width="200" height="32" rx="6" fill="#141815" stroke="#8A948E" stroke-width="2"/>
   <rect x="1200" y="342" width="180" height="456" fill="#0f1311" stroke="#8A948E" stroke-width="2"/>{fins}
   <rect x="1190" y="796" width="200" height="32" rx="6" fill="#141815" stroke="#8A948E" stroke-width="2"/>
   {rflow}
  </g>
  <path d="{up}" fill="none" stroke="#1b201d" stroke-width="26" stroke-linecap="round" id="{sid}-hu" opacity="0"/>
  <path d="{lo}" fill="none" stroke="#1b201d" stroke-width="26" stroke-linecap="round" id="{sid}-hl" opacity="0"/>
  <path id="{sid}-fu" d="{up}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" class="drw"/>
  <path id="{sid}-fl2" d="{lo}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" class="drw"/>
  <path id="{sid}-fj" d="{jacket}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" class="drw"/>
  <path id="{sid}-mu" d="{up}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  <path id="{sid}-ml" d="{lo}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  <path id="{sid}-mj" d="{jacket}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  <!-- reservoirs -->
  <g id="{sid}-res0" opacity="0">{tank(f"{sid}-wash", 200, 260, 120, 170, 0.6, "#8A948E", 22)}</g>
  <g id="{sid}-res1" opacity="0">{tank(f"{sid}-brk", 640, 200, 110, 110, 0.62, "#C9B37A", 8)}</g>
  <g id="{sid}-res2" opacity="0">{tank(f"{sid}-cool", 1520, 250, 120, 170, 0.34, BRIGHT, 12)}
   <path d="M1520 360 C1470 360 1440 330 1390 326" fill="none" stroke="#3a443e" stroke-width="6"/></g>
  {leader(f"{sid}-l-co", [(1640, 300), (1700, 300)])}
  {leader(f"{sid}-l-bf", [(750, 240), (800, 240)])}
  {leader(f"{sid}-l-wa", [(320, 300), (380, 300)])}
 </svg>
 {label(f"{sid}-l-co", 1660, 440, "COOLANT", "chk")}
 {label(f"{sid}-l-bf", 812, 200, "BRAKE FLUID", "chk")}
 {label(f"{sid}-l-wa", 392, 270, "OTHER LEVELS", "chk")}
</div>
<div id="{sid}-low" style="position:absolute;left:0;top:0;width:1920px;height:1080px">
 <svg class="full" viewBox="0 0 1920 1080">{st_svg}</svg>
 {st_html}
 <div id="{sid}-note" class="mono" style="position:absolute;left:190px;top:704px;font-size:21px;letter-spacing:.08em;color:#8A948E;opacity:0">FLUID TYPES AND SERVICE INTERVALS VARY BY VEHICLE. CHECK YOUR OWNER'S MANUAL.</div>
</div>
{chap(sid, "SYSTEM 05 / 06", "Fluids &amp; cooling")}
"""
    dur = SCHED[sid]["dur"]
    t_co, t_bf, t_ot, t_tu = at(sid, 1, "Coolant"), at(sid, 1, "brake fluid"), at(sid, 1, "other levels"), at(sid, 1, "topped up")
    t_but, t_dr, t_fl = at(sid, 2), at(sid, 2, "draining"), at(sid, 2, "flushing")
    js = f"""
// the electric pulse arrives as liquid and becomes the cooling loop
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, 0);
D("#{sid}-fj", 0.0, 0.7, "power2.out"); D("#{sid}-fu", 0.45, 0.5, "none"); D("#{sid}-fl2", 0.9, 0.5, "none");
tl.fromTo(["#{sid}-eng", "#{sid}-rad", "#{sid}-hu", "#{sid}-hl"], {{opacity: 0}}, {{opacity: 1, duration: 0.6, stagger: 0.1, ease: "power2.out"}}, 0.2);
CHAP("{sid}", 0.3, 1.3);
// coolant circulates between engine and radiator
tl.fromTo(["#{sid}-mu", "#{sid}-ml", "#{sid}-mj"], {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_co - 0.4});
FLOW("#{sid}-mu", {t_co - 0.4}, {dur}, {dur * 120:.0f}); FLOW("#{sid}-ml", {t_co - 0.4}, {dur}, {dur * 120:.0f}); FLOW("#{sid}-mj", {t_co - 0.4}, {dur}, {dur * 120:.0f});
tl.to(".{sid}-rf", {{opacity: 0.8, duration: 0.3}}, {t_co - 0.2});
FLOW(".{sid}-rf", {t_co - 0.2}, {dur}, {-dur * 90:.0f});
tl.fromTo("#{sid}-res2", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_co - 0.1});
LB("{sid}-l-co", {t_co});
tl.fromTo("#{sid}-res1", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_bf - 0.1});
LB("{sid}-l-bf", {t_bf});
tl.fromTo("#{sid}-res0", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_ot - 0.1});
LB("{sid}-l-wa", {t_ot});
// topped up where needed: the coolant level rises from near MIN
tl.fromTo("#{sid}-cool-l", {{scaleY: 1, transformOrigin: "50% 100%"}}, {{scaleY: 1.95, transformOrigin: "50% 100%", duration: 1.0, ease: "power2.inOut"}}, {t_tu});
// a level check is not a fluid change
tl.to("#{sid}-cam", {{scale: 0.74, transformOrigin: "960px 170px", duration: 0.9, ease: "power3.inOut"}}, {t_but - 0.25});
tl.fromTo("#{sid}-si0", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_but});
tl.fromTo("#{sid}-ck", {{opacity: 0, y: 14}}, {{opacity: 1, y: -14, duration: 0.8, ease: "power2.inOut"}}, {t_but + 0.15});
LB("{sid}-st0", {t_but});
tl.fromTo("#{sid}-si1", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_but + 0.6});
tl.fromTo("#{sid}-sk1-l", {{scaleY: 1, transformOrigin: "50% 100%"}}, {{scaleY: 1.9, transformOrigin: "50% 100%", duration: 0.7, ease: "power2.inOut"}}, {t_but + 0.9});
LB("{sid}-st1", {t_but + 0.6});
tl.fromTo("#{sid}-si2", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_dr - 0.2});
tl.to("#{sid}-sk2-l", {{fill: "#8a6d3b", duration: 0.01}}, {t_dr - 0.2});
tl.to("#{sid}-sk2-l", {{scaleY: 0.02, transformOrigin: "50% 100%", duration: 0.5, ease: "power2.in"}}, {t_dr + 0.1});
tl.to("#{sid}-sk2-l", {{fill: "{BRIGHT}", duration: 0.01}}, {t_dr + 0.62});
tl.to("#{sid}-sk2-l", {{scaleY: 1, transformOrigin: "50% 100%", duration: 0.6, ease: "power2.out"}}, {t_dr + 0.65});
LB("{sid}-st2", {t_dr - 0.2});
tl.fromTo("#{sid}-si3", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_fl - 0.2});
FLOW("#{sid}-fl", {t_fl - 0.2}, {dur - t_fl + 0.2}, {(dur - t_fl) * 600:.0f});
LB("{sid}-st3", {t_fl - 0.2});
tl.fromTo("#{sid}-note", {{opacity: 0}}, {{opacity: 1, duration: 0.5}}, {t_but + 1.4});
// pull out: the whole cooling system shrinks into the front of the car
tl.to(["#{sid}-low"], {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {dur - 0.75});
tl.to("#{sid}-cam", {{scale: 0.18, x: 390, y: -40, opacity: 0, transformOrigin: "960px 540px", duration: 0.75, ease: "power3.in"}}, {dur - 0.75});
"""
    return scene(sid, "", html, js)

# ------------------------------------------------------------------ 07 UNDERBODY
def s07():
    sid = "s07"
    CS, CXo, CYo = 0.75, 323, 250
    gy = CYo + 590 * CS
    # bumpy road, three screens long
    g = rnd(3)
    pts, x = [], 0
    while x < 5900:
        pts.append((x, gy + (next(g) - 0.5) * 7))
        x += 60 + next(g) * 80
    road = "M" + " L".join(f"{px:.0f} {py:.1f}" for px, py in pts)
    # plan view (from underneath), front at the right
    def boot(cx, cy, ang, n=4):
        r = "".join(f'<ellipse cx="{k*9 - n*4.5:.0f}" cy="0" rx="5" ry="{13 - abs(k - n/2)*1.5:.1f}" fill="#121413" stroke="{WHITE}" stroke-width="1.8"/>' for k in range(n))
        return f'<g transform="translate({cx} {cy}) rotate({ang})">{r}</g>'
    plan = f"""<g id="{sid}-plan">
   <rect x="330" y="300" width="1260" height="480" rx="120" fill="#0f1311" stroke="#8A948E" stroke-width="2.5"/>
   <rect x="380" y="340" width="1160" height="400" rx="80" fill="none" stroke="#1F2421" stroke-width="2" stroke-dasharray="10 8"/>
   <rect x="1300" y="258" width="170" height="72" rx="14" fill="#151916" stroke="#8A948E" stroke-width="2"/>
   <rect x="1300" y="750" width="170" height="72" rx="14" fill="#151916" stroke="#8A948E" stroke-width="2"/>
   <rect x="450" y="258" width="170" height="72" rx="14" fill="#151916" stroke="#8A948E" stroke-width="2"/>
   <rect x="450" y="750" width="170" height="72" rx="14" fill="#151916" stroke="#8A948E" stroke-width="2"/>
   <rect x="1090" y="400" width="140" height="280" rx="12" fill="none" stroke="#3a443e" stroke-width="2" stroke-dasharray="8 6"/>
   <rect x="690" y="420" width="220" height="200" rx="16" fill="none" stroke="#3a443e" stroke-width="2" stroke-dasharray="8 6"/>
   <g id="{sid}-sus"><circle cx="1385" cy="378" r="36" fill="none" stroke="{WHITE}" stroke-width="2.5"/><circle cx="1385" cy="378" r="22" fill="none" stroke="{WHITE}" stroke-width="2"/>
    <circle cx="1385" cy="702" r="36" fill="none" stroke="{WHITE}" stroke-width="2.5"/><circle cx="1385" cy="702" r="22" fill="none" stroke="{WHITE}" stroke-width="2"/>
    <line x1="535" y1="340" x2="535" y2="740" stroke="{WHITE}" stroke-width="6"/>
    <circle cx="535" cy="380" r="26" fill="none" stroke="{WHITE}" stroke-width="2"/><circle cx="535" cy="700" r="26" fill="none" stroke="{WHITE}" stroke-width="2"/></g>
   <g id="{sid}-str"><rect x="1244" y="400" width="14" height="280" rx="4" fill="#1b201d" stroke="{WHITE}" stroke-width="2"/>
    <path d="M1251 400 L1360 318 M1251 680 L1360 762" stroke="{WHITE}" stroke-width="4"/>
    {boot(1251, 412, 90)}{boot(1251, 668, 90)}</g>
   <g id="{sid}-cv"><path d="M1160 520 L1385 300 M1160 560 L1385 780" stroke="#8A948E" stroke-width="5"/>
    {boot(1190, 490, -44)}{boot(1350, 334, -44)}{boot(1190, 590, 44)}{boot(1350, 746, 44)}</g>
   <g id="{sid}-exh"><path d="M1120 610 L990 600 L800 640 L420 642 L330 652" fill="none" stroke="#8A948E" stroke-width="9" stroke-linecap="round"/>
    <ellipse cx="985" cy="602" rx="54" ry="22" fill="#151916" stroke="#8A948E" stroke-width="2"/>
    <rect x="420" y="612" width="170" height="60" rx="22" fill="#151916" stroke="#8A948E" stroke-width="2"/></g>
   <rect id="{sid}-scan" x="0" y="290" width="4" height="500" fill="{BRIGHT}" opacity="0"/>
   <g id="{sid}-mk" opacity="0">
    <path d="M1432 396 C1432 396 1422 410 1422 417 A10 10 0 0 0 1442 417 C1442 410 1432 396 1432 396 Z" fill="{BRIGHT}"/>
    <path d="M1318 360 l8 -10 l6 8 l8 -12" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round"/>
    <circle cx="505" cy="642" r="16" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-dasharray="5 4"/>
    <text x="1452" y="424" font-family="JetBrains Mono" font-weight="600" font-size="20" letter-spacing="2" fill="{BRIGHT}">LEAK</text>
    <text x="1268" y="352" text-anchor="end" font-family="JetBrains Mono" font-weight="600" font-size="20" letter-spacing="2" fill="{BRIGHT}">WEAR</text>
    <text x="505" y="700" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="20" letter-spacing="2" fill="{BRIGHT}">DAMAGE</text>
   </g>
   {leader(f"{sid}-l-sus", [(1405, 345), (1560, 220)])}
   {leader(f"{sid}-l-st", [(1251, 680), (1251, 860), (1300, 880)])}
   {leader(f"{sid}-l-cv", [(1180, 480), (1000, 240), (980, 220)])}
   {leader(f"{sid}-l-ub", [(470, 672), (330, 860)])}
  </g>"""
    # side cut-away for the pothole
    WX, WY = 900, 640
    spring = "M" + " L".join(f"{WX + (30 if k % 2 else -30)} {300 + k*17}" for k in range(11))
    cut = f"""<g transform="translate(-225 -150) scale(1.25)"><g id="{sid}-cut" opacity="0">
   <path d="M420 400 L600 392 C640 300 760 250 900 250 C1040 250 1160 300 1200 392 L1500 400" fill="none" stroke="#3a443e" stroke-width="3"/>
   <rect x="{WX-60}" y="262" width="120" height="14" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   <line x1="{WX}" y1="276" x2="{WX}" y2="390" stroke="#8A948E" stroke-width="10"/>
   <g id="{sid}-spr"><path d="{spring}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>
   <g id="{sid}-low">
    <rect x="{WX-48}" y="470" width="96" height="10" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
    <rect x="{WX-20}" y="380" width="40" height="230" rx="8" fill="#141815" stroke="{WHITE}" stroke-width="2"/>
    {wheel(sid+"-cw", WX, WY, scale=1.6)}
   </g>
   <g id="{sid}-rd"><path d="M0 {WY+179} L1500 {WY+179} C1540 {WY+179} 1550 {WY+215} 1600 {WY+215} L1660 {WY+215} C1710 {WY+215} 1720 {WY+179} 1760 {WY+179} L4000 {WY+179}" fill="none" stroke="#8A948E" stroke-width="3"/>
    <path d="M1520 {WY+200} l20 6 l14 -8 l18 9" fill="none" stroke="#3a443e" stroke-width="2"/></g>
  </g></g>"""
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-side">
   <g id="{sid}-roadg"><path d="{road}" fill="none" stroke="#8A948E" stroke-width="3"/><path d="{road}" fill="none" stroke="#1F2421" stroke-width="2" transform="translate(0 26)"/></g>
   <g transform="translate({CXo} {CYo}) scale({CS})">
    <g id="{sid}-bob">{car(sid+"-car", wheels=False)}</g>
    {wheel(sid+"-w0", WHEELS[0][0], WHEELS[0][1])}{wheel(sid+"-w1", WHEELS[1][0], WHEELS[1][1])}
   </g>
  </g>
  {plan}
  {cut}
 </svg>
 {label(f"{sid}-l-sus", 1780, 150, "SUSPENSION", "chk", right=True)}
 {label(f"{sid}-l-st", 1314, 846, "STEERING PARTS", "chk")}
 {label(f"{sid}-l-cv", 720, 150, "CV BOOTS", "chk")}
 {label(f"{sid}-l-ub", 150, 868, "UNDERBODY", "chk", "VISIBLE INSPECTION")}
 {label(f"{sid}-l-sh", 1090, 250, "SHOCK ABSORBER &amp; SPRING", "chk")}
 {label(f"{sid}-l-ph", 1330, 900, "POTHOLE IMPACT")}
</div>
{chap(sid, "SYSTEM 06 / 06", "Suspension, steering &amp; underbody")}
"""
    css = f"#{sid}-car-body{{stroke-dasharray:none}}"
    dur = SCHED[sid]["dur"]
    t_us, t_su, t_st, t_vu, t_lk = at(sid, 0, "underneath"), at(sid, 0, "suspension"), at(sid, 0, "steering"), at(sid, 0, "visible underbody"), at(sid, 0, "leaks")
    t_us = max(t_us, 1.55); t_su = max(t_su, 2.45); t_st = max(t_st, t_su + 0.9); t_vu = max(t_vu, t_st + 0.9); t_lk = max(t_lk, t_vu + 0.8)
    t_ph = at(sid, 1)
    T_IMP = t_ph + 1.0
    roll = 4.6 * 0.4  # road speed (px per second / 1000)
    js = f"""
// pull out of the radiator onto the car driving over a rough road
tl.fromTo("#{sid}-cam", {{scale: 2.6, opacity: 0, transformOrigin: "1358px 497px"}}, {{scale: 1, opacity: 1, duration: 1.1, ease: "power3.out"}}, 0);
tl.fromTo("#{sid}-roadg", {{x: 0}}, {{x: -3600, duration: 3.2, ease: "none"}}, 0);
SPIN("#{sid}-w0", {WHEELS[0][0]}, {WHEELS[0][1]}, 1500, 0, 3.2);
SPIN("#{sid}-w1", {WHEELS[1][0]}, {WHEELS[1][1]}, 1500, 0, 3.2);
tl.fromTo("#{sid}-bob", {{y: 0}}, {{y: -7, duration: 0.22, ease: "sine.inOut", yoyo: true, repeat: 11}}, 0.1);
CHAP("{sid}", 0.3, 1.05);
// the camera drops underneath
tl.to("#{sid}-side", {{y: -980, duration: 0.9, ease: "power3.inOut"}}, {t_us - 0.2});
tl.fromTo("#{sid}-plan", {{y: 980}}, {{y: 0, duration: 0.9, ease: "power3.inOut"}}, {t_us - 0.2});
// suspension, steering, CV boots, underbody
tl.fromTo("#{sid}-sus *", {{stroke: "#FFFFFF"}}, {{stroke: "{MINT}", duration: 0.3}}, {t_su});
LB("{sid}-l-sus", {t_su});
tl.fromTo("#{sid}-str *", {{stroke: "#FFFFFF"}}, {{stroke: "{MINT}", duration: 0.3}}, {t_st});
LB("{sid}-l-st", {t_st});
LB("{sid}-l-cv", {t_st + 0.45});
tl.fromTo("#{sid}-scan", {{x: 1600, opacity: 0}}, {{x: 320, opacity: 0.9, duration: 1.6, ease: "power2.inOut"}}, {t_vu - 0.2});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.2}}, {t_vu + 1.4});
LB("{sid}-l-ub", {t_vu});
tl.fromTo("#{sid}-mk", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_lk});
tl.fromTo("#{sid}-mk path, #{sid}-mk circle", {{scale: 0.4, transformOrigin: "50% 50%"}}, {{scale: 1, transformOrigin: "50% 50%", duration: 0.5, stagger: 0.25, ease: "expo.out"}}, {t_lk});
// potholes: a side cut-away of the front corner
LBOUT("{sid}-l-sus", {t_ph - 0.35}); LBOUT("{sid}-l-st", {t_ph - 0.35}); LBOUT("{sid}-l-cv", {t_ph - 0.35}); LBOUT("{sid}-l-ub", {t_ph - 0.35});
tl.to("#{sid}-plan", {{opacity: 0, scale: 0.92, svgOrigin: "960 540", duration: 0.4, ease: "power2.in"}}, {t_ph - 0.35});
tl.fromTo("#{sid}-cut", {{opacity: 0}}, {{opacity: 1, duration: 0.4, ease: "power2.out"}}, {t_ph - 0.05});
SPIN("#{sid}-cw", {WX}, {WY}, 900, {t_ph - 0.05}, {dur - t_ph + 0.05});
tl.fromTo("#{sid}-rd", {{x: 0}}, {{x: -1500, duration: {dur - t_ph + 0.05:.3f}, ease: "none"}}, {t_ph - 0.05});
LB("{sid}-l-sh", {t_ph + 0.2});
// the wheel drops into the hole, the spring takes the hit
tl.to("#{sid}-low", {{y: 30, duration: 0.18, ease: "power2.in"}}, {T_IMP - 0.18});
tl.to("#{sid}-spr", {{scaleY: 1.18, svgOrigin: "{WX} 300", duration: 0.18, ease: "power2.in"}}, {T_IMP - 0.18});
tl.to("#{sid}-low", {{y: -36, duration: 0.12, ease: "power2.out"}}, {T_IMP});
tl.to("#{sid}-spr", {{scaleY: 0.78, svgOrigin: "{WX} 300", duration: 0.12, ease: "power2.out"}}, {T_IMP});
tl.to("#{sid}-low", {{y: 0, duration: 0.7, ease: "elastic.out(1, 0.55)"}}, {T_IMP + 0.12});
tl.to("#{sid}-spr", {{scaleY: 1, svgOrigin: "{WX} 300", duration: 0.7, ease: "elastic.out(1, 0.55)"}}, {T_IMP + 0.12});
tl.to("#{sid}-cam", {{x: 8, y: -6, duration: 0.04, yoyo: true, repeat: 3, ease: "none"}}, {T_IMP});
LB("{sid}-l-ph", {T_IMP + 0.05});
// pull back to the whole car
LBOUT("{sid}-l-sh", {dur - 0.6}); LBOUT("{sid}-l-ph", {dur - 0.6});
tl.to("#{sid}-cut", {{scale: 0.4, opacity: 0, svgOrigin: "900 560", duration: 0.55, ease: "power3.in"}}, {dur - 0.6});
"""
    return scene(sid, css, html, js)

# ------------------------------------------------------------------ 08 QUESTIONS
def s08():
    sid = "s08"
    CS, CXo, CYo = 0.46, 130, 300
    def c(px, py): return (CXo + px * CS, CYo + py * CS)
    # left-to-right in the order the systems sit on the car, so the links never cross
    ROW = [("brakes", "BRAKES", (380, 470)), ("suspension", "SUSPENSION", (560, 400)), ("tyre", "TYRES", (1220, 520)),
           ("engine", "ENGINE", (1330, 300)), ("battery", "ELECTRICAL", (1420, 330)), ("fluids", "FLUIDS", (1520, 360))]
    parts = [c(*p) for _, _, p in ROW]
    row_y = 720
    icons = ""
    starts = [(-200, 900), (300, 1300), (700, 1300), (1000, -300), (1400, -300), (1600, 1200)]
    for i, (k, name, _) in enumerate(ROW):
        ix = 160 + i * 128
        icons += (f'<g id="{sid}-i{i}"><rect x="{ix}" y="{row_y}" width="104" height="104" rx="8" fill="#121413" stroke="{MINT}" stroke-width="1.5"/>'
                  f'<g transform="translate({ix+17} {row_y+17}) scale(0.7)">{icon(k)}</g>'
                  f'<text x="{ix+52}" y="{row_y+136}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="20" letter-spacing="0.5" fill="#FFFFFF">{name}</text></g>')
    links = "".join(f'<path id="{sid}-k{i}" class="ld" pathLength="100" d="M{parts[i][0]:.0f} {parts[i][1]:.0f} L{160 + i*128 + 52} {row_y}"/>' for i in range(6))
    qs = ["WHAT WAS CHECKED?", "WHAT WAS REPLACED?", "WERE ANY ISSUES FOUND?", "WHAT NEEDS ATTENTION NEXT?"]
    qh = ""
    for i, q in enumerate(qs):
        y = 330 + i * 138
        qh += (f'<div id="{sid}-q{i}" class="q" style="top:{y}px">'
               f'<svg width="52" height="52" viewBox="0 0 52 52"><rect x="2" y="2" width="48" height="48" rx="6" fill="none" stroke="{MINT}" stroke-width="2.5" class="bx" pathLength="100"/>'
               f'<path d="M14 27 l8 8 l16 -18" fill="none" stroke="{BRIGHT}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" class="tk" pathLength="100"/></svg>'
               f'<span class="qt">{q}</span></div>')
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-car"><g transform="translate({CXo} {CYo}) scale({CS})">{car(sid+"-cr")}</g></g>
  <line x1="120" y1="{CYo + 590*CS:.0f}" x2="960" y2="{CYo + 590*CS:.0f}" stroke="#1F2421" stroke-width="2"/>
  {links}{icons}
 </svg>
</div>
<div id="{sid}-kick" class="mono" style="position:absolute;left:1000px;top:240px;font-weight:600;font-size:28px;letter-spacing:.2em;color:{MINT};opacity:0">BEFORE YOU LEAVE, ASK</div>
{qh}
"""
    css = f"""#{sid}-cr-body{{stroke-dasharray:none}}
.q{{position:absolute;left:1000px;display:flex;align-items:center;gap:26px}}
.q .qt{{font-weight:700;font-size:42px;letter-spacing:-.01em;opacity:0;white-space:nowrap}}
.q .bx{{stroke-dasharray:100 120;stroke-dashoffset:110}}
.q .tk{{stroke-dasharray:100 120;stroke-dashoffset:110}}"""
    dur = SCHED[sid]["dur"]
    qt = [at(sid, i) for i in (1, 2, 3, 4)]
    js = f"""
tl.fromTo("#{sid}-cam", {{opacity: 0, scale: 1.12, transformOrigin: "560px 470px"}}, {{opacity: 1, scale: 1, duration: 0.9, ease: "power3.out"}}, 0);
// six systems gather into one picture under the car
"""
    for i in range(6):
        sx, sy = starts[i]
        js += f'tl.fromTo("#{sid}-i{i}", {{x: {sx - (160 + i*128)}, y: {sy - row_y}, opacity: 0}}, {{x: 0, y: 0, opacity: 1, duration: 0.9, ease: "expo.out"}}, {0.4 + i*0.12:.2f});\n'
        js += f'D("#{sid}-k{i}", {1.1 + i*0.08:.2f}, 0.4, "power3.out");\n'
    js += f"""
tl.fromTo("#{sid}-kick", {{opacity: 0, x: -12}}, {{opacity: 1, x: 0, duration: 0.5, ease: "expo.out"}}, {at(sid, 0, "ask")});
"""
    for i, t in enumerate(qt):
        js += f"""
D("#{sid}-q{i} .bx", {t - 0.15:.3f}, 0.35, "power2.out");
tl.fromTo("#{sid}-q{i} .qt", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out"}}, {t:.3f});
D("#{sid}-q{i} .tk", {t + 0.35:.3f}, 0.3, "power2.out");
"""
    js += f"""
// a last sweep along the six systems while the questions are read
tl.to("[id^='{sid}-i'] rect", {{stroke: "{BRIGHT}", strokeWidth: 3, duration: 0.2, stagger: 0.12}}, {qt[-1] + 1.3:.3f});
tl.to("[id^='{sid}-i'] rect", {{stroke: "{MINT}", strokeWidth: 1.5, duration: 0.4, stagger: 0.12}}, {qt[-1] + 1.6:.3f});
tl.to(["#{sid}-cam", "#{sid}-kick", ".q"], {{opacity: 0, duration: 0.45, ease: "power2.in"}}, {dur - 0.5});
"""
    return scene(sid, css, html, js)

# ------------------------------------------------------------------ 09 CLOSE
def s09():
    sid = "s09"
    CS, CXo, CYo = 0.82, 263, 250
    def c(px, py): return (CXo + px * CS, CYo + py * CS)
    parts = [c(1350, 300), c(1220, 470), c(380, 470), c(1440, 330), c(1520, 360), c(1220, 360)]
    starts = [(1180, 80), (1640, 900), (240, 900), (1560, 120), (1800, 520), (900, 960)]
    icons = ""
    for i, (k, name) in enumerate(SYSTEMS):
        sx, sy = starts[i]
        icons += f'<g id="{sid}-i{i}" opacity="0"><g transform="translate({sx-45} {sy-45}) scale(0.9)">{icon(k)}</g></g>'
        icons += f'<circle id="{sid}-f{i}" cx="{parts[i][0]:.0f}" cy="{parts[i][1]:.0f}" r="30" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>'
    # logo (paths from marketing/logo/final/motorpal-logo-dark.svg)
    segs = ["M134.38 403.62 A172.0 172.0 0 0 1 90.76 234.26 L133.03 246.47 A128.0 128.0 0 0 0 165.49 372.51 Z",
            "M99.51 210.62 A172.0 172.0 0 0 1 242.91 110.50 L246.26 154.37 A128.0 128.0 0 0 0 139.54 228.88 Z",
            "M268.11 110.43 A172.0 172.0 0 0 1 412.08 209.73 L372.15 228.22 A128.0 128.0 0 0 0 265.01 154.32 Z",
            "M420.97 233.31 A172.0 172.0 0 0 1 378.32 402.92 L347.03 371.99 A128.0 128.0 0 0 0 378.76 245.77 Z"]
    seg_svg = "".join(f'<path id="{sid}-sg{i}" d="{d}" fill="{MINT}" fill-opacity="0" stroke="{BRIGHT}" stroke-width="4" pathLength="100" class="drw"/>' for i, d in enumerate(segs))
    letters = "".join(f'<tspan class="{sid}-lt" fill="{WHITE if i < 5 else MINT}" fill-opacity="0">{ch}</tspan>' for i, ch in enumerate("MotorPal"))
    LS, LX, LY = 0.78, 960 - 1360 * 0.78 / 2, 330
    logo = f"""<g transform="translate({LX:.1f} {LY}) scale({LS})"><g id="{sid}-logo">
     <g transform="translate(40 40) scale(0.625)">{seg_svg}
      <g id="{sid}-ndl" opacity="0"><path d="M256 282 L352 232" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none"/><circle cx="256" cy="282" r="30" fill="#FFFFFF"/></g></g>
     <text x="410" y="262" font-family="Plus Jakarta Sans" font-weight="700" font-size="190" letter-spacing="-7.6">{letters}</text>
    </g></g>"""
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-car"><g transform="translate({CXo} {CYo}) scale({CS})">{car(sid+"-cr")}
   <path id="{sid}-trace" d="{BODY}" fill="none" stroke="{BRIGHT}" stroke-width="5" stroke-linejoin="round" pathLength="100" class="drw"/></g></g>
  {icons}
  {logo}
 </svg>
</div>
<div id="{sid}-k" class="mono" style="position:absolute;left:0;width:1920px;text-align:center;top:244px;font-weight:600;font-size:30px;letter-spacing:.24em;color:{MINT};opacity:0">BEHIND THE SERVICE</div>
<div id="{sid}-end" style="position:absolute;left:0;width:1920px;text-align:center;top:700px;font-weight:600;font-size:46px;letter-spacing:-.01em;color:#fff;opacity:0">Know your vehicle. <span style="color:{MINT}">Ask the right questions.</span></div>
<div id="{sid}-black" style="position:absolute;inset:0;background:#0A0A0A;opacity:0"></div>
"""
    css = f"#{sid}-cr-body{{stroke-dasharray:none}}"
    dur = SCHED[sid]["dur"]
    t_mp, t_st = at(sid, 1), at(sid, 2)
    js = f"""
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.5, ease: "power2.out"}}, 0);
tl.fromTo("#{sid}-car", {{opacity: 0.0, scale: 0.94, svgOrigin: "960 540"}}, {{opacity: 1, scale: 1, svgOrigin: "960 540", duration: 1.2, ease: "power3.out"}}, 0);
// the six systems reconnect into the vehicle
"""
    for i in range(6):
        px, py = parts[i]
        sx, sy = starts[i]
        t = 0.35 + i * 0.16
        js += (f'tl.fromTo("#{sid}-i{i}", {{opacity: 0, x: 0, y: 0, scale: 1, svgOrigin: "{sx} {sy}"}}, {{opacity: 1, duration: 0.2}}, {t:.2f});\n'
               f'tl.to("#{sid}-i{i}", {{x: {px - sx:.0f}, y: {py - sy:.0f}, scale: 0.2, svgOrigin: "{sx} {sy}", duration: 0.7, ease: "power3.in"}}, {t + 0.15:.2f});\n'
               f'tl.to("#{sid}-i{i}", {{opacity: 0, duration: 0.1}}, {t + 0.82:.2f});\n'
               f'tl.fromTo("#{sid}-f{i}", {{opacity: 1, scale: 0.3, transformOrigin: "50% 50%"}}, {{opacity: 0, scale: 1.4, transformOrigin: "50% 50%", duration: 0.6, ease: "power2.out"}}, {t + 0.85:.2f});\n')
    js += f"""
// a mint line runs round the car ...
D("#{sid}-trace", 1.55, 1.25, "power2.inOut");
// ... and the car gives way to the logo dial
tl.to("#{sid}-car", {{opacity: 0, scale: 0.9, svgOrigin: "960 540", duration: 0.6, ease: "power2.in"}}, {t_mp - 0.7:.3f});
D("#{sid}-sg0, #{sid}-sg1, #{sid}-sg2, #{sid}-sg3", {t_mp - 0.45:.3f}, 0.5, "power2.out");
tl.to("#{sid}-sg0, #{sid}-sg1, #{sid}-sg2, #{sid}-sg3", {{fillOpacity: 1, strokeOpacity: 0, duration: 0.3, stagger: 0.06}}, {t_mp:.3f});
tl.fromTo("#{sid}-ndl", {{opacity: 0, rotation: -120, svgOrigin: "256 282"}}, {{opacity: 1, rotation: 0, svgOrigin: "256 282", duration: 0.8, ease: "power3.out"}}, {t_mp - 0.1:.3f});
tl.to(".{sid}-lt", {{fillOpacity: 1, duration: 0.08, stagger: 0.05}}, {t_mp + 0.05:.3f});
tl.fromTo("#{sid}-k", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "power4.out"}}, {t_st - 0.1:.3f});
tl.fromTo("#{sid}-end", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "power4.out"}}, {t_st + 0.4:.3f});
tl.to("#{sid}-black", {{opacity: 1, duration: 0.6, ease: "power2.in"}}, {dur - 0.65:.3f});
"""
    return scene(sid, css, html, js)
