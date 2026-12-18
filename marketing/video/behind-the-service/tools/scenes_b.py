"""Scenes 03 (tyres), 04 (brakes), 05 (electrical)."""
import math
from lib import *

def rnd(seed):
    """Small deterministic random generator (same numbers every build)."""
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

# ------------------------------------------------------------------ 03 TYRES
def s03():
    sid = "s03"
    CX, CY, R = 720, 520, 325
    tread = ""
    for i in range(64):
        a = math.radians(i * 360 / 64)
        w = math.radians(2.1)
        pts = [(CX + 308 * math.cos(a - w), CY + 308 * math.sin(a - w)), (CX + 329 * math.cos(a - w * 1.15), CY + 329 * math.sin(a - w * 1.15)),
               (CX + 329 * math.cos(a + w * 1.15), CY + 329 * math.sin(a + w * 1.15)), (CX + 308 * math.cos(a + w), CY + 308 * math.sin(a + w))]
        tread += f'<path d="{poly(pts)}" fill="#1b201d" stroke="#2f3833" stroke-width="1"/>'
    # wet road droplets (deterministic)
    g = rnd(11)
    drops, drop_js = "", ""
    for i in range(30):
        ang = math.radians(195 + next(g) * 40)
        sp = 220 + next(g) * 320
        dx, dy = sp * math.cos(ang), sp * math.sin(ang) * 0.9
        rr = 2.5 + next(g) * 3.5
        delay = next(g) * 1.2
        drops += f'<ellipse id="{sid}-dr{i}" cx="{CX - 40}" cy="{CY + R - 6}" rx="{rr*1.6:.1f}" ry="{rr:.1f}" fill="#c9f5e2" opacity="0"/>'
        drop_js += (f'tl.fromTo("#{sid}-dr{i}", {{x: 0, y: 0, opacity: 0.9}}, {{x: {dx:.0f}, y: {dy:.0f}, opacity: 0, duration: 0.7, ease: "power1.out", immediateRender: false, repeat: 2, repeatDelay: {0.25 + next(g)*0.3:.2f}}}, TW + {delay:.2f});\n')
    # gauge
    GX, GY = 1440, 300
    ticks = ""
    for i in range(11):
        a = math.radians(-200 + i * 22)
        r1 = 92 if i % 5 else 84
        ticks += f'<line x1="{GX + r1*math.cos(a):.1f}" y1="{GY + r1*math.sin(a):.1f}" x2="{GX + 104*math.cos(a):.1f}" y2="{GY + 104*math.sin(a):.1f}" stroke="#8A948E" stroke-width="2"/>'
    zone = ring_sector(GX, GY, 106, 114, -92, -48)
    # tread-depth inset
    IX, IY = 1440, 690
    inset = (f'<g id="{sid}-inset" opacity="0"><circle cx="{IX}" cy="{IY}" r="140" fill="#0e110f" stroke="#3a443e" stroke-width="2"/>'
             f'<clipPath id="{sid}-ic"><circle cx="{IX}" cy="{IY}" r="138"/></clipPath><g clip-path="url(#{sid}-ic)">'
             + "".join(f'<rect x="{IX - 190 + k*110}" y="{IY - 10}" width="80" height="150" rx="6" fill="#1b201d" stroke="#3a443e" stroke-width="2"/>' for k in range(4))
             + f'<rect x="{IX - 300}" y="{IY + 70}" width="600" height="80" fill="#151916"/>'
             f'<g id="{sid}-probe"><rect x="{IX - 28}" y="{IY - 150}" width="56" height="90" rx="6" fill="#121413" stroke="{MINT}" stroke-width="2"/>'
             f'<rect x="{IX - 4}" y="{IY - 60}" width="8" height="70" fill="{MINT}"/>'
             + "".join(f'<line x1="{IX + 14}" y1="{IY - 140 + k*12}" x2="{IX + 26}" y2="{IY - 140 + k*12}" stroke="#8A948E" stroke-width="1.5"/>' for k in range(7))
             + '</g></g></g>')
    # alignment / balancing / rotation drawings
    AX, AY = 1060, 250
    align = (f'<g id="{sid}-al" opacity="0">'
             f'<line x1="{AX-120}" y1="{AY}" x2="{AX+120}" y2="{AY}" stroke="#3a443e" stroke-width="4"/>'
             f'<line x1="{AX-120}" y1="{AY-95}" x2="{AX-120}" y2="{AY+95}" stroke="#8A948E" stroke-width="1.5" stroke-dasharray="6 6"/>'
             f'<line x1="{AX+120}" y1="{AY-95}" x2="{AX+120}" y2="{AY+95}" stroke="#8A948E" stroke-width="1.5" stroke-dasharray="6 6"/>'
             f'<g id="{sid}-alL"><rect x="{AX-144}" y="{AY-70}" width="48" height="140" rx="10" fill="#1b201d" stroke="{WHITE}" stroke-width="2"/></g>'
             f'<g id="{sid}-alR"><rect x="{AX+96}" y="{AY-70}" width="48" height="140" rx="10" fill="#1b201d" stroke="{WHITE}" stroke-width="2"/></g>'
             f'<path id="{sid}-alA" d="M{AX-120} {AY-80} A80 80 0 0 1 {AX-108} {AY-79}" fill="none" stroke="{MINT}" stroke-width="3"/></g>')
    BX, BY = 1560, 300
    wob = "M" + " L".join(f"{BX - 130 + k*4} {BY + 150 + 20*math.sin(k*0.42):.1f}" for k in range(66))
    bal = (f'<g id="{sid}-bal" opacity="0"><g id="{sid}-balw"><circle cx="{BX}" cy="{BY}" r="92" fill="#1b201d" stroke="{WHITE}" stroke-width="2"/>'
           f'<circle cx="{BX}" cy="{BY}" r="56" fill="none" stroke="#8A948E" stroke-width="2"/><circle cx="{BX}" cy="{BY}" r="8" fill="#8A948E"/>'
           f'<rect id="{sid}-wt" x="{BX + 40}" y="{BY - 46}" width="16" height="24" rx="3" fill="{MINT}" opacity="0"/></g>'
           f'<g id="{sid}-wave"><path d="{wob}" fill="none" stroke="{BRIGHT}" stroke-width="2.5"/></g></g>')
    RX, RY = 1300, 700
    tyres_r = [(RX-150, RY-92), (RX+110, RY-92), (RX-150, RY+70), (RX+110, RY+70)]
    rot = (f'<g id="{sid}-rot" opacity="0"><rect x="{RX-210}" y="{RY-80}" width="420" height="160" rx="54" fill="#121413" stroke="{WHITE}" stroke-width="2"/>'
           f'<path d="M{RX+90} {RY-60} C{RX+130} {RY-40} {RX+130} {RY+40} {RX+90} {RY+60}" fill="none" stroke="#3a443e" stroke-width="2"/>'
           + "".join(f'<g id="{sid}-rt{k}"><rect x="{x}" y="{y}" width="64" height="22" rx="5" fill="#1b201d" stroke="{MINT}" stroke-width="2"/></g>' for k, (x, y) in enumerate(tyres_r))
           + f'<path id="{sid}-ra1" d="M{RX-100} {RY-120} C{RX-40} {RY-150} {RX+60} {RY-150} {RX+130} {RY-122}" fill="none" stroke="{BRIGHT}" stroke-width="2.5" pathLength="100" class="drw"/>'
           f'<path id="{sid}-ra2" d="M{RX+130} {RY+122} C{RX+60} {RY+150} {RX-40} {RY+150} {RX-100} {RY+120}" fill="none" stroke="{BRIGHT}" stroke-width="2.5" pathLength="100" class="drw"/></g>')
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
   <path id="{sid}-side" d="M{CX + 282*math.cos(math.radians(150)):.1f} {CY + 282*math.sin(math.radians(150)):.1f} A282 282 0 0 1 {CX + 282*math.cos(math.radians(230)):.1f} {CY + 282*math.sin(math.radians(230)):.1f}" fill="none" stroke="{BRIGHT}" stroke-width="6" stroke-linecap="round" opacity="0"/>
  </g>
  {drops}
  <g id="{sid}-gauge" opacity="0"><circle cx="{GX}" cy="{GY}" r="122" fill="#0e110f" stroke="#3a443e" stroke-width="2"/>{ticks}
   <path d="{zone}" fill="{MINT}"/>
   <g id="{sid}-needle"><path d="M{GX} {GY} L{GX} {GY-96}" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/><circle cx="{GX}" cy="{GY}" r="12" fill="{WHITE}"/></g>
  </g>
  {inset}
  {align}{bal}{rot}
  <text id="{sid}-ne" x="{(CX*0.62+ -40)+330}" y="560" font-family="Plus Jakarta Sans" font-weight="800" font-size="150" fill="{MINT}" text-anchor="middle" opacity="0">&#8800;</text>
  {leader(f"{sid}-l-pr", [(878, 300), (1080, 230), (1300, 230)])}
  {leader(f"{sid}-l-td", [(CX + 300, CY + 120), (1300, 690)])}
  {leader(f"{sid}-l-sd", [(CX + 282*math.cos(math.radians(205)), CY + 282*math.sin(math.radians(205))), (300, 300), (300, 260)])}
 </svg>
 {label(f"{sid}-l-pr", 1300, 444, "PRESSURE", "chk")}
 {label(f"{sid}-l-td", 1300, 846, "TREAD DEPTH", "chk")}
 {label(f"{sid}-l-sd", 150, 176, "VISIBLE DAMAGE", "chk")}
 {label(f"{sid}-l-al", AX - 150, AY + 116, "ALIGNMENT", "sep")}
 {label(f"{sid}-l-bal", BX - 130, BY + 196, "BALANCING", "sep")}
 {label(f"{sid}-l-rot", RX - 210, RY + 150, "ROTATION", "sep")}
 {label(f"{sid}-l-chk", 150, 860, "PRESSURE · TREAD · DAMAGE", "chk", "COMMONLY CHECKED")}
</div>
{chap(sid, "SYSTEM 02 / 06", "Tyres &amp; wheels")}
"""
    dur = SCHED[sid]["dur"]
    t_pr, t_tr, t_dm = at(sid, 1, "Pressure"), at(sid, 1, "tread"), at(sid, 1, "visible damage")
    t_but, t_al, t_ba, t_ro = at(sid, 2), at(sid, 2, "alignment"), at(sid, 2, "balancing"), at(sid, 2, "rotation")
    t_one = at(sid, 3)
    js = f"""
const TW = {t_tr + 0.2};
// arrive: the crank pulley's circle becomes the tyre
tl.fromTo("#{sid}-cam", {{scale: 2.5, x: 240, y: 170, filter: "blur(12px)", transformOrigin: "{CX}px {CY}px"}}, {{scale: 1, x: 0, y: 0, filter: "blur(0px)", duration: 1.0, ease: "expo.out"}}, 0);
SPIN("#{sid}-tyre", {CX}, {CY}, 360 * {dur/2.2:.3f}, 0, {dur});
CHAP("{sid}", 0.3, 1.25);
// pressure
tl.fromTo("#{sid}-gauge", {{opacity: 0, scale: 0.85, svgOrigin: "{GX} {GY}"}}, {{opacity: 1, scale: 1, svgOrigin: "{GX} {GY}", duration: 0.5, ease: "expo.out"}}, {t_pr - 0.1});
tl.fromTo("#{sid}-needle", {{rotation: -100, svgOrigin: "{GX} {GY}"}}, {{rotation: -20, svgOrigin: "{GX} {GY}", duration: 1.0, ease: "power3.out"}}, {t_pr + 0.15});
LB("{sid}-l-pr", {t_pr});
// tread depth + wet road
tl.fromTo("#{sid}-inset", {{opacity: 0, scale: 0.8, svgOrigin: "{IX} {IY}"}}, {{opacity: 1, scale: 1, svgOrigin: "{IX} {IY}", duration: 0.5, ease: "expo.out"}}, {t_tr - 0.1});
tl.fromTo("#{sid}-probe", {{y: -40}}, {{y: 34, duration: 0.6, ease: "power2.inOut"}}, {t_tr + 0.3});
LB("{sid}-l-td", {t_tr});
FADE("#{sid}-road", {t_tr - 0.2}, 1, 0.4);
FLOW("#{sid}-roadf", {t_tr - 0.2}, {dur - t_tr + 0.2}, {(dur - t_tr) * 900:.0f});
{drop_js}
// sidewall damage scan
tl.fromTo("#{sid}-side", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_dm});
tl.fromTo("#{sid}-side", {{rotation: 0, svgOrigin: "{CX} {CY}"}}, {{rotation: 300, svgOrigin: "{CX} {CY}", duration: 1.3, ease: "power2.inOut"}}, {t_dm});
tl.to("#{sid}-side", {{opacity: 0, duration: 0.25}}, {t_dm + 1.2});
LB("{sid}-l-sd", {t_dm});
// separate jobs: the tyre steps aside, three different drawings arrive
LBOUT("{sid}-l-pr", {t_but - 0.2}); LBOUT("{sid}-l-td", {t_but - 0.2}); LBOUT("{sid}-l-sd", {t_but - 0.2});
tl.to(["#{sid}-gauge", "#{sid}-inset"], {{opacity: 0, scale: 0.9, duration: 0.3, ease: "power2.in"}}, {t_but - 0.2});
tl.to("[id^='{sid}-dr']", {{autoAlpha: 0, duration: 0.2}}, {t_but - 0.1});
tl.to("#{sid}-road", {{opacity: 0, duration: 0.3}}, {t_but - 0.2});
tl.to("#{sid}-tw", {{scale: 0.56, x: -330, y: -60, svgOrigin: "{CX} {CY}", duration: 0.9, ease: "power3.inOut"}}, {t_but - 0.15});
LB("{sid}-l-chk", {t_but + 0.55});
// alignment: wheels toe in, then straighten
tl.fromTo("#{sid}-al", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t_al - 0.1});
tl.fromTo("#{sid}-alL", {{rotation: 9, svgOrigin: "{AX-120} {AY}"}}, {{rotation: 0, svgOrigin: "{AX-120} {AY}", duration: 1.0, ease: "power3.inOut"}}, {t_al + 0.3});
tl.fromTo("#{sid}-alR", {{rotation: -9, svgOrigin: "{AX+120} {AY}"}}, {{rotation: 0, svgOrigin: "{AX+120} {AY}", duration: 1.0, ease: "power3.inOut"}}, {t_al + 0.3});
LB("{sid}-l-al", {t_al});
// balancing: a weight goes on, the wobble flattens
tl.fromTo("#{sid}-bal", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t_ba - 0.1});
SPIN("#{sid}-balw", {BX}, {BY}, 720, {t_ba - 0.1}, {dur - t_ba + 0.1});
tl.fromTo("#{sid}-wt", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_ba + 0.45});
tl.fromTo("#{sid}-wave", {{scaleY: 1, svgOrigin: "{BX} {BY+150}"}}, {{scaleY: 0.06, svgOrigin: "{BX} {BY+150}", duration: 0.9, ease: "power3.inOut"}}, {t_ba + 0.55});
LB("{sid}-l-bal", {t_ba});
// rotation: front and rear swap
tl.fromTo("#{sid}-rot", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t_ro - 0.1});
D("#{sid}-ra1", {t_ro + 0.15}, 0.5); D("#{sid}-ra2", {t_ro + 0.25}, 0.5);
tl.to("#{sid}-rt0", {{x: 260, duration: 0.7, ease: "power3.inOut"}}, {t_ro + 0.45});
tl.to("#{sid}-rt1", {{x: -260, duration: 0.7, ease: "power3.inOut"}}, {t_ro + 0.45});
tl.to("#{sid}-rt2", {{x: 260, duration: 0.7, ease: "power3.inOut"}}, {t_ro + 0.55});
tl.to("#{sid}-rt3", {{x: -260, duration: 0.7, ease: "power3.inOut"}}, {t_ro + 0.55});
LB("{sid}-l-rot", {t_ro});
// one does not mean the others
tl.fromTo("#{sid}-ne", {{opacity: 0, scale: 0.6, svgOrigin: "{CX*0.62+290} 510"}}, {{opacity: 1, scale: 1, svgOrigin: "{CX*0.62+290} 510", duration: 0.4, ease: "expo.out"}}, {t_one + 0.1});
tl.to(["#{sid}-l-al .tg", "#{sid}-l-bal .tg", "#{sid}-l-rot .tg"], {{borderColor: "#FFFFFF", color: "#FFFFFF", duration: 0.2, stagger: 0.12}}, {t_one + 0.4});
// back to the wheel and through the rim to the brake behind it
tl.to(["#{sid}-al", "#{sid}-bal", "#{sid}-rot", "#{sid}-ne"], {{opacity: 0, duration: 0.3, ease: "power2.in"}}, {dur - 0.95});
LBOUT("{sid}-l-al", {dur - 0.95}); LBOUT("{sid}-l-bal", {dur - 0.95}); LBOUT("{sid}-l-rot", {dur - 0.95}); LBOUT("{sid}-l-chk", {dur - 0.95});
tl.to("#{sid}-tw", {{scale: 1, x: 0, y: 0, svgOrigin: "{CX} {CY}", duration: 0.55, ease: "power3.inOut"}}, {dur - 0.95});
tl.to("#{sid}-cam", {{scale: 4.5, transformOrigin: "{CX}px {CY}px", duration: 0.45, ease: "power3.in"}}, {dur - 0.45});
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.15}}, {dur - 0.17});
"""
    return scene(sid, "", html, js)

# ------------------------------------------------------------------ 04 BRAKES
def s04():
    sid = "s04"
    CX, CY = 720, 520
    holes = ""
    for ring, (r, n, off) in enumerate([(230, 24, 0), (265, 24, 7.5), (300, 24, 0)]):
        for i in range(n):
            a = math.radians(i * 360 / n + off)
            holes += f'<circle cx="{CX + r*math.cos(a):.1f}" cy="{CY + r*math.sin(a):.1f}" r="7" fill="#0b0d0c" stroke="#3a443e" stroke-width="1"/>'
    lugs = "".join(f'<circle cx="{CX + 98*math.cos(math.radians(i*72-90)):.1f}" cy="{CY + 98*math.sin(math.radians(i*72-90)):.1f}" r="17" fill="#0b0d0c" stroke="#8A948E" stroke-width="2"/>' for i in range(5))
    caliper = ring_sector(CX, CY, 250, 372, -78, -14)
    # section view (pads either side of the disc)
    SX, SY = 1430, 520
    sec = f"""<g id="{sid}-sec" opacity="0">
   <rect x="{SX-170}" y="{SY-230}" width="340" height="440" rx="8" fill="#0e110f" stroke="#1F2421" stroke-width="1.5"/>
   <text x="{SX-150}" y="{SY-196}" font-family="JetBrains Mono" font-weight="500" font-size="18" letter-spacing="2.5" fill="#8A948E">SECTION</text>
   <rect x="{SX-14}" y="{SY-160}" width="28" height="330" fill="#2a2f2c" stroke="#8A948E" stroke-width="1.5"/>
   <line id="{sid}-secf" x1="{SX}" y1="{SY-160}" x2="{SX}" y2="{SY+170}" stroke="#4a554e" stroke-width="20" stroke-dasharray="6 10"/>
   <path id="{sid}-calL" d="M{SX-40} {SY-120} L{SX-150} {SY-120} L{SX-150} {SY+90} L{SX-40} {SY+90}" fill="none" stroke="{WHITE}" stroke-width="2.5"/>
   <path id="{sid}-calR" d="M{SX+40} {SY-120} L{SX+150} {SY-120} L{SX+150} {SY+90} L{SX+40} {SY+90}" fill="none" stroke="{WHITE}" stroke-width="2.5"/>
   <g id="{sid}-padL"><rect x="{SX-100}" y="{SY-90}" width="40" height="150" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/><rect x="{SX-62}" y="{SY-84}" width="18" height="138" rx="2" fill="{MINT}" id="{sid}-lin1"/></g>
   <g id="{sid}-padR"><rect x="{SX+60}" y="{SY-90}" width="40" height="150" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/><rect x="{SX+44}" y="{SY-84}" width="18" height="138" rx="2" fill="{MINT}" id="{sid}-lin2"/></g>
   <g id="{sid}-pist"><rect x="{SX-140}" y="{SY-60}" width="36" height="90" rx="4" fill="#121413" stroke="#8A948E" stroke-width="1.5"/></g>
  </g>"""
    # wear bar: 6 segments, 4 left
    wear = "".join(f'<rect x="{1600 + k*30}" y="612" width="24" height="8" rx="2" fill="{MINT if k < 4 else HAIR}" class="{sid}-wseg" opacity="0"/>' for k in range(6))
    TX, TY = 1150, 150
    tank = f"""<g id="{sid}-tank" opacity="0">
   <path d="M{TX} {TY+20} L{TX+110} {TY+20} L{TX+104} {TY+130} L{TX+6} {TY+130} Z" fill="#0f1513" stroke="#8A948E" stroke-width="2"/>
   <rect x="{TX+30}" y="{TY}" width="50" height="22" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   <rect id="{sid}-lvl" x="{TX+8}" y="{TY+55}" width="94" height="73" fill="{MINT}" opacity=".35"/>
   <line x1="{TX-6}" y1="{TY+48}" x2="{TX+6}" y2="{TY+48}" stroke="{WHITE}" stroke-width="2"/><line x1="{TX-6}" y1="{TY+104}" x2="{TX+6}" y2="{TY+104}" stroke="{WHITE}" stroke-width="2"/>
   <text x="{TX-12}" y="{TY+54}" text-anchor="end" font-family="JetBrains Mono" font-size="16" fill="#8A948E">MAX</text>
   <text x="{TX-12}" y="{TY+110}" text-anchor="end" font-family="JetBrains Mono" font-size="16" fill="#8A948E">MIN</text>
  </g>
  <path id="{sid}-line" d="M{TX+55} {TY+130} C{TX+55} 260 1010 250 990 300" fill="none" stroke="#3a443e" stroke-width="5"/>
  <path id="{sid}-lineh" d="M{TX+55} {TY+130} C{TX+55} 260 1010 250 990 300" fill="none" stroke="{MINT}" stroke-width="2.5" pathLength="100" class="drw"/>
  <path id="{sid}-pulse" d="M990 300 C1010 250 {TX+55} 260 {TX+55} {TY+130} C{TX+55} 60 1600 40 2000 60" fill="none" stroke="{BRIGHT}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="4 200" stroke-dashoffset="4"/>"""
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><radialGradient id="{sid}-dg" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="#3a403c"/><stop offset=".7" stop-color="#232825"/><stop offset="1" stop-color="#161a18"/></radialGradient></defs>
  <g id="{sid}-dw">
   <g id="{sid}-disc"><circle cx="{CX}" cy="{CY}" r="330" fill="url(#{sid}-dg)" stroke="#8A948E" stroke-width="2"/>
    <circle cx="{CX}" cy="{CY}" r="192" fill="none" stroke="#3a443e" stroke-width="2"/>{holes}
    <circle cx="{CX}" cy="{CY}" r="160" fill="#121413" stroke="#8A948E" stroke-width="2"/>{lugs}
    <circle cx="{CX}" cy="{CY}" r="52" fill="#0b0d0c" stroke="#8A948E" stroke-width="2"/></g>
   <path id="{sid}-scan" d="{ring_sector(CX, CY, 196, 326, -30, 10)}" fill="{BRIGHT}" opacity="0"/>
   <g id="{sid}-cal"><path d="{caliper}" fill="#121413" stroke="{WHITE}" stroke-width="2.5"/>
    <circle cx="{CX + 340*math.cos(math.radians(-70)):.1f}" cy="{CY + 340*math.sin(math.radians(-70)):.1f}" r="10" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
    <circle cx="{CX + 340*math.cos(math.radians(-22)):.1f}" cy="{CY + 340*math.sin(math.radians(-22)):.1f}" r="10" fill="#1b201d" stroke="#8A948E" stroke-width="2"/></g>
  </g>
  {tank}{sec}{wear}
  {leader(f"{sid}-l-pad", [(SX+80, SY-60), (1600, 400), (1600, 350)])}
  {leader(f"{sid}-l-disc", [(CX - 280, CY - 60), (350, 330), (350, 300)])}
  {leader(f"{sid}-l-fl", [(TX+110, TY+60), (1300, TY+60)])}
 </svg>
 {label(f"{sid}-l-pad", 1600, 268, "BRAKE PADS", "chk", "CHECKED FOR WEAR")}
 {label(f"{sid}-l-disc", 150, 218, "BRAKE DISCS", "chk")}
 {label(f"{sid}-l-fl", 1314, TY + 22, "FLUID &amp; VISIBLE PARTS", "chk")}
</div>
<div id="{sid}-trk" style="position:absolute;left:0;top:0;width:1920px;height:1080px">
 <svg class="full" viewBox="0 0 1920 1080">
  <line x1="300" y1="836" x2="1520" y2="836" stroke="#1F2421" stroke-width="2" id="{sid}-tb" opacity="0"/>
  <line x1="300" y1="836" x2="1520" y2="836" stroke="{MINT}" stroke-width="2" pathLength="100" class="drw" id="{sid}-tf"/>
  <circle cx="300" cy="836" r="9" fill="{MINT}" id="{sid}-n0" opacity="0"/>
  <circle cx="910" cy="836" r="9" fill="{MINT}" id="{sid}-n1" opacity="0"/>
  <circle cx="1520" cy="836" r="9" fill="#0A0A0A" stroke="{GREY}" stroke-width="2" stroke-dasharray="4 3" id="{sid}-n2" opacity="0"/>
 </svg>
 {label(f"{sid}-st0", 270, 866, "INSPECTION", "chk", "COMMONLY DONE")}
 {label(f"{sid}-st1", 880, 866, "REPLACEMENT", "rep", "ONLY WHEN WORN")}
 {label(f"{sid}-st2", 1490, 866, "DETAILED SERVICING", "sep")}
</div>
{chap(sid, "SYSTEM 03 / 06", "Brakes")}
"""
    dur = SCHED[sid]["dur"]
    t_pad, t_disc, t_vis = at(sid, 1, "Pads"), at(sid, 1, "discs"), at(sid, 1, "visible parts")
    t_but, t_rep, t_dis = at(sid, 2), at(sid, 2, "replaced"), at(sid, 2, "whole system")
    js = f"""
// arrive behind the wheel: the disc is still turning fast
tl.fromTo("#{sid}-cam", {{scale: 1.9, filter: "blur(12px)", opacity: 0, transformOrigin: "{CX}px {CY}px"}}, {{scale: 1, filter: "blur(0px)", opacity: 1, duration: 0.8, ease: "expo.out"}}, 0);
SPIN("#{sid}-disc", {CX}, {CY}, 900, 0, 2.6, "power2.out");
CHAP("{sid}", 0.3, 1.3);
// the pads close on the disc and it slows to a stop
tl.fromTo("#{sid}-sec", {{opacity: 0, x: 40}}, {{opacity: 1, x: 0, duration: 0.6, ease: "expo.out"}}, 0.5);
FLOW("#{sid}-secf", 0.5, 2.2, 220);
tl.fromTo("#{sid}-padL", {{x: -30}}, {{x: 0, duration: 0.6, ease: "power2.inOut"}}, 1.0);
tl.fromTo("#{sid}-pist", {{x: -30}}, {{x: 0, duration: 0.6, ease: "power2.inOut"}}, 1.0);
tl.fromTo("#{sid}-padR", {{x: 30}}, {{x: 0, duration: 0.6, ease: "power2.inOut"}}, 1.0);
// pads: checked for wear
LB("{sid}-l-pad", {t_pad});
tl.to(".{sid}-wseg", {{opacity: 1, duration: 0.15, stagger: 0.06}}, {t_pad + 0.55});
// discs: a scan runs round the friction face
tl.fromTo("#{sid}-scan", {{opacity: 0}}, {{opacity: 0.35, duration: 0.2}}, {t_disc});
tl.fromTo("#{sid}-scan", {{rotation: 0, svgOrigin: "{CX} {CY}"}}, {{rotation: 340, svgOrigin: "{CX} {CY}", duration: 1.4, ease: "power2.inOut"}}, {t_disc});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.3}}, {t_disc + 1.2});
LB("{sid}-l-disc", {t_disc});
// fluid and visible parts
tl.fromTo("#{sid}-tank", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_vis - 0.2});
D("#{sid}-lineh", {t_vis}, 0.6);
LB("{sid}-l-fl", {t_vis + 0.1});
// inspection is not replacement is not dismantling
tl.to("#{sid}-cam", {{scale: 0.78, y: -40, transformOrigin: "960px 120px", duration: 0.9, ease: "power3.inOut"}}, {t_but - 0.2});
tl.fromTo("#{sid}-tb", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_but});
tl.to("#{sid}-tf", {{strokeDashoffset: 80, duration: 0.5, ease: "power2.out"}}, {t_but + 0.1});
tl.fromTo("#{sid}-n0", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_but});
LB("{sid}-st0", {t_but});
tl.to("#{sid}-tf", {{strokeDashoffset: 50, duration: 0.5, ease: "power2.out"}}, {t_rep - 0.3});
tl.fromTo("#{sid}-n1", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_rep - 0.1});
LB("{sid}-st1", {t_rep - 0.2});
// the worn lining is swapped for a fresh one
tl.to(["#{sid}-lin1", "#{sid}-lin2"], {{fill: "#6b5a3a", duration: 0.2}}, {t_rep - 0.2});
tl.to(["#{sid}-lin1", "#{sid}-lin2"], {{fill: "{MINT}", duration: 0.3}}, {t_rep + 0.4});
tl.fromTo("#{sid}-n2", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {t_dis - 0.3});
LB("{sid}-st2", {t_dis - 0.4});
// dismantled: the caliper opens up in the section view
tl.to("#{sid}-calL", {{x: -36, strokeDasharray: "8 6", duration: 0.6, ease: "power3.out"}}, {t_dis});
tl.to("#{sid}-calR", {{x: 36, strokeDasharray: "8 6", duration: 0.6, ease: "power3.out"}}, {t_dis});
tl.to("#{sid}-padL", {{x: -46, duration: 0.6, ease: "power3.out"}}, {t_dis + 0.05});
tl.to("#{sid}-pist", {{x: -70, duration: 0.6, ease: "power3.out"}}, {t_dis + 0.05});
tl.to("#{sid}-padR", {{x: 46, duration: 0.6, ease: "power3.out"}}, {t_dis + 0.05});
tl.to("#{sid}-cal", {{x: 26, y: -26, opacity: 0.55, duration: 0.6, ease: "power3.out"}}, {t_dis + 0.05});
// a pulse leaves along the brake line
tl.to("#{sid}-pulse", {{strokeDashoffset: -100, duration: 0.85, ease: "power2.in"}}, {dur - 0.9});
tl.to(["#{sid}-trk", "#{sid}-dw", "#{sid}-sec"], {{opacity: 0, duration: 0.35, ease: "power2.in"}}, {dur - 0.5});
"""
    return scene(sid, "", html, js)

# ------------------------------------------------------------------ 05 ELECTRICAL
def s05():
    sid = "s05"
    # battery (iso box)
    B = dict(x=280, y=470, w=420, h=250, dx=70, dy=-62)
    x, y, w, h, dx, dy = B["x"], B["y"], B["w"], B["h"], B["dx"], B["dy"]
    front = f"M{x} {y} L{x+w} {y} L{x+w} {y+h} L{x} {y+h} Z"
    top = f"M{x} {y} L{x+dx} {y+dy} L{x+w+dx} {y+dy} L{x+w} {y} Z"
    side = f"M{x+w} {y} L{x+w+dx} {y+dy} L{x+w+dx} {y+h+dy} L{x+w} {y+h} Z"
    def term(cx, cy, idn):
        return (f'<g id="{idn}"><path d="M{cx-26} {cy} L{cx-26} {cy-30} A26 9 0 0 1 {cx+26} {cy-30} L{cx+26} {cy} A26 9 0 0 1 {cx-26} {cy} Z" fill="#2a2f2c" stroke="#8A948E" stroke-width="2"/>'
                f'<ellipse cx="{cx}" cy="{cy-30}" rx="26" ry="9" fill="#3a403c" stroke="#8A948E" stroke-width="2"/></g>')
    tp, tn = (x + 110, y - 22), (x + w - 70, y - 22)
    ribs = "".join(f'<line x1="{x+40}" y1="{y+40+k*22}" x2="{x+w-40}" y2="{y+40+k*22}" stroke="#1f2622" stroke-width="2"/>' for k in range(8))
    # car on the right
    CS, CXo, CYo = 0.48, 980, 300
    def c(px, py): return (CXo + px * CS, CYo + py * CS)
    hl, ind, dash, rear = c(1505, 312), c(1534, 352), c(1060, 250), c(178, 312)
    bay = c(1380, 330)
    wires = [("w0", f"M{tp[0]} {tp[1]-36} C{tp[0]} 280 700 240 900 300 S{bay[0]-80} 380 {bay[0]:.0f} {bay[1]:.0f}"),
             ("w1", f"M{bay[0]:.0f} {bay[1]:.0f} L{hl[0]:.0f} {hl[1]:.0f}"),
             ("w2", f"M{bay[0]:.0f} {bay[1]:.0f} L{ind[0]:.0f} {ind[1]:.0f}"),
             ("w3", f"M{bay[0]:.0f} {bay[1]:.0f} C{bay[0]-80:.0f} {bay[1]-40:.0f} {dash[0]+60:.0f} {dash[1]:.0f} {dash[0]:.0f} {dash[1]:.0f}"),
             ("w4", f"M{dash[0]:.0f} {dash[1]:.0f} C{dash[0]-200:.0f} {dash[1]+20:.0f} {rear[0]+100:.0f} {rear[1]:.0f} {rear[0]:.0f} {rear[1]:.0f}")]
    wsvg = "".join(f'<path d="{d}" fill="none" stroke="#2a312d" stroke-width="3"/><path id="{sid}-{n}" d="{d}" fill="none" stroke="{BRIGHT}" stroke-width="4" stroke-linecap="round" pathLength="100" stroke-dasharray="6 200" stroke-dashoffset="6"/>' for n, d in wires)
    # harness network for "every wire"
    g = rnd(5)
    pts = [c(250 + next(g) * 1250, 180 + next(g) * 220) for _ in range(26)]
    harness = ""
    for i, p in enumerate(pts):
        q = pts[(i * 7 + 3) % len(pts)]
        r = pts[(i * 5 + 1) % len(pts)]
        harness += f'<path d="M{p[0]:.0f} {p[1]:.0f} L{q[0]:.0f} {q[1]:.0f} M{p[0]:.0f} {p[1]:.0f} L{r[0]:.0f} {r[1]:.0f}" />'
        harness += f'<circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="4" fill="#0A0A0A"/>'
    # dashboard cluster with bulb-check glyphs
    DX, DY = 1180, 640
    glyphs = [
        f'<rect x="-16" y="-10" width="32" height="20" rx="3"/><path d="M-10 -10 v-5 M10 -10 v-5 M-9 0 h6 M3 0 h6 M6 -3 v6"/>',            # battery
        f'<path d="M-18 6 h22 l10 -10 h4 M-18 6 v-10 h8 l4 -4 h6 v4 h4 M18 -8 l2 6"/>',                                           # oil can
        f'<circle r="14"/><path d="M0 -7 v8 M0 5 v1"/>',                                                                           # brake (!)
        f'<path d="M0 -16 v20 M-6 -10 h6 M-6 -4 h6"/><circle cy="9" r="6"/><path d="M-16 14 c4 -3 8 3 12 0 s8 3 12 0 s8 3 8 0"/>',  # temp
        f'<path d="M-18 -6 h6 v-6 h16 l6 6 h8 v14 h-8 l-6 6 h-16 v-6 h-6 z"/>',                                                    # engine
    ]
    gl = "".join(f'<g transform="translate({DX + 70 + k*95} {DY + 70})"><g id="{sid}-gl{k}" fill="none" stroke="#2a312d" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{s}</g></g>' for k, s in enumerate(glyphs))
    dashc = (f'<g id="{sid}-cl" opacity="0"><rect x="{DX}" y="{DY}" width="520" height="140" rx="8" fill="#121413" stroke="#1F2421" stroke-width="1.5"/>{gl}</g>')
    # beam
    beam = f'<path id="{sid}-beam" d="M{hl[0]:.0f} {hl[1]-4:.0f} L1910 {hl[1]-60:.0f} L1910 {hl[1]+70:.0f} L{hl[0]:.0f} {hl[1]+6:.0f} Z" fill="url(#{sid}-bg)" opacity="0"/>'
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><linearGradient id="{sid}-bg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
  <path id="{sid}-in" d="M-40 640 C100 640 160 560 {tp[0]} {tp[1]-36}" fill="none" stroke="{BRIGHT}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="5 200" stroke-dashoffset="5"/>
  <g id="{sid}-car" opacity="0"><g transform="translate({CXo} {CYo}) scale({CS})">{car(sid+"-cr", stroke="#8A948E")}</g></g>
  <g id="{sid}-har" fill="none" stroke="#8A948E" stroke-width="1.2" stroke-dasharray="4 6" opacity="0">{harness}</g>
  {beam}
  <circle id="{sid}-ind1" cx="{ind[0]:.0f}" cy="{ind[1]:.0f}" r="9" fill="#FACC15" opacity="0"/>
  <circle id="{sid}-ind2" cx="{rear[0]:.0f}" cy="{rear[1]+8:.0f}" r="9" fill="#FACC15" opacity="0"/>
  <g id="{sid}-wires" opacity="0">{wsvg}</g>
  <g id="{sid}-bat">
   <path d="{side}" fill="#101412" stroke="#3a443e" stroke-width="2"/>
   <path d="{front}" fill="#141916" stroke="#8A948E" stroke-width="2"/>{ribs}
   <path d="{top}" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   {term(*tp, sid+"-tp")}{term(*tn, sid+"-tn")}
   <text x="{tp[0]}" y="{y+70}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="46" fill="{WHITE}">+</text>
   <text x="{tn[0]}" y="{y+70}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="46" fill="{WHITE}">&#8722;</text>
   <circle id="{sid}-ring1" cx="{tp[0]}" cy="{tp[1]-15}" r="44" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>
   <circle id="{sid}-ring2" cx="{tn[0]}" cy="{tn[1]-15}" r="44" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>
  </g>
  <g id="{sid}-test" opacity="0">
   <path d="M{tp[0]} {tp[1]-30} C{tp[0]-40} {tp[1]-120} 860 330 860 470" fill="none" stroke="#c2412d" stroke-width="3"/>
   <path d="M{tn[0]} {tn[1]-30} C{tn[0]+20} {tn[1]-90} 900 340 900 470" fill="none" stroke="#8A948E" stroke-width="3"/>
   <rect x="790" y="470" width="190" height="230" rx="10" fill="#121413" stroke="{WHITE}" stroke-width="2"/>
   <rect x="812" y="494" width="146" height="70" rx="4" fill="#0b0d0c" stroke="#1F2421"/>
   {''.join(f'<rect class="{sid}-ts" x="{822 + k*17}" y="512" width="12" height="34" rx="2" fill="{MINT}" opacity="0"/>' for k in range(7))}
   <text x="885" y="610" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="18" letter-spacing="2" fill="#8A948E">BATTERY TEST</text>
  </g>
  {dashc}
  {leader(f"{sid}-l-term", [(tp[0], tp[1]-58), (tp[0], 300), (tp[0]-20, 280)])}
  {leader(f"{sid}-l-lt", [(hl[0], hl[1]+20), (1700, 560), (1700, 590)])}
 </svg>
 {label(f"{sid}-l-bat", 280, 760, "BATTERY CONDITION", "chk")}
 {label(f"{sid}-l-term", 150, 196, "TERMINALS &amp; CONNECTIONS", "chk")}
 {label(f"{sid}-l-lt", 1760, 590, "LIGHTS &amp; BASIC FUNCTIONS", "chk", right=True)}
 {label(f"{sid}-l-diag", 1020, 168, "EVERY WIRE &amp; COMPONENT", "sep", "DETAILED DIAGNOSIS: SEPARATE JOB")}
</div>
{chap(sid, "SYSTEM 04 / 06", "Battery &amp; electrical")}
<div id="{sid}-ne" style="position:absolute;left:150px;top:880px;display:flex;align-items:center;gap:26px">
  <span class="a" style="font-weight:800;font-size:64px;letter-spacing:-.02em;opacity:0">Battery test</span>
  <span class="b" style="font-weight:800;font-size:64px;color:{MINT};opacity:0">&#8800;</span>
  <span class="c" style="font-weight:800;font-size:64px;letter-spacing:-.02em;opacity:0">Full diagnosis</span>
</div>
"""
    dur = SCHED[sid]["dur"]
    t_bc, t_te, t_li, t_bf = at(sid, 1, "Battery condition"), at(sid, 1, "terminals"), at(sid, 1, "lights"), at(sid, 1, "basic functions")
    t_but, t_wire = at(sid, 2), at(sid, 2, "every wire")
    js = f"""
// the pulse arrives along the cable and wakes the battery
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, 0);
tl.to("#{sid}-in", {{strokeDashoffset: -100, duration: 0.7, ease: "power2.out"}}, 0.0);
tl.fromTo("#{sid}-bat", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.8, ease: "expo.out"}}, 0.2);
CHAP("{sid}", 0.3, 1.45);
// battery condition test
tl.fromTo("#{sid}-test", {{opacity: 0, x: 30}}, {{opacity: 1, x: 0, duration: 0.5, ease: "expo.out"}}, {t_bc - 0.2});
tl.to(".{sid}-ts", {{opacity: 1, duration: 0.1, stagger: 0.12}}, {t_bc + 0.3});
LB("{sid}-l-bat", {t_bc});
// terminals
tl.fromTo(["#{sid}-ring1", "#{sid}-ring2"], {{opacity: 1, scale: 0.5, transformOrigin: "50% 50%"}}, {{opacity: 0.0, scale: 1.0, transformOrigin: "50% 50%", duration: 0.8, stagger: 0.12, ease: "power2.out"}}, {t_te});
tl.to(["#{sid}-tp ellipse", "#{sid}-tn ellipse"], {{stroke: "{BRIGHT}", duration: 0.2}}, {t_te});
LB("{sid}-l-term", {t_te - 0.1});
// lights: the pulse runs out to the car
tl.fromTo("#{sid}-car", {{opacity: 0, x: 30}}, {{opacity: 1, x: 0, duration: 0.6, ease: "expo.out"}}, {t_te + 0.2});
D("#{sid}-cr-body", {t_te + 0.2}, 1.0);
tl.fromTo("#{sid}-wires", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_li - 0.6});
tl.to("#{sid}-w0", {{strokeDashoffset: -100, duration: 0.6, ease: "power1.in"}}, {t_li - 0.6});
tl.to(["#{sid}-w1", "#{sid}-w2", "#{sid}-w3"], {{strokeDashoffset: -100, duration: 0.4, ease: "none"}}, {t_li});
tl.to("#{sid}-w4", {{strokeDashoffset: -100, duration: 0.5, ease: "none"}}, {t_li + 0.4});
tl.fromTo("#{sid}-beam", {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {t_li + 0.35});
tl.to("#{sid}-cr-lf", {{fill: "#ffffff", duration: 0.2}}, {t_li + 0.35});
tl.fromTo(["#{sid}-ind1", "#{sid}-ind2"], {{opacity: 0}}, {{opacity: 1, duration: 0.05, yoyo: true, repeat: 5, repeatDelay: 0.28}}, {t_li + 0.45});
LB("{sid}-l-lt", {t_li + 0.2});
// basic functions: the bulb check on the dashboard
tl.fromTo("#{sid}-cl", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_bf - 0.3});
tl.to("#{sid}-gl0, #{sid}-gl2", {{stroke: "#F87171", duration: 0.1}}, {t_bf});
tl.to("#{sid}-gl1, #{sid}-gl3, #{sid}-gl4", {{stroke: "#FACC15", duration: 0.1}}, {t_bf});
tl.to("[id^='{sid}-gl']", {{stroke: "#2a312d", duration: 0.15, stagger: 0.12}}, {t_bf + 0.9});
// not a full diagnosis: every wire appears
tl.to(["#{sid}-beam"], {{opacity: 0.25, duration: 0.4}}, {t_but});
tl.fromTo("#{sid}-har", {{opacity: 0}}, {{opacity: 0.65, duration: 0.6, ease: "power2.out"}}, {t_wire - 0.2});
FLOW("#{sid}-har", {t_wire - 0.2}, {dur - t_wire}, 80);
LB("{sid}-l-diag", {t_wire});
tl.fromTo("#{sid}-ne .a", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out"}}, {t_wire + 0.9});
tl.fromTo("#{sid}-ne .b", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "expo.out"}}, {t_wire + 1.15});
tl.fromTo("#{sid}-ne .c", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out"}}, {t_wire + 1.35});
tl.to("#{sid}-l-bat .lt, #{sid}-l-bat .tg", {{opacity: 0, duration: 0.25}}, {t_wire + 0.7});
// the pulse turns into liquid
tl.to(["#{sid}-cam", "#{sid}-ne span"], {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {dur - 0.5});
"""
    return scene(sid, "", html, js)
