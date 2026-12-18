"""Scenes 01 (hook) and 02 (engine)."""
import math
from lib import *

# ------------------------------------------------------------------ 01 HOOK
def s01():
    sid = "s01"
    CX, CY = 110, 200          # car offset on the canvas
    # where each system lives on the car (canvas coords) -> where its icon goes
    sysmap = [("engine", "ENGINE", (1345, 520), (1180, 120)),
              ("battery", "ELECTRICAL", (1450, 540), (1530, 120)),
              ("fluids", "FLUIDS", (1625, 570), (1720, 400)),
              ("tyre", "TYRES", (1330, 780), (1440, 820)),
              ("suspension", "SUSPENSION", (620, 600), (760, 820)),
              ("brakes", "BRAKES", (490, 670), (330, 820))]
    icons, leads = [], []
    for i, (k, name, (px, py), (ix, iy)) in enumerate(sysmap):
        icons.append(
            f'<g id="{sid}-ic{i}" class="h"><rect x="{ix-60}" y="{iy}" width="120" height="120" rx="8" fill="#121413" stroke="#1F2421" stroke-width="1.5" id="{sid}-icb{i}"/>'
            f'<g transform="translate({ix-40} {iy+20}) scale(0.8)"><g id="{sid}-icg{i}">{icon(k, "#8A948E")}</g></g>'
            f'<text x="{ix}" y="{iy+156}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="23" letter-spacing="1.5" fill="#FFFFFF">{name}</text></g>')
        ey = iy + 120 if iy < py else iy
        leads.append(f'<path id="{sid}-sl{i}" class="ld" pathLength="100" d="M{px} {py} L{ix} {ey}"/>'
                     f'<circle id="{sid}-sd{i}" class="ldot" cx="{px}" cy="{py}" r="6"/>')
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs>
   <clipPath id="{sid}-clip"><path d="{BODY}" transform="translate({CX} {CY})"/></clipPath>
   <linearGradient id="{sid}-sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <g id="{sid}-carwrap"><g transform="translate({CX} {CY})">{car(sid+"-car")}</g>
   <rect id="{sid}-sheenr" x="-400" y="300" width="380" height="560" fill="url(#{sid}-sheen)" clip-path="url(#{sid}-clip)"/>
   <line x1="200" y1="{CY+590}" x2="1720" y2="{CY+590}" stroke="#1F2421" stroke-width="2" id="{sid}-ground" class="h"/>
  </g>
  {''.join(leads)}
  {''.join(icons)}
  <rect id="{sid}-scan" x="0" y="0" width="3" height="1080" fill="{BRIGHT}" opacity="0"/>
 </svg>
</div>
<div id="{sid}-q" style="position:absolute;left:150px;top:330px;width:1400px">
  <div style="font-weight:700;font-size:100px;letter-spacing:-.025em;line-height:1.08">
   <div><span class="w">What</span> <span class="w" style="color:{MINT}">really</span> <span class="w">happens</span></div>
   <div><span class="w">during</span> <span class="w">a</span> <span class="w">vehicle</span> <span class="w">service?</span></div>
  </div>
</div>
<div id="{sid}-title" style="position:absolute;left:150px;top:350px">
  <div id="{sid}-kick" class="mono h" style="font-weight:600;font-size:26px;letter-spacing:.22em;color:{MINT};margin-bottom:26px">A MOTORPAL ORIGINAL</div>
  <div style="font-weight:800;font-size:150px;letter-spacing:-.03em;line-height:.96">
   <div><span class="tw">Behind</span> <span class="tw">the</span></div><div><span class="tw" style="color:{MINT}">service</span></div>
  </div>
</div>"""
    css = f"""#{sid}-q .w, #{sid}-title .tw{{opacity:0;display:inline-block}}"""
    ic_t = [2.3 + i * 0.17 for i in range(6)]
    js = f"""
// camera: slow approach toward the car
tl.fromTo("#{sid}-cam", {{scale: 0.9, transformOrigin: "960px 560px"}}, {{scale: 1, duration: 4.2, ease: "power2.inOut"}}, 0);
// darkness, then a scan line finds the car
tl.fromTo("#{sid}-scan", {{x: -20}}, {{x: 1940, duration: 1.5, ease: "power2.inOut"}}, 0.25);
tl.fromTo("#{sid}-scan", {{opacity: 0}}, {{opacity: 0.9, duration: 0.3}}, 0.25);
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.15}}, 1.62);
D("#{sid}-car-body", 0.55, 1.9, "power2.inOut");
tl.fromTo(["#{sid}-car-glass", "#{sid}-car-det", "#{sid}-car-lf", "#{sid}-car-lr"], {{opacity: 0}}, {{opacity: 1, duration: 0.8, stagger: 0.1, ease: "power2.out"}}, 1.6);
tl.fromTo(["#{sid}-car-w0", "#{sid}-car-w1"], {{opacity: 0}}, {{opacity: 1, duration: 0.7, ease: "power2.out"}}, 1.3);
FADE("#{sid}-ground", 1.6, 1, 0.6);
tl.fromTo("#{sid}-sheenr", {{x: 0}}, {{x: 2100, duration: 1.1, ease: "power2.inOut"}}, 2.0);
// the car separates into six systems, each lights in mint
"""
    for i, t in enumerate(ic_t):
        js += f"""
D("#{sid}-sl{i}", {t}, 0.35, "power3.out");
tl.fromTo("#{sid}-sd{i}", {{opacity: 0}}, {{opacity: 1, duration: 0.15}}, {t});
tl.fromTo("#{sid}-ic{i}", {{opacity: 0, scale: 0.6, svgOrigin: "{sysmap[i][3][0]} {sysmap[i][3][1]+60}"}}, {{opacity: 1, scale: 1, svgOrigin: "{sysmap[i][3][0]} {sysmap[i][3][1]+60}", duration: 0.5, ease: "expo.out"}}, {t + 0.2});
tl.to("#{sid}-icg{i} *", {{stroke: "{MINT}", duration: 0.25}}, {t + 0.45});
tl.to("#{sid}-icb{i}", {{stroke: "{MINT}", duration: 0.25}}, {t + 0.45});
"""
    js += f"""
// everything steps back for the question
tl.to(["#{sid}-carwrap", "#{sid}-cam .ld", "#{sid}-cam .ldot"], {{opacity: 0.18, duration: 0.5, ease: "power2.inOut"}}, 4.15);
tl.to("[id^='{sid}-ic']", {{opacity: 0.22, duration: 0.5, ease: "power2.inOut"}}, 4.15);
tl.fromTo("#{sid}-q .w", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.16, stagger: 0.08, ease: "power4.out"}}, 4.3);
tl.to("#{sid}-q .w", {{opacity: 0, filter: "blur(8px)", duration: 0.16, stagger: 0.03, ease: "power2.in"}}, 6.2);
tl.fromTo("#{sid}-kick", {{opacity: 0, x: -14}}, {{opacity: 1, x: 0, duration: 0.5, ease: "expo.out"}}, 6.45);
tl.fromTo("#{sid}-title .tw", {{opacity: 0, filter: "blur(10px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, stagger: 0.09, ease: "power4.out"}}, 6.5);
tl.to(["#{sid}-kick", "#{sid}-title .tw"], {{opacity: 0, filter: "blur(8px)", duration: 0.22, stagger: 0.03, ease: "power2.in"}}, 7.7);
// zoom through the engine icon into the next chapter
tl.to("[id^='{sid}-ic0']", {{opacity: 1, duration: 0.3}}, 7.6);
tl.to("#{sid}-cam", {{scale: 9, transformOrigin: "1180px 180px", duration: 0.75, ease: "power3.in"}}, 7.85);
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.18, ease: "power2.in"}}, 8.42);
"""
    return scene(sid, css, html, js)

# ------------------------------------------------------------------ 02 ENGINE
def s02():
    sid = "s02"
    pul = [(960, 505, 44, "wp"), (1135, 468, 36, "alt"), (1112, 622, 26, "ten"), (960, 690, 62, "crank"), (800, 598, 24, "idl")]
    belt = belt_path([(x, y, r) for x, y, r, _ in pul])
    pulleys = ""
    for x, y, r, n in pul:
        spokes = "".join(f'<line x1="{x}" y1="{y}" x2="{x + (r-6)*math.cos(math.radians(a)):.1f}" y2="{y + (r-6)*math.sin(math.radians(a)):.1f}" stroke="#3a443e" stroke-width="3"/>' for a in range(0, 360, 120))
        pulleys += (f'<g id="{sid}-p-{n}"><circle cx="{x}" cy="{y}" r="{r}" fill="#151916" stroke="#8A948E" stroke-width="2"/>'
                    f'<circle cx="{x}" cy="{y}" r="{r-7}" fill="none" stroke="#2a312d" stroke-width="2"/>{spokes}'
                    f'<circle cx="{x}" cy="{y}" r="7" fill="#8A948E"/></g>')
    ribs = "".join(f'<line x1="{x}" y1="282" x2="{x}" y2="328" stroke="#2a312d" stroke-width="3"/>' for x in range(760, 1180, 34))
    pleats = "M290 448 " + " ".join(f"L{290 + i*12} {448 if i % 2 == 0 else 372}" for i in range(1, 18))
    oil_ridges = "".join(f'<line x1="1236" y1="{y}" x2="1308" y2="{y}" stroke="#2a312d" stroke-width="2"/>' for y in range(590, 690, 14))
    pistons = "".join(f'<g><rect x="{x}" y="452" width="78" height="64" rx="6"/><path d="M{x+39} 516 L{x+39} 600"/><circle cx="{x+39}" cy="600" r="12"/></g>' for x in (762, 862, 1004, 1104))
    metal = f"""<linearGradient id="{sid}-metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a201c"/><stop offset="1" stop-color="#0e110f"/></linearGradient>"""
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080"><defs>{metal}</defs>
  <!-- hoses run off to the radiator -->
  <path id="{sid}-hose1" d="M1004 478 C1120 430 1250 360 1420 340 S1700 330 1800 300" fill="none" stroke="#1b201d" stroke-width="22" stroke-linecap="round"/>
  <path id="{sid}-hose2" d="M905 560 C820 640 640 700 470 720 S240 760 130 780" fill="none" stroke="#1b201d" stroke-width="22" stroke-linecap="round"/>
  <path id="{sid}-hose1h" d="M1004 478 C1120 430 1250 360 1420 340 S1700 330 1800 300" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
  <path id="{sid}-hose2h" d="M905 560 C820 640 640 700 470 720 S240 760 130 780" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
  <!-- air box with its filter -->
  <g id="{sid}-air">
   <path d="M520 410 C600 410 640 392 712 388" fill="none" stroke="#1b201d" stroke-width="44" stroke-linecap="round"/>
   <rect x="250" y="330" width="280" height="150" rx="14" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2"/>
   <g id="{sid}-afold"><path d="{pleats}" fill="none" stroke="#6b5a3a" stroke-width="2.5"/></g>
   <g id="{sid}-afnew" opacity="0"><path d="{pleats}" fill="none" stroke="{BRIGHT}" stroke-width="2.5"/></g>
  </g>
  <!-- engine -->
  <g id="{sid}-eng">
   <path d="M740 760 L1180 760 L1150 852 L770 852 Z" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2" id="{sid}-pan"/>
   <path d="M712 420 L1208 420 L1196 760 L724 760 Z" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2"/>
   <rect x="700" y="338" width="520" height="84" rx="8" fill="#141815" stroke="#3a443e" stroke-width="2"/>
   <rect x="722" y="272" width="476" height="70" rx="16" fill="#171c19" stroke="#4a554e" stroke-width="2"/>{ribs}
   <circle cx="1112" cy="300" r="19" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   <g id="{sid}-ghost" opacity="0" fill="none" stroke="{GREY}" stroke-width="2" stroke-dasharray="7 6">{pistons}</g>
   <path id="{sid}-oil" d="M770 838 C770 720 748 600 764 436 L1156 436 C1172 600 1150 720 1150 838" fill="none" stroke="{BRIGHT}" stroke-width="5" stroke-linecap="round" stroke-dasharray="10 16" opacity="0"/>
   <path id="{sid}-belt" d="{belt}" fill="none" stroke="#2f3833" stroke-width="10" stroke-linejoin="round"/>
   <path id="{sid}-belth" d="{belt}" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
   <path id="{sid}-beltf" d="{belt}" fill="none" stroke="#56635b" stroke-width="2" stroke-dasharray="4 18"/>
   {pulleys}
   <g id="{sid}-ofilt"><rect x="1230" y="572" width="84" height="128" rx="12" fill="#3a3326" stroke="#6b5a3a" stroke-width="2"/>{oil_ridges}</g>
   <g id="{sid}-onew" opacity="0"><rect x="1230" y="572" width="84" height="128" rx="12" fill="#0f2a1f" stroke="{BRIGHT}" stroke-width="2.5"/>{oil_ridges.replace('#2a312d', '#1e5a40')}</g>
   <path d="M1208 600 L1230 600 M1208 650 L1230 650" stroke="#3a443e" stroke-width="6"/>
  </g>
  <!-- leak marker -->
  <g id="{sid}-leak" opacity="0">
   <path d="M1062 868 C1062 868 1050 884 1050 892 A12 12 0 0 0 1074 892 C1074 884 1062 868 1062 868 Z" fill="{BRIGHT}"/>
   <circle id="{sid}-leakr" cx="1062" cy="890" r="26" fill="none" stroke="{BRIGHT}" stroke-width="2"/>
  </g>
  <!-- inspection scan -->
  <rect id="{sid}-scan" x="0" y="250" width="4" height="640" fill="{BRIGHT}" opacity="0"/>
  {leader(f"{sid}-l-oil", [(1165, 800), (1330, 800), (1360, 770)])}
  {leader(f"{sid}-l-of", [(1314, 610), (1400, 560), (1440, 560)])}
  {leader(f"{sid}-l-af", [(390, 330), (390, 250)])}
  {leader(f"{sid}-l-belt", [(1160, 470), (1300, 400), (1440, 400)])}
  {leader(f"{sid}-l-leak", [(1088, 890), (1260, 930), (1290, 930)])}
  {leader(f"{sid}-l-int", [(800, 484), (700, 610), (660, 610)])}
 </svg>
 {label(f"{sid}-l-oil", 1374, 752, "OIL", "rep")}
 {label(f"{sid}-l-of", 1454, 524, "OIL FILTER", "rep")}
 {label(f"{sid}-l-af", 250, 168, "AIR FILTER", "rep")}
 {label(f"{sid}-l-belt", 1454, 364, "BELTS &amp; HOSES", "chk")}
 {label(f"{sid}-l-leak", 1304, 896, "VISIBLE LEAKS", "chk")}
 {label(f"{sid}-l-int", 646, 572, "FLUSH / INTERNAL INSPECTION", "sep", "NOT AUTOMATIC", right=True)}
</div>
{chap(sid, "SYSTEM 01 / 06", "Engine &amp; engine bay")}
<div id="{sid}-ne" style="position:absolute;left:150px;top:846px;display:flex;align-items:center;gap:28px">
  <span class="ne1" style="font-weight:800;font-size:72px;letter-spacing:-.02em;opacity:0">Checked</span>
  <span class="ne2" style="font-weight:800;font-size:72px;color:{MINT};opacity:0">&#8800;</span>
  <span class="ne3" style="font-weight:800;font-size:72px;letter-spacing:-.02em;opacity:0">Replaced</span>
</div>
"""
    t_oil, t_filt = at(sid, 1, "Oil"), at(sid, 1, "filters")
    t_belt, t_leak = at(sid, 1, "belts"), at(sid, 1, "visible leaks")
    t_flush, t_int = at(sid, 2, "engine flush"), at(sid, 2, "full internal")
    t_auto = at(sid, 2, "isn't automatically")
    dur = SCHED[sid]["dur"]
    js = f"""
// arrive out of the zoom
tl.fromTo("#{sid}-cam", {{scale: 2.4, filter: "blur(14px)", opacity: 0, transformOrigin: "960px 560px"}}, {{scale: 1, filter: "blur(0px)", opacity: 1, duration: 0.9, ease: "expo.out"}}, 0);
// the belt drive turns the whole time (mechanical heartbeat)
SPIN("#{sid}-p-crank", 960, 690, 360 * {dur/1.6:.3f}, 0, {dur});
SPIN("#{sid}-p-wp", 960, 505, 360 * {dur/1.6*62/44:.3f}, 0, {dur});
SPIN("#{sid}-p-alt", 1135, 468, 360 * {dur/1.6*62/36:.3f}, 0, {dur});
SPIN("#{sid}-p-ten", 1112, 622, -360 * {dur/1.6*62/26:.3f}, 0, {dur});
SPIN("#{sid}-p-idl", 800, 598, -360 * {dur/1.6*62/24:.3f}, 0, {dur});
FLOW("#{sid}-beltf", 0, {dur}, {dur * 240:.0f});
CHAP("{sid}", 0.3, 1.45);
// oil
FADE("#{sid}-oil", {t_oil}, 1, 0.4);
FLOW("#{sid}-oil", {t_oil}, {dur - t_oil}, {(dur - t_oil) * 70:.0f});
LB("{sid}-l-oil", {t_oil + 0.1});
// filters: the old element comes out, a new one goes in
LB("{sid}-l-of", {t_filt});
LB("{sid}-l-af", {t_filt + 0.35});
tl.to("#{sid}-ofilt", {{y: 160, opacity: 0, duration: 0.45, ease: "power3.in"}}, {t_filt + 0.35});
tl.fromTo("#{sid}-onew", {{y: 160, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "expo.out"}}, {t_filt + 0.8});
tl.to("#{sid}-afold", {{y: -120, opacity: 0, duration: 0.45, ease: "power3.in"}}, {t_filt + 0.45});
tl.fromTo("#{sid}-afnew", {{y: -120, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "expo.out"}}, {t_filt + 0.9});
// belts and hoses: a scan passes over and they light
tl.fromTo("#{sid}-scan", {{x: 640, opacity: 0}}, {{x: 1820, opacity: 0.85, duration: 0.9, ease: "power2.inOut"}}, {t_belt - 0.1});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.15}}, {t_belt + 0.8});
D("#{sid}-belth", {t_belt}, 0.8);
D("#{sid}-hose1h", {t_belt + 0.2}, 0.8);
D("#{sid}-hose2h", {t_belt + 0.3}, 0.8);
LB("{sid}-l-belt", {t_belt + 0.15});
// visible leaks
tl.fromTo("#{sid}-cam", {{y: 0}}, {{y: -40, duration: 1.0, ease: "power2.inOut"}}, {t_leak - 0.3});
tl.fromTo("#{sid}-leak", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.4, ease: "expo.out"}}, {t_leak});
tl.fromTo("#{sid}-leakr", {{scale: 0.4, opacity: 1, svgOrigin: "1062 890"}}, {{scale: 1.6, opacity: 0.0, svgOrigin: "1062 890", duration: 0.9, ease: "power2.out"}}, {t_leak + 0.1});
LB("{sid}-l-leak", {t_leak + 0.1});
// what a routine service does not automatically include
tl.to(["#{sid}-l-oil .lt", "#{sid}-l-oil .tg", "#{sid}-l-of .lt", "#{sid}-l-of .tg", "#{sid}-l-af .lt", "#{sid}-l-af .tg", "#{sid}-l-belt .lt", "#{sid}-l-belt .tg", "#{sid}-l-leak .lt", "#{sid}-l-leak .tg"], {{opacity: 0.35, duration: 0.4}}, {t_flush - 0.1});
tl.to("#{sid}-cam", {{y: -10, duration: 0.8, ease: "power2.inOut"}}, {t_flush - 0.1});
tl.fromTo("#{sid}-ghost", {{opacity: 0}}, {{opacity: 1, duration: 0.6, ease: "power2.out"}}, {t_flush});
FLOW("#{sid}-ghost", {t_flush}, {dur - t_flush}, 60);
LB("{sid}-l-int", {t_flush + 0.3});
tl.fromTo("#{sid}-ne .ne1", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out"}}, {t_auto + 0.2});
tl.fromTo("#{sid}-ne .ne2", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "expo.out"}}, {t_auto + 0.45});
tl.fromTo("#{sid}-ne .ne3", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out"}}, {t_auto + 0.65});
// push into the crank pulley: its circle becomes the tyre
tl.to("#{sid}-ne span", {{opacity: 0, duration: 0.2}}, {dur - 0.75});
tl.to("#{sid}-cam", {{scale: 7.5, transformOrigin: "960px 690px", duration: 0.7, ease: "power3.in"}}, {dur - 0.72});
"""
    return scene(sid, "", html, js)
