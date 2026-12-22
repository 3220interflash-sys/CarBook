"""Builds the third design, "Five lights" (see SPEC.md). One composition, one clock (tools/timing.py).
Run: python3 tools/build.py"""
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import SCHED, TOTAL, S, L, E, P
W, H = 1080, 1920
MINT, OBS, RED, AMB = "#00A86B", "#0A0A0A", "#FF3B2F", "#FFAE1A"
V2 = open(f"{P}/../behind-the-service-v2/tools/lib2d.py").read()
ns = {}; exec(V2[V2.index("BODY = ("):V2.index("def wheel(")], {"WHITE": "#fff"}, ns)
BODY, GLASS = ns["BODY"], ns["GLASS"]
FONTS = "".join(f"@font-face{{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]) + \
    "@font-face{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-SemiBold.ttf');font-weight:600}\n"

# ------------------------------------------------ the five signs, drawn on one 200 grid with one line weight
SIGN = {
"oil": '<path d="M-52 -16H16L36 2L74 -20L84 -8L42 40H-52Z"/><path d="M-52 -6L-82 -18V8L-52 24"/><path d="M-18 -16V-34M-36 -34H0"/>',
"temp": '<path d="M0 -72V22"/><path d="M4 -58H28M4 -34H28M4 -10H28"/><circle cx="0" cy="30" r="13" fill="currentColor"/><path d="M-80 26q12 -13 24 0t24 0M32 26q12 -13 24 0t24 0"/><path d="M-80 66q13.3 -13 26.7 0t26.7 0t26.6 0t26.7 0t26.6 0t26.7 0"/>',
"brake": '<circle r="46"/><path d="M0 -24V6"/><path d="M0 23V24"/><path d="M-56 -50A75 75 0 0 0 -56 50M56 -50A75 75 0 0 1 56 50"/>',
"batt": '<rect x="-76" y="-36" width="152" height="88" rx="6"/><path d="M-52 -36V-52H-26V-36M26 -36V-52H52V-36"/><path d="M-52 8H-24M24 8H52M38 -6V22"/>',
"eng": '<path d="M-40 -28H24L42 -10H54V-24H78V44H54V30H44L26 48H-20L-38 30H-54V-10H-40Z"/><path d="M-26 -50H16M-5 -50V-28"/><path d="M-54 10H-80M-80 -12V32"/>',
}
DROP = "M0 -20C9 -6 14 1 14 9A14 14 0 0 1 -14 9C-14 1 -9 -6 0 -20Z"
COL = {k: RED for k in SIGN}; COL["eng"] = AMB
HOT = {k: "#FF7A6B" for k in SIGN}; HOT["eng"] = "#FFD27A"
def glyph(k, extra=""):
    return f'<svg viewBox="-100 -100 200 200" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{SIGN[k]}{extra}</svg>'
def sign(k):
    d = f'<path d="{DROP}" transform="translate(80 28) scale(.8)" fill="currentColor" stroke="none"/>' if k == "oil" else ""
    return (f'<div class="sign" id="s-{k}"><div class="br" id="b-{k}"><div class="off">{glyph(k, d)}</div><div class="lit" id="l-{k}" style="color:{COL[k]}">'
            f'<div class="g3">{glyph(k, d)}</div><div class="g2">{glyph(k, d)}</div><div class="g1">{glyph(k, d)}</div>'
            f'<div class="core" style="color:{HOT[k]}">{glyph(k, d)}</div></div></div></div>')

# ------------------------------------------------ pictures: dark metal, lit from above by the sign
DEFS = f"""<defs>
<linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="0" y1="530" x2="0" y2="935"><stop offset="0" stop-color="#FF9484"/><stop offset=".45" stop-color="#8E4A42"/><stop offset="1" stop-color="#38302E"/></linearGradient>
<linearGradient id="met" gradientUnits="userSpaceOnUse" x1="0" y1="530" x2="0" y2="935"><stop offset="0" stop-color="#3A2220"/><stop offset=".5" stop-color="#1A1615"/><stop offset="1" stop-color="#0E0F0E"/></linearGradient>
<linearGradient id="stl" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#2A2322"/><stop offset=".28" stop-color="#8F7A76"/><stop offset=".5" stop-color="#4A3D3B"/><stop offset="1" stop-color="#1B1716"/></linearGradient>
<linearGradient id="oilg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#D08A2C"/><stop offset="1" stop-color="#5A3510"/></linearGradient>
<linearGradient id="fld" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#C98A3A"/><stop offset="1" stop-color="#6A3F14"/></linearGradient>
<radialGradient id="sun"><stop offset="0" stop-color="#FFE3B0"/><stop offset=".22" stop-color="#FFB45E"/><stop offset=".55" stop-color="#C2602A" stop-opacity=".45"/><stop offset="1" stop-color="#7A2E14" stop-opacity="0"/></radialGradient>
<radialGradient id="tail"><stop offset="0" stop-color="#FF6A5A"/><stop offset=".3" stop-color="#FF3B2F" stop-opacity=".7"/><stop offset="1" stop-color="#FF3B2F" stop-opacity="0"/></radialGradient>
<radialGradient id="haz"><stop offset="0" stop-color="#FFE0A0"/><stop offset=".25" stop-color="#FFAE1A" stop-opacity=".8"/><stop offset="1" stop-color="#FFAE1A" stop-opacity="0"/></radialGradient>
<radialGradient id="warm"><stop offset="0" stop-color="#FFE9BE"/><stop offset=".3" stop-color="#FFC46B" stop-opacity=".55"/><stop offset="1" stop-color="#FFC46B" stop-opacity="0"/></radialGradient>
<linearGradient id="cab" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#E9A55A"/><stop offset="1" stop-color="#7A4A22"/></linearGradient>
<linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="win" maskUnits="userSpaceOnUse" x="-400" y="520" width="1880" height="430"><rect x="-400" y="520" width="1880" height="430" fill="url(#fade)"/></mask>
<filter id="b20" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="16"/></filter>
<clipPath id="gl"><path d="{GLASS}"/></clipPath></defs>"""
R = 'fill="url(#met)" stroke="url(#rim)" stroke-width="3"'

# hook: the road home
road = "".join(f'<path class="dash" id="rd{i}" fill="#C9CFCB"/>' for i in range(9))
ROAD = f"""<g mask="url(#win)"><path d="M530 582H550L1180 960H-100Z" fill="#111413"/><path d="M530 582L-100 960M550 582L1180 960" stroke="#4A524E" stroke-width="3"/>{road}
<path d="M-400 582C-200 560 120 576 300 566C420 560 480 578 600 572C760 562 900 574 1480 560V584H-400Z" fill="#0F1311"/></g>
<circle id="hm-g" cx="606" cy="566" r="62" fill="url(#warm)" opacity=".8"/><path d="M586 574V558L606 543L626 558V574Z" fill="#171B19"/><rect x="600" y="558" width="11" height="11" fill="#FFE2A8"/>"""

# oil: four cylinders in line, cut open
CYL = [195, 425, 655, 885]
eng = '<path d="M80 860H1000V896C1000 914 988 926 970 926H110C92 926 80 914 80 896Z" ' + R + '/><rect id="oilp" x="90" y="893" width="900" height="24" rx="10" fill="url(#oilg)"/>'
for i, x in enumerate(CYL):
    eng += (f'<path d="M{x-86} 548H{x-66}V770H{x-86}ZM{x+66} 548H{x+86}V770H{x+66}Z" {R}/>'
            f'<circle cx="{x}" cy="826" r="50" fill="#131110" stroke="#4A3734" stroke-width="3"/><path id="rod{i}" fill="none" stroke="url(#stl)" stroke-width="20" stroke-linecap="round"/><circle id="pin{i}" r="13" fill="#6B5753" stroke="#1B1716" stroke-width="4"/>'
            f'<g id="pis{i}"><rect x="{x-62}" y="0" width="124" height="82" rx="8" fill="url(#stl)"/><path d="M{x-62} 17H{x+62}M{x-62} 31H{x+62}" stroke="#171312" stroke-width="5"/><path id="hot{i}" d="M{x-62} 8V76M{x+62} 8V76" stroke="#FFB27A" stroke-width="5" stroke-linecap="round" opacity="0"/><circle cx="{x}" cy="58" r="10" fill="#1B1716"/></g>')
ENG = f'<g>{eng}</g><path id="fall" d="{DROP}" fill="{RED}" transform="translate(644 421)" opacity="0"/>'

# temperature: the climb to Kandy
def gy(x): return 905 - 0.235 * x
def veh(x, inner, w): return f'<g transform="translate({x} {gy(x):.1f}) rotate(-13.2)">{inner}</g>'
def wh(x, r): return f'<circle cx="{x}" cy="{-r+2}" r="{r}" fill="#080909" stroke="#5A4A44" stroke-width="2.5"/>'
VS = 'fill="#151413" stroke="#7E665C" stroke-width="2.5" stroke-linejoin="round"'
bus = f'<path d="M0 -12V-84Q0 -92 8 -92H176Q190 -92 192 -78L196 -12Z" {VS}/><path d="M12 -78H176V-50H12Z" fill="#2E2520"/><path d="M40 -78V-50M70 -78V-50M100 -78V-50M130 -78V-50" stroke="#151413" stroke-width="5"/>{wh(40,16)}{wh(156,16)}<circle cx="0" cy="-30" r="24" fill="url(#tail)"/>'
tuk = f'<path d="M0 -10V-52Q2 -76 26 -76H70Q80 -76 84 -62L96 -34L104 -10Z" {VS}/><path d="M16 -64H40V-36H16ZM50 -64H72L82 -38H50Z" fill="#2E2520"/>{wh(20,11)}{wh(88,11)}<circle cx="0" cy="-24" r="20" fill="url(#tail)"/>'
def carv(c): return f'<g transform="scale(.112) translate(-160 -470)"><path d="{BODY}" fill="#151413" stroke="{c}" stroke-width="24" stroke-linejoin="round"/><path d="{GLASS}" fill="#3A2C25"/></g>{wh(25,12)}{wh(119,12)}<circle cx="0" cy="-20" r="22" fill="url(#tail)"/>'
HILL = f"""<circle id="sunn" cx="830" cy="650" r="250" fill="url(#sun)"/><g mask="url(#win)">
<path d="M-400 760C-100 700 100 720 300 680C480 640 700 690 900 610C1060 560 1200 590 1480 540V960H-400Z" fill="#1A1210"/>
<path d="M-400 {gy(-400)+14:.0f}L1480 {gy(1480)+14:.0f}V960H-400Z" fill="#0D0C0B"/><path d="M-400 {gy(-400):.0f}L1480 {gy(1480):.0f}" stroke="#6B5148" stroke-width="3"/></g>
<g id="jam">{veh(60, tuk, 104)}{veh(200, bus, 196)}{veh(645, tuk, 104)}{veh(790, carv('#7E665C'), 150)}</g>
<g id="ours">{veh(445, carv('#FFD9C4'), 150)}<circle id="hz1" cx="446" cy="775" r="38" fill="url(#haz)" opacity="0"/><circle id="hz2" cx="592" cy="742" r="38" fill="url(#haz)" opacity="0"/></g>"""
fins = "".join(f'<path d="M{120+30*i} 880V950" stroke="#4A3734" stroke-width="4"/>' for i in range(29))
CAP = f"""<g mask="url(#win)">{fins}</g><rect x="90" y="800" width="900" height="80" rx="18" {R}/><path d="M462 800V742H618V800Z" {R}/>
<g id="stm" filter="url(#b20)">{''.join(f'<ellipse class="st" id="st{i}" cx="{540+(-1)**i*(120+12*(i%3))}" cy="728" rx="34" ry="22" fill="#EBD8D2" opacity="0"/>' for i in range(10))}</g>
<g id="cap"><path d="M390 742V706Q390 690 406 690H674Q690 690 690 706V742Z" {R}/><path d="M440 690V668Q440 654 454 654H626Q640 654 640 668V690Z" {R}/>
{''.join(f'<path d="M{412+32*i} 700V734" stroke="#1A1110" stroke-width="5"/>' for i in range(9))}</g>"""

# brakes: the lever, the fluid, the family
LEV = f"""<path d="M90 905H990" stroke="#3A322F" stroke-width="3"/><path d="M150 905L190 800H330L370 905Z" {R}/>
<g id="lever"><path d="M246 822H640" stroke="#120F0E" stroke-width="46" stroke-linecap="round"/><path d="M250 822H640" stroke="url(#stl2)" stroke-width="36" stroke-linecap="round"/>
<path d="M560 822H850" stroke="#2A2120" stroke-width="66" stroke-linecap="round"/><path d="M560 797H852" stroke="#C9776A" stroke-width="3" stroke-linecap="round" opacity=".8"/><path d="{' '.join(f'M{600+34*i} 806V838' for i in range(7))}" stroke="#120F0E" stroke-width="6" stroke-linecap="round"/><circle cx="880" cy="822" r="13" fill="#8F7A76"/></g>
<circle cx="260" cy="832" r="20" fill="#3A302E" stroke="#8E6A62" stroke-width="3"/>"""
RES = f"""<path d="M470 566H610V600H470Z" {R}/><clipPath id="rc"><path d="M392 600H688Q712 600 712 624V888Q712 912 688 912H392Q368 912 368 888V624Q368 600 392 600Z"/></clipPath>
<g clip-path="url(#rc)"><rect x="368" y="600" width="344" height="312" fill="#1B1514"/><g id="flu"><path d="M100 0q43 -12 86 0t86 0t86 0t86 0t86 0t86 0t86 0t86 0t86 0V400H100Z" fill="url(#fld)"/></g></g>
<path d="M392 600H688Q712 600 712 624V888Q712 912 688 912H392Q368 912 368 888V624Q368 600 392 600Z" fill="none" stroke="url(#rim)" stroke-width="4"/>
<path d="M368 664H430M368 800H430" stroke="#F2E6E2" stroke-width="4"/><text x="344" y="673" text-anchor="end" class="mk">MAX</text><text x="344" y="809" text-anchor="end" class="mk">MIN</text>"""
def head(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1A110B"/><path d="M{x-r*1.9} {y+r*3.4}Q{x-r*1.8} {y+r*1.15} {x} {y+r*1.15}Q{x+r*1.8} {y+r*1.15} {x+r*1.9} {y+r*3.4}Z" fill="#1A110B"/>'
FAM = f"""<ellipse cx="540" cy="908" rx="470" ry="12" fill="#000"/><path d="M60 905H1020" stroke="#3A322F" stroke-width="3"/><g transform="translate(540 905) scale(.62) translate(-842 -548)">
<path d="{BODY}" fill="#171312" stroke="#A98478" stroke-width="5" stroke-linejoin="round"/><path d="{GLASS}" fill="url(#cab)"/>
<g clip-path="url(#gl)">{head(925,206,21)}{head(1030,212,19)}{head(690,218,14)}{head(765,212,17)}</g><path d="{GLASS}" fill="none" stroke="#A98478" stroke-width="4"/>
<path d="M560 262V404M850 255V404M1092 258V404" stroke="#4A3B36" stroke-width="3" fill="none"/>
{''.join(f'<circle cx="{x}" cy="470" r="76" fill="#0B0B0B" stroke="#6E5A54" stroke-width="5"/><circle cx="{x}" cy="470" r="42" fill="#1B1716" stroke="#8E746C" stroke-width="4"/>' for x in (380,1220))}</g>"""

# battery: alternator, cable, cells, and what is using the power
cells = "".join(f'<rect class="cell" id="ce{i}" x="{566+66*i}" y="650" width="52" height="128" rx="5" fill="#FF6A5A"/>' for i in range(6))
SNOW = "".join(f'<path d="M0 0V-30M0 -20L-8 -28M0 -20L8 -28" transform="rotate({60*a})"/>' for a in range(6))
BAT = f"""<g id="belt"><circle cx="250" cy="650" r="105" fill="none" stroke="#120F0E" stroke-width="0"/><path id="bl" d="M145 650A105 105 0 0 1 355 650L318 846A68 68 0 0 1 182 846Z" fill="none" stroke="#5A4640" stroke-width="12"/><path id="bl2" d="M145 650A105 105 0 0 1 355 650L318 846A68 68 0 0 1 182 846Z" fill="none" stroke="#B98A7E" stroke-width="4" stroke-dasharray="14 18"/></g>
<g id="pu1"><circle cx="250" cy="650" r="92" {R}/>{''.join(f'<path d="M250 622V582" transform="rotate({60*a} 250 650)" stroke="#8E5A50" stroke-width="10" stroke-linecap="round"/>' for a in range(6))}<circle cx="250" cy="650" r="20" fill="#8F7A76"/></g>
<g id="pu2"><circle cx="250" cy="846" r="58" {R}/><path d="M250 806V886M210 846H290" stroke="#6B453D" stroke-width="9" stroke-linecap="round"/><circle cx="250" cy="846" r="14" fill="#8F7A76"/></g>
<path d="M356 714H470V714H540" fill="none" stroke="#3A2A27" stroke-width="12" stroke-linecap="round"/><path id="cur" d="M356 714H540" fill="none" stroke="#FFC08A" stroke-width="5" stroke-dasharray="16 14"/>
<path d="M600 596H660V624H600ZM872 596H932V624H872Z" {R}/><rect x="544" y="622" width="430" height="184" rx="14" {R}/>{cells}
<g stroke="#D9A79C" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M640 806V846M759 806V846M878 806V846" stroke="#5A4640"/>
<g id="ac"><g transform="translate(640 890)">{SNOW}</g></g>
<g transform="translate(759 890)"><path d="M-4 -24A24 24 0 0 0 -4 24Q12 24 12 0T-4 -24M24 -16L42 -20M24 0H42M24 16L42 20"/></g>
<g transform="translate(878 890)"><path d="M-34 -14H34V26H-34ZM-22 -14L12 -30"/><circle cx="-14" cy="6" r="9"/><path d="M8 0H24M8 12H24"/></g></g>"""
STL2 = '<linearGradient id="stl2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="804" y2="840"><stop offset="0" stop-color="#B08A82"/><stop offset=".4" stop-color="#5A4A47"/><stop offset="1" stop-color="#1B1716"/></linearGradient>'
ARTS = {"road": ROAD, "engine": ENG, "hill": HILL, "cap": CAP, "lev": STL2 + LEV, "res": RES, "fam": FAM, "bat": BAT}
arts = "".join(f'<g class="art" id="a-{k}" opacity="0">{v}</g>' for k, v in ARTS.items())

# ------------------------------------------------ words: (in, out, size, lines); *x* is bright; each line may have its own cue
def C(t0, t1, size, *lines): return (t0, t1, size, [(l if isinstance(l, tuple) else (l, t0)) for l in lines])
CARDS = [
 C(0, L("hook",2)-.12, 76, "If *this light* comes on,", ("*don’t try to make it home.*", L("hook",1))),
 C(L("hook",2), L("oil",0)-.15, 70, "Most of us do.", ("*“Only ten more minutes.”*", L("hook",3,2))),
 C(L("oil",0), L("oil",1)-.1, 84, "This is your", "*oil pressure.*"),
 C(L("oil",1), L("oil",3)-.12, 62, "Without it,", ("metal grinds on metal.", L("oil",1,2)), ("*Ruined in minutes.*", L("oil",2,4))),
 C(L("oil",3), S("temp")+.1, 62, "*Pull over,* somewhere safe.", ("*Switch off.*", L("oil",4)), ("*Call for help.*", L("oil",5))),
 C(L("temp",0), L("temp",3)-.12, 70, "The climb *to Kandy.*", ("Hot. Bumper to bumper.", L("temp",1))),
 C(L("temp",3), L("temp",5)-.12, 76, "And *this one* turns red.", ("*Overheating.*", L("temp",4,3))),
 C(L("temp",5), L("temp",6)-.1, 62, "*Stop.*", ("*Switch off.*", L("temp",5,1)), ("*Let it cool.*", L("temp",5,3))),
 C(L("temp",6,2), S("brake")+.1, 70, "*Never* open the radiator cap", ("while it’s hot.", L("temp",6,7))),
 C(L("brake",0), L("brake",1)-.1, 84, "This one is", "*your brakes.*"),
 C(L("brake",1), L("brake",3)-.12, 76, "First, *the handbrake.*", ("We’ve all done it.", L("brake",2))),
 C(L("brake",3), L("brake",5)-.12, 92, "Still on?", ("*Then don’t drive.*", L("brake",4))),
 C(L("brake",5), L("brake",6)-.1, 76, "Your *brake fluid*", "could be low."),
 C(L("brake",6), S("batt")+.1, 66, "Not a chance you take", ("*with your family in the car.*", L("brake",6,8))),
 C(L("batt",0), L("batt",1)-.1, 84, "The *battery* light", ("fools everyone.", L("batt",0,3))),
 C(L("batt",1), L("batt",2)-.1, 66, "It doesn’t always mean", "*you need a new battery.*"),
 C(L("batt",2), L("batt",4)-.12, 66, "It isn’t *being charged.*", ("You’re running on *what’s left.*", L("batt",3))),
 C(L("batt",4), S("eng")+.1, 66, "*Turn off the AC.*", ("Go straight *to a garage.*", L("batt",5))),
 C(L("eng",0), L("eng",2)-.12, 70, "And the *amber* one", ("we all learn to ignore.", L("eng",1,2))),
 C(L("eng",2), L("eng",3)-.12, 72, "*Steady?*", ("Book a check soon.", L("eng",2,3))),
 C(L("eng",3), S("close")+.1, 72, "*Flashing?*", ("Slow down. *Check it now.*", L("eng",3,3))),
 C(L("close",0), L("close",1)-.1, 70, "You don’t need to be", "*a mechanic.*"),
 C(L("close",1), E("close",2)+.45, 66, "You just need to know", ("*what your car is telling you.*", L("close",2))),
]
cards, cjs = "", ""
for i, (a, b, size, lines) in enumerate(CARDS):
    cards += f'<div class="card" id="c{i}" style="font-size:{size}px">' + "".join(f'<div class="ln" id="c{i}-{j}">{re.sub(r"[*]([^*]+)[*]", r"<b>\1</b>", l[0])}</div>' for j, l in enumerate(lines)) + "</div>"
    for j, (_, t) in enumerate(lines):
        if t <= 0: cjs += f'tl.set("#c{i}-{j}",{{opacity:1}},0);'
        else: cjs += f'tl.fromTo("#c{i}-{j}",{{opacity:0,y:22}},{{opacity:1,y:0,duration:.42,ease:"power3.out"}},{max(t-.06,0):.3f});'
    cjs += f'tl.to("#c{i}",{{opacity:0,duration:.14,ease:"none"}},{b-.15:.3f});'

# ------------------------------------------------ the end: signs become the gauge
SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', open(f"{P}/assets/logo/motorpal-logo-dark.svg").read()); assert len(SEG) == 4
k_ = 900 / 1360; GX, GY = 118 + (40 + 256 * .625) * k_, 470 + (40 + 282 * .625) * k_; BIG = 2.5; CXY = (540, 610)
seg = "".join(f'<path id="sg{i}" d="{d}" fill="{RED}" opacity="0"/>' for i, d in enumerate(SEG))
LOGO = f"""<div id="logo"><svg viewBox="0 0 1360 400" width="900" height="{400*k_:.1f}" style="overflow:visible"><defs><clipPath id="ncl"><rect id="ncr" x="392" y="0" width="0" height="400"/></clipPath></defs>
<g transform="translate(40 40) scale(.625)">{seg}<path id="ndl" d="M256 282L352 232" stroke="{AMB}" stroke-width="28" stroke-linecap="round" opacity="0"/><circle id="hub" cx="256" cy="282" r="30" fill="{AMB}" opacity="0"/></g>
<g clip-path="url(#ncl)"><text x="410" y="262" font-family="Plus Jakarta Sans" font-weight="700" font-size="190" letter-spacing="-7.6"><tspan fill="#fff">Motor</tspan><tspan fill="{MINT}">Pal</tspan></text></g></svg></div>
<svg id="pl" viewBox="0 0 900 80" width="900" height="80"><path id="plp" d="M0 40H380L404 40L420 8L442 72L462 22L478 40H900" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>
<div id="tagl">{''.join(f'<span id="tw{i}">{w}</span>' for i, w in enumerate(['Know','your','vehicle','better.']))}</div>"""

# ------------------------------------------------ direction
J = []; j = J.append
KEYS = ["oil", "temp", "brake", "batt", "eng"]
def lit(k, t, room=True):
    j(f'tl.set("#l-{k}",{{opacity:.55}},{t:.3f});tl.set("#l-{k}",{{opacity:.15}},{t+.07:.3f});tl.to("#l-{k}",{{opacity:1,duration:.16,ease:"power2.out"}},{t+.12:.3f});')
    j(f'tl.fromTo("#b-{k}",{{scale:1.1}},{{scale:1,duration:.7,ease:"power3.out",immediateRender:false}},{t+.1:.3f});')
    if room: j(f'tl.to("#room-{"a" if k=="eng" else "r"}",{{opacity:1,duration:.3,ease:"power2.out"}},{t+.1:.3f});')
def dim(k, t, d=.5): j(f'tl.to("#l-{k}",{{opacity:0,duration:{d}}},{t:.3f});tl.to("#room-{"a" if k=="eng" else "r"}",{{opacity:0,duration:{d}}},{t:.3f});')
def art(k, t, d=.6, y=60, x=0): j(f'tl.fromTo("#a-{k}",{{opacity:0,y:{y},x:{x}}},{{opacity:1,y:0,x:0,duration:{d},ease:"power3.out"}},{t:.3f});')
def gone(k, t, d=.35, y=0, x=0): j(f'tl.to("#a-{k}",{{opacity:0,y:{y},x:{x},duration:{d},ease:"power2.in"}},{t:.3f});')
def truck(a, b, t):   # the camera trucks right: old sign leaves left, the next comes in unlit from the right
    dim(a, t - .1, .4)
    j(f'tl.to("#s-{a}",{{x:-1000,duration:1.0,ease:"power3.inOut"}},{t:.3f});tl.fromTo("#s-{b}",{{x:1000,opacity:1}},{{x:0,opacity:1,duration:1.0,ease:"power3.inOut"}},{t:.3f});')
for k in KEYS[1:]: j(f'tl.set("#s-{k}",{{x:1000,opacity:0,scale:1.3,y:-215}},0);')
# hook
j('tl.set("#s-oil",{scale:2.7,y:-20},0);tl.set("#l-oil",{opacity:1},0);tl.set("#room-r",{opacity:1,y:-20,scale:1.5},0);')
j(f'tl.fromTo("#b-oil",{{scale:.97}},{{scale:1.03,duration:1.7,ease:"sine.inOut",yoyo:true,repeat:1}},0);')
h = L("hook", 2) - .35
j(f'tl.to("#s-oil",{{scale:1.3,y:-215,duration:1.3,ease:"power3.inOut"}},{h:.3f});tl.to("#room-r",{{y:-215,scale:1,duration:1.3,ease:"power3.inOut"}},{h:.3f});')
art("road", h + .5, .8, 40)
j(f'const rd={{p:0}};tl.to(rd,{{p:{(S("oil")+.6-h)*1.1:.2f},duration:{S("oil")+.6-h:.3f},ease:"none",onUpdate:roadDraw}},{h:.3f});')
# oil
o = S("oil"); gone("road", o - .1, .4)
j(f'tl.set("#fall",{{opacity:1}},{o+.05:.3f});tl.fromTo("#fall",{{attr:{{transform:"translate(644 421)"}}}},{{attr:{{transform:"translate(644 900)"}},duration:.62,ease:"power2.in"}},{o+.05:.3f});tl.set("#fall",{{opacity:0}},{o+.67:.3f});')
art("engine", o + .1, .6, 70)
r0, r1 = o, L("oil", 4)
j(f'const cr={{a:.6}};tl.to(cr,{{a:{.6+6.9*(r1-r0):.2f},duration:{r1-r0:.3f},ease:"none",onUpdate:engDraw}},{r0:.3f});tl.to(cr,{{a:{.6+6.9*(r1-r0)+4.8:.2f},duration:1.4,ease:"power2.out",onUpdate:engDraw}},{r1:.3f});')
j(f'tl.to("#oilp",{{attr:{{y:911,height:6}},duration:{L("oil",2)-L("oil",1):.3f},ease:"power1.inOut"}},{L("oil",1):.3f});')
g = L("oil", 1, 3); j(f'tl.to("[id^=hot]",{{opacity:.95,duration:.35,stagger:.08}},{g:.3f});tl.to("[id^=hot]",{{opacity:0,duration:1.6}},{r1+.2:.3f});')
j(f'tl.to("#a-engine",{{x:2.5,duration:.05,ease:"none",yoyo:true,repeat:{int((r1-g)/.05)//2*2+1}}},{g:.3f});')
# temperature
t = S("temp"); gone("engine", t, .5, 0, -260); truck("oil", "temp", t); art("hill", t + .3, .9, 0, 260)
j(f'tl.to("#jam",{{x:26,y:-6,duration:{L("temp",6)-t-.3:.3f},ease:"none"}},{t+.3:.3f});tl.to("#ours",{{x:16,y:-3.8,duration:{L("temp",5)-t-.3:.3f},ease:"none"}},{t+.3:.3f});')
tr = L("temp", 3, 3); lit("temp", tr); j(f'tl.to("#sunn",{{opacity:.35,duration:.6}},{tr:.3f});')
j(f'tl.to("#ours",{{x:22,y:14,duration:.9,ease:"power2.out"}},{L("temp",5):.3f});')
hz = L("temp", 5, 1)
for q in range(4): j(f'tl.to(["#hz1","#hz2"],{{opacity:1,duration:.08}},{hz+.62*q:.3f});tl.to(["#hz1","#hz2"],{{opacity:0,duration:.12}},{hz+.62*q+.31:.3f});')
c = L("temp", 6) - .1; gone("hill", c, .35, -40); art("cap", c + .3, .6, 60)
for i in range(10):
    s0 = L("temp", 6, 2) - .1 + .3 * i; sx = (-1) ** i
    j(f'tl.fromTo("#st{i}",{{opacity:0,x:0,y:0,scale:.6,transformOrigin:"50% 50%"}},{{x:{sx*(60+14*(i%4))},y:-120,scale:2.1,duration:1.5,ease:"power1.out"}},{s0:.3f});tl.to("#st{i}",{{opacity:.5,duration:.25}},{s0:.3f});tl.to("#st{i}",{{opacity:0,duration:1.0}},{s0+.4:.3f});')
j(f'tl.to("#cap",{{y:-3,rotation:.5,transformOrigin:"50% 100%",duration:.06,ease:"none",yoyo:true,repeat:51}},{L("temp",6,2):.3f});')
# brakes
t = S("brake"); gone("cap", t, .5, 0, -260); truck("temp", "brake", t); art("lev", t + .3, .8, 0, 260)
j(f'tl.set("#lever",{{rotation:-18,svgOrigin:"260 832"}},0);'); lit("brake", L("brake", 0) - .1)
j(f'tl.to("#lever",{{rotation:-21,duration:.35,ease:"power1.inOut"}},{L("brake",1)+.3:.3f});tl.to("#lever",{{rotation:0,duration:.7,ease:"back.out(1.3)"}},{L("brake",1,3)+.05:.3f});')
q = L("brake", 3) - .1; j(f'tl.to("#s-brake",{{scale:1.5,duration:.5,ease:"power3.out"}},{q:.3f});tl.to("#s-brake",{{scale:1.3,duration:.8,ease:"power2.inOut"}},{L("brake",4)+.9:.3f});tl.to("#a-lev",{{opacity:.35,duration:.4}},{q:.3f});')
f = L("brake", 5) - .3; gone("lev", f - .25, .3); art("res", f, .6, 50)
j(f'tl.fromTo("#flu",{{y:690}},{{y:846,duration:1.5,ease:"power2.inOut"}},{f+.2:.3f});tl.fromTo("#flu",{{x:0}},{{x:172,duration:{L("brake",6)-f+.4:.3f},ease:"none"}},{f:.3f});')
f = L("brake", 6) - .1; gone("res", f - .1, .3, -40); art("fam", f + .15, .8, 40)
# battery
t = S("batt"); gone("fam", t, .5, 0, -260); truck("brake", "batt", t); art("bat", t + .3, .8, 0, 260); lit("batt", L("batt", 0, 1))
stop = L("batt", 2, 4); run = stop - t
for p_, x_, y_, n in (("pu1", 250, 650, 200), ("pu2", 250, 846, 320)):
    j(f'tl.to("#{p_}",{{rotation:{n*run:.0f},svgOrigin:"{x_} {y_}",duration:{run:.3f},ease:"none"}},{t:.3f});tl.to("#{p_}",{{rotation:{n*run+n*.6:.0f},svgOrigin:"{x_} {y_}",duration:1.2,ease:"power2.out"}},{stop:.3f});')
j(f'tl.fromTo("#bl2",{{strokeDashoffset:0}},{{strokeDashoffset:{-320*run:.0f},duration:{run:.3f},ease:"none"}},{t:.3f});tl.to("#bl2",{{strokeDashoffset:{-320*run-192:.0f},duration:1.2,ease:"power2.out"}},{stop:.3f});')
j(f'tl.fromTo("#cur",{{strokeDashoffset:0}},{{strokeDashoffset:{-90*run:.0f},duration:{run:.3f},ease:"none"}},{t:.3f});tl.to("#cur",{{opacity:0,duration:.4}},{stop:.3f});')
for n, i in enumerate((5, 4, 3, 2)): j(f'tl.to("#ce{i}",{{opacity:.1,duration:.25}},{stop+.55+.62*n:.3f});')
j(f'tl.to("#ac",{{opacity:.18,duration:.25}},{L("batt",4,3):.3f});')
# check engine: the sign acts alone
t = S("eng"); gone("bat", t, .5, 0, -260)
j(f'tl.set("#s-eng",{{scale:2.5,y:0}},{t-.05:.3f});tl.set("#room-a",{{y:0,scale:1.4}},0);'); truck("batt", "eng", t); lit("eng", L("eng", 0, 2))
j(f'tl.to("#l-eng",{{opacity:.3,duration:1.0}},{L("eng",1,3):.3f});tl.to("#room-a",{{opacity:.25,duration:1.0}},{L("eng",1,3):.3f});')
s_ = L("eng", 2, 2) - .1; j(f'tl.to(["#l-eng","#room-a"],{{opacity:1,duration:.25}},{s_:.3f});tl.to("#s-eng",{{scale:2.7,duration:{S("close")-s_-.1:.3f},ease:"sine.inOut"}},{s_:.3f});')
FL = []; f = L("eng", 3, 2) - .1
while f < S("close") - .5: FL.append(f); j(f'tl.to(["#l-eng","#room-a"],{{opacity:.06,duration:.1}},{f:.3f});tl.to(["#l-eng","#room-a"],{{opacity:1,duration:.1}},{f+.36:.3f});'); f += .72
# close: all five together
t = S("close"); POS = [164, 352, 540, 728, 916]
j(f'tl.to("#s-eng",{{scale:.74,x:{POS[4]-540},duration:1.1,ease:"power3.inOut"}},{t:.3f});tl.to("#room-a",{{opacity:.35,x:300,scale:1,duration:1.1}},{t:.3f});tl.set("#room-r",{{y:0,x:-150}},{t:.3f});tl.to("#room-r",{{opacity:.75,duration:.9}},{t+.3:.3f});')
for i, k in enumerate(KEYS[:4]):
    j(f'tl.set("#s-{k}",{{x:{POS[i]-540-500},y:0,scale:.74,opacity:0}},{t:.3f});tl.set("#l-{k}",{{opacity:1}},{t:.3f});tl.to("#s-{k}",{{x:{POS[i]-540},opacity:1,duration:1.0,ease:"power3.out"}},{t+.25+.07*(3-i):.3f});')
for i, k in enumerate(KEYS): j(f'tl.to("#b-{k}",{{scale:1.12,duration:.3,ease:"sine.inOut",yoyo:true,repeat:1}},{L("close",2)+.16*i:.3f});')
# the logo: big gauge first, then the name
g0 = S("tag") + .1; nm = L("tag", 0); sc = k_ * .625 * BIG
MID = [math.radians(a) for a in (167, 236.5, 306, 375.5)]
j(f'tl.set("#logo",{{transformOrigin:"{GX-118:.2f}px {GY-470:.2f}px",x:{CXY[0]-GX:.2f},y:{CXY[1]-GY:.2f},scale:{BIG}}},0);tl.to(["#room-r","#room-a"],{{opacity:0,duration:.9}},{g0+.3:.3f});tl.to("#rail",{{opacity:0,duration:.4}},{t:.3f});')
for i, k in enumerate(KEYS):
    dx, dy = (152 * sc * math.cos(MID[i]), 152 * sc * math.sin(MID[i])) if i < 4 else (48 * sc, -25 * sc)
    a = g0 + .06 * i
    j(f'tl.to("#s-{k}",{{x:{CXY[0]-540+dx:.1f},y:{CXY[1]-600+dy:.1f},scale:.36,duration:.75,ease:"power3.inOut"}},{a:.3f});tl.to("#s-{k}",{{opacity:0,duration:.2}},{a+.62:.3f});')
    tgt = f'"#sg{i}"' if i < 4 else '["#ndl","#hub"]'
    j(f'tl.to({tgt},{{opacity:1,duration:.2}},{a+.58:.3f});')
j(f'tl.to("[id^=sg]",{{attr:{{fill:"{MINT}"}},duration:.45,stagger:.06}},{g0+1.0:.3f});tl.to("#ndl",{{attr:{{stroke:"#FFFFFF"}},duration:.45}},{g0+1.15:.3f});tl.to("#hub",{{attr:{{fill:"#FFFFFF"}},duration:.45}},{g0+1.15:.3f});')
j(f'tl.fromTo("#ndl",{{rotation:0,svgOrigin:"256 282"}},{{rotation:-150,duration:.4,ease:"power2.inOut",immediateRender:false}},{g0+.98:.3f});tl.to("#ndl",{{rotation:0,duration:.75,ease:"back.out(1.5)"}},{g0+1.38:.3f});')
j(f'tl.to("#logo",{{x:0,y:0,scale:1,duration:.9,ease:"power3.inOut"}},{nm-.55:.3f});tl.to("#ncr",{{attr:{{width:1000}},duration:.9,ease:"expo.out"}},{nm+.02:.3f});')
j(f'tl.to("#plp",{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},{nm+.55:.3f});')
for i in range(4): j(f'tl.fromTo("#tw{i}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},{L("tag",1,i)-.05:.3f});')
# strip of five
j(f'tl.to("#man",{{opacity:1,duration:.4}},{L("close",0)+.6:.3f});tl.to("#man",{{opacity:0,duration:.2}},{S("tag")-.05:.3f});')
j(f'tl.to("#rail",{{opacity:1,duration:.5}},{L("oil",0):.3f});')
for i, k in enumerate(KEYS):
    on = [L("oil",0), L("temp",3,3)+.1, L("brake",0), L("batt",0,1)+.1, L("eng",0,2)+.1][i]
    j(f'tl.to("#ra-{k}",{{color:"{COL[k]}",duration:.3}},{on:.3f});')
    if i < 4: j(f'tl.to("#ra-{k}",{{color:"{"#7A2B25"}",duration:.5}},{S(KEYS[i+1]):.3f});')

HELP = f"""const $=s=>document.querySelector(s);const CX={CYL};
function engDraw(){{for(let i=0;i<4;i++){{const a=cr.a+[0,Math.PI,Math.PI,0][i],px=CX[i]+30*Math.sin(a),py=826-30*Math.cos(a),d=px-CX[i],y=py-Math.sqrt(135*135-d*d);
$("#pis"+i).setAttribute("transform",`translate(0 ${{(y-58).toFixed(2)}})`);$("#rod"+i).setAttribute("d",`M${{CX[i]}} ${{y.toFixed(2)}}L${{px.toFixed(2)}} ${{py.toFixed(2)}}`);$("#pin"+i).setAttribute("cx",px.toFixed(2));$("#pin"+i).setAttribute("cy",py.toFixed(2));}}}}
function roadDraw(){{for(let i=0;i<9;i++){{const u=((i+rd.p*2)%9)/9,z=x=>582+378*Math.pow(x,2.6),y0=z(u),y1=z(Math.min(1.2,u+.055)),w=y=>1.2+(y-582)*.026;
$("#rd"+i).setAttribute("d",`M${{540-w(y0)}} ${{y0}}H${{540+w(y0)}}L${{540+w(y1)}} ${{y1}}H${{540-w(y1)}}Z`);}}}}
"""
body = J[:]
src = "\n".join(J).replace("const rd={p:0};", "").replace("const cr={a:.6};", "")
film = f"""<template><style>{FONTS}
#root{{position:absolute;inset:0;width:{W}px;height:{H}px;overflow:hidden;background:{OBS};font-family:'Plus Jakarta Sans',sans-serif}}
#stage{{position:absolute;left:0;top:130px;width:{W}px;height:{H}px}}
.room{{position:absolute;left:-560px;top:-500px;width:2200px;height:2200px;opacity:0}}
#room-r{{background:radial-gradient(circle,rgba(255,59,47,.30) 0,rgba(200,40,32,.15) 16%,rgba(120,24,20,.06) 34%,rgba(10,10,10,0) 55%)}}
#room-a{{background:radial-gradient(circle,rgba(255,174,26,.26) 0,rgba(200,130,20,.12) 16%,rgba(110,70,14,.05) 34%,rgba(10,10,10,0) 55%)}}
.sign{{position:absolute;left:440px;top:500px;width:200px;height:200px}}.br,.br>div,.lit>div{{position:absolute;inset:0}}.sign svg{{width:200px;height:200px;overflow:visible;display:block}}
.off{{color:#1D211F}}.lit{{opacity:0}}.g3{{filter:blur(26px);opacity:.75}}.g2{{filter:blur(8px);opacity:.7}}.core{{opacity:.55}}.core svg{{stroke-width:3px}}
#pic{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:visible}}.mk{{font:600 30px 'JetBrains Mono';fill:#E8D6D1}}
.card{{position:absolute;left:90px;top:965px;width:900px;line-height:1.1;letter-spacing:-.03em;font-weight:600;color:#9AA39E}}.card b{{font-weight:800;color:#fff}}.ln{{opacity:0;white-space:nowrap}}
#rail{{position:absolute;left:84px;top:1198px;display:flex;gap:26px;opacity:0}}.ra{{width:44px;height:44px;color:#2A302D}}.ra svg{{width:44px;height:44px;stroke-width:12px;display:block}}
#man{{position:absolute;left:90px;top:1194px;font-size:31px;font-weight:500;color:#8A948E;opacity:0;white-space:nowrap}}
#logo{{position:absolute;left:118px;top:470px;width:900px;height:{400*k_:.1f}px}}#pl{{position:absolute;left:90px;top:735px;overflow:visible}}
#tagl{{position:absolute;left:0;top:845px;width:{W}px;display:flex;justify-content:center;gap:17px;font-weight:700;font-size:68px;letter-spacing:-.02em;color:#fff}}#tw3{{color:#00C47F}}#tagl span{{opacity:0}}
</style>
<div id="root" data-composition-id="film" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap><div id="stage">
<div class="room" id="room-r"></div><div class="room" id="room-a"></div>
<svg id="pic" viewBox="0 0 {W} {H}">{DEFS}{arts}</svg>
{''.join(sign(k) for k in KEYS)}{LOGO}{cards}
<div id="man">Signs differ between models. Check your owner’s manual.</div>
<div id="rail">{''.join(f'<div class="ra" id="ra-{k}">{glyph(k)}</div>' for k in KEYS)}</div>
</div></div>
<script>(function(){{const tl=gsap.timeline({{paused:true}});const rd={{p:0}},cr={{a:.6}};{HELP}
engDraw();roadDraw();
{src}
{cjs}
window.__timelines["film"]=tl;}})();</script></template>"""
for f in os.listdir(f"{P}/compositions"): os.remove(f"{P}/compositions/{f}")
open(f"{P}/compositions/film.html", "w").write(film)
open(f"{P}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-composition-variables='[]'><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/><title>MotorPal | Five lights</title><script src="assets/js/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{OBS}}}
#grain{{position:absolute;inset:0;z-index:9;pointer-events:none;opacity:.06;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23n)'/></svg>")}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="film" data-composition-id="film" data-composition-src="compositions/film.html" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>
<div id="grain" data-layout-ignore></div>
<script>window.__timelines=window.__timelines||{{}};window.__timelines["main"]=gsap.timeline({{paused:true}});</script>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
</div></body></html>""")
import json; json.dump({"flash": FL}, open(f"{P}/assets/vo/cues.json", "w"))
print("total", TOTAL, "cards", len(CARDS))
