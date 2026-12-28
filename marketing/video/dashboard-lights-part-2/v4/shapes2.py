"""Adds Part 2's drawings (stability control sign, the car from above, new words) to the outlines carried over from Part 1."""
import os; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src = open(H + "/../dashboard-lights-reel/v4/shapes.py").read(); g = {"__file__": H + "/../dashboard-lights-reel/v4/shapes.py"}
exec(src[:src.index("O = {k: polys(v + ")], g); exec(src[src.index("from fontTools.ttLib"):src.index('for s in ("CHECK ENGINE"')], g); polys, word = g["polys"], g["word"]; import json; os.chdir(H)
O = json.load(open("v4/shapes.json")); FI = lambda d: f'<path d="{d}" fill="#000"/>'
O["tpms"] = polys('<path d="M-40 -66C-46 -46 -78 -34 -78 6C-78 28 -66 42 -54 52H54C66 42 78 28 78 6C78 -34 46 -46 40 -66"/><path d="M-54 52V66M-27 52V66M0 52V66M27 52V66M54 52V66"/><path d="M0 -48V8M0 29V30"/>', 11)
O["esc"] = polys('<path d="M-30 -66H30L42 -34H-42Z"/><path d="M-42 -34Q-56 -30 -56 -16V6H56V-16Q56 -30 42 -34"/><path d="M-44 8V18M44 8V18"/><path d="M-32 -14H-30M30 -14H32"/><path d="M-34 32C-66 42 -10 58 -40 70C-52 75 -56 78 -56 84M46 32C14 42 70 58 40 70C28 75 24 78 24 84"/>', 10)
O["airbag"] = polys('<circle cx="-34" cy="-62" r="14" fill="#000"/><circle cx="38" cy="-14" r="33"/><path d="M-52 -34L-58 36H0L30 80"/><path d="M-36 -36L-22 4H-6"/><path d="M-78 -40L-84 58H-24"/>', 11)
W = (0, 0, 100, 200)
O["top"] = polys(FI("M18 30Q20 6 50 4Q80 6 82 30L88 70V150L84 184Q80 197 50 198Q20 197 16 184L12 150V70Z"), 1, W)
O["topglass"] = polys(FI("M22 66Q50 50 78 66L72 88Q50 80 28 88Z") + FI("M29 150Q50 156 71 150L77 170Q50 180 23 170Z") + FI("M18 80L25 94V142L18 154Z") + FI("M82 80L75 94V142L82 154Z"), 1, W)
O["toplamp"] = polys(FI("M20 22Q24 12 34 9L33 18Z") + FI("M80 22Q76 12 66 9L67 18Z"), 1, W); O["toptail"] = polys(FI("M18 182H34V191Q22 190 18 182Z") + FI("M82 182H66V191Q78 190 82 182Z"), 1, W)
for s in ("KOTTU", "RICE & CURRY", "DINNER", "TYRE PRESSURE", "FRONT", "REAR", "LOCKED", "ESC OFF", "COLOMBO", "110 KM", "PSI", "LOW"): O["T " + s] = word(s)
json.dump(O, open("v4/shapes.json", "w"))
from PIL import Image, ImageDraw
im = Image.new("L", (1500, 320), 255); d = ImageDraw.Draw(im)
for i, k in enumerate(("tpms", "abs", "airbag", "esc", "steer", "top")):
    for q in O[k]["p"]:
        for j, r in enumerate(q): d.polygon([(125 + 250 * i + x * 220, 290 - y * 220) for x, y in r], fill=0 if j == 0 else 255)
im.save("/tmp/claude-0/s/491817284118/scratchpad/sh.png")
