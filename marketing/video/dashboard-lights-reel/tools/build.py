"""Builds the edit of "Ten more minutes": the 3D plates (v4/film.py) as one picture track, words on top, one clock (tools/timing.py).
python3 tools/build.py            writes index.html and compositions/film.html
python3 tools/build.py plate      also joins the rendered frames into assets/plate.mp4"""
import json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import TOTAL, FPS, S, L, E, P, shots, BEEP, TURN, CHAPTERS, OPENERS
R, A, G, K = "#8E150E", "#944900", "#00623B", "#1F1B18"
SHOT = {n: (a, b) for n, _, a, b in shots()}
if "plate" in sys.argv:
    D = os.environ.get("PLATES", "/tmp/claude-0/s/491817284118/scratchpad/plates"); n = 0
    from transitions import bake; TX = bake(D)
    import shutil; seq = f"{D}/_seq"; shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)   # numbered pictures at a fixed rate: a concat list doubles and skips frames
    if True:
        for s, _, a, b in shots():
            for q in sorted(os.listdir(f"{D}/{s}")): assert int(q[:5]) == n, (s, q, n); os.symlink(TX.get(n, f"{D}/{s}/{q}"), f"{seq}/{n:05d}.jpg"); n += 1
    assert n == round(TOTAL * FPS), (n, TOTAL * FPS)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{seq}/%05d.jpg", "-vf", f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.35,noise=alls=2:allf=t,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "13", "-g", "12", "-r", str(FPS), f"{P}/assets/plate.mp4"], check=True)
# (from, to, thin line, bold line, colour, small print)
sh = lambda n: SHOT[n]
C = [(-1, sh("hook")[1], "YOUR DASHBOARD", "LIGHTS UP.", K), (L("hook", 1), sh("hook2")[1], "", "YOU PANIC.", K), (L("hook", 2), BEEP()[1] + .1, "DO YOU KNOW", "WHAT TO DO?", K),
 (L("road", 0) - .1, sh("road1")[1], "YOU’RE DRIVING", "HOME TO KANDY.", K), (L("road", 2), sh("lamp")[1], "THEN", "A LIGHT COMES UP.", A),
 (L("road", 3, 4), L("road", 3, 8) - .08, "“I’M", "TEN MINUTES AWAY.", K), (L("road", 3, 8), sh("road2")[1], "I’LL JUST", "KEEP DRIVING.”", K), (L("road", 4), L("road", 4, 4) - .05, "BUT", "IS THAT SAFE?", R), (L("road", 4, 5), sh("five")[1], "THAT DEPENDS", "ON THE LIGHT.", K),
 (L("eng", 0) + .1, sh("d_eng")[1], "NUMBER ONE", "CHECK ENGINE", A), (L("eng", 1), L("eng", 2) - .1, "STAYS ON?", "GET IT CHECKED SOON.", A), (L("eng", 2), sh("eng")[1], "FLASHING?", "EASE OFF.|STOP SAFELY.", R),
 (TURN("batt"), sh("d_batt")[1], "NUMBER TWO", "BATTERY", R), (L("batt", 1), L("batt", 2) - .1, "YOU MAY NOT", "NEED A NEW ONE.", K), (L("batt", 2, 4), L("batt", 3) - .1, "IT JUST", "ISN’T CHARGING.", R), (L("batt", 3), sh("batt")[1], "TURN OFF", "THE AC.", K),
 (L("batt", 3, 5), L("batt", 3, 11) - .1, "HEAD TO", "THE NEAREST|GARAGE.", K), (L("batt", 3, 11) - .02, sh("garage")[1], "ENGINE HEATING UP TOO?", "STOP.", R),
 (TURN("brake"), sh("d_brake")[1], "NUMBER THREE", "BRAKES", R), (L("brake", 1), L("brake", 3) - .1, "CHECK YOUR HANDBRAKE", "FULLY DOWN?", K), (L("brake", 3), sh("lever")[1], "STILL ON?", "STOP SAFELY.", R), (L("brake", 4), sh("disc")[1], "PLEASE", "DON’T DRIVE.", R),
 (TURN("temp"), sh("d_temp")[1], "NUMBER FOUR", "TEMPERATURE", R), (L("temp", 2) + .1, L("temp", 3) - .1, "YOUR ENGINE", "IS OVERHEATING.", R), (L("temp", 3), sh("temp")[1], "PULL OVER. SWITCH OFF.", "LET IT COOL.", R), (L("temp", 4, 1), sh("cap")[1], "DON’T OPEN THE CAP", "WHILE IT’S HOT.", R),
 (TURN("oil"), sh("d_oil")[1], "NUMBER FIVE", "THE MOST SERIOUS.", R), (L("oil", 1, 1), sh("oil")[1], "OIL PRESSURE", "STOP NOW.", R),
 (L("oil", 3), L("oil", 4) - .08, "WITHOUT OIL,", "THE PARTS GRIND.", A), (L("oil", 4), sh("engine")[1], "UNTIL", "THE ENGINE LOCKS.", R),
 (L("oil", 5, 2), L("oil", 6) - .1, "A REBUILD, OR", "A NEW ENGINE.", K), (L("oil", 6), sh("bill")[1], "THAT CAN COST YOU", "LAKHS.", R), (L("oil", 7), L("oil", 7, 5) - .08, "PULL OVER.", "SWITCH OFF.", R), (L("oil", 7, 5), sh("pull")[1], "AND", "CALL FOR HELP.", K),
 (S("home") + .3, sh("home")[1], "DON’T GUESS.", "SAVE THIS.", G)]
DARK = {"hook", "hook2", "hook3", "lamp", "road1", "road2", "five", "garage", "pull", "engine"} | {n for n in SHOT if n.startswith("d_")}
at = lambda t: next(n for n, (a, b) in SHOT.items() if a <= max(0, t + .1) < b)
C = [(a, b, l, h, {R: "#FF8571", A: "#FFB740", K: "#FFF4E4"}.get(c, c) if at(a) in DARK else c) for a, b, l, h, c in C]
HS, LS = 84, 50
fit = lambda q, m, w: min(m, int(930 / (max(len(y) for y in q.split("|")) * w)))
cards, J = [], []; j = J.append
for i, (a, b, l, h, c) in enumerate(C):
    dk = at(a) in DARK; b -= .06; ink = "#FFF4E4" if dk else K; sp = lambda t, k: "".join(f'<span class="w"><i class="{k}{i}">{w}</i></span> ' for w in t.split(" "))
    cards.append(f'<div class="card" id="c{i}">' + f'<div class="l" style="font-size:{fit(l or "A",LS,.82)}px;color:{ink}">{sp(l,"l") if l else "&nbsp;"}</div>' + f'<div class="h" style="font-size:{160 if h == "LAKHS." else fit(h,HS,.72)}px;color:{c}">' + "".join(f"<div>{sp(q,'h')}</div>" for q in h.split("|")) + "</div></div>")
    if a < 0: j(f'tl.set("#c{i}",{{opacity:1}},0);tl.to("#c{i} i",{{yPercent:-115,duration:.2,ease:"power2.in"}},{b-.2:.3f});tl.set("#c{i}",{{opacity:0}},{b:.3f});'); continue   # already there on the very first frame
    j(f'tl.set("#c{i} i",{{yPercent:115}},{a-.1:.3f});tl.set("#c{i}",{{opacity:1}},{a-.06:.3f});tl.fromTo("#c{i} i",{{yPercent:115}},{{yPercent:0,duration:.45,stagger:.035,ease:"expo.out",immediateRender:false}},{a-.06:.3f});tl.to("#c{i} i",{{yPercent:-115,duration:.18,ease:"power2.in"}},{b-.2:.3f});tl.set("#c{i}",{{opacity:0}},{b:.3f});')
zz = 1.03
for i, (n, _, a, b) in enumerate(shots()):   # one slow breath in and out; each shot starts exactly where the last one ended, so nothing jumps at a cut
    z0 = zz; z1 = 1.05 if n.startswith("hook") else min(1.07, z0 + .009 * (b - a)) if i % 2 else max(1.03, z0 - .009 * (b - a)); zz = z1
    if n in OPENERS or n == "road1": z0 = 1.03 if i % 2 else 1.055; z1 = zz = min(1.07, z0 + .009 * (b - a)) if i % 2 else 1.03
    if n == "hook": z0 = 1.05
    if n == "home": z0 = z1 = zz = 1.0   # the summary holds still, so it can be read and screenshotted
    j(f'tl.fromTo("#pw",{{scale:{z0:.4f}}},{{scale:{z1:.4f},duration:{b-a:.3f},ease:"none",immediateRender:{"true" if i==0 else "false"}}},{a:.3f});')
# shake: hard at the first alarm, then a nervous tremble; and once when the engine seizes
WB = lambda t: (math.sin(t * 47) * .6 + math.sin(t * 29 + 1) * .4, math.cos(t * 41) * .55 + math.sin(t * 23 + 2) * .45)   # smooth hand-held tremble, set on every frame
def put_shake(i, g): x, y = WB(i / FPS); j(f'tl.set("#shk",{{x:{g*x:.2f},y:{g*y:.2f},rotation:{g*x*.025:.4f}}},{i/FPS:.4f});')
def shake(t0, t1, amp, tag=""):
    a, b = round(t0 * FPS), round(t1 * FPS)
    for i in range(a, b): put_shake(i, amp * (1 - (i - a) / (b - a)) ** 2 if tag else amp * min(1, (i - a) / 4))
    j(f'tl.set("#shk",{{x:0,y:0,rotation:0}},{b/FPS:.4f});')
SZ = E("oil", 4) - .02; H0, H1 = BEEP(); shake(0, H0, 9); shake(L("oil", 3, 1), SZ - .02, 4); shake(SZ, SZ + .5, 26, "x"); [shake(q, q + .3, 12, "x") for q in (L("oil", 5, 5) + .15, L("oil", 5, 9) + .15)]
for i in range(round(H0 * FPS), round(H1 * FPS)): put_shake(i, 9 + 11 * ((i / FPS - H0) / (H1 - H0)) ** 2)
RS = S("road")
for i in range(round(H1 * FPS), round(RS * FPS)): put_shake(i, 20 * (1 - (i / FPS - H1) / (RS - H1)) ** 2)
j(f'tl.set("#shk",{{x:0,y:0,rotation:0}},{RS:.3f});')
q = 0
while q < H0 - .3: j(f'tl.fromTo("#red",{{opacity:0}},{{opacity:.8,duration:.05,ease:"none",immediateRender:false}},{q:.3f});tl.to("#red",{{opacity:.12,duration:.2,ease:"power1.in"}},{q+.15:.3f});'); q += .4
j(f'tl.fromTo("#red",{{opacity:.12}},{{opacity:1,duration:{H1-H0-.02:.3f},ease:"power2.in",immediateRender:false}},{H0:.3f});tl.to("#red",{{opacity:0,duration:.5,ease:"power1.inOut"}},{H1:.3f});')   # one long build, no flicker
# black and silence after the beep, then the road fades up; every chapter after that opens out of a soft fade
j(f'tl.to("#dip",{{opacity:1,duration:{RS-H1-.02:.3f},ease:"sine.inOut"}},{H1:.3f});tl.to("#dip",{{opacity:0,duration:1.1,ease:"sine.inOut"}},{RS+.03:.3f});')
for c in CHAPTERS: j(f'tl.fromTo("#dip",{{opacity:0}},{{opacity:1,duration:.32,ease:"sine.in",immediateRender:false}},{S(c)-.34:.3f});tl.to("#dip",{{opacity:0,duration:.38,ease:"power1.out"}},{S(c)+.02:.3f});')
def fade(el, on):   # follows the picture: fades with a dissolve, switches at a hard cut
    last = 0; j(f'tl.set("{el}",{{opacity:0}},0);')
    for n, _, a, b in shots():
        v = on(n)
        if v != last:
            w = 0 if n in HARD else .34 if n in MORPH else .24
            j(f'tl.set("{el}",{{opacity:{v}}},{a:.3f});' if not w else f'tl.fromTo("{el}",{{opacity:{last}}},{{opacity:{v},duration:{2*w:.2f},ease:"sine.inOut",immediateRender:false}},{a-w:.3f});')
        last = v
from transitions import HARD, MORPH
fade("#top", lambda n: int(n in DARK))
RAIN = ("road1", "road2", "garage", "pull")
fade("#rain", lambda n: int(n in RAIN))
for k, d in enumerate((.62, .9)): j(f'tl.fromTo("#r{k}",{{x:0,y:-960}},{{x:-154,y:0,duration:{d},repeat:{math.ceil(TOTAL/d)-1},ease:"none"}},0);')   # one unbroken fall, so it never restarts in view
CH5 = CHAPTERS[:5]; e5 = S("home")
j(f'tl.fromTo("#prog",{{opacity:0}},{{opacity:1,duration:.4}},{S("eng")+.1:.3f});tl.to("#prog",{{opacity:0,duration:.3}},{e5-.25:.3f});')
for i, c in enumerate(CH5): j(f'tl.fromTo("#pg{i}",{{scaleX:0}},{{scaleX:1,duration:{(S(CHAPTERS[i+1]) - S(c)):.3f},ease:"none"}},{S(c):.3f});')
nm, tg = L("tag", 0), L("tag", 1)
KL = .78; LX0, LY0 = 540 - (1190 - 40) / 2 * KL, 640; MW = 2 * 160 * KL   # the logo file's own proportions, centred on the frame
svg = open(f"{P}/assets/logo/motorpal-logo-dark.svg").read(); SEG = re.findall(r'<path id="segment-[^"]+" d="([^"]+)"', svg)
# the real logo: the dial comes to the centre, its needle swings up, then it moves aside and the name slides out from behind it
g0 = S("tag"); lock = nm - .02
for i in range(4): j(f'tl.fromTo("#g{i}",{{opacity:0,rotation:-50,svgOrigin:"256 282"}},{{opacity:1,rotation:0,duration:.35,ease:"power3.out",immediateRender:true}},{g0+.05+.05*i:.3f});')
j(f'tl.fromTo("#tile",{{opacity:0,scale:.82,svgOrigin:"256 256"}},{{opacity:1,scale:1,duration:.3,ease:"power3.out",immediateRender:true}},{g0+.0:.3f});')
j(f'tl.fromTo("#hub",{{opacity:0}},{{opacity:1,duration:.15}},{g0+.1:.3f});tl.fromTo("#needle",{{opacity:0,rotation:-150,svgOrigin:"256 282"}},{{opacity:1,rotation:0,duration:.55,ease:"back.out(1.4)",immediateRender:true}},{g0+.15:.3f});')
j(f'tl.fromTo("#dial",{{x:{540-LX0-MW/2:.1f},scale:1.75}},{{x:0,scale:1,duration:.5,ease:"power3.inOut",immediateRender:true}},{lock-.22:.3f});')
j(f'tl.fromTo("#nm i",{{xPercent:-104}},{{xPercent:0,duration:.55,ease:"power3.out",immediateRender:true}},{lock:.3f});')
for i in range(3): j(f'tl.fromTo("#tw{i}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},{L("tag",1,i)-.05:.3f});')
bt = L("tag", 2)
j(f'tl.fromTo("#tw3",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.42,ease:"power4.out"}},{bt-.04:.3f});')
BD = [("CHECK IT SOON.", "Flashing? Stop safely", A), ("NEAREST GARAGE.", "Heating up too? Stop", R), ("HANDBRAKE DOWN?", "Still on? Don’t drive", R), ("STOP. LET IT COOL.", "Don’t open the hot cap", R), ("STOP. CALL FOR HELP.", "Switch the engine off", R)]
b0, b1 = sh("home"); BY = [622, 806, 990, 1174, 1356]
for i in range(5): j(f'tl.fromTo("#bd{i}",{{opacity:0,x:26}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{b0+.5+.22*i:.3f});')
j(f'tl.fromTo("#man",{{opacity:0}},{{opacity:1,duration:.35}},{b0+1.9:.3f});tl.to("#board",{{opacity:0,duration:.15}},{b1-.15:.3f});')
# steam from the radiator cap: soft puffs that rise, spread and thin out
ST = []; t0, t1 = L("temp", 4, 3) - .3, sh("cap")[1]; i = 0
while t0 + .11 * i < t1 - .3:
    q = t0 + .11 * i; sd = 1 if i % 2 else -1; w = 150 + (i * 53) % 110; x = 540 + sd * (205 + (i * 29) % 40); dx = sd * (60 + (i * 41) % 130); ST.append(f'<div class="st" id="st{i}" style="left:{x-w/2:.0f}px;top:{985-w/2:.0f}px;width:{w}px;height:{w}px"></div>')
    j(f'tl.fromTo("#st{i}",{{x:0,y:0,scale:.35}},{{x:{dx},y:{-250-(i*67)%150},scale:{2.0+(i%4)*.25},duration:1.7,ease:"power1.out",immediateRender:false}},{q:.3f});tl.fromTo("#st{i}",{{opacity:0}},{{opacity:.62,duration:.25,immediateRender:false}},{q:.3f});tl.to("#st{i}",{{opacity:0,duration:{min(1.4,t1-q-.27):.3f},ease:"none"}},{q+.26:.3f});'); i += 1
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
.st{{position:absolute;opacity:0;border-radius:50%;background:radial-gradient(circle,rgba(255,252,246,.95) 0,rgba(255,250,242,.55) 35%,rgba(255,248,238,0) 70%)}}.card{{position:absolute;left:60px;top:328px;width:960px;text-align:center;opacity:0;white-space:nowrap}}.w{{display:inline-block;overflow:hidden;vertical-align:top;padding:.04em 0}}.w i{{display:inline-block;font-style:normal}}
.l{{font-weight:400;letter-spacing:.14em;margin-right:-.14em;height:58px;line-height:58px}}.h{{font-weight:800;letter-spacing:.05em;margin-right:-.05em;line-height:1.16;margin-top:8px}}
#rain{{position:absolute;inset:0;opacity:0;overflow:hidden}}#rain div{{position:absolute;left:-200px;top:0;width:1500px;height:2880px}}#red{{position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse 72% 62% at 50% 46%,rgba(255,30,10,0) 45%,rgba(220,10,0,.75) 100%)}}
#top{{position:absolute;left:0;top:0;width:1080px;height:760px;opacity:0;background:linear-gradient(rgba(12,17,22,.72),rgba(12,17,22,.6) 45%,rgba(12,17,22,0))}}
#dip{{position:absolute;inset:0;opacity:0;background:#0B0D0E}}
#prog{{position:absolute;left:350px;top:288px;width:380px;height:6px;display:flex;gap:10px;opacity:0}}#prog div{{flex:1;background:rgba(140,132,122,.45);border-radius:2px;overflow:hidden}}#prog i{{display:block;width:100%;height:100%;background:#00A86B;transform-origin:0 50%}}
.sm{{background:radial-gradient(circle,rgba(150,144,138,.8) 0,rgba(120,114,108,.4) 40%,rgba(100,95,90,0) 70%)}}
#logo{{position:absolute;left:{LX0:.1f}px;top:{LY0}px;width:0;height:0}}#dial{{position:absolute;left:0;top:0;width:{MW:.1f}px;height:{MW:.1f}px;overflow:visible}}
#nm{{position:absolute;left:{(410-40)*KL:.1f}px;top:0;height:{MW:.1f}px;width:{(1310-410)*KL:.0f}px;overflow:hidden;white-space:nowrap;font-weight:700;font-size:{190*KL:.1f}px;letter-spacing:{-7.6*KL:.2f}px;color:#0B0B0F}}#nm i{{position:absolute;left:0;top:{(222-190*.985)*KL:.1f}px;font-style:normal;line-height:1.26}}
#tg{{position:absolute;left:0;top:{LY0+MW+30:.0f}px;width:1080px;display:flex;justify-content:center;align-items:baseline;gap:16px;font-size:58px;font-weight:400;letter-spacing:.01em;color:{K}}}#tg b{{font-weight:800;color:#006E47;font-weight:700}}#tw3{{display:inline-block}}
.bd{{position:absolute;left:392px;width:650px;opacity:0}}.bd b{{display:block;font-size:48px;font-weight:800;letter-spacing:.02em;line-height:1.15}}.bd span{{display:block;font-size:36px;font-weight:500;line-height:1.3;color:{K}}}
#man{{position:absolute;left:0;top:1468px;width:1080px;text-align:center;font-size:40px;line-height:1.3;font-weight:500;color:{K}}}</style>
<div id="root" data-composition-id="film" data-width="1080" data-height="1920" data-layout-allow-overflow><div id="rain">{RN}</div><div id="red"></div><div id="top"></div><div id="prog">{"".join(f'<div><i id="pg{i}"></i></div>' for i in range(5))}</div>{''.join(ST)}{''.join(cards)}
<div id="board">{"".join(f'<div class="bd" id="bd{i}" style="top:{BY[i]-54}px"><b style="color:{c}">{h}</b><span>{q}</span></div>' for i, (h, q, c) in enumerate(BD))}<div id="man">Signs differ between models.<br>Check your owner’s manual.</div></div>
<div id="logo"><div id="nm"><i>Motor<span style="color:#006E47">Pal</span></i></div><svg id="dial" viewBox="0 0 512 512"><rect id="tile" width="512" height="512" rx="120" fill="#050505"/>{"".join(f'<path id="g{i}" d="{d}" fill="#00A86B"/>' for i, d in enumerate(SEG))}<path id="needle" d="M256 282L352 232" stroke="#FFFFFF" stroke-width="28" stroke-linecap="round" fill="none"/><circle id="hub" cx="256" cy="282" r="30" fill="#FFFFFF"/></svg></div><div id="tg">{''.join(f'<span id="tw{i}">{w}</span>' for i, w in enumerate(['Know','your','vehicle','<b>better.</b>']))}</div><div id="dip"></div></div>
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
