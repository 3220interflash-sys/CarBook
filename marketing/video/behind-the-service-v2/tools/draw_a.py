"""2D drawings for scenes 01 (opening), 02 (engine), 03 (tyres). Same look as v1, retimed to the v2 voice."""
import math
from lib2d import *

# ------------------------------------------------------------------ 01 OPENING
def s01():
    sid = "s01"
    CX, CY, CS = 560, 250, 0.74
    def c(px, py): return (CX + px * CS, CY + py * CS)
    # left to right in the order the parts sit on the car, so the leader lines never cross
    sysmap = [("brakes", "BRAKES", (380, 470)), ("suspension", "SUSPENSION", (510, 400)), ("tyre", "TYRES", (1220, 400)),
              ("engine", "ENGINE", (1235, 320)), ("battery", "ELECTRICAL", (1340, 340)), ("fluids", "FLUIDS", (1515, 370))]
    icons, leads = [], []
    for i, (k, name, pp) in enumerate(sysmap):
        px, py = c(*pp)
        ix, iy = 960 + i * 164, 70
        icons.append(
            f'<g id="{sid}-ic{i}" class="h"><rect x="{ix-60}" y="{iy}" width="120" height="120" rx="8" fill="#121413" stroke="#1F2421" stroke-width="1.5" id="{sid}-icb{i}"/>'
            f'<g transform="translate({ix-40} {iy+20}) scale(0.8)"><g id="{sid}-icg{i}">{icon(k, "#8A948E")}</g></g>'
            f'<text x="{ix}" y="{iy+158}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="22" letter-spacing="1" fill="#FFFFFF">{name}</text></g>')
        leads.append(f'<path id="{sid}-sl{i}" class="ld" pathLength="100" d="M{px:.0f} {py:.0f} L{ix} {iy + 176}"/>'
                     f'<circle id="{sid}-sd{i}" class="ldot" cx="{px:.0f}" cy="{py:.0f}" r="6"/>')
    ex, ey = c(1330, 300)   # under the bonnet
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs>
   <clipPath id="{sid}-clip"><path d="{BODY}" transform="translate({CX} {CY}) scale({CS})"/></clipPath>
   <linearGradient id="{sid}-sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <g id="{sid}-carwrap"><g transform="translate({CX} {CY}) scale({CS})">{car(sid+"-car")}</g>
   <rect id="{sid}-sheenr" x="-400" y="300" width="380" height="500" fill="url(#{sid}-sheen)" clip-path="url(#{sid}-clip)"/>
   <line x1="460" y1="{CY+590*CS:.0f}" x2="1860" y2="{CY+590*CS:.0f}" stroke="#1F2421" stroke-width="2" id="{sid}-ground" class="h"/>
  </g>
  {''.join(leads)}
  {''.join(icons)}
  <circle id="{sid}-ping" cx="{ex:.0f}" cy="{ey:.0f}" r="40" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>
  <rect id="{sid}-scan" x="0" y="0" width="3" height="1080" fill="{BRIGHT}" opacity="0"/>
 </svg>
</div>"""
    dur = SCHED[sid]["dur"]
    t_imp = at(sid, 0, "important")
    t_q, t_ck, t_rp, t_sj, t_look = at(sid, 1), at(sid, 2, "checked"), at(sid, 2, "replaced"), at(sid, 2, "separate job"), at(sid, 3)
    js = f"""
// slow approach; a scan line finds the car in the dark
tl.fromTo("#{sid}-cam", {{scale: 0.92, transformOrigin: "1180px 480px"}}, {{scale: 1, duration: 6, ease: "power2.inOut"}}, 0);
tl.fromTo("#{sid}-scan", {{x: -20}}, {{x: 1940, duration: 1.6, ease: "power2.inOut"}}, 0.25);
tl.fromTo("#{sid}-scan", {{opacity: 0}}, {{opacity: 0.9, duration: 0.3}}, 0.25);
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.15}}, 1.72);
D("#{sid}-car-body", 0.6, 2.0, "power2.inOut");
tl.fromTo(["#{sid}-car-glass", "#{sid}-car-det", "#{sid}-car-lf", "#{sid}-car-lr"], {{opacity: 0}}, {{opacity: 1, duration: 0.8, stagger: 0.1, ease: "power2.out"}}, 1.7);
tl.fromTo(["#{sid}-car-w0", "#{sid}-car-w1"], {{opacity: 0}}, {{opacity: 1, duration: 0.7, ease: "power2.out"}}, 1.4);
FADE("#{sid}-ground", 1.7, 1, 0.6);
tl.fromTo("#{sid}-sheenr", {{x: 0}}, {{x: 2300, duration: 1.3, ease: "power2.inOut"}}, 2.3);
// the important things: six systems light up one by one
"""
    for i in range(6):
        t = t_imp - 0.6 + i * 0.32
        ix = 960 + i * 164
        js += f"""
D("#{sid}-sl{i}", {t:.3f}, 0.35, "power3.out");
tl.fromTo("#{sid}-sd{i}", {{opacity: 0}}, {{opacity: 1, duration: 0.15}}, {t:.3f});
tl.fromTo("#{sid}-ic{i}", {{opacity: 0, scale: 0.6, svgOrigin: "{ix} 130"}}, {{opacity: 1, scale: 1, svgOrigin: "{ix} 130", duration: 0.5, ease: "expo.out"}}, {t + 0.2:.3f});
tl.to("#{sid}-icg{i} *", {{stroke: "{MINT}", duration: 0.25}}, {t + 0.45:.3f});
tl.to("#{sid}-icb{i}", {{stroke: "{MINT}", duration: 0.25}}, {t + 0.45:.3f});
"""
    js += f"""
// the question: the systems step back
tl.to(["[id^='{sid}-ic']", "#{sid}-cam .ld", "#{sid}-cam .ldot"], {{opacity: 0.28, duration: 0.6, ease: "power2.inOut"}}, {t_q - 0.2:.3f});
// checked, replaced, separate job: three quick pings over the car
tl.fromTo("#{sid}-ping", {{opacity: 1, scale: 0.4, svgOrigin: "{ex:.0f} {ey:.0f}"}}, {{opacity: 0, scale: 2.2, svgOrigin: "{ex:.0f} {ey:.0f}", duration: 0.9, ease: "power2.out"}}, {t_ck:.3f});
tl.fromTo("#{sid}-ping", {{opacity: 1, scale: 0.4, svgOrigin: "{ex:.0f} {ey:.0f}"}}, {{opacity: 0, scale: 2.2, svgOrigin: "{ex:.0f} {ey:.0f}", duration: 0.9, ease: "power2.out", immediateRender: false}}, {t_rp:.3f});
tl.fromTo("#{sid}-ping", {{opacity: 1, scale: 0.4, svgOrigin: "{ex:.0f} {ey:.0f}"}}, {{opacity: 0, scale: 2.2, svgOrigin: "{ex:.0f} {ey:.0f}", duration: 0.9, ease: "power2.out", immediateRender: false}}, {t_sj:.3f});
// a closer look: the systems fold away and the camera pushes under the bonnet
tl.to(["[id^='{sid}-ic']", "#{sid}-cam .ld", "#{sid}-cam .ldot"], {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {t_look:.3f});
tl.fromTo("#{sid}-scan", {{x: 420, opacity: 0}}, {{x: {ex:.0f}, opacity: 0.9, duration: 0.8, ease: "power2.inOut", immediateRender: false}}, {t_look:.3f});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.2}}, {t_look + 0.8:.3f});
tl.to("#{sid}-cam", {{scale: 9, transformOrigin: "{ex:.0f}px {ey:.0f}px", duration: 0.8, ease: "power3.in"}}, {dur - 0.85:.3f});
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.2, ease: "power2.in"}}, {dur - 0.22:.3f});
"""
    return scene(sid, "", html, js)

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
    dirt = "".join(f'<circle cx="{300 + (i*37) % 200}" cy="{385 + (i*23) % 55}" r="{2 + i % 3}" fill="#6b5a3a"/>' for i in range(16))
    oil_ridges = "".join(f'<line x1="1236" y1="{y}" x2="1308" y2="{y}" stroke="#2a312d" stroke-width="2"/>' for y in range(590, 690, 14))
    pistons = "".join(f'<g id="{sid}-pi{i}"><rect x="{x}" y="452" width="78" height="64" rx="6"/><path d="M{x+39} 516 L{x+39} 600"/><circle cx="{x+39}" cy="600" r="12"/></g>' for i, x in enumerate((762, 862, 1004, 1104)))
    metal = f"""<linearGradient id="{sid}-metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a201c"/><stop offset="1" stop-color="#0e110f"/></linearGradient>"""
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080"><defs>{metal}</defs>
  <path id="{sid}-hose1" d="M1004 478 C1120 430 1250 360 1420 340 S1700 330 1800 300" fill="none" stroke="#1b201d" stroke-width="22" stroke-linecap="round"/>
  <path id="{sid}-hose2" d="M905 560 C820 640 640 700 470 720 S240 760 130 780" fill="none" stroke="#1b201d" stroke-width="22" stroke-linecap="round"/>
  <path id="{sid}-hose1h" d="M1004 478 C1120 430 1250 360 1420 340 S1700 330 1800 300" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
  <path id="{sid}-hose2h" d="M905 560 C820 640 640 700 470 720 S240 760 130 780" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
  <g id="{sid}-air">
   <path d="M520 410 C600 410 640 392 712 388" fill="none" stroke="#1b201d" stroke-width="44" stroke-linecap="round"/>
   <rect x="250" y="330" width="280" height="150" rx="14" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2"/>
   <g id="{sid}-afold"><path d="{pleats}" fill="none" stroke="#6b5a3a" stroke-width="2.5"/>{dirt}</g>
   <g id="{sid}-afnew" opacity="0"><path d="{pleats}" fill="none" stroke="{BRIGHT}" stroke-width="2.5"/></g>
   <rect id="{sid}-afscan" x="250" y="330" width="6" height="150" fill="{BRIGHT}" opacity="0"/>
  </g>
  <g id="{sid}-eng">
   <path d="M740 760 L1180 760 L1150 852 L770 852 Z" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2" id="{sid}-pan"/>
   <path d="M712 420 L1208 420 L1196 760 L724 760 Z" fill="url(#{sid}-metal)" stroke="#3a443e" stroke-width="2"/>
   <g id="{sid}-ghost" opacity="0" fill="none" stroke="{GREY}" stroke-width="2" stroke-dasharray="7 6">{pistons}</g>
   <g id="{sid}-head"><rect x="700" y="338" width="520" height="84" rx="8" fill="#141815" stroke="#3a443e" stroke-width="2"/>
   <rect x="722" y="272" width="476" height="70" rx="16" fill="#171c19" stroke="#4a554e" stroke-width="2"/>{ribs}
   <circle cx="1112" cy="300" r="19" fill="#1b201d" stroke="#8A948E" stroke-width="2"/></g>
   <path id="{sid}-oil" d="M770 838 C770 720 748 600 764 436 L1156 436 C1172 600 1150 720 1150 838" fill="none" stroke="{BRIGHT}" stroke-width="5" stroke-linecap="round" stroke-dasharray="10 16" opacity="0"/>
   <rect id="{sid}-oillvl" x="772" y="790" width="376" height="56" fill="{MINT}" opacity="0"/>
   <path id="{sid}-belt" d="{belt}" fill="none" stroke="#2f3833" stroke-width="10" stroke-linejoin="round"/>
   <path id="{sid}-belth" d="{belt}" fill="none" stroke="{MINT}" stroke-width="3" pathLength="100" class="drw"/>
   <path id="{sid}-beltf" d="{belt}" fill="none" stroke="#56635b" stroke-width="2" stroke-dasharray="4 18"/>
   {pulleys}
   <g id="{sid}-ofilt"><rect x="1230" y="572" width="84" height="128" rx="12" fill="#3a3326" stroke="#6b5a3a" stroke-width="2"/>{oil_ridges}</g>
   <g id="{sid}-onew" opacity="0"><rect x="1230" y="572" width="84" height="128" rx="12" fill="#0f2a1f" stroke="{BRIGHT}" stroke-width="2.5"/>{oil_ridges.replace('#2a312d', '#1e5a40')}</g>
   <path d="M1208 600 L1230 600 M1208 650 L1230 650" stroke="#3a443e" stroke-width="6"/>
  </g>
  <g id="{sid}-heat" opacity="0">{''.join(f'<path d="M{x} 250 q10 -14 0 -28 q-10 -14 0 -28" fill="none" stroke="{GREY}" stroke-width="2.5" stroke-linecap="round"/>' for x in (820, 900, 980, 1060))}</g>
  <g id="{sid}-leak" opacity="0">
   <path d="M1062 868 C1062 868 1050 884 1050 892 A12 12 0 0 0 1074 892 C1074 884 1062 868 1062 868 Z" fill="{BRIGHT}"/>
   <circle id="{sid}-leakr" cx="1062" cy="890" r="26" fill="none" stroke="{BRIGHT}" stroke-width="2"/>
  </g>
  <rect id="{sid}-scan" x="0" y="250" width="4" height="640" fill="{BRIGHT}" opacity="0"/>
  {leader(f"{sid}-l-oil", [(770, 790), (600, 800), (580, 800)])}
  {leader(f"{sid}-l-of", [(1314, 610), (1400, 560), (1440, 560)])}
  {leader(f"{sid}-l-af", [(390, 330), (390, 262)])}
  {leader(f"{sid}-l-belt", [(1160, 470), (1300, 400), (1440, 400)])}
  {leader(f"{sid}-l-leak", [(1088, 890), (1260, 880), (1280, 880)])}
 </svg>
 {lab(f"{sid}-l-oil", 150, 714, "ENGINE OIL", [("inf", "LUBRICATES MOVING PARTS"), ("inf", "REDUCES FRICTION AND HEAT")])}
 {lab(f"{sid}-l-oilr", 150, 760, "", [("rep", "REPLACED WHEN DUE")])}
 {lab(f"{sid}-l-of", 1454, 524, "OIL FILTER", [("rep", "REPLACED WITH THE OIL")])}
 {lab(f"{sid}-l-af", 150, 104, "AIR FILTER", [("chk", "INSPECTED FOR DIRT AND BLOCKAGE")])}
 {lab(f"{sid}-l-af2", 150, 200, "", [("rep", "REPLACED WHEN NECESSARY")])}
 {lab(f"{sid}-l-belt", 1454, 364, "BELTS &amp; HOSES", [("chk", "CHECKED")])}
 {lab(f"{sid}-l-leak", 1294, 846, "VISIBLE LEAKS", [("chk", "CHECKED")])}
</div>
"""
    dur = SCHED[sid]["dur"]
    t_oil, t_lub, t_fr = at(sid, 1), at(sid, 1, "moving parts"), at(sid, 1, "friction")
    t_rep, t_of = at(sid, 2, "oil is commonly"), at(sid, 2, "oil filter")
    t_af, t_dirt, t_afr = at(sid, 3), at(sid, 3, "dirt"), at(sid, 3, "replaced when")
    t_belt, t_hose, t_leak = at(sid, 4), at(sid, 4, "hoses"), at(sid, 4, "visible leaks")
    t_but, t_fl, t_cl, t_dis = at(sid, 5), at(sid, 5, "engine flush"), at(sid, 5, "full engine clean"), at(sid, 5, "dismantling")
    js = f"""
tl.fromTo("#{sid}-cam", {{scale: 2.4, filter: "blur(14px)", opacity: 0, transformOrigin: "960px 560px"}}, {{scale: 1, filter: "blur(0px)", opacity: 1, duration: 0.9, ease: "expo.out"}}, 0);
// the belt drive turns the whole time (the engine's heartbeat)
SPIN("#{sid}-p-crank", 960, 690, 360 * {dur/1.6:.3f}, 0, {dur});
SPIN("#{sid}-p-wp", 960, 505, 360 * {dur/1.6*62/44:.3f}, 0, {dur});
SPIN("#{sid}-p-alt", 1135, 468, 360 * {dur/1.6*62/36:.3f}, 0, {dur});
SPIN("#{sid}-p-ten", 1112, 622, -360 * {dur/1.6*62/26:.3f}, 0, {dur});
SPIN("#{sid}-p-idl", 800, 598, -360 * {dur/1.6*62/24:.3f}, 0, {dur});
FLOW("#{sid}-beltf", 0, {dur}, {dur * 240:.0f});
// engine oil: it runs round the moving parts
FADE("#{sid}-oil", {t_oil:.3f}, 1, 0.4);
FLOW("#{sid}-oil", {t_oil:.3f}, {dur - t_oil:.3f}, {(dur - t_oil) * 70:.0f});
FADE("#{sid}-oillvl", {t_oil:.3f}, 0.35, 0.5);
tl.fromTo("#{sid}-ghost", {{opacity: 0}}, {{opacity: 0.9, duration: 0.5}}, {t_lub - 0.2:.3f});
tl.to(["#{sid}-pi0", "#{sid}-pi3"], {{y: 40, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: 11}}, {t_lub - 0.2:.3f});
tl.fromTo(["#{sid}-pi1", "#{sid}-pi2"], {{y: 40}}, {{y: 0, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: 11}}, {t_lub - 0.2:.3f});
tl.to("#{sid}-head", {{opacity: 0.45, duration: 0.4}}, {t_lub - 0.2:.3f});
tl.fromTo("#{sid}-heat", {{opacity: 0, y: 10}}, {{opacity: 0.8, y: 0, duration: 0.5}}, {t_fr:.3f});
tl.to("#{sid}-heat", {{opacity: 0, y: -16, duration: 0.6}}, {t_fr + 1.4:.3f});
LB("{sid}-l-oil", {t_oil + 0.1:.3f});
tl.to("#{sid}-ghost", {{opacity: 0, duration: 0.4}}, {t_rep - 0.4:.3f});
tl.to("#{sid}-head", {{opacity: 1, duration: 0.4}}, {t_rep - 0.4:.3f});
// replaced when due: old oil drains, fresh oil fills, and the filter is swapped
tl.to("#{sid}-l-oil .tg", {{opacity: 0, duration: 0.25}}, {t_rep - 0.3:.3f});
LB("{sid}-l-oilr", {t_rep - 0.1:.3f});
tl.to("#{sid}-oillvl", {{fill: "#6b5a3a", opacity: 0.6, duration: 0.3}}, {t_rep:.3f});
tl.to("#{sid}-oillvl", {{scaleY: 0.05, transformOrigin: "50% 100%", duration: 0.7, ease: "power2.in"}}, {t_rep + 0.4:.3f});
tl.set("#{sid}-oillvl", {{fill: "{MINT}"}}, {t_rep + 1.12:.3f});
tl.to("#{sid}-oillvl", {{scaleY: 1, opacity: 0.45, transformOrigin: "50% 100%", duration: 0.9, ease: "power2.out"}}, {t_rep + 1.15:.3f});
LB("{sid}-l-of", {t_of - 0.2:.3f});
tl.to("#{sid}-ofilt", {{y: 160, opacity: 0, duration: 0.45, ease: "power3.in"}}, {t_of + 0.1:.3f});
tl.fromTo("#{sid}-onew", {{y: 160, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "expo.out"}}, {t_of + 0.6:.3f});
// air filter: inspected for dirt and blockage, then replaced only when necessary
LBOUT("{sid}-l-oil", {t_af - 0.4:.3f}); LBOUT("{sid}-l-oilr", {t_af - 0.4:.3f});
LB("{sid}-l-af", {t_af:.3f});
tl.fromTo("#{sid}-afscan", {{x: 0, opacity: 0}}, {{x: 274, opacity: 0.9, duration: 1.2, ease: "power2.inOut"}}, {t_dirt - 0.3:.3f});
tl.to("#{sid}-afscan", {{opacity: 0, duration: 0.2}}, {t_dirt + 0.9:.3f});
tl.to("#{sid}-afold circle", {{fill: "#FACC15", duration: 0.2, stagger: 0.03}}, {t_dirt:.3f});
LB("{sid}-l-af2", {t_afr - 0.2:.3f});
tl.to("#{sid}-afold", {{y: -120, opacity: 0, duration: 0.45, ease: "power3.in"}}, {t_afr + 0.1:.3f});
tl.fromTo("#{sid}-afnew", {{y: -120, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "expo.out"}}, {t_afr + 0.55:.3f});
// belts, hoses and visible leaks
LBOUT("{sid}-l-of", {t_belt - 0.3:.3f});
tl.fromTo("#{sid}-scan", {{x: 640, opacity: 0}}, {{x: 1820, opacity: 0.85, duration: 1.0, ease: "power2.inOut"}}, {t_belt - 0.1:.3f});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.15}}, {t_belt + 0.9:.3f});
D("#{sid}-belth", {t_belt:.3f}, 0.8);
LB("{sid}-l-belt", {t_belt + 0.1:.3f});
D("#{sid}-hose1h", {t_hose:.3f}, 0.8); D("#{sid}-hose2h", {t_hose + 0.1:.3f}, 0.8);
tl.fromTo("#{sid}-cam", {{y: 0}}, {{y: -40, duration: 1.0, ease: "power2.inOut"}}, {t_leak - 0.3:.3f});
tl.fromTo("#{sid}-leak", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.4, ease: "expo.out"}}, {t_leak:.3f});
tl.fromTo("#{sid}-leakr", {{scale: 0.4, opacity: 1, svgOrigin: "1062 890"}}, {{scale: 1.6, opacity: 0.0, svgOrigin: "1062 890", duration: 0.9, ease: "power2.out"}}, {t_leak + 0.1:.3f});
LB("{sid}-l-leak", {t_leak + 0.1:.3f});
// what an oil change does not automatically include: the camera makes room for the list
LBOUT("{sid}-l-af", {t_but - 0.3:.3f}); LBOUT("{sid}-l-af2", {t_but - 0.3:.3f}); LBOUT("{sid}-l-belt", {t_but - 0.3:.3f}); LBOUT("{sid}-l-leak", {t_but - 0.3:.3f});
tl.to(["#{sid}-air", "#{sid}-leak", "#{sid}-hose2", "#{sid}-hose2h"], {{opacity: 0, duration: 0.4}}, {t_but - 0.2:.3f});
tl.to("#{sid}-cam", {{x: 520, y: 20, scale: 0.8, transformOrigin: "960px 540px", duration: 1.3, ease: "power2.inOut"}}, {t_but - 0.2:.3f});
// engine flush: something different runs through the whole engine
tl.to("#{sid}-oil", {{stroke: "#C9D1CC", strokeDasharray: "4 10", duration: 0.3}}, {t_fl:.3f});
tl.to("#{sid}-oil", {{stroke: "{BRIGHT}", strokeDasharray: "10 16", duration: 0.3}}, {t_cl - 0.2:.3f});
// full engine clean: a wipe passes over the outside
tl.fromTo("#{sid}-scan", {{x: 640, opacity: 0}}, {{x: 1260, opacity: 0.6, duration: 0.9, ease: "power2.inOut", immediateRender: false}}, {t_cl:.3f});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.2}}, {t_cl + 0.9:.3f});
// dismantling for an internal inspection: the head lifts away and the inside shows
tl.to("#{sid}-head", {{y: -120, opacity: 0.55, duration: 0.9, ease: "power3.inOut"}}, {t_dis:.3f});
tl.fromTo("#{sid}-ghost", {{opacity: 0}}, {{opacity: 1, duration: 0.6, immediateRender: false}}, {t_dis + 0.3:.3f});
FLOW("#{sid}-ghost", {t_dis + 0.3:.3f}, {dur - t_dis - 1.8:.3f}, 60);
// back to the engine, then push into the crank pulley: its circle becomes the tyre
tl.to("#{sid}-head", {{y: 0, opacity: 1, duration: 0.7, ease: "power2.inOut"}}, {dur - 1.75:.3f});
tl.to("#{sid}-ghost", {{opacity: 0, duration: 0.4}}, {dur - 1.75:.3f});
tl.to("#{sid}-cam", {{x: 0, y: 0, scale: 1, duration: 0.9, ease: "power2.inOut"}}, {dur - 1.7:.3f});
tl.to("#{sid}-cam", {{scale: 7.5, transformOrigin: "960px 690px", duration: 0.7, ease: "power3.in"}}, {dur - 0.72:.3f});
"""
    return scene(sid, "", html, js)

# ------------------------------------------------------------------ 03 TYRES
def s03():
    sid = "s03"
    CX, CY, R = 900, 540, 325
    tread = ""
    for i in range(64):
        a = math.radians(i * 360 / 64)
        w = math.radians(2.1)
        pts = [(CX + 308 * math.cos(a - w), CY + 308 * math.sin(a - w)), (CX + 329 * math.cos(a - w * 1.15), CY + 329 * math.sin(a - w * 1.15)),
               (CX + 329 * math.cos(a + w * 1.15), CY + 329 * math.sin(a + w * 1.15)), (CX + 308 * math.cos(a + w), CY + 308 * math.sin(a + w))]
        tread += f'<path d="{poly(pts)}" fill="#1b201d" stroke="#2f3833" stroke-width="1"/>'
    # gauge
    GX, GY = 1540, 270
    ticks = ""
    for i in range(11):
        a = math.radians(-200 + i * 22)
        r1 = 92 if i % 5 else 84
        ticks += f'<line x1="{GX + r1*math.cos(a):.1f}" y1="{GY + r1*math.sin(a):.1f}" x2="{GX + 104*math.cos(a):.1f}" y2="{GY + 104*math.sin(a):.1f}" stroke="#8A948E" stroke-width="2"/>'
    zone = ring_sector(GX, GY, 106, 114, -92, -48)
    # tread-depth inset
    IX, IY = 1540, 650
    inset = (f'<g id="{sid}-inset" opacity="0"><circle cx="{IX}" cy="{IY}" r="140" fill="#0e110f" stroke="#3a443e" stroke-width="2"/>'
             f'<clipPath id="{sid}-ic"><circle cx="{IX}" cy="{IY}" r="138"/></clipPath><g clip-path="url(#{sid}-ic)">'
             + "".join(f'<rect x="{IX - 190 + k*110}" y="{IY - 10}" width="80" height="150" rx="6" fill="#1b201d" stroke="#3a443e" stroke-width="2"/>' for k in range(4))
             + f'<rect x="{IX - 300}" y="{IY + 70}" width="600" height="80" fill="#151916"/>'
             f'<g id="{sid}-probe"><rect x="{IX - 28}" y="{IY - 150}" width="56" height="90" rx="6" fill="#121413" stroke="{MINT}" stroke-width="2"/>'
             f'<rect x="{IX - 4}" y="{IY - 60}" width="8" height="70" fill="{MINT}"/>'
             + "".join(f'<line x1="{IX + 14}" y1="{IY - 140 + k*12}" x2="{IX + 26}" y2="{IY - 140 + k*12}" stroke="#8A948E" stroke-width="1.5"/>' for k in range(7))
             + '</g></g></g>')
    # the three separate jobs, each drawn large on the right while its card is read on the left
    AX, AY = 1240, 560   # alignment: a front axle seen from above
    align = (f'<g id="{sid}-al" opacity="0">'
             f'<line x1="{AX-300}" y1="{AY}" x2="{AX+300}" y2="{AY}" stroke="#3a443e" stroke-width="8"/>'
             f'<rect x="{AX-40}" y="{AY-26}" width="80" height="52" rx="8" fill="#121413" stroke="#3a443e" stroke-width="2"/>'
             f'<line x1="{AX-300}" y1="{AY-230}" x2="{AX-300}" y2="{AY+230}" stroke="#8A948E" stroke-width="2" stroke-dasharray="8 8"/>'
             f'<line x1="{AX+300}" y1="{AY-230}" x2="{AX+300}" y2="{AY+230}" stroke="#8A948E" stroke-width="2" stroke-dasharray="8 8"/>'
             f'<g id="{sid}-alL"><rect x="{AX-348}" y="{AY-170}" width="96" height="340" rx="22" fill="#1b201d" stroke="{WHITE}" stroke-width="2.5"/>'
             + "".join(f'<line x1="{AX-348}" y1="{AY-150+k*30}" x2="{AX-252}" y2="{AY-150+k*30}" stroke="#2a312d" stroke-width="3"/>' for k in range(11)) + '</g>'
             f'<g id="{sid}-alR"><rect x="{AX+252}" y="{AY-170}" width="96" height="340" rx="22" fill="#1b201d" stroke="{WHITE}" stroke-width="2.5"/>'
             + "".join(f'<line x1="{AX+252}" y1="{AY-150+k*30}" x2="{AX+348}" y2="{AY-150+k*30}" stroke="#2a312d" stroke-width="3"/>' for k in range(11)) + '</g>'
             f'<path id="{sid}-alA" d="M{AX-300} {AY-200} A200 200 0 0 1 {AX-262} {AY-196}" fill="none" stroke="{BRIGHT}" stroke-width="4"/>'
             f'<path id="{sid}-alB" d="M{AX+300} {AY-200} A200 200 0 0 0 {AX+262} {AY-196}" fill="none" stroke="{BRIGHT}" stroke-width="4"/></g>')
    BX, BY = 1240, 470   # balancing: a wheel that wobbles until a weight goes on
    wob = "M" + " L".join(f"{BX - 300 + k*6} {BY + 300 + 34*math.sin(k*0.3):.1f}" for k in range(101))
    bal = (f'<g id="{sid}-bal" opacity="0"><g id="{sid}-balw"><circle cx="{BX}" cy="{BY}" r="200" fill="#1b201d" stroke="{WHITE}" stroke-width="2.5"/>'
           f'<circle cx="{BX}" cy="{BY}" r="176" fill="none" stroke="#2a312d" stroke-width="10"/>'
           f'<circle cx="{BX}" cy="{BY}" r="124" fill="#121413" stroke="#8A948E" stroke-width="2"/><circle cx="{BX}" cy="{BY}" r="16" fill="#8A948E"/>'
           + "".join(f'<line x1="{BX}" y1="{BY}" x2="{BX + 118*math.cos(math.radians(a)):.1f}" y2="{BY + 118*math.sin(math.radians(a)):.1f}" stroke="#3a443e" stroke-width="6"/>' for a in range(-90, 270, 72))
           + f'<rect id="{sid}-wt" x="{BX + 88}" y="{BY - 100}" width="26" height="40" rx="4" fill="{MINT}" opacity="0"/></g>'
           f'<g id="{sid}-wave"><path d="{wob}" fill="none" stroke="{BRIGHT}" stroke-width="3"/></g>'
           f'<line x1="{BX-300}" y1="{BY+300}" x2="{BX+300}" y2="{BY+300}" stroke="#1F2421" stroke-width="2"/></g>')
    RX, RY = 1240, 540   # rotation: four positions on a car seen from above; the pattern depends on the vehicle
    pos = {"FL": (RX+170, RY-150), "FR": (RX+170, RY+150), "RL": (RX-200, RY-150), "RR": (RX-200, RY+150)}
    rot = (f'<g id="{sid}-rot" opacity="0"><rect x="{RX-330}" y="{RY-130}" width="660" height="260" rx="80" fill="#121413" stroke="{WHITE}" stroke-width="2.5"/>'
           f'<path d="M{RX+150} {RY-100} C{RX+210} {RY-60} {RX+210} {RY+60} {RX+150} {RY+100}" fill="none" stroke="#3a443e" stroke-width="2"/>'
           f'<text x="{RX+300}" y="{RY+10}" text-anchor="end" font-family="JetBrains Mono" font-size="22" letter-spacing="2" fill="#8A948E">FRONT</text>'
           + "".join(f'<g id="{sid}-rt{k}"><rect x="{x-60}" y="{y-22}" width="120" height="44" rx="10" fill="#1b201d" stroke="{MINT}" stroke-width="2.5"/></g>' for k, (x, y) in enumerate(pos.values()))
           + f'<path id="{sid}-pa1" d="M{RX+100} {RY-190} C{RX+40} {RY-230} {RX-90} {RY-230} {RX-150} {RY-190} M{RX+100} {RY+190} C{RX+40} {RY+230} {RX-90} {RY+230} {RX-150} {RY+190}" fill="none" stroke="{BRIGHT}" stroke-width="3" pathLength="100" class="drw"/>'
           f'<path id="{sid}-pa2" d="M{RX+110} {RY-120} L{RX-140} {RY+120} M{RX+110} {RY+120} L{RX-140} {RY-120}" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-dasharray="10 8" opacity="0"/></g>')
    # the three jobs side by side at the end
    def mini(i, kind):
        x = 700 + i * 330
        if kind == 0:
            body = f'<rect x="{x-60}" y="600" width="30" height="100" rx="8" fill="none" stroke="{WHITE}" stroke-width="2.5" transform="rotate(-8 {x-45} 650)"/><rect x="{x+30}" y="600" width="30" height="100" rx="8" fill="none" stroke="{WHITE}" stroke-width="2.5" transform="rotate(8 {x+45} 650)"/><line x1="{x-45}" y1="650" x2="{x+45}" y2="650" stroke="#3a443e" stroke-width="4"/>'
        elif kind == 1:
            body = f'<circle cx="{x}" cy="650" r="52" fill="none" stroke="{WHITE}" stroke-width="2.5"/><circle cx="{x}" cy="650" r="30" fill="none" stroke="#8A948E" stroke-width="2"/><rect x="{x+22}" y="612" width="10" height="16" rx="2" fill="{MINT}"/>'
        else:
            body = f'<rect x="{x-60}" y="610" width="120" height="80" rx="24" fill="none" stroke="{WHITE}" stroke-width="2.5"/><path d="M{x+30} 600 C{x+10} 580 {x-10} 580 {x-30} 600 M{x+30} 700 C{x+10} 720 {x-10} 720 {x-30} 700" fill="none" stroke="{BRIGHT}" stroke-width="2.5"/>'
        return f'<g id="{sid}-mn{i}" opacity="0">{body}</g>'
    minis = "".join(mini(i, i) for i in range(3))
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <g id="{sid}-road" opacity="0">
   <rect x="0" y="{CY+R}" width="1920" height="40" fill="#0f1412"/>
   <line x1="0" y1="{CY+R}" x2="1920" y2="{CY+R}" stroke="#3a443e" stroke-width="2"/>
   <line id="{sid}-roadf" x1="0" y1="{CY+R+14}" x2="1920" y2="{CY+R+14}" stroke="#2c4a3e" stroke-width="3" stroke-dasharray="40 30"/>
  </g>
  <g id="{sid}-tw">
   <g id="{sid}-tyre">{wheel(sid+"-wh", CX, CY, scale=2.9)}{tread}</g>
   <path id="{sid}-patch" d="M{CX-110} {CY+R-1} L{CX+110} {CY+R-1}" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" opacity="0"/>
   <path id="{sid}-side" d="M{CX + 282*math.cos(math.radians(150)):.1f} {CY + 282*math.sin(math.radians(150)):.1f} A282 282 0 0 1 {CX + 282*math.cos(math.radians(230)):.1f} {CY + 282*math.sin(math.radians(230)):.1f}" fill="none" stroke="{BRIGHT}" stroke-width="6" stroke-linecap="round" opacity="0"/>
   <g id="{sid}-dmg" opacity="0"><path d="M{CX-250} {CY-110} l14 -10 l8 12 l14 -14" fill="none" stroke="#FACC15" stroke-width="3.5" stroke-linecap="round"/><circle cx="{CX-236}" cy="{CY-112}" r="30" fill="none" stroke="#FACC15" stroke-width="2" stroke-dasharray="5 4"/></g>
  </g>
  <g id="{sid}-gauge" opacity="0"><circle cx="{GX}" cy="{GY}" r="122" fill="#0e110f" stroke="#3a443e" stroke-width="2"/>{ticks}
   <path d="{zone}" fill="{MINT}"/>
   <g id="{sid}-needle"><path d="M{GX} {GY} L{GX} {GY-96}" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/><circle cx="{GX}" cy="{GY}" r="12" fill="{WHITE}"/></g>
  </g>
  {inset}
  {align}{bal}{rot}{minis}
  {leader(f"{sid}-l-cp", [(CX + 80, CY + R - 4), (CX + 250, CY + R - 70), (CX + 280, CY + R - 70)])}
  {leader(f"{sid}-l-pr", [(1236, 360), (1400, 300), (1418, 300)])}
  {leader(f"{sid}-l-td", [(CX + 300, CY + 120), (1400, 650)])}
  {leader(f"{sid}-l-sd", [(CX - 250, CY - 120), (440, 240), (440, 220)])}
 </svg>
 {lab(f"{sid}-l-cp", CX + 294, CY + R - 130, "CONTACT PATCH", [("inf", "THE ONLY CONTACT WITH THE ROAD")])}
 {lab(f"{sid}-l-pr", 1404, 410, "TYRE PRESSURE", [("chk", "CHECKED")])}
 {lab(f"{sid}-l-td", 1404, 806, "TREAD WEAR", [("chk", "CHECKED")])}
 {lab(f"{sid}-l-sd", 330, 104, "SIDEWALLS &amp; VISIBLE DAMAGE", [("chk", "CHECKED")])}
 {''.join(lab(f"{sid}-mt{i}", 700 + i * 330 - 110, 760, n, [("sep", "SEPARATE JOB")]) for i, n in enumerate(["ALIGNMENT", "BALANCING", "ROTATION"]))}
</div>
"""
    dur = SCHED[sid]["dur"]
    t_road = at(sid, 1, "contact")
    t_pr, t_tr, t_sw, t_dm = at(sid, 2, "pressure"), at(sid, 2, "tread"), at(sid, 2, "sidewalls"), at(sid, 2, "visible damage")
    t_but, t_al, t_ba, t_ro, t_req = at(sid, 3), at(sid, 4), at(sid, 5), at(sid, 6), at(sid, 6, "according")
    t_sep = at(sid, 7)
    spin_rate = 360 / 2.2
    js = f"""
// arrive: the crank pulley's circle becomes the tyre
tl.fromTo("#{sid}-cam", {{scale: 2.5, x: 60, y: 170, filter: "blur(12px)", transformOrigin: "{CX}px {CY}px"}}, {{scale: 1, x: 0, y: 0, filter: "blur(0px)", duration: 1.0, ease: "expo.out"}}, 0);
SPIN("#{sid}-tyre", {CX}, {CY}, {spin_rate * (t_al - 0.3):.1f}, 0, {t_al - 0.3:.3f});
// the only contact with the road
FADE("#{sid}-road", {t_road - 0.3:.3f}, 1, 0.5);
FLOW("#{sid}-roadf", {t_road - 0.3:.3f}, {t_but - t_road + 0.3:.3f}, {(t_but - t_road) * 640:.0f});
tl.fromTo("#{sid}-patch", {{opacity: 0, scaleX: 0.2, svgOrigin: "{CX} {CY+R}"}}, {{opacity: 1, scaleX: 1, svgOrigin: "{CX} {CY+R}", duration: 0.6, ease: "expo.out"}}, {t_road:.3f});
LB("{sid}-l-cp", {t_road + 0.1:.3f});
LBOUT("{sid}-l-cp", {t_pr - 0.5:.3f});
tl.to("#{sid}-patch", {{opacity: 0, duration: 0.3}}, {t_pr - 0.5:.3f});
// pressure
tl.fromTo("#{sid}-gauge", {{opacity: 0, scale: 0.85, svgOrigin: "{GX} {GY}"}}, {{opacity: 1, scale: 1, svgOrigin: "{GX} {GY}", duration: 0.5, ease: "expo.out"}}, {t_pr - 0.2:.3f});
tl.fromTo("#{sid}-needle", {{rotation: -100, svgOrigin: "{GX} {GY}"}}, {{rotation: -20, svgOrigin: "{GX} {GY}", duration: 1.0, ease: "power3.out"}}, {t_pr + 0.1:.3f});
LB("{sid}-l-pr", {t_pr:.3f});
// tread wear
tl.fromTo("#{sid}-inset", {{opacity: 0, scale: 0.8, svgOrigin: "{IX} {IY}"}}, {{opacity: 1, scale: 1, svgOrigin: "{IX} {IY}", duration: 0.5, ease: "expo.out"}}, {t_tr - 0.1:.3f});
tl.fromTo("#{sid}-probe", {{y: -40}}, {{y: 34, duration: 0.6, ease: "power2.inOut"}}, {t_tr + 0.3:.3f});
LB("{sid}-l-td", {t_tr:.3f});
// sidewalls and visible damage
tl.fromTo("#{sid}-side", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_sw:.3f});
tl.fromTo("#{sid}-side", {{rotation: 0, svgOrigin: "{CX} {CY}"}}, {{rotation: 300, svgOrigin: "{CX} {CY}", duration: 1.4, ease: "power2.inOut"}}, {t_sw:.3f});
tl.to("#{sid}-side", {{opacity: 0, duration: 0.25}}, {t_sw + 1.3:.3f});
tl.fromTo("#{sid}-dmg", {{opacity: 0, scale: 0.5, svgOrigin: "{CX-236} {CY-112}"}}, {{opacity: 1, scale: 1, svgOrigin: "{CX-236} {CY-112}", duration: 0.4, ease: "expo.out"}}, {t_dm:.3f});
LB("{sid}-l-sd", {t_sw + 0.2:.3f});
// a pressure check is not wheel alignment: the tyre moves right to make room
LBOUT("{sid}-l-pr", {t_but - 0.4:.3f}); LBOUT("{sid}-l-td", {t_but - 0.4:.3f}); LBOUT("{sid}-l-sd", {t_but - 0.4:.3f});
tl.to(["#{sid}-gauge", "#{sid}-inset", "#{sid}-dmg"], {{opacity: 0, duration: 0.35, ease: "power2.in"}}, {t_but - 0.4:.3f});
tl.to("#{sid}-road", {{opacity: 0, duration: 0.4}}, {t_but - 0.3:.3f});
tl.to("#{sid}-tw", {{x: 340, y: 20, scale: 0.86, svgOrigin: "{CX} {CY}", duration: 1.0, ease: "power3.inOut"}}, {t_but - 0.3:.3f});
// alignment: the wheels toe in, then straighten
tl.to("#{sid}-tw", {{opacity: 0, scale: 0.7, svgOrigin: "{CX} {CY}", duration: 0.4, ease: "power2.in"}}, {t_al - 0.4:.3f});
tl.fromTo("#{sid}-al", {{opacity: 0, scale: 0.92, svgOrigin: "{AX} {AY}"}}, {{opacity: 1, scale: 1, svgOrigin: "{AX} {AY}", duration: 0.5, ease: "expo.out"}}, {t_al - 0.1:.3f});
tl.fromTo("#{sid}-alL", {{rotation: 7, svgOrigin: "{AX-300} {AY}"}}, {{rotation: 0, svgOrigin: "{AX-300} {AY}", duration: 1.2, ease: "power3.inOut"}}, {t_al + 0.6:.3f});
tl.fromTo("#{sid}-alR", {{rotation: -7, svgOrigin: "{AX+300} {AY}"}}, {{rotation: 0, svgOrigin: "{AX+300} {AY}", duration: 1.2, ease: "power3.inOut"}}, {t_al + 0.6:.3f});
tl.to(["#{sid}-alA", "#{sid}-alB"], {{opacity: 0, duration: 0.5}}, {t_al + 1.3:.3f});
tl.to("#{sid}-al", {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {t_ba - 0.3:.3f});
// balancing: a weight goes on and the wobble flattens
tl.fromTo("#{sid}-bal", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t_ba - 0.1:.3f});
SPIN("#{sid}-balw", {BX}, {BY}, 1440, {t_ba - 0.1:.3f}, {t_ro - t_ba:.3f});
tl.fromTo("#{sid}-wave", {{x: 0}}, {{x: -60, duration: {t_ro - t_ba:.3f}, ease: "none"}}, {t_ba - 0.1:.3f});
tl.fromTo("#{sid}-wt", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_ba + 1.3:.3f});
tl.fromTo("#{sid}-wave", {{scaleY: 1, svgOrigin: "{BX} {BY+300}"}}, {{scaleY: 0.05, svgOrigin: "{BX} {BY+300}", duration: 1.0, ease: "power3.inOut"}}, {t_ba + 1.5:.3f});
tl.to("#{sid}-bal", {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {t_ro - 0.3:.3f});
// rotation: tyres move between positions; one pattern, then another, because it depends on the vehicle
tl.fromTo("#{sid}-rot", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t_ro - 0.1:.3f});
D("#{sid}-pa1", {t_ro + 0.4:.3f}, 0.6);
tl.to("#{sid}-rt0", {{x: -370, duration: 0.8, ease: "power3.inOut"}}, {t_ro + 0.9:.3f});
tl.to("#{sid}-rt2", {{x: 370, duration: 0.8, ease: "power3.inOut"}}, {t_ro + 0.9:.3f});
tl.to("#{sid}-rt1", {{x: -370, duration: 0.8, ease: "power3.inOut"}}, {t_ro + 1.0:.3f});
tl.to("#{sid}-rt3", {{x: 370, duration: 0.8, ease: "power3.inOut"}}, {t_ro + 1.0:.3f});
tl.to("#{sid}-pa1", {{opacity: 0, duration: 0.3}}, {t_req - 0.2:.3f});
tl.to(["#{sid}-rt0", "#{sid}-rt1", "#{sid}-rt2", "#{sid}-rt3"], {{x: 0, duration: 0.01}}, {t_req - 0.15:.3f});
tl.fromTo("#{sid}-pa2", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_req:.3f});
tl.to("#{sid}-rt0", {{x: -370, y: 300, duration: 0.9, ease: "power3.inOut"}}, {t_req + 0.3:.3f});
tl.to("#{sid}-rt1", {{x: -370, y: -300, duration: 0.9, ease: "power3.inOut"}}, {t_req + 0.3:.3f});
tl.to("#{sid}-rt2", {{x: 370, duration: 0.9, ease: "power3.inOut"}}, {t_req + 0.4:.3f});
tl.to("#{sid}-rt3", {{x: 370, duration: 0.9, ease: "power3.inOut"}}, {t_req + 0.4:.3f});
tl.to("#{sid}-rot", {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {t_sep - 0.3:.3f});
// three separate jobs, side by side
"""
    for i in range(3):
        js += f'tl.fromTo("#{sid}-mn{i}", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_sep + 0.1 + i * 0.25:.3f}); LB("{sid}-mt{i}", {t_sep + 0.2 + i * 0.25:.3f});\n'
    js += f"""
// back to the wheel, then through the rim to the brake behind it
tl.to(["#{sid}-mn0", "#{sid}-mn1", "#{sid}-mn2"], {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {dur - 1.6:.3f});
LBOUT("{sid}-mt0", {dur - 1.6:.3f}); LBOUT("{sid}-mt1", {dur - 1.6:.3f}); LBOUT("{sid}-mt2", {dur - 1.6:.3f});
tl.to("#{sid}-tw", {{x: 0, y: 0, scale: 1, opacity: 1, svgOrigin: "{CX} {CY}", duration: 0.8, ease: "power3.out"}}, {dur - 1.4:.3f});
tl.to("#{sid}-tyre", {{rotation: "+=540", svgOrigin: "{CX} {CY}", duration: 1.4, ease: "power2.in"}}, {dur - 1.4:.3f});
tl.to("#{sid}-cam", {{scale: 4.5, transformOrigin: "{CX}px {CY}px", duration: 0.45, ease: "power3.in"}}, {dur - 0.47:.3f});
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.15}}, {dur - 0.17:.3f});
"""
    return scene(sid, "", html, js)
