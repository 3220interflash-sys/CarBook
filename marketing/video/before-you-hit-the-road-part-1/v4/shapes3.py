"""Adds this film's drawings and words to the outlines carried over from the warning light reels: v4/shapes.json"""
import os, json; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R1 = H + "/../dashboard-lights-reel/v4/shapes.py"; src = open(R1).read(); g = {"__file__": R1}
exec(src[:src.index("O = {k: polys(v + ")], g); exec(src[src.index("from fontTools.ttLib"):src.index('for s in ("CHECK ENGINE"')], g); polys, word = g["polys"], g["word"]; os.chdir(H)
O = json.load(open("../dashboard-lights-part-2/v4/shapes.json"))
O["washer"] = polys('<path d="M-70 30Q0 -14 70 30L54 78Q0 50 -54 78Z"/><path d="M0 20V-20M0 -20Q-8 -52 -40 -44M0 -20Q8 -52 40 -44M-48 -22V-20M48 -22V-20"/>', 10)
for s in ["JANUARY", "2027", "MIN", "MAX", "M", "T", "W", "F", "S", "NORMAL LOAD", "FULL LOAD", "WASHER", "COOLANT"] + [str(i) for i in range(1, 32)]: O["T " + s] = word(s)
json.dump(O, open("v4/shapes.json", "w")); print(len(O))
