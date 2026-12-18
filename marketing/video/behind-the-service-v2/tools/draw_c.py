"""2D drawings for scenes 07 (underneath), 08 (how often), 09 (questions and close)."""
import math
from lib2d import *

# ------------------------------------------------------------------ 07 UNDERNEATH
def s07():
    sid = "s07"
    CS, CXo, CYo = 0.75, 323, 250
    gy = CYo + 590 * CS
    g = rnd(3)
    pts, x = [], 0
    while x < 5900:
        pts.append((x, gy + (next(g) - 0.5) * 7))
        x += 60 + next(g) * 80
    road = "M" + " L".join(f"{px:.0f} {py:.1f}" for px, py in pts)
    # plan view from underneath (v1 drawing), placed lower right so the panel on the left stays clear
    PT = lambda x, y: (264 + 0.78 * x, 229 + 0.78 * y)
    def boot(cx, cy, ang, n=4):
        r = "".join(f'<ellipse cx="{k*9 - n*4.5:.0f}" cy="0" rx="5" ry="{13 - abs(k - n/2)*1.5:.1f}" fill="#121413" stroke="{WHITE}" stroke-width="1.8"/>' for k in range(n))
        return f'<g transform="translate({cx} {cy}) rotate({ang})">{r}</g>'
    plan = f"""<g id="{sid}-plan" opacity="0"><g transform="translate(264 229) scale(0.78)">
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
  </g>
  <rect id="{sid}-scan" x="0" y="{PT(0, 290)[1]:.0f}" width="4" height="{500*0.78:.0f}" fill="{BRIGHT}" opacity="0"/>
  </g>"""
    def mark(id, x, y, glyph, text, anchor="start", dx=22, dy=8):
        return (f'<g id="{sid}-mk-{id}" opacity="0">{glyph}'
                f'<text x="{x+dx}" y="{y+dy}" text-anchor="{anchor}" font-family="JetBrains Mono" font-weight="600" font-size="24" letter-spacing="2" fill="{BRIGHT}">{text}</text></g>')
    wx, wy = PT(1318, 360); lx, ly = PT(1432, 410); dx_, dy_ = PT(505, 642); cx_, cy_ = PT(860, 370)
    marks = (mark("wear", wx, wy, f'<path d="M{wx-14:.0f} {wy+6:.0f} l8 -10 l6 8 l8 -12" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round"/>', "WEAR", "end", -26, 0)
             + mark("dmg", dx_, dy_, f'<circle cx="{dx_:.0f}" cy="{dy_:.0f}" r="14" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-dasharray="5 4"/>', "DAMAGE", "middle", 0, 46)
             + mark("leak", lx, ly, f'<path d="M{lx:.0f} {ly-14:.0f} C{lx:.0f} {ly-14:.0f} {lx-9:.0f} {ly-2:.0f} {lx-9:.0f} {ly+4:.0f} A9 9 0 0 0 {lx+9:.0f} {ly+4:.0f} C{lx+9:.0f} {ly-2:.0f} {lx:.0f} {ly-14:.0f} {lx:.0f} {ly-14:.0f} Z" fill="{BRIGHT}"/>', "LEAKS")
             + mark("cor", cx_, cy_, "".join(f'<circle cx="{cx_ + ox:.0f}" cy="{cy_ + oy:.0f}" r="{r}" fill="#b07a3a"/>' for ox, oy, r in [(-10, -4, 4), (6, 2, 5), (-2, 10, 3), (14, -8, 3)]), "CORROSION", "start", 26, 8))
    # side cut-away of the front corner (v1), with the joints, bushes and steering added
    WX, WY = 900, 640
    spring = "M" + " L".join(f"{WX + (30 if k % 2 else -30)} {300 + k*17}" for k in range(11))
    R = WY + 179
    rd = (f"M0 {R} L1440 {R} C1480 {R} 1490 {R+36} 1540 {R+36} L1600 {R+36} C1650 {R+36} 1660 {R} 1700 {R} L2200 {R} "
          + " ".join(f"L{2200 + k*25} {R - (8 if k % 2 else 0)}" for k in range(1, 13))
          + f" L3000 {R} C3050 {R} 3080 {R-40} 3120 {R-40} C3160 {R-40} 3190 {R} 3240 {R} L6000 {R}")
    cut = f"""<g id="{sid}-cutw"><g transform="translate(-225 -150) scale(1.25)"><g id="{sid}-cut" opacity="0">
   <path d="M420 400 L600 392 C640 300 760 250 900 250 C1040 250 1160 300 1200 392 L1500 400" fill="none" stroke="#3a443e" stroke-width="3"/>
   <rect x="{WX-60}" y="262" width="120" height="14" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   <line x1="{WX}" y1="276" x2="{WX}" y2="390" stroke="#8A948E" stroke-width="10"/>
   <g id="{sid}-spr"><path d="{spring}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>
   <rect x="1110" y="404" width="110" height="26" rx="6" fill="#141815" stroke="#8A948E" stroke-width="2" id="{sid}-rack"/>
   <g id="{sid}-low">
    <rect x="{WX-48}" y="470" width="96" height="10" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
    <rect id="{sid}-shock" x="{WX-20}" y="380" width="40" height="230" rx="8" fill="#141815" stroke="{WHITE}" stroke-width="2"/>
    {wheel(sid+"-cw", WX, WY, scale=1.6)}
    <path id="{sid}-arm" d="M640 600 L{WX-30} {WY+8}" stroke="{WHITE}" stroke-width="7" stroke-linecap="round"/>
    <circle id="{sid}-bj" cx="{WX-30}" cy="{WY+8}" r="10" fill="#141815" stroke="{WHITE}" stroke-width="2.5"/>
    <path id="{sid}-tie" d="M1110 417 L{WX+30} 560" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/>
    <circle cx="{WX+30}" cy="560" r="8" fill="#141815" stroke="{WHITE}" stroke-width="2"/>
    <g id="{sid}-drip" opacity="0"><path d="M{WX+22} 560 C{WX+22} 560 {WX+14} 572 {WX+14} 578 A8 8 0 0 0 {WX+30} 578 C{WX+30} 572 {WX+22} 560 {WX+22} 560 Z" fill="#FACC15"/></g>
   </g>
   <g id="{sid}-bush"><circle cx="640" cy="600" r="16" fill="#141815" stroke="{WHITE}" stroke-width="2.5"/><circle cx="640" cy="600" r="7" fill="none" stroke="#8A948E" stroke-width="2"/></g>
   <path id="{sid}-crack" d="M628 588 l8 8 l-4 6 l10 8" fill="none" stroke="#FACC15" stroke-width="2.5" opacity="0"/>
   <g id="{sid}-rd"><path d="{rd}" fill="none" stroke="#8A948E" stroke-width="3"/>
    <path d="M1520 {R+20} l20 6 l14 -8 l18 9" fill="none" stroke="#3a443e" stroke-width="2"/></g>
  </g></g></g>"""
    S = lambda x, y: (-225 + 1.25 * x, -150 + 1.25 * y)   # cut-away to screen
    shx, shy = S(WX + 20, 500); bjx, bjy = S(WX - 30, WY + 8); bux, buy = S(640, 600); trx, try_ = S(1165, 404)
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
  {marks}
  {cut}
  {leader(f"{sid}-l-sus", [(PT(1385, 345)[0], PT(1385, 345)[1]), (1540, 400), (1560, 400)])}
  {leader(f"{sid}-l-st", [(PT(1251, 680)[0], PT(1251, 680)[1]), (1540, 760), (1560, 760)])}
  {leader(f"{sid}-l-ub", [(PT(500, 672)[0], PT(500, 672)[1]), (560, 860), (540, 860)])}
  {leader(f"{sid}-l-sh", [(shx, shy), (1100, shy - 40), (1120, shy - 40)])}
  {leader(f"{sid}-l-bj", [(bjx, bjy), (700, 820), (680, 820)])}
  {leader(f"{sid}-l-bu", [(bux - 18, buy), (440, buy - 60), (420, buy - 60)])}
  {leader(f"{sid}-l-tr", [(trx, try_), (trx + 120, try_ - 90), (trx + 140, try_ - 90)])}
 </svg>
 {lab(f"{sid}-l-sus", 1570, 360, "SUSPENSION", [("chk", "MAY BE INSPECTED")])}
 {lab(f"{sid}-l-st", 1570, 720, "STEERING", [("chk", "MAY BE INSPECTED")])}
 {lab(f"{sid}-l-ub", 530, 820, "VISIBLE UNDERBODY", [("chk", "MAY BE INSPECTED")], right=True)}
 {lab(f"{sid}-l-sh", 1130, shy - 76, "SHOCK ABSORBERS", [])}
 {lab(f"{sid}-l-bj", 670, 784, "SUSPENSION JOINTS", [], right=True)}
 {lab(f"{sid}-l-bu", 410, buy - 96, "BUSHES", [], right=True)}
 {lab(f"{sid}-l-tr", trx + 150, try_ - 126, "STEERING COMPONENTS", [])}
 {lab(f"{sid}-l-ws", 1130, 380, "WARNING SIGNS", [("inf", "A VISUAL INSPECTION CAN SPOT THEM")])}
 {lab(f"{sid}-l-fd", 1130, 480, "", [("sep", "SOME NEED FURTHER DIAGNOSIS")])}
</div>
"""
    dur = SCHED[sid]["dur"]
    t_us = at(sid, 1) - 0.5
    t_su, t_st, t_vu = at(sid, 1, "suspension"), at(sid, 1, "steering"), at(sid, 1, "visible underbody")
    t_mk = [at(sid, 1, w) for w in ("wear", "damage", "leaks", "corrosion")]
    t_cut = at(sid, 2) - 0.4
    t_sh, t_bj, t_bu, t_tr, t_hd = at(sid, 2, "shock"), at(sid, 2, "joints"), at(sid, 2, "bushes"), at(sid, 2, "steering"), at(sid, 2, "handles")
    t_ph, t_un, t_sb = at(sid, 3, "potholes"), at(sid, 3, "uneven"), at(sid, 3, "speed bumps")
    t_ws, t_fd = at(sid, 4, "warning signs"), at(sid, 4, "further diagnosis")
    js = f"""
// the car drives over a rough road
tl.fromTo("#{sid}-cam", {{scale: 2.6, opacity: 0, transformOrigin: "1358px 497px"}}, {{scale: 1, opacity: 1, duration: 1.1, ease: "power3.out"}}, 0);
tl.fromTo("#{sid}-roadg", {{x: 0}}, {{x: -3600, duration: {t_us + 0.9:.3f}, ease: "none"}}, 0);
SPIN("#{sid}-w0", {WHEELS[0][0]}, {WHEELS[0][1]}, 1500, 0, {t_us + 0.9:.3f});
SPIN("#{sid}-w1", {WHEELS[1][0]}, {WHEELS[1][1]}, 1500, 0, {t_us + 0.9:.3f});
tl.fromTo("#{sid}-bob", {{y: 0}}, {{y: -7, duration: 0.22, ease: "sine.inOut", yoyo: true, repeat: {int((t_us) / 0.22) // 2 * 2 + 1}}}, 0.1);
// the camera drops underneath
tl.to("#{sid}-side", {{y: -980, duration: 0.9, ease: "power3.inOut"}}, {t_us:.3f});
tl.fromTo("#{sid}-plan", {{y: 980, opacity: 1}}, {{y: 0, opacity: 1, duration: 0.9, ease: "power3.inOut"}}, {t_us:.3f});
tl.fromTo("#{sid}-sus *", {{stroke: "#FFFFFF"}}, {{stroke: "{MINT}", duration: 0.3}}, {t_su:.3f});
LB("{sid}-l-sus", {t_su:.3f});
tl.fromTo("#{sid}-str *", {{stroke: "#FFFFFF"}}, {{stroke: "{MINT}", duration: 0.3}}, {t_st:.3f});
LB("{sid}-l-st", {t_st:.3f});
tl.fromTo("#{sid}-scan", {{x: 1500, opacity: 0}}, {{x: 500, opacity: 0.9, duration: 1.6, ease: "power2.inOut"}}, {t_vu - 0.2:.3f});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.2}}, {t_vu + 1.4:.3f});
LB("{sid}-l-ub", {t_vu:.3f});
""" + "".join(f'tl.fromTo("#{sid}-mk-{k}", {{opacity: 0, scale: 0.5, transformOrigin: "50% 50%"}}, {{opacity: 1, scale: 1, transformOrigin: "50% 50%", duration: 0.45, ease: "expo.out"}}, {t:.3f});\n' for k, t in zip(("wear", "dmg", "leak", "cor"), t_mk)) + f"""
// a side cut-away of the front corner: the parts that shape how the car handles
LBOUT("{sid}-l-sus", {t_cut - 0.3:.3f}); LBOUT("{sid}-l-st", {t_cut - 0.3:.3f}); LBOUT("{sid}-l-ub", {t_cut - 0.3:.3f});
tl.to(["#{sid}-plan", "[id^='{sid}-mk-']"], {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {t_cut - 0.3:.3f});
tl.fromTo("#{sid}-cut", {{opacity: 0}}, {{opacity: 1, duration: 0.5, ease: "power2.out"}}, {t_cut:.3f});
tl.to("#{sid}-shock", {{stroke: "{BRIGHT}", duration: 0.3}}, {t_sh:.3f}); LB("{sid}-l-sh", {t_sh:.3f});
tl.to(["#{sid}-arm", "#{sid}-bj"], {{stroke: "{BRIGHT}", duration: 0.3}}, {t_bj:.3f}); LB("{sid}-l-bj", {t_bj:.3f});
tl.to("#{sid}-bush circle", {{stroke: "{BRIGHT}", duration: 0.3}}, {t_bu:.3f}); LB("{sid}-l-bu", {t_bu:.3f});
tl.to(["#{sid}-tie", "#{sid}-rack"], {{stroke: "{BRIGHT}", duration: 0.3}}, {t_tr:.3f}); LB("{sid}-l-tr", {t_tr:.3f});
// potholes, uneven surfaces and speed bumps: the road rolls under the wheel and each one hits
LBOUT("{sid}-l-sh", {t_ph - 0.8:.3f}); LBOUT("{sid}-l-bj", {t_ph - 0.8:.3f}); LBOUT("{sid}-l-bu", {t_ph - 0.8:.3f}); LBOUT("{sid}-l-tr", {t_ph - 0.8:.3f});
tl.to(["#{sid}-shock", "#{sid}-arm", "#{sid}-bj", "#{sid}-bush circle", "#{sid}-tie", "#{sid}-rack"], {{stroke: "{WHITE}", duration: 0.4}}, {t_ph - 0.8:.3f});
tl.to("#{sid}-cutw", {{x: 200, scale: 0.85, svgOrigin: "900 874", duration: 1.0, ease: "power2.inOut"}}, {t_ph - 0.9:.3f});
tl.fromTo("#{sid}-rd", {{x: 0}}, {{x: -600, duration: 1.0, ease: "none"}}, {t_ph - 1.0:.3f});
tl.to("#{sid}-rd", {{x: -1400, duration: {t_un - t_ph:.3f}, ease: "none"}}, {t_ph:.3f});
tl.to("#{sid}-rd", {{x: -2200, duration: {t_sb - t_un:.3f}, ease: "none"}}, {t_un:.3f});
tl.to("#{sid}-rd", {{x: -3000, duration: {dur - t_sb:.3f}, ease: "none"}}, {t_sb:.3f});
SPIN("#{sid}-cw", {WX}, {WY}, {(dur - t_ph + 1.0) * 300:.0f}, {t_ph - 1.0:.3f}, {dur - t_ph + 1.0:.3f});
// pothole: the wheel drops in, the spring takes the hit
tl.to("#{sid}-low", {{y: 30, duration: 0.18, ease: "power2.in"}}, {t_ph + 0.05:.3f});
tl.to("#{sid}-spr", {{scaleY: 1.18, svgOrigin: "{WX} 300", duration: 0.18, ease: "power2.in"}}, {t_ph + 0.05:.3f});
tl.to("#{sid}-low", {{y: -30, duration: 0.12, ease: "power2.out"}}, {t_ph + 0.23:.3f});
tl.to("#{sid}-spr", {{scaleY: 0.8, svgOrigin: "{WX} 300", duration: 0.12, ease: "power2.out"}}, {t_ph + 0.23:.3f});
tl.to("#{sid}-low", {{y: 0, duration: 0.7, ease: "power3.out"}}, {t_ph + 0.35:.3f});
tl.to("#{sid}-spr", {{scaleY: 1, svgOrigin: "{WX} 300", duration: 0.7, ease: "power3.out"}}, {t_ph + 0.35:.3f});
// uneven surface: a run of small knocks
tl.to("#{sid}-low", {{y: -7, duration: 0.09, ease: "sine.inOut", yoyo: true, repeat: 5}}, {max(t_un - 0.1, t_ph + 1.1):.3f});
tl.to("#{sid}-spr", {{scaleY: 0.95, svgOrigin: "{WX} 300", duration: 0.09, ease: "sine.inOut", yoyo: true, repeat: 5}}, {max(t_un - 0.1, t_ph + 1.1):.3f});
// speed bump: up and over
tl.to("#{sid}-low", {{y: -48, duration: 0.3, ease: "power2.out"}}, {t_sb - 0.15:.3f});
tl.to("#{sid}-spr", {{scaleY: 0.72, svgOrigin: "{WX} 300", duration: 0.3, ease: "power2.out"}}, {t_sb - 0.15:.3f});
tl.to("#{sid}-low", {{y: 0, duration: 0.6, ease: "power3.inOut"}}, {t_sb + 0.2:.3f});
tl.to("#{sid}-spr", {{scaleY: 1, svgOrigin: "{WX} 300", duration: 0.6, ease: "power3.inOut"}}, {t_sb + 0.2:.3f});
// warning signs a visual inspection can spot, and problems that need further diagnosis
tl.to("#{sid}-cutw", {{x: 140, y: 30, scale: 0.8, svgOrigin: "900 874", duration: 0.9, ease: "power2.inOut"}}, {t_ws - 0.8:.3f});
tl.fromTo("#{sid}-drip", {{opacity: 0, y: -6}}, {{opacity: 1, y: 6, duration: 0.6, ease: "power2.in"}}, {t_ws - 0.2:.3f});
tl.fromTo("#{sid}-crack", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_ws + 0.2:.3f});
LB("{sid}-l-ws", {t_ws:.3f});
LB("{sid}-l-fd", {t_fd - 0.2:.3f});
// pull back to the whole car
LBOUT("{sid}-l-ws", {dur - 0.7:.3f}); LBOUT("{sid}-l-fd", {dur - 0.7:.3f});
tl.to("#{sid}-cut", {{scale: 0.4, opacity: 0, svgOrigin: "900 560", duration: 0.6, ease: "power3.in"}}, {dur - 0.65:.3f});
"""
    return scene(sid, f"#{sid}-car-body{{stroke-dasharray:none}}", html, js)

# ------------------------------------------------------------------ 08 HOW OFTEN (the panels sit on top; the car keeps driving underneath)
def s08():
    sid = "s08"
    CS, CXo, CYo = 0.5, 560, 600
    gy = CYo + 590 * CS
    posts = "".join(f'<line x1="{x}" y1="{gy-46}" x2="{x}" y2="{gy}" stroke="#3a443e" stroke-width="3"/><rect x="{x-14}" y="{gy-62}" width="28" height="18" rx="3" fill="none" stroke="#3a443e" stroke-width="2"/>' for x in range(200, 6000, 620))
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-rd"><line x1="0" y1="{gy}" x2="6000" y2="{gy}" stroke="#8A948E" stroke-width="3"/>
   <line x1="0" y1="{gy+22}" x2="6000" y2="{gy+22}" stroke="#2c4a3e" stroke-width="3" stroke-dasharray="40 30"/>{posts}</g>
  <g transform="translate({CXo} {CYo}) scale({CS})">
   <g id="{sid}-bob">{car(sid+"-car", wheels=False)}</g>
   {wheel(sid+"-w0", WHEELS[0][0], WHEELS[0][1])}{wheel(sid+"-w1", WHEELS[1][0], WHEELS[1][1])}
  </g>
 </svg>
</div>
"""
    dur = SCHED[sid]["dur"]
    js = f"""
tl.fromTo("#{sid}-cam", {{opacity: 0, scale: 1.25, transformOrigin: "960px 760px"}}, {{opacity: 1, scale: 1, duration: 1.2, ease: "power3.out"}}, 0);
tl.fromTo("#{sid}-rd", {{x: 0}}, {{x: -4200, duration: {dur:.3f}, ease: "none"}}, 0);
SPIN("#{sid}-w0", {WHEELS[0][0]}, {WHEELS[0][1]}, {dur * 360:.0f}, 0, {dur:.3f});
SPIN("#{sid}-w1", {WHEELS[1][0]}, {WHEELS[1][1]}, {dur * 360:.0f}, 0, {dur:.3f});
tl.fromTo("#{sid}-bob", {{y: 0}}, {{y: -4, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: {int(dur / 0.5) - 1}}}, 0);
// at the end the car drives on to the right, where the questions will sit beside it
tl.to("#{sid}-cam", {{x: 488, y: -282, scale: 0.92, transformOrigin: "960px 760px", duration: 1.2, ease: "power2.inOut"}}, {dur - 1.3:.3f});
"""
    return scene(sid, f"#{sid}-car-body{{stroke-dasharray:none}}", html, js)

# ------------------------------------------------------------------ 09 QUESTIONS AND CLOSE
def s09():
    sid = "s09"
    CS, CXo, CYo = 0.46, 1080, 330
    def c(px, py): return (CXo + px * CS, CYo + py * CS)
    ROW = [("brakes", "BRAKES", (380, 470)), ("suspension", "SUSPENSION", (560, 400)), ("tyre", "TYRES", (1220, 520)),
           ("engine", "ENGINE", (1330, 300)), ("battery", "ELECTRICAL", (1420, 330)), ("fluids", "FLUIDS", (1520, 360))]
    parts = [c(*p) for _, _, p in ROW]
    row_y, x0, step = 720, 1100, 124
    icons = ""
    for i, (k, name, _) in enumerate(ROW):
        ix = x0 + i * step
        icons += (f'<g id="{sid}-i{i}"><rect x="{ix}" y="{row_y}" width="104" height="104" rx="8" fill="#121413" stroke="{MINT}" stroke-width="1.5"/>'
                  f'<g transform="translate({ix+17} {row_y+17}) scale(0.7)">{icon(k)}</g></g>')
    links = "".join(f'<path id="{sid}-k{i}" class="ld" pathLength="100" d="M{parts[i][0]:.0f} {parts[i][1]:.0f} L{x0 + i*step + 52} {row_y}"/>' for i in range(6))
    flashes = "".join(f'<circle id="{sid}-f{i}" cx="{parts[i][0]:.0f}" cy="{parts[i][1]:.0f}" r="24" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>' for i in range(6))
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-car"><g transform="translate({CXo} {CYo}) scale({CS})">{car(sid+"-cr")}
   <path id="{sid}-trace" d="{BODY}" fill="none" stroke="{BRIGHT}" stroke-width="5" stroke-linejoin="round" pathLength="100" class="drw"/></g></g>
  <line id="{sid}-gnd" x1="1040" y1="{CYo + 590*CS:.0f}" x2="1880" y2="{CYo + 590*CS:.0f}" stroke="#1F2421" stroke-width="2"/>
  {links}{icons}{flashes}
 </svg>
</div>
"""
    dur = SCHED[sid]["dur"]
    qt = [at(sid, i) for i in range(1, 6)]
    t_end = at(sid, 6)
    js = f"""
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.6, ease: "power2.out"}}, 0);
"""
    for i in range(6):
        js += f'tl.fromTo("#{sid}-i{i}", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.7, ease: "expo.out"}}, {0.3 + i*0.1:.2f});\n'
        js += f'D("#{sid}-k{i}", {0.8 + i*0.08:.2f}, 0.4, "power3.out");\n'
    # each question lights the row in turn
    for t in qt:
        js += f'tl.to("[id^=\'{sid}-i\'] rect", {{stroke: "{BRIGHT}", strokeWidth: 3, duration: 0.15, stagger: 0.05}}, {t + 0.2:.3f}); tl.to("[id^=\'{sid}-i\'] rect", {{stroke: "{MINT}", strokeWidth: 1.5, duration: 0.3, stagger: 0.05}}, {t + 0.5:.3f});\n'
    js += f"""
// a little clarity: the six systems fold back into the vehicle and a mint line runs round it
tl.to("#{sid}-cam .ld", {{opacity: 0, duration: 0.3}}, {t_end - 0.2:.3f});
"""
    for i in range(6):
        px, py = parts[i]
        ix, iy = x0 + i * step + 52, row_y + 52
        t = t_end + i * 0.14
        js += (f'tl.to("#{sid}-i{i}", {{x: {px - ix:.0f}, y: {py - iy:.0f}, scale: 0.2, svgOrigin: "{ix} {iy}", duration: 0.7, ease: "power3.in"}}, {t:.2f});\n'
               f'tl.to("#{sid}-i{i}", {{opacity: 0, duration: 0.1}}, {t + 0.66:.2f});\n'
               f'tl.fromTo("#{sid}-f{i}", {{opacity: 1, scale: 0.3, transformOrigin: "50% 50%"}}, {{opacity: 0, scale: 1.6, transformOrigin: "50% 50%", duration: 0.6, ease: "power2.out"}}, {t + 0.7:.2f});\n')
    js += f"""
D("#{sid}-trace", {t_end + 1.4:.3f}, 1.4, "power2.inOut");
// the drawing gives way to the logo
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.7, ease: "power2.in"}}, {dur - 0.75:.3f});
"""
    return scene(sid, f"#{sid}-cr-body{{stroke-dasharray:none}}", html, js)
