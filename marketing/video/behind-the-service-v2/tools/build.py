"""Builds the HyperFrames compositions for BEHIND THE SERVICE v2.
Run: python3 tools/build.py [--captions]
- compositions/world.html : the 3D film (Three.js) plus labels that follow parts of the car
- compositions/oNN.html   : one overlay per scene (titles, takeaways, lists, panels)
- compositions/captions.html, compositions/rail.html, index.html
All times come from the voice-over (tools/timing.py)."""
import os, re, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import SCHED, TOTAL, VO, at, G, P, fr, TK

CAPTIONS = "--captions" in sys.argv
os.makedirs(f"{P}/compositions", exist_ok=True)
MINT, DEEP, BRIGHT, DEEP2 = "#00A86B", "#006E47", "#00C47F", "#007A51"
OBS, CARBON, HAIR, GREY, WHITE = "#0A0A0A", "#121413", "#1F2421", "#8A948E", "#FFFFFF"

FONTS = "".join(
    f"@font-face{{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]) + "".join(
    f"@font-face{{font-family:'JetBrains Mono';src:url('assets/fonts/jetbrains-mono/JetBrainsMono-{n}.ttf');font-weight:{w}}}\n"
    for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)])

ICON = {
    "chk": '<svg viewBox="0 0 18 18"><path d="M3.5 9.5l3.5 3.5 7.5-8" fill="none" stroke="#34D38B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "rep": '<svg viewBox="0 0 18 18"><path d="M3 6h10l-3-3M15 12H5l3 3" fill="none" stroke="#051B10" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "sep": f'<svg viewBox="0 0 18 18"><path d="M9 3.5v11M3.5 9h11" fill="none" stroke="{GREY}" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 2.2"/></svg>',
    "inf": "",
}
def tag(kind, text):
    return f'<span class="tg {kind}">{ICON[kind]}{text}</span>'

TAG_CSS = f"""
.tg{{display:inline-flex;align-items:center;gap:8px;font-family:'JetBrains Mono',monospace;font-weight:600;font-size:26px;letter-spacing:.06em;padding:7px 12px 7px 10px;border-radius:6px;line-height:1;white-space:nowrap}}
.tg svg{{width:21px;height:21px;flex:none}}
.tg.chk{{border:1.5px solid {MINT};color:#34D38B;background:rgba(10,10,10,.72)}}
.tg.rep{{background:{MINT};color:#051B10;border:1.5px solid {MINT}}}
.tg.sep{{border:1.5px dashed {GREY};color:#C9D1CC;background:rgba(10,10,10,.72)}}
.tg.inf{{border:1.5px solid #3a443e;color:#C9D1CC;background:rgba(10,10,10,.72)}}
"""

# ================================================================ 3D labels that follow the car
# (scene, anchor, in, out, title, kind, tag, dx, dy)   anchor: a name from the world's anchor list or "x,y,z"
s = lambda sid, si, w=None: at(sid, si, w)
L = []
def lab(sid, anchor, tin, tout, title, kind, text, dx=90, dy=-110):
    L.append(dict(sid=sid, a=anchor, i=round(SCHED[sid]["start"] + tin, 3), o=round(SCHED[sid]["start"] + tout, 3), title=title, kind=kind, text=text, dx=dx, dy=dy))
# s02 engine
lab("s02", "oil", s("s02", 1) + 0.2, s("s02", 2) - 0.2, "ENGINE OIL", "inf", "LUBRICATES · REDUCES FRICTION AND HEAT", 140, -150)
lab("s02", "1.97,0.37,0.12", s("s02", 2) + 0.4, s("s02", 3) - 0.3, "OIL + OIL FILTER", "rep", "REPLACED WHEN DUE", -120, -170)
lab("s02", "airFilter", s("s02", 3) + 0.3, s("s02", 4) - 0.2, "AIR FILTER", "chk", "INSPECTED · REPLACED IF NEEDED", 110, -150)
lab("s02", "belt", s("s02", 4) + 0.1, s("s02", 5) - 0.3, "DRIVE BELT", "chk", "CHECKED", -110, -140)
lab("s02", "1.8,0.5,-0.36", s("s02", 4, "hoses") + 0.1, s("s02", 5) - 0.3, "HOSES", "chk", "CHECKED", 120, -190)
lab("s02", "1.74,0.12,0.0", s("s02", 4, "visible leaks"), s("s02", 5) - 0.3, "VISIBLE LEAKS", "chk", "CHECKED", 120, 70)
# s03 tyres
lab("s03", "1.3,0.02,0.86", s("s03", 1) + 0.3, s("s03", 2) - 0.1, "CONTACT PATCH", "inf", "THE ONLY CONTACT WITH THE ROAD", -120, -200)
lab("s03", "1.47,0.17,0.95", s("s03", 2, "pressure") - 0.2, s("s03", 2, "tread") + 0.4, "TYRE PRESSURE", "chk", "CHECKED", 120, -120)
lab("s03", "0.95,0.64,2.6", s("s03", 2, "tread") + 0.5, s("s03", 2, "sidewalls") + 0.2, "HEALTHY TREAD", "inf", "DEEP GROOVES", -100, -140)
lab("s03", "1.75,0.64,2.6", s("s03", 2, "tread") + 0.7, s("s03", 2, "sidewalls") + 0.2, "WORN TREAD", "inf", "SHALLOW GROOVES", 100, -140)
lab("s03", "1.35,0.56,0.9", s("s03", 2, "sidewalls") + 0.5, s("s03", 3) - 0.1, "SIDEWALLS · VISIBLE DAMAGE", "chk", "CHECKED", 110, -150)
# s04 brakes
lab("s04", "1.24,0.24,0.77", s("s04", 0) + 0.3, s("s04", 1) - 0.4, "BRAKE DISC", "inf", "TURNS WITH THE WHEEL", -110, 120)
lab("s04", "1.43,0.45,0.77", s("s04", 0) + 0.8, s("s04", 1) - 0.4, "CALIPER + PADS", "inf", "CLAMP THE DISC", 110, -130)
lab("s04", "pedal", s("s04", 1, "brake pedal") + 0.6, s("s04", 1) + 4.6, "BRAKE PEDAL", "inf", "PUSHES FLUID", -120, -120)
lab("s04", "0.3,0.22,0.05", s("s04", 1, "braking system") + 0.4, s("s04", 1) + 4.6, "BRAKE LINES", "inf", "CARRY HYDRAULIC PRESSURE", 120, 120)
lab("s04", "1.43,0.45,0.77", s("s04", 1, "rotating discs") - 0.6, s("s04", 2) - 0.2, "PADS CLAMP THE DISC", "inf", "THE WHEEL SLOWS", 120, -140)
lab("s04", "1.25,0.33,1.26", s("s04", 2) + 0.5, s("s04", 3) - 0.3, "HEALTHY PAD", "inf", "PLENTY OF FRICTION MATERIAL", -100, -150)
lab("s04", "1.45,0.33,1.26", s("s04", 2) + 0.9, s("s04", 3) - 0.3, "WORN PAD", "inf", "LITTLE MATERIAL LEFT", 100, -150)
lab("s04", "brakeRes", s("s04", 3) + 0.4, s("s04", 4) - 0.6, "BRAKE FLUID LEVEL", "chk", "CHECKED", 120, -150)
# s05 electrical
lab("s05", "battery", s("s05", 1, "condition") - 0.2, s("s05", 1) + 3.6, "BATTERY", "chk", "CONDITION TESTED", -150, 130)
lab("s05", "terminals", s("s05", 1, "terminals"), s("s05", 1) + 3.6, "TERMINALS · CONNECTIONS", "chk", "CHECKED", -170, -170)
lab("s05", "2.22,0.72,0.6", s("s05", 1, "lights") , s("s05", 1) + 9.0, "LIGHTS", "chk", "CHECKED", 110, -150)
lab("s05", "2.12,0.7,-0.78", s("s05", 1, "indicators"), s("s05", 1) + 9.0, "INDICATORS", "chk", "CHECKED", 100, 110)
lab("s05", "horn", s("s05", 1, "horn"), s("s05", 1) + 9.0, "HORN", "chk", "CHECKED", 140, 40)
lab("s05", "wipers", s("s05", 1, "wipers"), s("s05", 1) + 9.0, "WIPERS", "chk", "CHECKED", -120, -140)
lab("s05", "cluster", s("s05", 3) + 0.9, s("s05", 3) + 5.4, "WARNING LIGHTS", "sep", "MAY NEED FURTHER DIAGNOSIS", 140, -250)
# s06 fluids
for word, anchor, title, dx, dy in [("coolant", "coolantRes", "COOLANT", 130, -120), ("brake fluid", "brakeRes", "BRAKE FLUID", -140, -150),
                                    ("transmission", "transmission", "TRANSMISSION FLUID", -150, -260), ("power steering", "psRes", "POWER STEERING FLUID", 150, -260),
                                    ("washer", "washerRes", "WASHER FLUID", 140, 60)]:
    lab("s06", anchor, s("s06", 1, word) - 0.1, s("s06", 2) - 0.3, title, "chk", "LEVEL CHECKED", dx, dy)
lab("s06", "radiator", s("s06", 3) + 0.6, s("s06", 4) - 0.6, "RADIATOR", "inf", "RELEASES HEAT", 130, -150)
lab("s06", "thermostat", s("s06", 3) + 2.4, s("s06", 4) - 0.6, "THERMOSTAT", "inf", "CONTROLS THE FLOW", -140, -170)
lab("s06", "fan", s("s06", 3) + 1.4, s("s06", 4) - 0.6, "FAN", "inf", "DRAWS AIR THROUGH", 140, 110)
lab("s06", "hoses", s("s06", 3) + 3.4, s("s06", 4) - 0.6, "COOLANT HOSES", "inf", "CARRY COOLANT", -150, 90)
# s07 underneath
for k, (anchor, title, dx, dy) in enumerate([("1.35,0.58,0.56", "SHOCK ABSORBERS", 120, -160), ("1.35,0.7,-0.56", "SPRINGS", -140, -150),
                                              ("1.12,0.21,0.3", "BUSHES", -140, 110), ("1.33,0.22,0.66", "SUSPENSION JOINTS", 130, 120),
                                              ("rack", "STEERING COMPONENTS", -150, 170), ("1.36,0.32,0.6", "CV BOOTS", 150, 40)]):
    lab("s07", anchor, s("s07", 2) + 0.2 + k * 0.75, s("s07", 3) - 0.4, title, "chk", "MAY BE INSPECTED", dx, dy)
lab("s07", "-1.45,0.3,0.66", s("s07", 4) + 0.3, s("s07", 4) + 5.6, "LEAKING SHOCK ABSORBER", "inf", "A WARNING SIGN", 130, -150)
lab("s07", "-1.6,0.2,0.15", s("s07", 4) + 1.8, s("s07", 4) + 5.6, "CORROSION", "inf", "A WARNING SIGN", -140, 120)

def world_html():
    items, svg = [], []
    for n, l in enumerate(L):
        items.append(f'<div class="wl" id="wl{n}" data-a="{l["a"]}" data-in="{l["i"]}" data-out="{l["o"]}" data-dx="{l["dx"]}" data-dy="{l["dy"]}">'
                     f'<span class="lt">{l["title"]}</span>{tag(l["kind"], l["text"])}</div>')
        svg.append(f'<line id="wl{n}-ln" x1="0" y1="0" x2="0" y2="0"/><circle id="wl{n}-dot" r="6" cx="0" cy="0"/><circle id="wl{n}-ring" r="13" cx="0" cy="0"/>')
    return f"""<template>
<style>{FONTS}{TAG_CSS}
#root{{position:absolute;inset:0;overflow:hidden;background:{OBS}}}
#world-canvas{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
#world-lines{{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible}}
#world-lines line{{stroke:{MINT};stroke-width:1.6;opacity:0}}
#world-lines circle{{fill:{BRIGHT};opacity:0}}
#world-lines circle[id$="-ring"]{{fill:none;stroke:{BRIGHT};stroke-width:1.5}}
.wl{{position:absolute;left:0;top:0;display:flex;flex-direction:column;align-items:flex-start;gap:9px;opacity:0;white-space:nowrap}}
.wl.r{{align-items:flex-end}}
.wl .lt{{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:28px;letter-spacing:.08em;color:{WHITE};text-shadow:0 0 1px #000}}
</style>
<div id="root" data-composition-id="world" data-width="1920" data-height="1080" data-duration="{TOTAL}" data-layout-allow-overflow data-layout-allow-overlap>
<canvas id="world-canvas" width="1920" height="1080"></canvas>
<svg id="world-lines" viewBox="0 0 1920 1080">{''.join(svg)}</svg>
{''.join(items)}
</div>
<script>
(function () {{
  window.__timelines = window.__timelines || {{}};
  window.__timelines["world"] = gsap.timeline({{ paused: true }});
  window.__hf = window.__hf || {{}};
  window.__hf.buildReady = window.__hf.buildReady || {{}};
  let D = null, W = null;
  const labels = Array.from(document.querySelectorAll(".wl")).map((el) => ({{
    el, a: el.dataset.a, i: +el.dataset.in, o: +el.dataset.out, dx: +el.dataset.dx, dy: +el.dataset.dy,
    ln: document.getElementById(el.id + "-ln"), dot: document.getElementById(el.id + "-dot"), ring: document.getElementById(el.id + "-ring"),
  }}));
  const ready = (async () => {{
    const base = document.baseURI;
    const [w, d, T] = await Promise.all([import(new URL("assets/world/world.js", base).href), import(new URL("assets/world/director.js", base).href), import(new URL("assets/js/three.module.min.js", base).href)]);
    if (document.fonts) {{ await document.fonts.load("600 26px 'JetBrains Mono'"); await document.fonts.load("700 30px 'JetBrains Mono'"); }}
    W = w.buildWorld(document.getElementById("world-canvas"));
    await W.ready;
    D = d.makeDirector(W);
    for (const l of labels) {{ l.p = D.anchors[l.a] ? D.anchors[l.a].clone() : new T.Vector3(...l.a.split(",").map(Number)); if (l.dx < 0) l.el.classList.add("r"); }}
    await W.renderer.compileAsync(W.scene, W.camera);
    D.renderAt(0);
    const g = W.renderer.getContext(); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4));
  }})();
  window.__hf.buildReady["world"] = ready;
  const sm = (x) => x * x * (3 - 2 * x);
  function drawLabels(t) {{
    for (const l of labels) {{
      const k = Math.min(Math.max((t - l.i) / 0.35, 0), Math.max((l.o - t) / 0.3, 0), 1);
      if (k <= 0) {{ l.el.style.opacity = 0; l.ln.style.opacity = 0; l.dot.style.opacity = 0; l.ring.style.opacity = 0; continue; }}
      const p = D.project(l.p);
      if (!p.front) {{ l.el.style.opacity = 0; l.ln.style.opacity = 0; l.dot.style.opacity = 0; l.ring.style.opacity = 0; continue; }}
      const e = sm(k), grow = sm(Math.min(1, (t - l.i) / 0.35));
      const ex = p.x + l.dx * grow, ey = p.y + l.dy * grow;
      l.ln.setAttribute("x1", p.x); l.ln.setAttribute("y1", p.y); l.ln.setAttribute("x2", ex); l.ln.setAttribute("y2", ey);
      for (const c of [l.dot, l.ring]) {{ c.setAttribute("cx", p.x); c.setAttribute("cy", p.y); }}
      l.ln.style.opacity = e; l.dot.style.opacity = e; l.ring.style.opacity = e * 0.6;
      const plateX = l.dx < 0 ? ex - 10 : ex + 10, plateY = ey - 22;
      l.el.style.transform = `translate(${{plateX}}px, ${{plateY}}px) translateX(${{l.dx < 0 ? "-100%" : "0"}})`;
      l.el.style.opacity = sm(Math.min(1, Math.max(0, (t - l.i - 0.18) / 0.3))) * e;
    }}
  }}
  function draw(t) {{ D.renderAt(t); drawLabels(t); }}
  window.addEventListener("hf-seek", (e) => {{
    const t = e.detail.time;
    if (D) draw(t); else e.detail.waitUntil(ready.then(() => draw(t)));
  }});
}})();
</script>
</template>
"""
# The 3D world was set aside in favour of v1's 2D look (the owner's choice, Dec 2026); its code stays for reference.
if os.path.exists(f"{P}/compositions/world.html"): os.remove(f"{P}/compositions/world.html")

# ================================================================ 2D drawings (one per scene, v1's look)
import importlib
DRAW = {}
for m in ("draw_a", "draw_b", "draw_c"):
    if os.path.exists(f"{P}/tools/{m}.py"):
        mod = importlib.import_module(m)
        for sid in SCHED:
            if hasattr(mod, sid): DRAW[sid] = getattr(mod, sid)
for sid, fn in DRAW.items():
    open(f"{P}/compositions/d{sid[1:]}.html", "w").write(fn())

# ================================================================ overlays (one per scene)
BASE_CSS = f"""
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;color:{WHITE}}}
.h{{opacity:0}}
.mono{{font-family:'JetBrains Mono',monospace}}
.chap{{position:absolute;left:120px;top:92px;display:flex;flex-direction:column;gap:14px}}
.chap .k{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;letter-spacing:.16em;color:{MINT};opacity:0}}
.chap .t{{font-weight:700;font-size:72px;letter-spacing:-.02em;line-height:1;display:flex;gap:18px;text-shadow:0 2px 24px rgba(0,0,0,.6)}}
.chap .t span{{opacity:0}}
.take{{position:absolute;left:50%;top:96px;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:16px;opacity:0;white-space:nowrap}}
.take .bar{{background:rgba(10,10,10,.86);border:1px solid {HAIR};border-radius:8px;padding:22px 34px 24px;display:flex;flex-direction:column;align-items:center;gap:12px}}
.take .k{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;letter-spacing:.18em;color:{MINT}}}
.take .t{{font-weight:800;font-size:50px;letter-spacing:-.015em;line-height:1.08;text-align:center}}
.take .s{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;letter-spacing:.1em;color:{GREY}}}
.take .rule{{height:3px;width:0;background:{MINT};border-radius:2px}}
.panel{{position:absolute;background:rgba(10,10,10,.86);border:1px solid {HAIR};border-radius:8px;padding:22px 26px;display:flex;flex-direction:column;gap:14px;opacity:0}}
.panel .k{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;letter-spacing:.16em;color:{GREY}}}
.row{{display:flex;align-items:center;gap:16px;opacity:0;white-space:nowrap}}
.row .n{{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:28px;letter-spacing:.06em}}
.card{{position:absolute;width:520px;background:rgba(10,10,10,.88);border:1px solid {HAIR};border-radius:8px;padding:22px 24px;display:flex;flex-direction:column;gap:12px;opacity:0}}
.card .n{{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.08em}}
.card .d{{font-size:28px;color:#C9D1CC;line-height:1.3}}
.card .note{{font-family:'JetBrains Mono',monospace;font-size:26px;letter-spacing:.08em;color:{GREY}}}
{TAG_CSS}"""

JS = """
const tl = gsap.timeline({ paused: true });
const $ = (s) => document.querySelectorAll(s);
function IN(sel, t, d){ tl.fromTo(sel, {opacity: 0, filter: "blur(8px)"}, {opacity: 1, filter: "blur(0px)", duration: d || 0.3, ease: "power4.out"}, t); }
function UP(sel, t, d){ tl.fromTo(sel, {opacity: 0, y: 18}, {opacity: 1, y: 0, duration: d || 0.45, ease: "expo.out"}, t); }
function OUT(sel, t, d){ tl.to(sel, {opacity: 0, filter: "blur(6px)", duration: d || 0.25, ease: "power2.in"}, t); }
function CHAP(p, t, hold){
  tl.fromTo("#" + p + "-chap .k", {opacity: 0}, {opacity: 1, duration: 0.3, ease: "power2.out"}, t);
  tl.fromTo("#" + p + "-chap .t span", {opacity: 0, filter: "blur(6px)"}, {opacity: 1, filter: "blur(0px)", duration: 0.16, stagger: 0.07, ease: "power4.out"}, t + 0.1);
  tl.to(["#" + p + "-chap .k", "#" + p + "-chap .t span"], {opacity: 0, filter: "blur(6px)", duration: 0.22, stagger: 0.03, ease: "power2.in"}, t + hold);
}
function TAKE(id, t, t2){
  tl.fromTo("#" + id, {opacity: 0, y: -14}, {opacity: 1, y: 0, duration: 0.5, ease: "expo.out"}, t);
  tl.fromTo("#" + id + " .rule", {width: 0}, {width: 220, duration: 0.6, ease: "power3.inOut"}, t + 0.15);
  tl.to("#" + id, {opacity: 0, y: -10, duration: 0.3, ease: "power2.in"}, t2);
}
"""

def chap(p, kicker, words):
    sp = "".join(f"<span>{w}</span>" for w in words.split())
    return f'<div id="{p}-chap" class="chap"><div class="k">{kicker}</div><div class="t">{sp}</div></div>'
def take(id, text, kicker="TAKEAWAY", small=""):
    sm = f'<div class="s">{small}</div>' if small else ""
    return f'<div id="{id}" class="take"><div class="bar"><div class="k">{kicker}</div><div class="t">{text}</div><div class="rule"></div>{sm}</div></div>'
def scene_html(sid, html, js, css=""):
    return f"""<template>
<style>{FONTS}{BASE_CSS}{css}</style>
<div id="root" data-composition-id="o{sid[1:]}" data-width="1920" data-height="1080" data-layout-allow-overflow data-layout-allow-overlap>
{html}
</div>
<script>
{JS}
{js}
window.__timelines["o{sid[1:]}"] = tl;
</script>
</template>
"""
def end(sid): return SCHED[sid]["dur"]
OV = {}

# ---------------- s01 opening
html = f"""
<div id="o01-title" style="position:absolute;left:120px;top:120px;display:flex;flex-direction:column;gap:18px">
 <div id="o01-k" class="mono h" style="font-weight:500;font-size:26px;letter-spacing:.2em;color:{MINT}">MOTORPAL · VEHICLE EDUCATION</div>
 <div id="o01-t" class="h" style="font-weight:800;font-size:112px;letter-spacing:-.03em;line-height:.95">BEHIND THE<br>SERVICE</div>
 <div id="o01-r" style="height:3px;width:0;background:{MINT};border-radius:2px"></div>
</div>
<div id="o01-q" class="h" style="position:absolute;left:120px;top:690px;font-weight:700;font-size:54px;letter-spacing:-.015em;text-shadow:0 2px 24px rgba(0,0,0,.6)">What does a service actually include?</div>
<div id="o01-tags" style="position:absolute;left:120px;top:780px;display:flex;gap:16px">
 <span id="o01-a" class="h">{tag("chk", "CHECKED")}</span><span id="o01-b" class="h">{tag("rep", "REPLACED")}</span><span id="o01-c" class="h">{tag("sep", "SEPARATE JOB")}</span>
</div>"""
js = f"""
IN("#o01-k", 0.7, 0.5); UP("#o01-t", 1.0, 0.8);
tl.to("#o01-r", {{width: 260, duration: 0.7, ease: "power3.inOut"}}, 1.5);
OUT(["#o01-k", "#o01-t", "#o01-r"], 7.4, 0.4);
UP("#o01-q", {s("s01", 1):.3f}, 0.5);
UP("#o01-a", {s("s01", 2, "checked"):.3f}, 0.4); UP("#o01-b", {s("s01", 2, "replaced"):.3f}, 0.4); UP("#o01-c", {s("s01", 2, "separate job"):.3f}, 0.4);
OUT(["#o01-q", "#o01-a", "#o01-b", "#o01-c"], {end("s01") - 0.9:.3f}, 0.4);
"""
OV["s01"] = scene_html("s01", html, js)

# ---------------- s02 engine
rows = "".join(f'<div class="row" id="o02-r{i}">{tag("sep", "NOT AUTOMATICALLY INCLUDED")}<span class="n">{n}</span></div>'
               for i, n in enumerate(["ENGINE FLUSH", "FULL ENGINE CLEAN", "INTERNAL INSPECTION"]))
html = chap("o02", "01 — ENGINE", "Under the bonnet") + f"""
<div id="o02-list" class="panel" style="left:120px;top:330px"><div class="k">AN OIL CHANGE DOESN'T AUTOMATICALLY INCLUDE</div>{rows}</div>
""" + take("o02-take", "OIL CHANGE ≠ COMPLETE ENGINE OVERHAUL", "TAKEAWAY", "OIL AND FILTERS — WHEN DUE UNDER THE SERVICE SCHEDULE")
js = f"""
CHAP("o02", 0.3, 3.4);
IN("#o02-list", {s("s02", 5, "engine flush") - 0.6:.3f}, 0.4);
UP("#o02-r0", {s("s02", 5, "engine flush"):.3f}); UP("#o02-r1", {s("s02", 5, "full engine clean"):.3f}); UP("#o02-r2", {s("s02", 5, "dismantling"):.3f});
OUT("#o02-list", {TK["s02"][1]:.3f}, 0.35);
TAKE("o02-take", {TK["s02"][0]:.3f}, {TK["s02"][1]:.3f});
"""
OV["s02"] = scene_html("s02", html, js)

# ---------------- s03 tyres
cards = [("ALIGNMENT", "Adjusts the angles of the wheels.", "", s("s03", 4)),
         ("BALANCING", "Corrects uneven weight in the wheel and tyre assembly.", "", s("s03", 5)),
         ("ROTATION", "Moves tyres between positions.", "THE PATTERN DEPENDS ON THE VEHICLE", s("s03", 6))]
html = chap("o03", "02 — TYRES", "Tyres and wheels")
for i, (n, d, note, t0) in enumerate(cards):
    nt = f'<div class="note">{note}</div>' if note else ""
    html += f'<div id="o03-c{i}" class="card" style="left:120px;top:300px"><div class="n">{n}</div>{tag("sep", "SEPARATE JOB")}<div class="d">{d}</div>{nt}</div>'
html += f'<div id="o03-neq" class="h" style="position:absolute;left:120px;top:300px;display:flex;flex-direction:column;gap:14px"><span class="tg chk" style="font-size:28px">{ICON["chk"]}PRESSURE CHECK</span><span class="mono" style="font-size:44px;color:{GREY};padding-left:16px">≠</span><span class="tg sep" style="font-size:28px">{ICON["sep"]}WHEEL ALIGNMENT</span></div>'
html += take("o03-take", "A TYRE CHECK IS NOT A COMPLETE WHEEL SERVICE.", "TAKEAWAY", "ALIGNMENT · BALANCING · ROTATION — NOT AUTOMATICALLY INCLUDED")
js = f"""
CHAP("o03", 0.3, 3.4);
UP("#o03-neq", {s("s03", 3):.3f}); OUT("#o03-neq", {s("s03", 4) - 0.25:.3f});
UP("#o03-c0", {cards[0][3]:.3f}); OUT("#o03-c0", {cards[1][3] - 0.2:.3f});
UP("#o03-c1", {cards[1][3]:.3f}); OUT("#o03-c1", {cards[2][3] - 0.2:.3f});
UP("#o03-c2", {cards[2][3]:.3f}); OUT("#o03-c2", {s("s03", 7) - 0.2:.3f});
TAKE("o03-take", {TK["s03"][0]:.3f}, {TK["s03"][1]:.3f});
"""
OV["s03"] = scene_html("s03", html, js)

# ---------------- s04 brakes
rows = "".join(f'<div class="row" id="o04-r{i}">{tag("sep", "SEPARATE JOB")}<span class="n">{n}</span></div>'
               for i, n in enumerate(["REPLACING DISCS", "SERVICING CALIPERS", "BRAKE FLUID FLUSH"]))
html = chap("o04", "03 — BRAKES", "Brakes") + f"""
<div id="o04-list" class="panel" style="left:120px;top:360px"><div class="k">WHEN THEY'RE REQUIRED</div>{rows}</div>
""" + take("o04-take", "INSPECTED DOESN'T MEAN REPLACED.", "TAKEAWAY", "PADS AND DISCS ARE COMMONLY INSPECTED — NOT AUTOMATICALLY REPLACED")
js = f"""
CHAP("o04", 0.3, 3.0);
TAKE("o04-take", {TK["s04"][0]:.3f}, {TK["s04"][1]:.3f});
IN("#o04-list", {s("s04", 5) - 0.1:.3f}, 0.4);
UP("#o04-r0", {s("s04", 5, "discs"):.3f}); UP("#o04-r1", {s("s04", 5, "calipers"):.3f}); UP("#o04-r2", {s("s04", 5, "flushing"):.3f});
OUT("#o04-list", {TK["s04"][1]:.3f}, 0.35);
"""
OV["s04"] = scene_html("s04", html, js)

# ---------------- s05 electrical
html = chap("o05", "04 — ELECTRICAL", "Battery and electrics") + f"""
<div id="o05-a" class="card" style="left:120px;top:330px;width:470px"><div class="n">BATTERY TEST</div>{tag("chk", "BATTERY CONDITION")}<div class="d">Tells you about the battery itself.</div></div>
<div id="o05-b" class="card" style="right:120px;top:330px;width:560px"><div class="n">FULL ELECTRICAL DIAGNOSIS</div>{tag("sep", "A SEPARATE, MORE DETAILED JOB")}<div class="d">Tests the wider electrical system when there are faults or warning lights.</div></div>
""" + take("o05-take", "A BATTERY TEST IS NOT A FULL ELECTRICAL DIAGNOSIS.", "TAKEAWAY")
js = f"""
CHAP("o05", 0.3, 3.0);
UP("#o05-a", {s("s05", 2) + 0.1:.3f}); UP("#o05-b", {s("s05", 2, "but it isn't") + 0.2:.3f});
OUT(["#o05-a", "#o05-b"], {s("s05", 3) + 0.4:.3f});
TAKE("o05-take", {TK["s05"][0]:.3f}, {TK["s05"][1]:.3f});
"""
OV["s05"] = scene_html("s05", html, js)

# ---------------- s06 fluids and cooling
stages = [("LEVEL CHECK", "chk", "LOOKED AT"), ("TOP-UP", "chk", "ADDED TO"), ("REPLACEMENT", "rep", "DRAINED AND REFILLED"), ("SYSTEM FLUSH", "sep", "CLEANED THROUGH")]
st_html = "".join(f'<div class="stg" id="o06-s{i}"><div class="n">{n}</div>{tag(k, d)}</div>' for i, (n, k, d) in enumerate(stages))
html = chap("o06", "05 — FLUIDS", "Fluids and cooling") + f"""
<div id="o06-note" class="h" style="position:absolute;left:120px;top:240px">{tag("inf", "WHERE APPLICABLE · DEPENDS ON THE VEHICLE")}</div>
<div id="o06-stages" style="position:absolute;left:50%;top:800px;transform:translateX(-50%);display:flex;gap:14px">{st_html}</div>
""" + take("o06-take", "CHECKING A LEVEL ISN'T THE SAME AS CHANGING THE FLUID.", "TAKEAWAY", "THE CORRECT FLUID AND ITS SCHEDULE DEPEND ON THE VEHICLE")
css = f""".stg{{width:390px;background:rgba(10,10,10,.88);border:1px solid {HAIR};border-radius:8px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;opacity:0}}
.stg .n{{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:28px;letter-spacing:.08em}}
.stg .tg{{font-size:22px}}"""
st_t = [s("s06", 4, "checking"), s("s06", 4, "topping"), s("s06", 4, "replacing"), s("s06", 4, "flushing")]
js = f"""
CHAP("o06", 0.3, 3.0);
UP("#o06-note", {s("s06", 1) + 0.3:.3f}); OUT("#o06-note", {s("s06", 2) - 0.3:.3f});
""" + "".join(f'UP("#o06-s{i}", {t0:.3f}); tl.to("#o06-s{i}", {{borderColor: "{MINT}", duration: 0.3}}, {t0 + 0.1:.3f}); tl.to("#o06-s{i}", {{borderColor: "{HAIR}", duration: 0.4}}, {t0 + 1.4:.3f});\n' for i, t0 in enumerate(st_t)) + f"""
OUT("#o06-stages", {TK["s06"][1]:.3f}, 0.35);
TAKE("o06-take", {TK["s06"][0]:.3f}, {TK["s06"][1]:.3f});
"""
OV["s06"] = scene_html("s06", html, js, css)

# ---------------- s07 underneath
chips = lambda ids, words: "".join(f'<span id="{ids}{i}" class="h">{tag("inf", w)}</span>' for i, w in enumerate(words))
html = chap("o07", "06 — UNDERNEATH", "Suspension, steering and underbody") + f"""
<div id="o07-p1" class="panel" style="left:120px;top:300px"><div class="k">VISIBLE PARTS MAY BE INSPECTED FOR</div><div style="display:flex;gap:12px">{chips("o07-a", ["WEAR", "DAMAGE", "LEAKS", "CORROSION"])}</div></div>
<div id="o07-p2" class="panel" style="left:120px;top:300px"><div class="k">REPEATED STRESS FROM</div><div style="display:flex;gap:12px">{chips("o07-b", ["POTHOLES", "UNEVEN SURFACES", "SPEED BUMPS"])}</div></div>
""" + take("o07-take", "WHAT YOU CAN'T SEE CAN STILL NEED ATTENTION.", "TAKEAWAY", "SOME PROBLEMS NEED FURTHER DIAGNOSIS")
js = f"""
CHAP("o07", 0.3, 2.8);
IN("#o07-p1", {s("s07", 1, "wear") - 0.6:.3f}); """ + "".join(f'UP("#o07-a{i}", {s("s07", 1, w):.3f}, 0.35);' for i, w in enumerate(["wear", "damage", "leaks", "corrosion"])) + f"""
OUT("#o07-p1", {s("s07", 2) - 0.3:.3f});
IN("#o07-p2", {s("s07", 3):.3f}); """ + "".join(f'UP("#o07-b{i}", {s("s07", 3, w):.3f}, 0.35);' for i, w in enumerate(["potholes", "uneven", "speed bumps"])) + f"""
OUT("#o07-p2", {s("s07", 4) - 0.3:.3f});
TAKE("o07-take", {TK["s07"][0]:.3f}, {TK["s07"][1]:.3f});
"""
OV["s07"] = scene_html("s07", html, js)

# ---------------- s08 how often + Sri Lankan conditions (drawn panels)
def icon_svg(kind):
    st = f'fill="none" stroke="{WHITE}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    mt = f'fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "traffic":
        return (f'<rect x="14" y="58" width="56" height="26" rx="8" {st}/><rect x="80" y="58" width="56" height="26" rx="8" {st}/>'
                f'<circle cx="28" cy="88" r="6" {st}/><circle cx="56" cy="88" r="6" {st}/><circle cx="94" cy="88" r="6" {st}/><circle cx="122" cy="88" r="6" {st}/>'
                f'<rect x="60" y="14" width="30" height="34" rx="6" {mt}/><circle class="i-blink" cx="75" cy="24" r="4" fill="{BRIGHT}"/><circle cx="75" cy="38" r="4" fill="#3a443e"/>')
    if kind == "short":
        return (f'<circle cx="28" cy="70" r="9" {st}/><circle cx="122" cy="70" r="9" {st}/><path d="M37 70 Q75 30 113 70" {mt} stroke-dasharray="6 8" class="i-dash"/>'
                f'<path d="M64 98 h22" {st}/>')
    if kind == "heat":
        return (f'<rect x="64" y="14" width="22" height="62" rx="11" {st}/><circle cx="75" cy="88" r="14" {st}/><rect class="i-rise" x="70" y="40" width="10" height="44" rx="5" fill="{BRIGHT}"/>'
                f'<path d="M108 30 q8 8 0 16 q-8 8 0 16" {mt}/><path d="M42 30 q8 8 0 16 q-8 8 0 16" {mt}/>')
    if kind == "humid":
        return (f'<path d="M75 16 C60 40 48 54 48 72 a27 27 0 0 0 54 0 C102 54 90 40 75 16Z" {st}/><path d="M62 74 a13 13 0 0 0 13 13" {mt}/>'
                f'<text x="118" y="38" font-family="JetBrains Mono" font-size="20" fill="{BRIGHT}">%</text>')
    if kind == "rain":
        drops = "".join(f'<path class="i-rain" d="M{x} {y} l-6 14" {mt}/>' for x, y in [(40, 60), (62, 76), (84, 60), (106, 76), (128, 60), (52, 92), (96, 92)])
        return f'<path d="M36 50 a22 22 0 0 1 22-26 a28 28 0 0 1 52 6 a18 18 0 0 1 4 34 H44 a16 16 0 0 1-8-14z" {st}/>' + drops
    if kind == "dust":
        dots = "".join(f'<circle class="i-dust" cx="{x}" cy="{y}" r="{r}" fill="#C9D1CC" opacity=".7"/>' for x, y, r in [(30, 40, 3), (52, 62, 4), (78, 34, 3), (98, 58, 5), (120, 40, 3), (64, 86, 3), (110, 84, 4), (40, 84, 2.5)])
        return f'<path d="M14 104 h122" {st}/>' + dots
    if kind == "roads":
        return (f'<path d="M14 70 h32 q14 22 28 0 h18 q8 -16 16 0 h28" {st}/><path d="M50 72 q10 14 20 0" {mt}/>'
                f'<circle cx="56" cy="48" r="8" {st}/><circle cx="96" cy="48" r="8" {st}/>')
    if kind == "coast":
        return (f'<path class="i-wave" d="M10 80 q15 -12 30 0 t30 0 t30 0 t30 0 t30 0" {mt}/><path d="M10 100 q15 -12 30 0 t30 0 t30 0 t30 0 t30 0" {st} opacity=".5"/>'
                f'<circle cx="112" cy="36" r="14" {st}/>')
    return ""
COND = [("STOP-START TRAFFIC", "traffic", "stop-start"), ("SHORT JOURNEYS", "short", "short journeys"), ("HIGH TEMPERATURES", "heat", "high temperatures"),
        ("HUMIDITY", "humid", "humidity"), ("HEAVY RAIN", "rain", "heavy rain"), ("DUST", "dust", "dust"), ("UNEVEN ROADS", "roads", "uneven roads")]
tiles = "".join(f'<div class="ct" id="o08-c{i}"><svg viewBox="0 0 150 112" width="150" height="112">{icon_svg(k)}</svg><div class="n">{n}</div></div>' for i, (n, k, w) in enumerate(COND))
tiles += f'<div class="ct coast" id="o08-c7"><svg viewBox="0 0 150 112" width="150" height="112">{icon_svg("coast")}</svg><div class="n">COASTAL AIR</div>{tag("inf", "CAN ADD TO CORROSION")}</div>'
css = f"""
.ct{{width:360px;height:250px;background:rgba(18,20,19,.94);border:1px solid {HAIR};border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;opacity:0}}
.ct .n{{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:28px;letter-spacing:.08em}}
.ct.coast{{border-color:{DEEP}}}
.big{{font-weight:800;font-size:64px;letter-spacing:-.02em;line-height:1.05}}
.sc{{width:470px;height:330px;background:rgba(18,20,19,.94);border:1px solid {HAIR};border-radius:8px;padding:26px;display:flex;flex-direction:column;gap:16px;opacity:0;position:relative}}
.sc .k{{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;letter-spacing:.16em;color:{GREY}}}
.sc .n{{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.06em}}
.odo{{display:flex;gap:6px}} .odo span{{width:44px;height:64px;border:1px solid #3a443e;border-radius:6px;display:flex;align-items:center;justify-content:center;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:38px;font-variant-numeric:tabular-nums;overflow:hidden;position:relative}}
.odo span i{{position:absolute;left:0;top:0;width:100%;display:flex;flex-direction:column;align-items:center;font-style:normal}}
.odo span i b{{height:64px;line-height:64px;font-weight:700}}
.cal{{display:grid;grid-template-columns:repeat(6,56px);gap:8px}} .cal div{{height:40px;border:1px solid #3a443e;border-radius:6px}}
"""
digits = []
for i in range(6):
    col = "".join(f"<b>{(n) % 10}</b>" for n in range(0, 11))
    digits.append(f'<span><i id="o08-d{i}">{col}</i></span>')
html = chap("o08", "07 — FREQUENCY", "How often?") + f"""
<div id="o08-dim" style="position:absolute;inset:0;background:{OBS};opacity:0"></div>
<div id="o08-q" class="h" style="position:absolute;left:120px;top:300px"><div class="big">No single interval<br>suits every vehicle.</div></div>
<div id="o08-sched" style="position:absolute;left:50%;top:170px;transform:translateX(-50%);display:flex;gap:28px">
 <div class="sc" id="o08-s0"><div class="k">TIME</div><div class="n">CALENDAR</div><div class="cal">{''.join(f'<div id="o08-m{i}"></div>' for i in range(12))}</div></div>
 <div class="sc" id="o08-s1"><div class="k">MILEAGE</div><div class="n">ODOMETER</div><div class="odo">{''.join(digits)}</div><div class="mono" style="color:{GREY};font-size:26px;letter-spacing:.1em">KM</div></div>
 <div class="sc" id="o08-s2"><div class="k">THE SOURCE</div><div class="n">MANUFACTURER'S<br>SCHEDULE</div>
  <svg viewBox="0 0 160 110" width="160" height="110"><path d="M20 14 h52 q8 0 8 8 v80 q0-8-8-8 h-52z M140 14 h-52 q-8 0-8 8 v80 q0-8 8-8 h52z" fill="none" stroke="{WHITE}" stroke-width="3" stroke-linejoin="round"/><path d="M32 36 h34 M32 52 h34 M32 68 h24 M94 36 h34 M94 52 h34 M94 68 h24" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round"/></svg></div>
</div>
<div id="o08-first" class="h" style="position:absolute;left:50%;top:540px;transform:translateX(-50%)">{tag("chk", "MILEAGE OR TIME — WHICHEVER COMES FIRST")}</div>
<div id="o08-also" class="h" style="position:absolute;left:50%;top:608px;transform:translateX(-50%);display:flex;gap:14px">{tag("inf", "DRIVING CONDITIONS")}{tag("inf", "THE VEHICLE'S AGE")}</div>
<div id="o08-sl" class="h mono" style="position:absolute;left:120px;top:96px;font-weight:500;font-size:26px;letter-spacing:.18em;color:{MINT}">DRIVING IN SRI LANKA</div>
<div id="o08-grid" style="position:absolute;left:50%;top:150px;transform:translateX(-50%);display:grid;grid-template-columns:repeat(4,360px);gap:18px">{tiles}</div>
""" + take("o08-take", "YOUR DRIVING CONDITIONS MATTER.", "TAKEAWAY", "CHECK WHETHER YOUR SCHEDULE RECOMMENDS MORE FREQUENT ATTENTION")
c_times = [s("s08", 4, w) for (_, _, w) in COND]
js = f"""
CHAP("o08", 0.3, 2.8);
tl.to("#o08-dim", {{opacity: 0.62, duration: 1.2, ease: "power2.inOut"}}, 2.6);
UP("#o08-q", {s("s08", 1):.3f}, 0.6); OUT("#o08-q", {s("s08", 2) - 0.3:.3f});
UP("#o08-s0", {s("s08", 2, "manufacturer") - 0.4:.3f}); UP("#o08-s1", {s("s08", 2, "mileage") - 0.2:.3f}); UP("#o08-s2", {s("s08", 2, "manufacturer"):.3f});
""" + "".join(f'tl.to("#o08-m{i}", {{backgroundColor: "{DEEP}", borderColor: "{MINT}", duration: 0.2}}, {s("s08", 2, "time") - 0.6 + i * 0.12:.3f});' for i in range(12)) + "".join(
    f'tl.fromTo("#o08-d{i}", {{y: 0}}, {{y: -{64 * (d)}, duration: 2.2, ease: "power2.out"}}, {s("s08", 2, "mileage") - 0.2:.3f});' for i, d in enumerate([0, 3, 7, 4, 2, 8])) + f"""
UP("#o08-first", {s("s08", 2, "whichever"):.3f});
UP("#o08-also", {s("s08", 3) + 0.2:.3f});
OUT(["#o08-sched", "#o08-first", "#o08-also"], {s("s08", 4) - 0.45:.3f}, 0.35);
IN("#o08-sl", {s("s08", 4) - 0.1:.3f});
""" + "".join(f'UP("#o08-c{i}", {t0:.3f}, 0.4);' for i, t0 in enumerate(c_times)) + f"""
UP("#o08-c7", {s("s08", 5) + 0.3:.3f}, 0.4);
tl.to(".i-rain", {{y: 12, opacity: 0.2, duration: 0.5, ease: "none", stagger: 0.07, repeat: 30, yoyo: false}}, {c_times[4]:.3f});
tl.to(".i-blink", {{opacity: 0.15, duration: 0.5, repeat: 34, yoyo: true, ease: "none"}}, {c_times[0]:.3f});
tl.to(".i-dust", {{x: 10, y: -6, duration: 1.4, repeat: 12, yoyo: true, ease: "sine.inOut", stagger: 0.15}}, {c_times[5]:.3f});
tl.fromTo(".i-rise", {{scaleY: 0.3, transformOrigin: "50% 100%"}}, {{scaleY: 1, duration: 1.4, ease: "power2.out"}}, {c_times[2]:.3f});
tl.to(".i-wave", {{x: -30, duration: 1.6, repeat: 6, ease: "none"}}, {s("s08", 5):.3f});
tl.fromTo(".i-dash", {{strokeDashoffset: 0}}, {{strokeDashoffset: -140, duration: 10, ease: "none"}}, {c_times[1]:.3f});
OUT(["#o08-grid", "#o08-sl"], {s("s08", 6) - 0.4:.3f}, 0.4);
TAKE("o08-take", {TK["s08"][0]:.3f}, {TK["s08"][1]:.3f});
tl.to("#o08-dim", {{opacity: 0, duration: 1.0, ease: "power2.inOut"}}, {end("s08") - 1.2:.3f});
"""
OV["s08"] = scene_html("s08", html, js, css)

# ---------------- s09 questions
QS = [("WHAT WAS CHECKED?", "What was checked"), ("WHAT WAS REPLACED?", "What was replaced"), ("WERE ANY ISSUES FOUND?", "Were any issues"),
      ("WHAT WAS NOT INCLUDED?", "Which jobs"), ("WHAT NEEDS ATTENTION NEXT?", "what should I plan")]
qrows = "".join(f'<div class="q" id="o09-q{i}"><span class="box" id="o09-b{i}"><svg viewBox="0 0 18 18"><path d="M3.5 9.5l3.5 3.5 7.5-8" fill="none" stroke="#051B10" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span><span class="t">{q}</span></div>' for i, (q, _) in enumerate(QS))
css = f""".q{{display:flex;align-items:center;gap:22px;opacity:0;white-space:nowrap}}
.q .t{{font-weight:700;font-size:46px;letter-spacing:-.01em}}
.q .box{{width:44px;height:44px;border:2px solid {MINT};border-radius:6px;display:flex;align-items:center;justify-content:center}}
.q .box svg{{width:30px;height:30px;opacity:0}}"""
html = f"""
<div id="o09-k" class="mono h" style="position:absolute;left:120px;top:170px;font-weight:500;font-size:28px;letter-spacing:.18em;color:{MINT}">BEFORE YOU LEAVE THE GARAGE, ASK</div>
<div id="o09-list" style="position:absolute;left:120px;top:250px;display:flex;flex-direction:column;gap:30px">{qrows}</div>
<div id="o09-end" class="h" style="position:absolute;left:120px;top:780px;font-weight:600;font-size:32px;color:#C9D1CC">A little clarity today helps you look after your vehicle tomorrow.</div>"""
q_times = [s("s09", 1), s("s09", 2), s("s09", 3), s("s09", 4), s("s09", 5)]
js = f"""IN("#o09-k", {s("s09", 0) - 0.2:.3f});
""" + "".join(f'UP("#o09-q{i}", {t0 - 0.1:.3f}, 0.45); tl.to("#o09-b{i}", {{backgroundColor: "{MINT}", duration: 0.2}}, {t0 + 0.55:.3f}); tl.fromTo("#o09-b{i} svg", {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {t0 + 0.6:.3f});\n' for i, t0 in enumerate(q_times)) + f"""
UP("#o09-end", {s("s09", 6):.3f}, 0.5);
OUT(["#o09-k", "#o09-list", "#o09-end"], {end("s09") - 0.6:.3f}, 0.4);
"""
OV["s09"] = scene_html("s09", html, js, css)

# ---------------- s10 logo: the dial builds, the needle sweeps, the name lands, a pulse, then the tagline
SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', open(f"{P}/assets/logo/motorpal-logo-dark.svg").read())
segs = "".join(f'<path class="seg" id="o10-s{i}" d="{d}" fill="{MINT}"/>' for i, d in enumerate(SEG))
t_name, t_tag = s("s10", 0), s("s10", 1)
TW = ["Know", "your", "vehicle", "better."]
tag_spans = "".join(f'<span id="o10-w{i}" style="display:inline-block;margin-right:{0 if i == 3 else 16}px;{"color:" + BRIGHT if i == 3 else ""}">{w}</span>' for i, w in enumerate(TW))
html = f"""
<div id="o10-bg" style="position:absolute;inset:0;background:{OBS};opacity:0"></div>
<div id="o10-logo" style="position:absolute;left:512px;top:318px;width:960px;height:282px">
<svg viewBox="0 0 1360 400" width="960" height="282" style="overflow:visible">
<defs><clipPath id="o10-clip"><rect id="o10-cr" x="380" y="0" width="0" height="400"/></clipPath></defs>
<g transform="translate(40 40) scale(0.625)">
<mask id="o10-m" maskUnits="userSpaceOnUse" x="0" y="0" width="520" height="520"><path id="o10-wedge" d="M256 282 Z" fill="#fff"/></mask>
<g id="o10-dial" mask="url(#o10-m)">{segs}</g>
<path id="o10-needle" d="M256 282 L172 345" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none" opacity="0"/>
<circle id="o10-hub" cx="256" cy="282" r="0" fill="#FFFFFF"/>
</g>
<g clip-path="url(#o10-clip)"><text id="o10-name" x="410" y="262" font-family="Plus Jakarta Sans" font-weight="700" font-size="190" letter-spacing="-7.6"><tspan fill="#FFFFFF">Motor</tspan><tspan fill="{MINT}">Pal</tspan></text></g>
</svg></div>
<svg id="o10-pulse" viewBox="0 0 1200 80" width="1200" height="80" style="position:absolute;left:360px;top:612px;overflow:visible">
<path id="o10-pl" d="M0 40 H520 L548 40 L566 6 L590 74 L612 22 L630 40 H1200" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
</svg>
<div id="o10-tag" style="position:absolute;left:0;width:1920px;top:712px;text-align:center;font-weight:600;font-size:66px;letter-spacing:-.015em;white-space:nowrap">{tag_spans}</div>"""
ws = [t_tag + 0.05, t_tag + 0.30, t_tag + 0.55, t_tag + 0.95]
LOGO_JS = r"""// the dial is revealed by a sweep from its low end, over the top, to its high end (pieces never move)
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
tl.to(sw, {a: 406, duration: 1.1, ease: "power2.inOut", onUpdate: () => document.querySelector("#o10-wedge").setAttribute("d", wedge(sw.a))}, 0.55);
tl.to("#o10-hub", {attr: {r: 30}, duration: 0.45, ease: "back.out(2.4)"}, 1.0);
tl.to("#o10-needle", {opacity: 1, duration: 0.2}, 1.1);
tl.fromTo(nd, {a: 135}, {a: NEND, duration: 1.3, ease: "back.out(1.4)", immediateRender: true, onUpdate: () => document.querySelector("#o10-needle").setAttribute("d", needle(nd.a))}, 1.1);
"""
js = f"""tl.to("#o10-bg", {{opacity: 1, duration: 1.0, ease: "power2.inOut"}}, 0.0);
""" + LOGO_JS + f"""tl.to("#o10-cr", {{attr: {{width: 1000}}, duration: 1.1, ease: "expo.out"}}, {t_name - 0.25:.3f});
tl.to("#o10-logo", {{y: -46, duration: 1.4, ease: "power3.inOut"}}, {t_name + 1.3:.3f});
tl.to("#o10-pl", {{strokeDashoffset: 0, duration: 1.5, ease: "power2.inOut"}}, {t_name + 1.6:.3f});
""" + "".join(f'tl.fromTo("#o10-w{i}", {{opacity: 0, y: 22}}, {{opacity: 1, y: 0, duration: 0.6, ease: "expo.out"}}, {w:.3f});\n' for i, w in enumerate(ws))
OV["s10"] = scene_html("s10", html, js)

for sid, h in OV.items():
    open(f"{P}/compositions/o{sid[1:]}.html", "w").write(h)

# ================================================================ progress rail (systems 1-6) across s02..s07
SYS = ["s02", "s03", "s04", "s05", "s06", "s07"]
r0, r1 = SCHED["s02"]["start"], SCHED["s08"]["start"]
segs = "".join(f'<div class="seg"><div class="fill" id="rail-f{i}"></div></div>' for i in range(6))
rail_js = "".join(f'tl.to("#rail-f{i}", {{scaleX: 1, duration: 0.6, ease: "power3.out"}}, {SCHED[sid]["start"] - r0 + 0.4:.3f});\n' for i, sid in enumerate(SYS))
rail_js += "".join(f'tl.to("#rail-f{i}", {{backgroundColor: "{DEEP}", duration: 0.4}}, {SCHED[SYS[i + 1]]["start"] - r0 + 0.3:.3f});\n' for i in range(5))
open(f"{P}/compositions/rail.html", "w").write(f"""<template>
<style>
#root{{position:absolute;inset:0}}
#rail{{position:absolute;left:50%;top:1010px;margin-left:-399px;display:flex;gap:9px;opacity:0}}
.seg{{width:126px;height:6px;border-radius:2px;background:{HAIR};overflow:hidden}}
.fill{{width:100%;height:100%;background:{MINT};transform:scaleX(0);transform-origin:0 50%}}
</style>
<div id="root" data-composition-id="rail" data-width="1920" data-height="1080"><div id="rail">{segs}</div></div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#rail", {{opacity: 0}}, {{opacity: 1, duration: 0.5, ease: "power2.out"}}, 0.3);
{rail_js}
tl.to("#rail", {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {r1 - r0 - 0.5:.3f});
window.__timelines["rail"] = tl;
</script>
</template>""")

# ================================================================ captions
def chunks(text, maxw=7):
    words, out, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or (len(cur) >= 3 and re.search(r"[,.?!:]$", w)):
            out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out
caps, cap_js, srt, n = [], "", [], 0
def ts(x): h, r = divmod(x, 3600); m, r = divmod(r, 60); return f"{int(h):02}:{int(m):02}:{int(r):02},{int(round((r % 1) * 1000)) % 1000:03}"
for sid in SCHED:
    for st in VO[sid]["sentences"]:
        parts = chunks(st["text"]); total = sum(len(p) for p in parts)
        t0 = SCHED[sid]["start"] + SCHED[sid]["vo"] + st["start"]; span = st["end"] - st["start"]
        for p in parts:
            d = span * len(p) / total
            caps.append(f'<div class="cap" id="cap{n}">{p}</div>')
            cap_js += f'tl.fromTo("#cap{n}", {{opacity: 0}}, {{opacity: 1, duration: 0.08}}, {t0:.3f}); tl.to("#cap{n}", {{opacity: 0, duration: 0.08}}, {t0 + d - 0.02:.3f});\n'
            srt.append(f"{n + 1}\n{ts(t0)} --> {ts(t0 + d)}\n{p}\n")
            t0 += d; n += 1
open(f"{P}/compositions/captions.html", "w").write(f"""<template>
<style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;top:930px;transform:translateX(-50%);white-space:nowrap;font-family:'Plus Jakarta Sans',sans-serif;font-weight:600;font-size:36px;color:#fff;background:rgba(10,10,10,.82);padding:8px 18px;border-radius:6px;opacity:0}}
</style>
<div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>{''.join(caps)}</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{cap_js}
window.__timelines["captions"] = tl;
</script>
</template>""")
os.makedirs(f"{P}/out", exist_ok=True)
open(f"{P}/out/behind-the-service-v2.en.srt", "w").write("\n".join(srt))

# ================================================================ root
GRAIN = ("data:image/svg+xml;utf8," +
         "<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23n)'/></svg>")
dhosts = "\n".join(f'<div id="d{sid[1:]}" data-composition-id="d{sid[1:]}" data-composition-src="compositions/d{sid[1:]}.html" data-start="{v["start"]}" data-duration="{v["dur"]}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:1"></div>' for sid, v in SCHED.items() if sid in DRAW)
hosts = "\n".join(f'<div id="o{sid[1:]}" data-composition-id="o{sid[1:]}" data-composition-src="compositions/o{sid[1:]}.html" data-start="{v["start"]}" data-duration="{v["dur"]}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:3"></div>' for sid, v in SCHED.items())
open(f"{P}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-composition-variables='[]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<title>MotorPal | Behind the Service — Extended Edition</title>
<script src="assets/js/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:{OBS}}}
#bg{{position:absolute;inset:0;background-color:{OBS};
  background-image:linear-gradient(#121413 1px,transparent 1px),linear-gradient(90deg,#121413 1px,transparent 1px);
  background-size:48px 48px;background-position:-1px -1px;z-index:0}}
#vig{{position:absolute;inset:0;z-index:8;pointer-events:none;background:radial-gradient(ellipse 75% 70% at 50% 50%,rgba(10,10,10,0) 55%,rgba(10,10,10,.72) 100%)}}
#grain{{position:absolute;inset:0;z-index:9;pointer-events:none;opacity:.035;background-image:url("{GRAIN}");background-size:320px 320px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
<div id="bg" data-layout-ignore></div>
{dhosts}
{hosts}
<div id="rail" data-composition-id="rail" data-composition-src="compositions/rail.html" data-start="{r0}" data-duration="{fr(r1 - r0)}" data-track-index="3" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:5"></div>
<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:7"{'' if CAPTIONS else ' data-hidden'}></div>
<div id="vig" data-layout-ignore></div>
<div id="grain" data-layout-ignore></div>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
""")
print("built: drawings", sorted(DRAW), "overlays", sorted(OV), "captions", n, "total", TOTAL, "captions on" if CAPTIONS else "clean")
