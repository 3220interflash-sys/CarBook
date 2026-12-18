"""2D drawings for scenes 04 (brakes), 05 (battery and electrical), 06 (fluids and cooling)."""
import math
from lib2d import *

def row_label(id, x, y, text, tags, center=False):
    """A label whose tags sit in a row and can be animated one by one (#id-t0, #id-t1 ...)."""
    tg = "".join(f'<span id="{id}-t{i}" class="tw">{tag(k, tx)}</span>' for i, (k, tx) in enumerate(tags))
    tr = "transform:translateX(-50%);align-items:center;" if center else ""
    return (f'<div id="{id}" class="lb" style="left:{x}px;top:{y}px;{tr}"><span class="lt">{text}</span>'
            f'<div style="display:flex;gap:10px">{tg}</div></div>')
ROW_CSS = ".tw .tg{opacity:1}.tw{opacity:0;display:inline-flex}"
ROW_JS = """
function RT(id, i, t){ tl.fromTo("#" + id + "-t" + i, {opacity: 0, x: -10}, {opacity: 1, x: 0, duration: 0.35, ease: "expo.out"}, t); }
function RTEXT(id, t){ tl.fromTo("#" + id + " .lt", {opacity: 0, filter: "blur(6px)"}, {opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "power4.out"}, t); }
function ROUT(id, t){ tl.to(["#" + id + " .lt", "#" + id + " .tw"], {opacity: 0, duration: 0.25, ease: "power2.in"}, t); }
"""

# ------------------------------------------------------------------ 04 BRAKES
def s04():
    sid = "s04"
    CX, CY = 820, 540
    holes = ""
    for ring, (r, n, off) in enumerate([(230, 24, 0), (265, 24, 7.5), (300, 24, 0)]):
        for i in range(n):
            a = math.radians(i * 360 / n + off)
            holes += f'<circle cx="{CX + r*math.cos(a):.1f}" cy="{CY + r*math.sin(a):.1f}" r="7" fill="#0b0d0c" stroke="#3a443e" stroke-width="1"/>'
    lugs = "".join(f'<circle cx="{CX + 98*math.cos(math.radians(i*72-90)):.1f}" cy="{CY + 98*math.sin(math.radians(i*72-90)):.1f}" r="17" fill="#0b0d0c" stroke="#8A948E" stroke-width="2"/>' for i in range(5))
    caliper = ring_sector(CX, CY, 250, 372, -78, -14)
    calx, caly = CX + 380 * math.cos(math.radians(-46)), CY + 380 * math.sin(math.radians(-46))
    # section view: the pads either side of the disc
    SX, SY = 1560, 540
    sec = f"""<g id="{sid}-sec" opacity="0">
   <rect x="{SX-170}" y="{SY-230}" width="340" height="440" rx="8" fill="#0e110f" stroke="#1F2421" stroke-width="1.5"/>
   <text x="{SX-150}" y="{SY-194}" font-family="JetBrains Mono" font-weight="500" font-size="22" letter-spacing="2.5" fill="#8A948E">SECTION</text>
   <rect x="{SX-14}" y="{SY-160}" width="28" height="330" fill="#2a2f2c" stroke="#8A948E" stroke-width="1.5"/>
   <line id="{sid}-secf" x1="{SX}" y1="{SY-160}" x2="{SX}" y2="{SY+170}" stroke="#4a554e" stroke-width="20" stroke-dasharray="6 10"/>
   <path id="{sid}-calL" d="M{SX-40} {SY-120} L{SX-150} {SY-120} L{SX-150} {SY+90} L{SX-40} {SY+90}" fill="none" stroke="{WHITE}" stroke-width="2.5"/>
   <path id="{sid}-calR" d="M{SX+40} {SY-120} L{SX+150} {SY-120} L{SX+150} {SY+90} L{SX+40} {SY+90}" fill="none" stroke="{WHITE}" stroke-width="2.5"/>
   <g id="{sid}-padL"><rect x="{SX-100}" y="{SY-90}" width="40" height="150" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/><rect x="{SX-62}" y="{SY-84}" width="18" height="138" rx="2" fill="{MINT}" id="{sid}-lin1"/></g>
   <g id="{sid}-padR"><rect x="{SX+60}" y="{SY-90}" width="40" height="150" rx="3" fill="#1b201d" stroke="#8A948E" stroke-width="1.5"/><rect x="{SX+44}" y="{SY-84}" width="18" height="138" rx="2" fill="{MINT}" id="{sid}-lin2"/></g>
   <g id="{sid}-pist"><rect x="{SX-140}" y="{SY-60}" width="36" height="90" rx="4" fill="#121413" stroke="#8A948E" stroke-width="1.5"/></g>
   <path id="{sid}-press" d="M{SX-210} {SY-15} L{SX-150} {SY-15}" stroke="{BRIGHT}" stroke-width="5" stroke-linecap="round" opacity="0"/>
  </g>"""
    wear = "".join(f'<rect x="{SX-160 + k*56}" y="{SY+240}" width="48" height="10" rx="2" fill="{MINT if k < 4 else HAIR}" class="{sid}-wseg" opacity="0"/>' for k in range(6))
    # the pedal and master cylinder (left)
    PX, PY = 250, 330
    pedal = f"""<g id="{sid}-ped" opacity="0">
   <rect x="{PX+110}" y="{PY+30}" width="120" height="56" rx="8" fill="#121413" stroke="#8A948E" stroke-width="2"/>
   <text x="{PX+170}" y="{PY+66}" text-anchor="middle" font-family="JetBrains Mono" font-size="20" fill="#8A948E">MC</text>
   <g id="{sid}-arm"><path d="M{PX} {PY} L{PX+30} {PY+300}" stroke="{WHITE}" stroke-width="8" stroke-linecap="round"/>
    <rect x="{PX-10}" y="{PY+290}" width="90" height="26" rx="6" fill="#1b201d" stroke="{WHITE}" stroke-width="2.5" transform="rotate(-6 {PX+35} {PY+303})"/>
    <path d="M{PX+12} {PY+110} L{PX+110} {PY+58}" stroke="#8A948E" stroke-width="4"/></g>
   <circle cx="{PX}" cy="{PY}" r="11" fill="#121413" stroke="{WHITE}" stroke-width="2.5"/>
  </g>"""
    line_d = f"M{PX+230} {PY+58} C{PX+380} {PY+40} {PX+420} 140 {CX} 140 S{calx:.0f} {caly - 80:.0f} {calx:.0f} {caly:.0f}"
    TX, TY = 1230, 120
    tank_svg = f"""<g id="{sid}-tank" opacity="0">
   <path d="M{TX} {TY+20} L{TX+110} {TY+20} L{TX+104} {TY+130} L{TX+6} {TY+130} Z" fill="#0f1513" stroke="#8A948E" stroke-width="2"/>
   <rect x="{TX+30}" y="{TY}" width="50" height="22" rx="4" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
   <rect id="{sid}-lvl" x="{TX+8}" y="{TY+55}" width="94" height="73" fill="{MINT}" opacity=".35"/>
   <line id="{sid}-lvlscan" x1="{TX-10}" y1="{TY+55}" x2="{TX+120}" y2="{TY+55}" stroke="{BRIGHT}" stroke-width="3" opacity="0"/>
   <line x1="{TX-6}" y1="{TY+48}" x2="{TX+6}" y2="{TY+48}" stroke="{WHITE}" stroke-width="2"/><line x1="{TX-6}" y1="{TY+104}" x2="{TX+6}" y2="{TY+104}" stroke="{WHITE}" stroke-width="2"/>
   <text x="{TX-12}" y="{TY+55}" text-anchor="end" font-family="JetBrains Mono" font-size="20" fill="#8A948E">MAX</text>
   <text x="{TX-12}" y="{TY+111}" text-anchor="end" font-family="JetBrains Mono" font-size="20" fill="#8A948E">MIN</text>
   <path d="M{TX+55} {TY+130} C{TX+55} 300 {calx+60:.0f} {caly - 60:.0f} {calx:.0f} {caly:.0f}" fill="none" stroke="#3a443e" stroke-width="4"/>
  </g>"""
    out_d = f"M{calx:.0f} {caly:.0f} C{calx+60:.0f} {caly-120:.0f} {calx+300:.0f} 120 1960 60"
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><radialGradient id="{sid}-dg" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="#3a403c"/><stop offset=".7" stop-color="#232825"/><stop offset="1" stop-color="#161a18"/></radialGradient></defs>
  <path id="{sid}-line" d="{line_d}" fill="none" stroke="#3a443e" stroke-width="5" opacity="0"/>
  <path id="{sid}-lineh" d="{line_d}" fill="none" stroke="{MINT}" stroke-width="2.5" pathLength="100" class="drw"/>
  <path id="{sid}-pulse" d="{line_d}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="6 200" stroke-dashoffset="6"/>
  <path id="{sid}-flush" d="{line_d}" fill="none" stroke="#C9D1CC" stroke-width="3" stroke-dasharray="4 12" opacity="0"/>
  {pedal}
  <g id="{sid}-dw">
   <g id="{sid}-newdisc" opacity="0"><circle cx="{CX}" cy="{CY}" r="330" fill="none" stroke="{GREY}" stroke-width="2.5" stroke-dasharray="12 9"/></g>
   <g id="{sid}-disc"><circle cx="{CX}" cy="{CY}" r="330" fill="url(#{sid}-dg)" stroke="#8A948E" stroke-width="2"/>
    <circle cx="{CX}" cy="{CY}" r="192" fill="none" stroke="#3a443e" stroke-width="2"/>{holes}
    <circle cx="{CX}" cy="{CY}" r="160" fill="#121413" stroke="#8A948E" stroke-width="2"/>{lugs}
    <circle cx="{CX}" cy="{CY}" r="52" fill="#0b0d0c" stroke="#8A948E" stroke-width="2"/>
    <path id="{sid}-mark" d="M{CX-250} {CY+120} l16 -6 l10 10 l16 -8" fill="none" stroke="#FACC15" stroke-width="3.5" stroke-linecap="round" opacity="0"/></g>
   <path id="{sid}-scan" d="{ring_sector(CX, CY, 196, 326, -30, 10)}" fill="{BRIGHT}" opacity="0"/>
   <g id="{sid}-cal"><path id="{sid}-calp" d="{caliper}" fill="#121413" stroke="{WHITE}" stroke-width="2.5"/>
    <circle cx="{CX + 340*math.cos(math.radians(-70)):.1f}" cy="{CY + 340*math.sin(math.radians(-70)):.1f}" r="10" fill="#1b201d" stroke="#8A948E" stroke-width="2"/>
    <circle cx="{CX + 340*math.cos(math.radians(-22)):.1f}" cy="{CY + 340*math.sin(math.radians(-22)):.1f}" r="10" fill="#1b201d" stroke="#8A948E" stroke-width="2"/></g>
  </g>
  <path id="{sid}-out" d="{out_d}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="5 200" stroke-dashoffset="5"/>
  {tank_svg}{sec}{wear}
  {leader(f"{sid}-l-ped", [(PX+60, PY+320), (PX+60, PY+400), (PX+40, PY+420)])}
  {leader(f"{sid}-l-sq", [(SX, SY-160), (SX, SY-250), (SX-20, SY-262)])}
  {leader(f"{sid}-l-pad", [(SX+80, SY-60), (SX+80, SY-250), (SX+60, SY-262)])}
  {leader(f"{sid}-l-disc", [(CX - 250, CY + 160), (430, 800), (400, 800)])}
  {leader(f"{sid}-l-fl", [(TX+110, TY+60), (TX+150, TY+60)])}
 </svg>
 {lab(f"{sid}-l-ped", PX - 100, PY + 420, "BRAKE PEDAL", [("inf", "PRESSED")])}
 {lab(f"{sid}-l-sq", SX + 160, SY - 340, "PADS CLAMP THE DISC", [("inf", "THE WHEEL SLOWS")], right=True)}
 {lab(f"{sid}-l-pad", SX + 160, SY - 340, "BRAKE PADS", [("chk", "INSPECTED FOR WEAR")], right=True)}
 {lab(f"{sid}-l-pad2", SX + 160, SY + 274, "", [("inf", "NOT AUTOMATICALLY REPLACED")], right=True)}
 {lab(f"{sid}-l-disc", 150, 770, "BRAKE DISCS", [("chk", "WEAR &amp; VISIBLE DAMAGE")])}
 {lab(f"{sid}-l-fl", TX + 164, TY + 26, "BRAKE FLUID LEVEL", [("chk", "CHECKED")])}
 {lab(f"{sid}-l-vc", 150, 110, "VISIBLE COMPONENTS", [("chk", "MAY BE CHECKED")])}
</div>
"""
    dur = SCHED[sid]["dur"]
    t_ped, t_sys, t_push, t_rot, t_slow = at(sid, 1, "press"), at(sid, 1, "braking system"), at(sid, 1, "pushes"), at(sid, 1, "rotating"), at(sid, 1, "slow")
    t_ins, t_pad, t_disc, t_dmg = at(sid, 2), at(sid, 2, "brake pads"), at(sid, 2, "discs"), at(sid, 2, "visible damage")
    t_fl, t_vc = at(sid, 3, "brake fluid level"), at(sid, 3, "visible components")
    t_but, t_rep = at(sid, 4), at(sid, 4, "replaced")
    t_sep, t_d, t_c, t_f = at(sid, 5), at(sid, 5, "discs"), at(sid, 5, "calipers"), at(sid, 5, "flushing")
    w = 420.0
    t_stop = t_slow + 0.8
    D_ = t_stop - t_push
    js = f"""
// arrive behind the wheel: the disc is turning
tl.fromTo("#{sid}-cam", {{scale: 1.9, filter: "blur(12px)", opacity: 0, transformOrigin: "{CX}px {CY}px"}}, {{scale: 1, filter: "blur(0px)", opacity: 1, duration: 0.8, ease: "expo.out"}}, 0);
SPIN("#{sid}-disc", {CX}, {CY}, {w * t_push:.1f}, 0, {t_push:.3f});
tl.to("#{sid}-disc", {{rotation: {w * t_push + w * D_ / 2:.1f}, svgOrigin: "{CX} {CY}", duration: {D_:.3f}, ease: "power1.out"}}, {t_push:.3f});
// press the pedal: pressure runs down the brake line
tl.fromTo("#{sid}-ped", {{opacity: 0, x: -30}}, {{opacity: 1, x: 0, duration: 0.6, ease: "expo.out"}}, {t_ped - 0.8:.3f});
FADE("#{sid}-line", {t_ped - 0.8:.3f}, 1, 0.6);
tl.fromTo("#{sid}-arm", {{rotation: 0, svgOrigin: "{PX} {PY}"}}, {{rotation: -9, svgOrigin: "{PX} {PY}", duration: 0.5, ease: "power2.inOut"}}, {t_ped:.3f});
LB("{sid}-l-ped", {t_ped:.3f});
tl.to("#{sid}-pulse", {{strokeDashoffset: -100, duration: 1.0, ease: "power1.in"}}, {t_sys - 0.2:.3f});
// the pads clamp the rotating disc, and it slows to a stop
tl.fromTo("#{sid}-sec", {{opacity: 0, x: 40}}, {{opacity: 1, x: 0, duration: 0.6, ease: "expo.out"}}, {t_push - 0.6:.3f});
FLOW("#{sid}-secf", {t_push - 0.6:.3f}, {D_ + 0.6:.3f}, {220 * (D_ + 0.6) / 2.2:.0f});
tl.fromTo(["#{sid}-padL", "#{sid}-pist"], {{x: -30}}, {{x: 0, duration: 0.5, ease: "power2.inOut"}}, {t_push:.3f});
tl.fromTo("#{sid}-padR", {{x: 30}}, {{x: 0, duration: 0.5, ease: "power2.inOut"}}, {t_push:.3f});
tl.fromTo("#{sid}-press", {{opacity: 0}}, {{opacity: 1, duration: 0.2, yoyo: true, repeat: 1, repeatDelay: 0.8}}, {t_push:.3f});
tl.to("#{sid}-calp", {{stroke: "{BRIGHT}", duration: 0.3}}, {t_push:.3f});
tl.to("#{sid}-calp", {{stroke: "{WHITE}", duration: 0.5}}, {t_stop:.3f});
LB("{sid}-l-sq", {t_rot - 0.2:.3f});
// release
tl.to("#{sid}-arm", {{rotation: 0, svgOrigin: "{PX} {PY}", duration: 0.6, ease: "power2.inOut"}}, {t_stop + 0.2:.3f});
LBOUT("{sid}-l-ped", {t_ins - 0.4:.3f}); LBOUT("{sid}-l-sq", {t_ins - 0.4:.3f});
tl.to("#{sid}-ped", {{opacity: 0, x: -30, duration: 0.5, ease: "power2.in"}}, {t_ins - 0.4:.3f});
// inspected for wear and visible damage
LB("{sid}-l-pad", {t_pad:.3f});
tl.to(".{sid}-wseg", {{opacity: 1, duration: 0.15, stagger: 0.07}}, {t_pad + 0.5:.3f});
tl.fromTo("#{sid}-scan", {{opacity: 0}}, {{opacity: 0.35, duration: 0.2}}, {t_disc:.3f});
tl.fromTo("#{sid}-scan", {{rotation: 0, svgOrigin: "{CX} {CY}"}}, {{rotation: 340, svgOrigin: "{CX} {CY}", duration: 1.5, ease: "power2.inOut"}}, {t_disc:.3f});
tl.to("#{sid}-scan", {{opacity: 0, duration: 0.3}}, {t_disc + 1.3:.3f});
LB("{sid}-l-disc", {t_disc:.3f});
tl.fromTo("#{sid}-mark", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_dmg:.3f});
// brake fluid level, then the visible components along the line
tl.fromTo("#{sid}-tank", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_fl - 0.5:.3f});
tl.fromTo("#{sid}-lvlscan", {{opacity: 0, y: 60}}, {{opacity: 1, y: 0, duration: 0.8, ease: "power2.inOut"}}, {t_fl:.3f});
tl.to("#{sid}-lvlscan", {{opacity: 0, duration: 0.3}}, {t_fl + 1.2:.3f});
LB("{sid}-l-fl", {t_fl:.3f});
D("#{sid}-lineh", {t_vc - 0.1:.3f}, 1.0);
tl.to("#{sid}-calp", {{stroke: "{MINT}", duration: 0.3}}, {t_vc + 0.4:.3f});
LB("{sid}-l-vc", {t_vc - 0.1:.3f});
// inspecting the pads doesn't mean they're replaced (the takeaway rises at the top)
LBOUT("{sid}-l-vc", {t_but - 0.4:.3f}); LBOUT("{sid}-l-fl", {t_but - 0.4:.3f}); LBOUT("{sid}-l-disc", {t_but - 0.4:.3f});
tl.to("#{sid}-tank", {{opacity: 0, y: -20, duration: 0.4, ease: "power2.in"}}, {t_but - 0.4:.3f});
tl.to("#{sid}-calp", {{stroke: "{WHITE}", duration: 0.3}}, {t_but - 0.4:.3f});
tl.to("#{sid}-mark", {{opacity: 0, duration: 0.3}}, {t_but - 0.4:.3f});
tl.to("#{sid}-cam", {{y: 80, duration: 1.0, ease: "power2.inOut"}}, {t_but - 0.4:.3f});
tl.to(["#{sid}-lin1", "#{sid}-lin2"], {{fill: "{BRIGHT}", duration: 0.25, yoyo: true, repeat: 3}}, {t_rep - 0.3:.3f});
LBOUT("{sid}-l-pad", {t_but - 0.4:.3f});
LB("{sid}-l-pad2", {t_rep - 0.6:.3f});
// separate jobs, when required: the camera makes room for the list
LBOUT("{sid}-l-pad2", {t_sep + 0.5:.3f});
tl.to(["#{sid}-sec", ".{sid}-wseg"], {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {t_sep - 0.4:.3f});
tl.to("#{sid}-cam", {{x: 330, y: 70, scale: 0.86, transformOrigin: "960px 540px", duration: 1.1, ease: "power2.inOut"}}, {t_sep - 0.3:.3f});
// replacing discs: a new disc outline waits beside the old one
tl.fromTo("#{sid}-newdisc", {{opacity: 0, x: 0}}, {{opacity: 1, x: 70, duration: 0.6, ease: "power3.out"}}, {t_d:.3f});
// servicing calipers: the caliper comes away
tl.to("#{sid}-cal", {{x: 50, y: -50, opacity: 0.6, duration: 0.6, ease: "power3.out"}}, {t_c:.3f});
tl.to("#{sid}-calp", {{strokeDasharray: "8 6", duration: 0.3}}, {t_c:.3f});
// flushing the brake fluid: something different runs the length of the line
tl.fromTo("#{sid}-flush", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_f:.3f});
FLOW("#{sid}-flush", {t_f:.3f}, {dur - t_f:.3f}, {(dur - t_f) * 160:.0f});
// everything settles back, then a pulse leaves along the line toward the battery
tl.to("#{sid}-newdisc", {{opacity: 0, duration: 0.4}}, {dur - 2.0:.3f});
tl.to("#{sid}-cal", {{x: 0, y: 0, opacity: 1, duration: 0.6, ease: "power2.inOut"}}, {dur - 2.0:.3f});
tl.set("#{sid}-calp", {{strokeDasharray: "none"}}, {dur - 1.4:.3f});
tl.to("#{sid}-flush", {{opacity: 0, duration: 0.3}}, {dur - 1.4:.3f});
tl.to("#{sid}-cam", {{x: 0, y: 0, scale: 1, duration: 0.9, ease: "power2.inOut"}}, {dur - 2.0:.3f});
tl.to("#{sid}-out", {{strokeDashoffset: -100, duration: 0.85, ease: "power2.in"}}, {dur - 0.95:.3f});
tl.to(["#{sid}-dw", "#{sid}-line", "#{sid}-lineh"], {{opacity: 0, duration: 0.35, ease: "power2.in"}}, {dur - 0.5:.3f});
"""
    return scene(sid, "", html, js)

# ------------------------------------------------------------------ 05 BATTERY AND ELECTRICAL
def s05():
    sid = "s05"
    B = dict(x=260, y=470, w=420, h=250, dx=70, dy=-62)
    x, y, w, h, dx, dy = B["x"], B["y"], B["w"], B["h"], B["dx"], B["dy"]
    front = f"M{x} {y} L{x+w} {y} L{x+w} {y+h} L{x} {y+h} Z"
    top = f"M{x} {y} L{x+dx} {y+dy} L{x+w+dx} {y+dy} L{x+w} {y} Z"
    side = f"M{x+w} {y} L{x+w+dx} {y+dy} L{x+w+dx} {y+h+dy} L{x+w} {y+h} Z"
    def term(cx, cy, idn):
        return (f'<g id="{idn}"><path d="M{cx-26} {cy} L{cx-26} {cy-30} A26 9 0 0 1 {cx+26} {cy-30} L{cx+26} {cy} A26 9 0 0 1 {cx-26} {cy} Z" fill="#2a2f2c" stroke="#8A948E" stroke-width="2"/>'
                f'<ellipse cx="{cx}" cy="{cy-30}" rx="26" ry="9" fill="#3a403c" stroke="#8A948E" stroke-width="2"/></g>')
    tp, tn = (x + 110, y - 22), (x + w - 70, y - 22)
    ribs = "".join(f'<line x1="{x+40}" y1="{y+40+k*22}" x2="{x+w-40}" y2="{y+40+k*22}" stroke="#1f2622" stroke-width="2"/>' for k in range(8))
    CS, CXo, CYo = 0.5, 1000, 380
    def c(px, py): return (CXo + px * CS, CYo + py * CS)
    hl, ind, dash, rear = c(1505, 312), c(1534, 352), c(1060, 250), c(178, 312)
    bay, horn, wpv = c(1380, 330), c(1490, 370), c(1150, 252)
    wires = [("w0", f"M{tp[0]} {tp[1]-36} C{tp[0]} 300 700 300 900 360 S{bay[0]-80} 440 {bay[0]:.0f} {bay[1]:.0f}"),
             ("w1", f"M{bay[0]:.0f} {bay[1]:.0f} L{hl[0]:.0f} {hl[1]:.0f}"),
             ("w2", f"M{bay[0]:.0f} {bay[1]:.0f} L{ind[0]:.0f} {ind[1]:.0f}"),
             ("w3", f"M{bay[0]:.0f} {bay[1]:.0f} C{bay[0]-80:.0f} {bay[1]-40:.0f} {dash[0]+60:.0f} {dash[1]:.0f} {dash[0]:.0f} {dash[1]:.0f}"),
             ("w4", f"M{dash[0]:.0f} {dash[1]:.0f} C{dash[0]-200:.0f} {dash[1]+20:.0f} {rear[0]+100:.0f} {rear[1]:.0f} {rear[0]:.0f} {rear[1]:.0f}")]
    wsvg = "".join(f'<path d="{d}" fill="none" stroke="#2a312d" stroke-width="3"/><path id="{sid}-{n}" d="{d}" fill="none" stroke="{BRIGHT}" stroke-width="4" stroke-linecap="round" pathLength="100" stroke-dasharray="6 200" stroke-dashoffset="6"/>' for n, d in wires)
    g = rnd(5)
    pts = [c(250 + next(g) * 1250, 180 + next(g) * 220) for _ in range(26)]
    harness = ""
    for i, p in enumerate(pts):
        q = pts[(i * 7 + 3) % len(pts)]
        r = pts[(i * 5 + 1) % len(pts)]
        harness += f'<path d="M{p[0]:.0f} {p[1]:.0f} L{q[0]:.0f} {q[1]:.0f} M{p[0]:.0f} {p[1]:.0f} L{r[0]:.0f} {r[1]:.0f}" />'
        harness += f'<circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="4" fill="#0A0A0A"/>'
    fault = f"M{pts[3][0]:.0f} {pts[3][1]:.0f} L{pts[(3*7+3) % 26][0]:.0f} {pts[(3*7+3) % 26][1]:.0f}"
    DX, DY = 1180, 700
    glyphs = [
        f'<rect x="-16" y="-10" width="32" height="20" rx="3"/><path d="M-10 -10 v-5 M10 -10 v-5 M-9 0 h6 M3 0 h6 M6 -3 v6"/>',
        f'<path d="M-18 6 h22 l10 -10 h4 M-18 6 v-10 h8 l4 -4 h6 v4 h4 M18 -8 l2 6"/>',
        f'<circle r="14"/><path d="M0 -7 v8 M0 5 v1"/>',
        f'<path d="M0 -16 v20 M-6 -10 h6 M-6 -4 h6"/><circle cy="9" r="6"/><path d="M-16 14 c4 -3 8 3 12 0 s8 3 12 0 s8 3 8 0"/>',
        f'<path d="M-18 -6 h6 v-6 h16 l6 6 h8 v14 h-8 l-6 6 h-16 v-6 h-6 z"/>',
    ]
    gl = "".join(f'<g transform="translate({DX + 70 + k*95} {DY + 70})"><g id="{sid}-gl{k}" fill="none" stroke="#2a312d" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{s}</g></g>' for k, s in enumerate(glyphs))
    dashc = f'<g id="{sid}-cl" opacity="0"><rect x="{DX}" y="{DY}" width="520" height="140" rx="8" fill="#121413" stroke="#1F2421" stroke-width="1.5"/>{gl}</g>'
    beam = f'<path id="{sid}-beam" d="M{hl[0]:.0f} {hl[1]-4:.0f} L1910 {hl[1]-60:.0f} L1910 {hl[1]+70:.0f} L{hl[0]:.0f} {hl[1]+6:.0f} Z" fill="url(#{sid}-bg)" opacity="0"/>'
    hornw = "".join(f'<path class="{sid}-hw" d="M{horn[0]+30+k*22:.0f} {horn[1]-22-k*8:.0f} q{14+k*4} {22+k*8} 0 {44+k*16}" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round" opacity="0"/>' for k in range(3))
    wiper = f'<g id="{sid}-wip" opacity="0"><path d="M{wpv[0]:.0f} {wpv[1]:.0f} L{wpv[0]-70:.0f} {wpv[1]-4:.0f}" stroke="{WHITE}" stroke-width="4" stroke-linecap="round"/></g>'
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><linearGradient id="{sid}-bg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
  <path id="{sid}-in" d="M-40 640 C100 640 160 560 {tp[0]} {tp[1]-36}" fill="none" stroke="{BRIGHT}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="5 200" stroke-dashoffset="5"/>
  <g id="{sid}-car" opacity="0"><g transform="translate({CXo} {CYo}) scale({CS})">{car(sid+"-cr", stroke="#8A948E")}</g></g>
  <g id="{sid}-har" fill="none" stroke="#8A948E" stroke-width="1.2" stroke-dasharray="4 6" opacity="0">{harness}</g>
  <path id="{sid}-fault" d="{fault}" fill="none" stroke="#FACC15" stroke-width="3" opacity="0"/>
  {beam}
  <circle id="{sid}-ind1" cx="{ind[0]:.0f}" cy="{ind[1]:.0f}" r="9" fill="#FACC15" opacity="0"/>
  <circle id="{sid}-ind2" cx="{rear[0]:.0f}" cy="{rear[1]+8:.0f}" r="9" fill="#FACC15" opacity="0"/>
  {hornw}{wiper}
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
   <path d="M{tp[0]} {tp[1]-30} C{tp[0]-40} {tp[1]-120} 810 380 810 520" fill="none" stroke="#c2412d" stroke-width="3"/>
   <path d="M{tn[0]} {tn[1]-30} C{tn[0]+20} {tn[1]-90} 850 390 850 520" fill="none" stroke="#8A948E" stroke-width="3"/>
   <rect x="740" y="520" width="200" height="230" rx="10" fill="#121413" stroke="{WHITE}" stroke-width="2"/>
   <rect x="762" y="544" width="156" height="70" rx="4" fill="#0b0d0c" stroke="#1F2421"/>
   {''.join(f'<rect class="{sid}-ts" x="{772 + k*20}" y="562" width="14" height="34" rx="2" fill="{MINT}" opacity="0"/>' for k in range(7))}
   <text x="840" y="664" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="22" letter-spacing="1" fill="#8A948E">BATTERY</text>
   <text x="840" y="694" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="22" letter-spacing="1" fill="#8A948E">TEST</text>
  </g>
  {dashc}
  {leader(f"{sid}-l-term", [(tp[0], tp[1]-58), (tp[0], 300), (tp[0]-20, 280)])}
  {leader(f"{sid}-l-cl", [(DX + 260, DY + 140), (DX + 260, DY + 180), (DX + 240, DY + 190)])}
 </svg>
 {lab(f"{sid}-l-bat", 260, 760, "BATTERY CONDITION", [("chk", "MAY BE TESTED")])}
 {lab(f"{sid}-l-term", 150, 196, "TERMINALS &amp; CONNECTIONS", [("chk", "MAY BE CHECKED")])}
 {row_label(f"{sid}-l-bf", 1000, 200, "BASIC FUNCTIONS", [("chk", "LIGHTS"), ("chk", "INDICATORS"), ("chk", "HORN"), ("chk", "WIPERS")])}
 {lab(f"{sid}-l-diag", 1000, 190, "THE WIDER ELECTRICAL SYSTEM", [("sep", "DETAILED DIAGNOSIS: A SEPARATE JOB")])}
 {lab(f"{sid}-l-cl", 1180, 890, "WARNING LIGHTS", [])}
</div>
"""
    dur = SCHED[sid]["dur"]
    t_bc, t_te, t_bf = at(sid, 1, "condition"), at(sid, 1, "terminals"), at(sid, 1, "basic functions")
    t_li, t_in, t_ho, t_wi = at(sid, 1, "lights"), at(sid, 1, "indicators"), at(sid, 1, "horn"), at(sid, 1, "wipers")
    t_test, t_det, t_fa, t_wl = at(sid, 2), at(sid, 3, "detailed diagnosis"), at(sid, 3, "electrical faults"), at(sid, 3, "warning lights")
    js = ROW_JS + f"""
// the pulse arrives along the cable and wakes the battery
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, 0);
tl.to("#{sid}-in", {{strokeDashoffset: -100, duration: 0.7, ease: "power2.out"}}, 0.0);
tl.fromTo("#{sid}-bat", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.8, ease: "expo.out"}}, 0.2);
// the battery's condition
tl.fromTo("#{sid}-test", {{opacity: 0, x: 30}}, {{opacity: 1, x: 0, duration: 0.5, ease: "expo.out"}}, {t_bc - 0.4:.3f});
tl.to(".{sid}-ts", {{opacity: 1, duration: 0.1, stagger: 0.14}}, {t_bc + 0.2:.3f});
LB("{sid}-l-bat", {t_bc:.3f});
// terminals and connections
tl.fromTo(["#{sid}-ring1", "#{sid}-ring2"], {{opacity: 1, scale: 0.5, transformOrigin: "50% 50%"}}, {{opacity: 0.0, scale: 1.0, transformOrigin: "50% 50%", duration: 0.8, stagger: 0.12, ease: "power2.out"}}, {t_te:.3f});
tl.to(["#{sid}-tp ellipse", "#{sid}-tn ellipse"], {{stroke: "{BRIGHT}", duration: 0.2}}, {t_te:.3f});
LB("{sid}-l-term", {t_te - 0.1:.3f});
// basic functions: the pulse runs out to the car
tl.fromTo("#{sid}-car", {{opacity: 0, x: 30}}, {{opacity: 1, x: 0, duration: 0.6, ease: "expo.out"}}, {t_te + 0.4:.3f});
D("#{sid}-cr-body", {t_te + 0.4:.3f}, 1.0);
tl.fromTo("#{sid}-wip", {{opacity: 0}}, {{opacity: 1, duration: 0.5}}, {t_te + 0.9:.3f});
tl.fromTo("#{sid}-wires", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_bf - 0.4:.3f});
tl.to("#{sid}-w0", {{strokeDashoffset: -100, duration: 0.6, ease: "power1.in"}}, {t_bf - 0.4:.3f});
RTEXT("{sid}-l-bf", {t_bf:.3f});
// lights
tl.to("#{sid}-w1", {{strokeDashoffset: -100, duration: 0.4, ease: "none"}}, {t_li - 0.3:.3f});
tl.fromTo("#{sid}-beam", {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {t_li:.3f});
tl.to("#{sid}-cr-lf", {{fill: "#ffffff", duration: 0.2}}, {t_li:.3f});
RT("{sid}-l-bf", 0, {t_li:.3f});
// indicators
tl.to(["#{sid}-w2", "#{sid}-w4"], {{strokeDashoffset: -100, duration: 0.4, ease: "none"}}, {t_in - 0.3:.3f});
tl.fromTo(["#{sid}-ind1", "#{sid}-ind2"], {{opacity: 0}}, {{opacity: 1, duration: 0.05, yoyo: true, repeat: 7, repeatDelay: 0.3}}, {t_in:.3f});
RT("{sid}-l-bf", 1, {t_in:.3f});
// horn
tl.fromTo(".{sid}-hw", {{opacity: 0, x: -6}}, {{opacity: 1, x: 8, duration: 0.25, stagger: 0.08, yoyo: true, repeat: 3}}, {t_ho:.3f});
RT("{sid}-l-bf", 2, {t_ho:.3f});
// wipers
tl.to("#{sid}-w3", {{strokeDashoffset: -100, duration: 0.4, ease: "none"}}, {t_wi - 0.3:.3f});
tl.fromTo("#{sid}-wip", {{rotation: 0, svgOrigin: "{wpv[0]:.0f} {wpv[1]:.0f}"}}, {{rotation: 55, svgOrigin: "{wpv[0]:.0f} {wpv[1]:.0f}", duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 3}}, {t_wi:.3f});
RT("{sid}-l-bf", 3, {t_wi:.3f});
// a battery test is not a full electrical diagnosis: the drawing steps back while the two cards are read
LBOUT("{sid}-l-bat", {t_test - 0.3:.3f}); LBOUT("{sid}-l-term", {t_test - 0.3:.3f}); ROUT("{sid}-l-bf", {t_test - 0.3:.3f});
tl.to("#{sid}-beam", {{opacity: 0.25, duration: 0.4}}, {t_test - 0.3:.3f});
tl.to("#{sid}-cam", {{opacity: 0.22, duration: 0.6, ease: "power2.inOut"}}, {t_test - 0.1:.3f});
tl.to("#{sid}-cam", {{opacity: 1, duration: 0.6, ease: "power2.inOut"}}, {at(sid, 3) + 0.4:.3f});
// a more detailed diagnosis: every wire appears, a fault, and the warning lights
tl.fromTo("#{sid}-har", {{opacity: 0}}, {{opacity: 0.65, duration: 0.6, ease: "power2.out"}}, {t_det - 0.2:.3f});
FLOW("#{sid}-har", {t_det - 0.2:.3f}, {dur - t_det:.3f}, 80);
LB("{sid}-l-diag", {t_det:.3f});
tl.fromTo("#{sid}-fault", {{opacity: 0}}, {{opacity: 1, duration: 0.08, yoyo: true, repeat: 5, repeatDelay: 0.12}}, {t_fa:.3f});
tl.fromTo("#{sid}-cl", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {t_wl - 0.5:.3f});
tl.to("#{sid}-gl0, #{sid}-gl2", {{stroke: "#F87171", duration: 0.1}}, {t_wl:.3f});
tl.to("#{sid}-gl1, #{sid}-gl3, #{sid}-gl4", {{stroke: "#FACC15", duration: 0.1}}, {t_wl + 0.1:.3f});
LB("{sid}-l-cl", {t_wl:.3f});
// the pulse turns into liquid
tl.to("#{sid}-cam", {{opacity: 0, duration: 0.45, ease: "power2.in"}}, {dur - 0.5:.3f});
"""
    return scene(sid, ROW_CSS, html, js)

# ------------------------------------------------------------------ 06 FLUIDS AND COOLING
def s06():
    sid = "s06"
    # five reservoirs in the order the voice names them
    F = [("COOLANT", BRIGHT, "coolant"), ("BRAKE FLUID", "#C9B37A", "brake fluid"), ("TRANSMISSION", "#b0594a", "transmission"),
         ("POWER STEERING", "#9a8a5a", "power steering"), ("WASHER FLUID", "#8A948E", "washer")]
    TW, TH, TY = 120, 170, 400
    xs = [260 + i * 340 for i in range(5)]
    lv = [0.5, 0.62, 0.55, 0.58, 0.42]
    tanks = "".join(f'<g id="{sid}-t{i}">{tank(f"{sid}-tk{i}", x, TY, TW, TH, lv[i], col, 14)}'
                    f'<line id="{sid}-ts{i}" x1="{x-16}" y1="{TY + TH*(1-lv[i]):.0f}" x2="{x+TW+16}" y2="{TY + TH*(1-lv[i]):.0f}" stroke="{BRIGHT}" stroke-width="3" opacity="0"/></g>'
                    for i, (x, (n, col, w)) in enumerate(zip(xs, F)))
    tlabels = "".join(row_label(f"{sid}-tl{i}", x + TW // 2, TY + TH + 40, n, [("chk", "LEVEL")], center=True) for i, (x, (n, col, w)) in enumerate(zip(xs, F)))
    # cooling loop (v1)
    up = "M900 440 C1000 440 1080 326 1190 326"
    lo = "M1190 812 C1080 812 1000 720 900 720"
    jacket = "M900 720 L540 720 L540 440 L900 440"
    fins = "".join(f'<line x1="1204" y1="{y}" x2="1376" y2="{y}" stroke="#1f2622" stroke-width="2"/>' for y in range(352, 790, 13))
    rflow = "".join(f'<line class="{sid}-rf" x1="{x}" y1="345" x2="{x}" y2="795" stroke="{BRIGHT}" stroke-width="3" stroke-dasharray="10 22" opacity="0"/>' for x in range(1225, 1370, 36))
    CTX, CTY = 1520, 250       # where the coolant reservoir sits on the loop
    GX, GY = 1060, 210         # temperature gauge (no numbers: needle settles mid-scale)
    gticks = "".join(f'<line x1="{GX + 62*math.cos(math.radians(a)):.1f}" y1="{GY + 62*math.sin(math.radians(a)):.1f}" x2="{GX + 74*math.cos(math.radians(a)):.1f}" y2="{GY + 74*math.sin(math.radians(a)):.1f}" stroke="#8A948E" stroke-width="2"/>' for a in range(-180, 1, 20))
    gauge = (f'<g id="{sid}-gg" opacity="0"><path d="M{GX-84} {GY} A84 84 0 0 1 {GX+84} {GY}" fill="none" stroke="#3a443e" stroke-width="2"/>{gticks}'
             f'<text x="{GX-90}" y="{GY+30}" font-family="JetBrains Mono" font-size="22" fill="#8A948E">C</text><text x="{GX+76}" y="{GY+30}" font-family="JetBrains Mono" font-size="22" fill="#8A948E">H</text>'
             f'<g id="{sid}-gn"><path d="M{GX} {GY} L{GX-56} {GY}" stroke="{WHITE}" stroke-width="4" stroke-linecap="round"/></g><circle cx="{GX}" cy="{GY}" r="8" fill="{WHITE}"/></g>')
    html = f"""
<div id="{sid}-cam" class="cam">
 <svg class="full" viewBox="0 0 1920 1080">
  <defs><linearGradient id="{sid}-m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a201c" stop-opacity=".55"/><stop offset="1" stop-color="#0e110f" stop-opacity=".55"/></linearGradient></defs>
  <g id="{sid}-loop">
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
  <path d="M{CTX} {CTY+110} C1470 {CTY+110} 1440 330 1390 326" fill="none" stroke="#3a443e" stroke-width="6" id="{sid}-ctube" opacity="0"/>
  <path d="{up}" fill="none" stroke="#1b201d" stroke-width="26" stroke-linecap="round" id="{sid}-hu" opacity="0"/>
  <path d="{lo}" fill="none" stroke="#1b201d" stroke-width="26" stroke-linecap="round" id="{sid}-hl" opacity="0"/>
  <path id="{sid}-fu" d="{up}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" class="drw"/>
  <path id="{sid}-fl2" d="{lo}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" pathLength="100" class="drw"/>
  <path id="{sid}-fj" d="{jacket}" fill="none" stroke="{BRIGHT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" class="drw"/>
  <path id="{sid}-mu" d="{up}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  <path id="{sid}-ml" d="{lo}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  <path id="{sid}-mj" d="{jacket}" fill="none" stroke="#0A0A0A" stroke-width="3" stroke-dasharray="3 22" opacity="0"/>
  {gauge}
  </g>
  {tanks}
  {leader(f"{sid}-l-en", [(540, 580), (420, 580), (400, 580)])}
  {leader(f"{sid}-l-ra", [(1380, 600), (1460, 600), (1480, 600)])}
  {leader(f"{sid}-l-co", [(CTX + 60, CTY + 170), (CTX + 60, 560), (CTX + 80, 580)])}
 </svg>
 {tlabels}
 {lab(f"{sid}-l-en", 150, 540, "ENGINE", [("inf", "COOLANT TAKES UP HEAT")])}
 {lab(f"{sid}-l-ra", 1490, 600, "RADIATOR", [("inf", "RELEASES HEAT")])}
 {lab(f"{sid}-l-te", 1150, 96, "OPERATING TEMPERATURE", [("inf", "HELPS CONTROL IT")])}
 {lab(f"{sid}-l-co", 1490, 726, "", [("inf", "ALSO PROTECTS AGAINST CORROSION")])}
</div>
"""
    dur = SCHED[sid]["dur"]
    tw = [at(sid, 1, w) for (_, _, w) in F]
    t_app = at(sid, 1, "where applicable")
    t_cool, t_circ, t_en, t_ra = at(sid, 2), at(sid, 3, "circulates"), at(sid, 3, "engine"), at(sid, 3, "radiator")
    t_temp, t_corr = at(sid, 3, "operating temperature"), at(sid, 3, "corrosion")
    t_four = at(sid, 4)
    st = [at(sid, 4, "checking"), at(sid, 4, "topping"), at(sid, 4, "replacing"), at(sid, 4, "flushing")]
    lx0 = xs[0]
    dxm, dym = CTX - lx0, CTY - TY
    js = ROW_JS + f"""
tl.fromTo("#{sid}-cam", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, 0);
// the electric pulse arrives as liquid: five reservoirs fill in
""" + "".join(f'tl.fromTo("#{sid}-t{i}", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}}, {0.3 + i * 0.12:.2f});\n'
              f'tl.fromTo("#{sid}-tk{i}-l", {{scaleY: 0, transformOrigin: "50% 100%"}}, {{scaleY: 1, transformOrigin: "50% 100%", duration: 0.9, ease: "power2.out"}}, {0.4 + i * 0.12:.2f});\n' for i in range(5)) + "".join(
    f'tl.fromTo("#{sid}-ts{i}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power2.inOut"}}, {t - 0.1:.3f}); tl.to("#{sid}-ts{i}", {{opacity: 0, duration: 0.4}}, {t + 1.0:.3f});\n'
    f'RTEXT("{sid}-tl{i}", {t - 0.1:.3f}); RT("{sid}-tl{i}", 0, {t + 0.2:.3f}); tl.to("#{sid}-tk{i}-o", {{stroke: "{MINT}", duration: 0.3}}, {t:.3f});\n' for i, t in enumerate(tw)) + f"""
// where applicable: not every vehicle has every one
tl.to(["#{sid}-tk2-o", "#{sid}-tk3-o"], {{strokeDasharray: "9 7", stroke: "{GREY}", duration: 0.3}}, {t_app:.3f});
// the cooling system: the other reservoirs clear and the coolant moves to its place on the loop
""" + "".join(f'tl.to("#{sid}-t{i}", {{opacity: 0, y: 30, duration: 0.45, ease: "power2.in"}}, {t_cool - 0.4 + i * 0.05:.3f}); ROUT("{sid}-tl{i}", {t_cool - 0.4:.3f});\n' for i in range(1, 5)) + f"""
ROUT("{sid}-tl0", {t_cool - 0.4:.3f});
tl.to("#{sid}-t0", {{x: {dxm}, y: {dym}, duration: 1.2, ease: "power3.inOut"}}, {t_cool - 0.2:.3f});
D("#{sid}-fj", {t_cool + 0.2:.3f}, 0.7, "power2.out"); D("#{sid}-fu", {t_cool + 0.65:.3f}, 0.5, "none"); D("#{sid}-fl2", {t_cool + 1.1:.3f}, 0.5, "none");
tl.fromTo(["#{sid}-eng", "#{sid}-rad", "#{sid}-hu", "#{sid}-hl", "#{sid}-ctube"], {{opacity: 0}}, {{opacity: 1, duration: 0.6, stagger: 0.1, ease: "power2.out"}}, {t_cool + 0.2:.3f});
// coolant circulates through the engine and the radiator
tl.fromTo(["#{sid}-mu", "#{sid}-ml", "#{sid}-mj"], {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_circ - 0.3:.3f});
FLOW("#{sid}-mu", {t_circ - 0.3:.3f}, {dur - t_circ:.3f}, {(dur - t_circ) * 120:.0f}); FLOW("#{sid}-ml", {t_circ - 0.3:.3f}, {dur - t_circ:.3f}, {(dur - t_circ) * 120:.0f}); FLOW("#{sid}-mj", {t_circ - 0.3:.3f}, {dur - t_circ:.3f}, {(dur - t_circ) * 120:.0f});
tl.to(".{sid}-rf", {{opacity: 0.8, duration: 0.3}}, {t_ra - 0.2:.3f});
FLOW(".{sid}-rf", {t_ra - 0.2:.3f}, {dur - t_ra:.3f}, {-(dur - t_ra) * 90:.0f});
LB("{sid}-l-en", {t_en:.3f}); LB("{sid}-l-ra", {t_ra:.3f});
// operating temperature: the needle settles mid-scale
tl.fromTo("#{sid}-gg", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, {t_temp - 0.3:.3f});
tl.fromTo("#{sid}-gn", {{rotation: 0, svgOrigin: "{GX} {GY}"}}, {{rotation: 90, svgOrigin: "{GX} {GY}", duration: 1.6, ease: "power3.out"}}, {t_temp:.3f});
LB("{sid}-l-te", {t_temp:.3f});
LB("{sid}-l-co", {t_corr - 0.3:.3f});
// four different things: the camera rises to make room for the four stages
LBOUT("{sid}-l-en", {t_four - 0.4:.3f}); LBOUT("{sid}-l-ra", {t_four - 0.4:.3f}); LBOUT("{sid}-l-te", {t_four - 0.4:.3f}); LBOUT("{sid}-l-co", {t_four + 0.5:.3f});
tl.to("#{sid}-gg", {{opacity: 0, duration: 0.4}}, {t_four - 0.4:.3f});
tl.to("#{sid}-cam", {{scale: 0.8, y: -30, transformOrigin: "960px 540px", duration: 1.0, ease: "power2.inOut"}}, {t_four - 0.3:.3f});
// level check
tl.fromTo("#{sid}-ts0", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power2.inOut", immediateRender: false}}, {st[0]:.3f}); tl.to("#{sid}-ts0", {{opacity: 0, duration: 0.3}}, {st[0] + 0.9:.3f});
// top-up
tl.to("#{sid}-tk0-l", {{scaleY: 1.4, transformOrigin: "50% 100%", duration: 0.8, ease: "power2.inOut"}}, {st[1]:.3f});
// replacement: drained and refilled with fresh fluid
tl.to("#{sid}-tk0-l", {{fill: "#8a6d3b", duration: 0.2}}, {st[2] - 0.1:.3f});
tl.to("#{sid}-tk0-l", {{scaleY: 0.03, transformOrigin: "50% 100%", duration: 0.5, ease: "power2.in"}}, {st[2] + 0.2:.3f});
tl.set("#{sid}-tk0-l", {{fill: "{BRIGHT}"}}, {st[2] + 0.72:.3f});
tl.to("#{sid}-tk0-l", {{scaleY: 1.4, transformOrigin: "50% 100%", duration: 0.6, ease: "power2.out"}}, {st[2] + 0.75:.3f});
// system flush: the whole loop runs clear and fast
tl.to(["#{sid}-fu", "#{sid}-fl2", "#{sid}-fj"], {{stroke: "#C9D1CC", duration: 0.3}}, {st[3]:.3f});
tl.to(["#{sid}-mu", "#{sid}-ml", "#{sid}-mj"], {{strokeDasharray: "6 10", duration: 0.2}}, {st[3]:.3f});
tl.to(["#{sid}-fu", "#{sid}-fl2", "#{sid}-fj"], {{stroke: "{BRIGHT}", duration: 0.6}}, {st[3] + 2.0:.3f});
tl.to(["#{sid}-mu", "#{sid}-ml", "#{sid}-mj"], {{strokeDasharray: "3 22", duration: 0.2}}, {st[3] + 2.0:.3f});
// pull out: the whole cooling system shrinks into the front of the car
tl.to("#{sid}-cam", {{scale: 0.18, x: 390, y: -40, opacity: 0, transformOrigin: "960px 540px", duration: 0.75, ease: "power3.in"}}, {dur - 0.75:.3f});
"""
    return scene(sid, ROW_CSS, html, js)
