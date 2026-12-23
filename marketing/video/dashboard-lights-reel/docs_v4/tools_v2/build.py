"""Builds the edit of "Ten more minutes": the 3D plates (v4/film.py) as one picture track, words on top, one clock (tools/timing.py).
python3 tools/build.py            writes index.html and compositions/film.html
python3 tools/build.py plate      also joins the rendered frames into assets/plate.mp4"""
import json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import TOTAL, FPS, S, L, E, P, shots, BEEP, CHAPTERS
R, A, G, K = "#8E150E", "#A65300", "#00623B", "#1F1B18"
SHOT = {n: (a, b) for n, _, a, b in shots()}
if "plate" in sys.argv:
    D = os.environ.get("PLATES", "/tmp/claude-0/s/491817284118/scratchpad/plates"); lst = f"{D}/list.txt"; n = 0
    with open(lst, "w") as f:
        for s, _, a, b in shots():
            for q in sorted(os.listdir(f"{D}/{s}")): assert int(q[:5]) == n, (s, q, n); f.write(f"file '{D}/{s}/{q}'\nduration {1/FPS:.8f}\n"); n += 1
    assert n == round(TOTAL * FPS), (n, TOTAL * FPS)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.35,noise=alls=3:allf=t,fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "13", "-g", "12", "-r", str(FPS), f"{P}/assets/plate.mp4"], check=True)
# (from, to, thin line, bold line, colour, small print)
sh = lambda n: SHOT[n]
C = [(L("hook", 0) - .1, sh("hook")[1], "", "YOUR DASHBOARD|LIGHTS UP.", K), (L("hook", 1), sh("hook2")[1], "", "YOU PANIC.", K), (L("hook", 2), sh("hook3")[1] - .9, "DO YOU KNOW", "WHAT TO DO?", K),
 (L("road", 0, 3), L("road", 1) - .1, "YOU’RE DRIVING", "HOME TO KANDY.", K), (L("road", 1), L("road", 1, 6) - .1, "IT’S MISTY.", "RAINING HARD.", K), (L("road", 1, 6), sh("road1")[1], "YOU’RE", "RUNNING LATE.", K), (L("road", 2), sh("lamp")[1], "THEN", "A LIGHT COMES UP.", A),
 (L("road", 3, 4), L("road", 3, 9) - .1, "“I’M ONLY", "TEN MINUTES AWAY.", K), (L("road", 3, 9), sh("road2")[1], "I’LL JUST", "KEEP DRIVING.”", K), (L("road", 4), L("road", 4, 5) - .1, "IS THAT", "ACTUALLY SAFE?", R), (L("road", 4, 5), S("five") - .15, "IT DEPENDS ON", "WHICH LIGHT IT IS.", K),
 (L("five", 0, 4), sh("five")[1], "FIVE LIGHTS,", "ONE BY ONE.", K),
 (L("eng", 0, 4), sh("d_eng")[1], "NUMBER ONE", "CHECK ENGINE", A), (L("eng", 1), L("eng", 1, 9) - .1, "STAYS ON, AND", "THE CAR FEELS NORMAL?", K), (L("eng", 1, 9), L("eng", 2) - .15, "NO NEED TO PANIC.", "GET IT CHECKED SOON.", A), (L("eng", 2, 2), L("eng", 3) - .1, "FLASHING?", "A LOT MORE SERIOUS.", R), (L("eng", 3), sh("eng")[1], "SLOW DOWN.", "GET IT CHECKED|STRAIGHT AWAY.", R),
 (L("batt", 0, 4), sh("d_batt")[1], "NUMBER TWO", "BATTERY", R), (L("batt", 1), L("batt", 2) - .1, "DO YOU NEED", "A NEW BATTERY?", K), (L("batt", 2), L("batt", 3) - .15, "IT MAY JUST", "NOT BE CHARGING.", R), (L("batt", 3), L("batt", 4) - .15, "ONCE IT RUNS OUT,", "YOUR CAR WILL STOP.", R), (L("batt", 4), sh("batt")[1], "TURN OFF", "THE AC.", K), (L("batt", 5), sh("garage")[1], "HEAD TO", "THE NEAREST|GARAGE.", K),
 (L("brake", 0, 4), sh("d_brake")[1], "NUMBER THREE", "BRAKE WARNING", R), (L("brake", 1), L("brake", 3) - .15, "FIRST, CHECK", "YOUR HANDBRAKE.", K), (L("brake", 3), L("brake", 4) - .15, "LIGHT GOES OFF?", "THAT’S ALL IT WAS.", G), (L("brake", 4), sh("lever")[1], "BUT IF IT", "STAYS ON…", R), (L("brake", 5), L("brake", 6) - .15, "", "DON’T DRIVE.", R), (L("brake", 6, 4), sh("disc")[1], "YOUR BRAKES MIGHT", "NOT STOP IN TIME.", R),
 (L("temp", 0), sh("climb")[1], "UPHILL,", "IN SLOW TRAFFIC.", K), (L("temp", 1, 2), sh("d_temp")[1], "NUMBER FOUR", "TEMPERATURE", R), (L("temp", 2, 2), L("temp", 3) - .15, "YOUR ENGINE", "IS OVERHEATING.", R), (L("temp", 3), L("temp", 3, 5) - .1, "PULL OVER", "SOMEWHERE SAFE.", K), (L("temp", 3, 5), sh("temp")[1], "SWITCH OFF.", "LET IT COOL.", K), (L("temp", 4, 1), L("temp", 4, 10) - .1, "DON’T OPEN THE CAP", "WHILE IT’S HOT.", R), (L("temp", 4, 10), sh("cap")[1], "THE STEAM CAN", "BURN YOU BADLY.", R),
 (L("oil", 0), sh("d_oil")[1], "NUMBER FIVE", "THE MOST SERIOUS.", R), (L("oil", 1), sh("oil")[1], "", "OIL PRESSURE", R),
 (sh("engine")[0] + .1, L("oil", 3) - .15, "OIL STOPS METAL", "RUBBING ON METAL.", K), (L("oil", 3), L("oil", 4) - .15, "WITHOUT IT,", "THE PARTS GRIND.", A), (L("oil", 4), sh("engine")[1], "THE ENGINE CAN", "LOCK UP.", R),
 (L("oil", 5), L("oil", 6) - .1, "NOT JUST", "AN OIL TOP UP.", K), (L("oil", 6), L("oil", 7) - .15, "A REBUILD, OR", "A NEW ENGINE.", R), (L("oil", 7), sh("bill")[1], "THAT CAN COST YOU", "LAKHS.", R),
 (L("oil", 8, 7), L("oil", 8, 13) - .1, "PULL OVER.", "SWITCH OFF.", K), (L("oil", 8, 13), sh("pull")[1], "AND", "CALL FOR HELP.", K),
 (L("home", 0, 8), L("home", 1) - .15, "DON’T PANIC.", "DON’T GUESS.", K), (L("home", 1), L("home", 1, 6) - .1, "FIND OUT", "WHAT IT MEANS.", K), (L("home", 1, 6), sh("home")[1], "AND GET HOME", "SAFELY.", K),
 (L("next", 0, 6), L("next", 0, 9) - .05, "", "ABS BRAKES", A), (L("next", 0, 9), L("next", 0, 12) - .05, "", "AIRBAGS", A), (L("next", 0, 12), L("next", 1) - .1, "", "POWER STEERING", A), (L("next", 1), sh("next")[1], "MORE SIGNS IN", "OUR NEXT VIDEO.", R)]
DARK = {"hook", "hook2", "hook3", "lamp", "road1", "road2", "five", "garage", "climb", "pull", "home", "engine"} | {n for n in SHOT if n.startswith("d_")}
at = lambda t: next(n for n, (a, b) in SHOT.items() if a <= t + .1 < b)
C = [(a, b, l, h, {R: "#FF8571", A: "#FFB740", K: "#FFF4E4"}.get(c, c) if at(a) in DARK else c) for a, b, l, h, c in C]
fit = lambda q, m, tr: min(m if q != "LAKHS." else 190, int(890 / (max(len(y) for y in q.split("|")) * (.665 + tr))))
cards, J = [], []; j = J.append
for i, (a, b, l, h, c) in enumerate(C):
    dk = at(a) in DARK; b -= .06; ink = "#FFF4E4" if dk else K; sp = lambda t, k: "".join(f'<span class="w"><i class="{k}{i}">{w}</i></span> ' for w in t.split(" "))
    cards.append(f'<div class="card" id="c{i}"{" style=\"top:214px\"" if i == 0 else ""}>' + (f'<div class="l" style="font-size:{fit(l,56,.2)}px;color:{ink}">{sp(l,"l")}</div>' if l else "") + f'<div class="h" style="font-size:{fit(h,68 if i == 0 else 80,.12)}px;color:{c}">' + "".join(f"<div>{sp(q,'h')}</div>" for q in h.split("|")) + "</div></div>")
    j(f'tl.set("#c{i}",{{opacity:1}},{a-.06:.3f});tl.fromTo("#c{i} i",{{yPercent:115}},{{yPercent:0,duration:.5,stagger:.055,ease:"power3.out",immediateRender:false}},{a-.06:.3f});tl.to("#c{i} i",{{yPercent:-115,duration:.24,ease:"power2.in"}},{b-.26:.3f});tl.set("#c{i}",{{opacity:0}},{b:.3f});')
for i, (n, _, a, b) in enumerate(shots()):   # the picture is always drifting, a different way each shot
    z0, z1, x0, x1 = [(1.03, 1.075, 0, 0), (1.045, 1.045, 14, -14), (1.08, 1.035, 0, 0), (1.045, 1.06, -12, 12)][i % 4]
    if b - a > 6 and n not in ("bill", "next", "lever"): z1 = max(z0, z1) + .07   # long shots lean in slowly while she explains
    if n == "tag": z0, z1, x0, x1 = 1.03, 1.0, 0, 0
    if n.startswith("hook") or n == "engine": z0, z1, x0, x1 = 1.05, 1.05, 0, 0
    j(f'tl.fromTo("#pw",{{scale:{z0},x:{x0},y:0}},{{scale:{z1},x:{x1},y:0,duration:{b-a:.3f},ease:"none",immediateRender:{"true" if i==0 else "false"}}},{a:.3f});')
# shake: hard at the first alarm, then a nervous tremble; and once when the engine seizes
def shake(t0, t1, amp, tag=""):
    n = int((t1 - t0) / .05)
    for i in range(n):
        g = amp * (1 - i / n) if tag else amp * (.35 + .65 * max(0, 1 - ((t0 + i * .05 - .12) % .4) / .22)); x, y = g * math.sin(i * 2.399 + 1), g * math.cos(i * 3.77)
        j(f'tl.set("#shk",{{x:{x:.1f},y:{y:.1f},rotation:{x*.03:.3f}}},{t0+i*.05:.3f});')
    j(f'tl.set("#shk",{{x:0,y:0,rotation:0}},{t1:.3f});')
SZ = L("oil", 4, 8) + .2; H0, H1 = BEEP(); shake(.12, H0 - .02, 11); shake(L("oil", 3, 5), SZ - .02, 4); shake(SZ, SZ + .5, 26, "x"); [shake(q, q + .3, 12, "x") for q in (L("oil", 6, 4) + .2, L("oil", 6, 9) + .2)]
for i in range(int((H1 - H0) / .05) - 1): g = 3 + 19 * (i * .05 / (H1 - H0)) ** 2; j(f'tl.set("#shk",{{x:{g*math.sin(i*2.399):.1f},y:{g*math.cos(i*3.77):.1f},rotation:{g*.03*math.sin(i*2.399):.3f}}},{H0+i*.05:.3f});')
j(f'tl.set("#shk",{{x:0,y:0,rotation:0}},{H1:.3f});')
q = .12
while q < H0 - .3: j(f'tl.fromTo("#red",{{opacity:0}},{{opacity:.8,duration:.05,ease:"none",immediateRender:false}},{q:.3f});tl.to("#red",{{opacity:.12,duration:.2,ease:"power1.in"}},{q+.15:.3f});'); q += .4
j(f'tl.fromTo("#red",{{opacity:.12}},{{opacity:1,duration:{H1-H0-.02:.3f},ease:"power2.in",immediateRender:false}},{H0:.3f});tl.set("#red",{{opacity:0}},{H1:.3f});')   # one long build, no flicker
# black and silence after the beep, then the road fades up; every chapter after that opens out of a soft fade
j(f'tl.set("#dip",{{opacity:1}},{H1:.3f});tl.to("#dip",{{opacity:0,duration:1.5,ease:"power1.inOut"}},{H1+.75:.3f});')
for c in CHAPTERS: j(f'tl.fromTo("#dip",{{opacity:0}},{{opacity:1,duration:.5,ease:"power1.in",immediateRender:false}},{S(c)-.5:.3f});tl.to("#dip",{{opacity:0,duration:.6,ease:"power1.out"}},{S(c)+.02:.3f});')
for n in DARK: a, b = SHOT[n]; j(f'tl.set("#top",{{opacity:1}},{a:.3f});tl.set("#top",{{opacity:0}},{b-.002:.3f});')
RAIN = ("road1", "road2", "garage", "climb", "pull", "home")
for n in RAIN:
    a, b = SHOT[n]; g = .5 if n == "home" else 1
    j(f'tl.set("#rain",{{opacity:{g}}},{a:.3f});tl.set("#rain",{{opacity:0}},{b:.3f});')
    for k, (dy, d) in enumerate(((960, .62), (960, .9))): j(f'tl.fromTo("#r{k}",{{x:0,y:-960}},{{x:{-dy*.16:.0f},y:0,duration:{d},repeat:{math.ceil((b-a)/d)-1},ease:"none",immediateRender:false}},{a:.3f});')
nm, tg = L("tag", 0), L("tag", 1)
KL = .78; LX0, LY0 = 540 - (1190 - 40) / 2 * KL, 640; MW = 2 * 160 * KL   # the logo file's own proportions, centred on the frame
svg = open(f"{P}/assets/logo/motorpal-logo-dark.svg").read(); SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', svg)
# the real logo: the dial comes to the centre, its needle swings up, then it moves aside and the name slides out from behind it
g0 = S("tag"); lock = nm - .12
for i in range(4): j(f'tl.fromTo("#g{i}",{{opacity:0,rotation:-50,svgOrigin:"256 282"}},{{opacity:1,rotation:0,duration:.6,ease:"power3.out",immediateRender:true}},{g0+.35+.11*i:.3f});')
j(f'tl.fromTo("#tile",{{opacity:0,scale:.82,svgOrigin:"256 256"}},{{opacity:1,scale:1,duration:.5,ease:"power3.out",immediateRender:true}},{g0+.05:.3f});')
j(f'tl.fromTo("#hub",{{opacity:0}},{{opacity:1,duration:.25}},{g0+.3:.3f});tl.fromTo("#needle",{{opacity:0,rotation:-150,svgOrigin:"256 282"}},{{opacity:1,rotation:0,duration:1.1,ease:"back.out(1.5)",immediateRender:true}},{g0+.75:.3f});')
j(f'tl.fromTo("#dial",{{x:{540-LX0-MW/2:.1f},scale:1.75}},{{x:0,scale:1,duration:.7,ease:"power3.inOut",immediateRender:true}},{lock-.35:.3f});')
j(f'tl.fromTo("#nm i",{{xPercent:-104}},{{xPercent:0,duration:.75,ease:"power3.out",immediateRender:true}},{lock:.3f});')
j(f'tl.fromTo("#rule",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power2.inOut"}},{tg-.5:.3f});')
for i in range(3): j(f'tl.fromTo("#tw{i}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},{L("tag",1,i)-.05:.3f});')
bt = L("tag", 2)
j(f'tl.fromTo("#tw3",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.42,ease:"power4.out"}},{bt-.04:.3f});')
j(f'tl.fromTo("#man",{{opacity:0}},{{opacity:1,duration:.4}},{L("next",1)+.5:.3f});tl.to("#man",{{opacity:0,duration:.2}},{sh("next")[1]-.3:.3f});')
# steam from the radiator cap: soft puffs that rise, spread and thin out
ST = []; t0, t1 = L("temp", 4, 3) - .3, sh("cap")[1]; i = 0
while t0 + .11 * i < t1 - .3:
    q = t0 + .11 * i; sd = 1 if i % 2 else -1; w = 150 + (i * 53) % 110; x = 540 + sd * (205 + (i * 29) % 40); dx = sd * (60 + (i * 41) % 130); ST.append(f'<div class="st" id="st{i}" style="left:{x-w/2:.0f}px;top:{985-w/2:.0f}px;width:{w}px;height:{w}px"></div>')
    j(f'tl.fromTo("#st{i}",{{x:0,y:0,scale:.35}},{{x:{dx},y:{-330-(i*67)%170},scale:{2.0+(i%4)*.25},duration:1.7,ease:"power1.out",immediateRender:false}},{q:.3f});tl.fromTo("#st{i}",{{opacity:0}},{{opacity:.62,duration:.25,immediateRender:false}},{q:.3f});tl.to("#st{i}",{{opacity:0,duration:{min(1.4,t1-q-.27):.3f},ease:"none"}},{q+.26:.3f});'); i += 1
j(f'tl.set(".st",{{opacity:0}},{t1:.3f});')
for i2 in range(16):   # smoke when the engine seizes
    q = SZ + .1 + .09 * i2; e = sh("engine")[1]; w = 190 + (i2 * 53) % 120; x = 540 + (-1) ** i2 * ((i2 * 37) % 150)
    if q > e - .35: break
    ST.append(f'<div class="st sm" id="sm{i2}" style="left:{x-w/2:.0f}px;top:{1330-w/2:.0f}px;width:{w}px;height:{w}px"></div>')
    j(f'tl.fromTo("#sm{i2}",{{x:0,y:0,scale:.4}},{{x:{(-1)**i2*(40+(i2*41)%90)},y:{-420-(i2*67)%200},scale:2.3,duration:1.9,ease:"power1.out",immediateRender:false}},{q:.3f});tl.fromTo("#sm{i2}",{{opacity:0}},{{opacity:.5,duration:.3,immediateRender:false}},{q:.3f});tl.set("#sm{i2}",{{opacity:0}},{e:.3f});')
def streaks(k, n, ln, op, w):   # one 960 px tile of rain, stacked three times so it can fall for ever
    d = "".join(f'M{(i*197.3+k*61)%1500:.0f} {(i*131.7+k*40)%960:.0f}l{-ln*.16:.1f} {ln*(.7+.6*((i*.37)%1)):.0f}' for i in range(n)); d3 = "".join(f'<g transform="translate(0 {960*m})"><path d="{d}"/></g>' for m in range(-1, 4))
    return f'<div id="r{k}"><svg width="1500" height="2880" viewBox="0 0 1500 2880" fill="none" stroke="#E4ECEF" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round">{d3}</svg></div>'
RN = streaks(0, 70, 120, .34, 2.6) + streaks(1, 110, 70, .2, 1.6)
FONTS = "".join(f"@font-face{{font-family:'Plus Jakarta Sans';src:url('assets/fonts/plus-jakarta-sans/PlusJakartaSans-{n}.ttf');font-weight:{w}}}" for n, w in [("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700), ("ExtraBold", 800)])
film = f"""<template><style>{FONTS}
#root{{position:absolute;inset:0;width:1080px;height:1920px;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif}}
.st{{position:absolute;opacity:0;border-radius:50%;background:radial-gradient(circle,rgba(255,252,246,.95) 0,rgba(255,250,242,.55) 35%,rgba(255,248,238,0) 70%)}}.card{{position:absolute;left:60px;top:268px;width:960px;text-align:center;opacity:0;white-space:nowrap}}.w{{display:inline-block;overflow:hidden;vertical-align:top;padding:.04em 0}}.w i{{display:inline-block;font-style:normal}}
.l{{font-weight:300;letter-spacing:.2em;margin-right:-.2em;line-height:1.25}}.h{{font-weight:800;letter-spacing:.12em;margin-right:-.12em;line-height:1.2;margin-top:12px}}
#rain{{position:absolute;inset:0;opacity:0;overflow:hidden}}#rain div{{position:absolute;left:-200px;top:0;width:1500px;height:2880px}}#red{{position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse 72% 62% at 50% 46%,rgba(255,30,10,0) 45%,rgba(220,10,0,.75) 100%)}}
#top{{position:absolute;left:0;top:0;width:1080px;height:760px;opacity:0;background:linear-gradient(rgba(12,17,22,.72),rgba(12,17,22,.6) 45%,rgba(12,17,22,0))}}
#dip{{position:absolute;inset:0;opacity:0;background:#0B0D0E}}
.sm{{background:radial-gradient(circle,rgba(150,144,138,.8) 0,rgba(120,114,108,.4) 40%,rgba(100,95,90,0) 70%)}}
#logo{{position:absolute;left:{LX0:.1f}px;top:{LY0}px;width:0;height:0}}#dial{{position:absolute;left:0;top:0;width:{MW:.1f}px;height:{MW:.1f}px;overflow:visible}}
#nm{{position:absolute;left:{(410-40)*KL:.1f}px;top:0;height:{MW:.1f}px;width:{(1310-410)*KL:.0f}px;overflow:hidden;white-space:nowrap;font-weight:700;font-size:{190*KL:.1f}px;letter-spacing:{-7.6*KL:.2f}px;color:#0B0B0F}}#nm i{{position:absolute;left:0;top:{(222-190*.985)*KL:.1f}px;font-style:normal;line-height:1.26}}
#rule{{position:absolute;left:510px;top:{LY0+MW+42:.0f}px;width:60px;height:3px;background:{K}}}#tg{{position:absolute;left:0;top:{LY0+MW+78:.0f}px;width:1080px;display:flex;justify-content:center;align-items:baseline;gap:16px;font-size:60px;font-weight:400;letter-spacing:.01em;color:{K}}}#tg b{{font-weight:800;color:#006E47;font-size:76px}}#tw3{{display:inline-block}}
#man{{position:absolute;left:0;top:456px;width:1080px;text-align:center;font-size:32px;font-weight:500;color:{K}}}</style>
<div id="root" data-composition-id="film" data-width="1080" data-height="1920" data-layout-allow-overflow><div id="rain">{RN}</div><div id="red"></div><div id="top"></div>{''.join(ST)}{''.join(cards)}
<div id="man">Signs differ between models. Check your owner’s manual.</div>
<div id="logo"><div id="nm"><i>Motor<span style="color:#006E47">Pal</span></i></div><svg id="dial" viewBox="0 0 512 512"><rect id="tile" width="512" height="512" rx="120" fill="#050505"/>{"".join(f'<path id="g{i}" d="{d}" fill="#00A86B"/>' for i, d in enumerate(SEG))}<path id="needle" d="M256 282L352 232" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none"/><circle id="hub" cx="256" cy="282" r="30" fill="#FFFFFF"/></svg></div><div id="rule"></div><div id="tg">{''.join(f'<span id="tw{i}">{w}</span>' for i, w in enumerate(['Know','your','vehicle','<b>better.</b>']))}</div><div id="dip"></div></div>
<script>(function(){{const tl=gsap.timeline({{paused:true}});
{chr(10).join(q for q in J if '#pw' not in q and '#shk' not in q)}
window.__timelines["film"]=tl;}})();</script></template>"""
os.makedirs(f"{P}/compositions", exist_ok=True); open(f"{P}/compositions/film.html", "w").write(film)
open(f"{P}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-composition-variables='[]'><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/><title>MotorPal | Ten more minutes</title><script src="assets/js/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#3E3732}}#shk,#pw{{position:absolute;inset:0;transform-origin:50% 55%}}#plate{{width:1080px;height:1920px;display:block}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="shk"><div id="pw"><video id="plate" class="clip" src="assets/plate.mp4" muted playsinline data-start="0" data-duration="{TOTAL}" data-track-index="0"></video></div></div>
<div id="film" data-composition-id="film" data-composition-src="compositions/film.html" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:2"></div>
<script>window.__timelines=window.__timelines||{{}};(function(){{const tl=gsap.timeline({{paused:true}});{chr(10).join(q for q in J if '#pw' in q or '#shk' in q)}
window.__timelines["main"]=tl;}})();</script>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
</div></body></html>""")
print("total", TOTAL, "cards", len(C))
