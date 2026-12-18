"""Builds index.html and compositions/*.html for 'Behind the Service'.
Run: python3 tools/build.py [--captions]   (captions on = the captioned master)"""
import sys, os, json, re, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

CAPTIONS = "--captions" in sys.argv
mods = [importlib.import_module(m) for m in ("scenes_a", "scenes_b", "scenes_c") if os.path.exists(f"{P}/tools/{m}.py")]
builders = {}
for m in mods:
    for sid in SCHED:
        if hasattr(m, sid):
            builders[sid] = getattr(m, sid)

os.makedirs(f"{P}/compositions", exist_ok=True)
for sid, fn in builders.items():
    open(f"{P}/compositions/{sid}.html", "w").write(fn())

# ---------------------------------------------------------------- rail (systems 1-6 progress), s02..s07
r0, r1 = SCHED["s02"]["start"], SCHED["s08"]["start"]
segs = "".join(f'<div class="seg" id="rail-g{i}"><div class="fill" id="rail-f{i}"></div></div>' for i in range(6))
rail_js = ""
for i, sid in enumerate(["s02", "s03", "s04", "s05", "s06", "s07"]):
    t = SCHED[sid]["start"] - r0
    rail_js += f'tl.to("#rail-f{i}", {{scaleX: 1, duration: 0.5, ease: "power3.out"}}, {t + 0.4:.3f});\n'
    rail_js += f'tl.to("#rail-n", {{textContent: "{SYSTEMS[i][1]}", duration: 0.01, snap: {{textContent: 1}}}}, {t + 0.4:.3f});\n' if False else ""
    if i > 0:
        rail_js += f'tl.to("#rail-f{i-1}", {{backgroundColor: "{DEEP}", duration: 0.4}}, {t + 0.3:.3f});\n'
rail = f"""<template>
<style>
#root{{position:absolute;inset:0}}
#rail{{position:absolute;left:50%;top:1004px;margin-left:-399px;display:flex;gap:9px;opacity:0}}
.seg{{width:126px;height:6px;border-radius:2px;background:#1F2421;overflow:hidden}}
.fill{{width:100%;height:100%;background:{MINT}}}
</style>
<div id="root" data-composition-id="rail" data-width="1920" data-height="1080"><div id="rail">{segs}</div></div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo(".fill", {{scaleX: 0, transformOrigin: "0% 50%"}}, {{scaleX: 0, duration: 0.01}}, 0);
tl.fromTo("#rail", {{opacity: 0}}, {{opacity: 1, duration: 0.5, ease: "power2.out"}}, 0.3);
{rail_js}
tl.to("#rail", {{opacity: 0, duration: 0.4, ease: "power2.in"}}, {r1 - r0 - 0.45:.3f});
window.__timelines["rail"] = tl;
</script>
</template>"""
open(f"{P}/compositions/rail.html", "w").write(rail)

# ---------------------------------------------------------------- captions (short lines, sentence-timed)
def chunks(text, maxw=7):
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or (len(cur) >= 3 and re.search(r"[,.?!]$", w)):
            out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out

caps, cap_js, n = [], "", 0
for sid in SCHED:
    for s in T[sid]["sentences"]:
        parts = chunks(s["text"])
        total = sum(len(p) for p in parts)
        t0 = SCHED[sid]["start"] + SCHED[sid]["vo"] + s["start"]
        span = s["end"] - s["start"]
        for p in parts:
            d = span * len(p) / total
            caps.append(f'<div class="cap" id="cap{n}">{p}</div>')
            cap_js += f'tl.fromTo("#cap{n}", {{opacity: 0}}, {{opacity: 1, duration: 0.08}}, {t0:.3f}); tl.to("#cap{n}", {{opacity: 0, duration: 0.08}}, {t0 + d - 0.02:.3f});\n'
            t0 += d; n += 1
cap_html = f"""<template>
<style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;top:902px;transform:translateX(-50%);white-space:nowrap;font-family:'Plus Jakarta Sans',sans-serif;font-weight:600;font-size:38px;letter-spacing:-.005em;color:#fff;background:rgba(10,10,10,.82);padding:8px 18px;border-radius:6px;opacity:0}}
</style>
<div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>{''.join(caps)}</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{cap_js}
window.__timelines["captions"] = tl;
</script>
</template>"""
open(f"{P}/compositions/captions.html", "w").write(cap_html)

# ---------------------------------------------------------------- index
hosts = ""
for sid in SCHED:
    s = SCHED[sid]
    if sid not in builders: continue
    hosts += (f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
              f'data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="1" data-track-kind="graphics" '
              f'data-width="1920" data-height="1080" style="z-index:2"></div>\n')
grain = ("data:image/svg+xml;utf8," +
         "<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23n)'/></svg>")
index = f"""<!doctype html>
<html lang="en" data-composition-variables='[]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<title>MotorPal | Behind the Service</title>
<script src="assets/js/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:{OBS}}}
#bg{{position:absolute;inset:0;background-color:{OBS};
  background-image:linear-gradient(#121413 1px,transparent 1px),linear-gradient(90deg,#121413 1px,transparent 1px);
  background-size:48px 48px;background-position:-1px -1px;z-index:0}}
#vig{{position:absolute;inset:0;z-index:8;pointer-events:none;
  background:radial-gradient(ellipse 75% 70% at 50% 50%,rgba(10,10,10,0) 55%,rgba(10,10,10,.72) 100%)}}
#grain{{position:absolute;inset:0;z-index:9;pointer-events:none;opacity:.035;background-image:url("{grain}");background-size:320px 320px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
<div id="bg" data-layout-ignore></div>
{hosts}
<div id="rail" data-composition-id="rail" data-composition-src="compositions/rail.html" data-start="{r0}" data-duration="{fr(r1 - r0)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:5"></div>
<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:7"{'' if CAPTIONS else ' data-hidden'}></div>
<div id="vig" data-layout-ignore></div>
<div id="grain" data-layout-ignore></div>
{'<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="' + str(TOTAL) + '" data-track-index="4" data-volume="1"></audio>' if os.path.exists(f"{P}/assets/audio/mix.wav") else ''}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
open(f"{P}/index.html", "w").write(index)
json.dump({"sched": SCHED, "total": TOTAL}, open(f"{P}/assets/schedule.json", "w"), indent=1)
print("built", sorted(builders), "total", TOTAL, "captions" if CAPTIONS else "clean")
