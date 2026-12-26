"""Shared clock, in seconds. Scene starts come from the recorded voice-over; L(scene, line, word) is an absolute time."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = json.load(open(f"{P}/assets/vo/timings.json"))
LEAD = {"hook": .1, "road": 1.0, "eng": .4, "batt": .45, "brake": .45, "temp": .6, "oil": .45, "home": .5, "tag": .8}
FPS = 30
SCHED, t = {}, 0.0
for k, v in VO.items():
    SCHED[k] = {"start": round(t, 3), "vo": round(t + LEAD[k], 3)}; t += LEAD[k] + v["duration"] + (v["after"] if k != "tag" else 1.3)
TOTAL = round(round(t * FPS) / FPS, 4)
def S(s): return SCHED[s]["start"]
def L(s, i, w=0): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["words"][w], 3)
def E(s, i): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["end"], 3)
CHAPTERS = ["eng", "batt", "brake", "temp", "oil", "home", "tag"]   # each opens out of a soft fade
OPENERS = {"d_eng", "d_batt", "d_brake", "d_temp", "d_oil", "home", "tag"}   # the first shot of each chapter
def BEEP(): return round(E("hook", 2) + .05, 3), round(S("road") - .55, 3)               # the long warning tone: starts, and begins to fade; the road shot opens .55 s later
def TURN(n):   # chapter shots: the last lamp goes out, the view slides to the next one, and it lights up here
    return round(S(n) + (.15 if n == "eng" else .85), 3)
def shots():
    """name, scene builder, start, end. Cuts land just before the word they belong to."""
    q = [("hook", "dash", S("hook")), ("hook2", "dash", L("hook", 1) - .1), ("hook3", "dash", L("hook", 2) - .1), ("road1", "road", S("road")), ("lamp", "dash", L("road", 2) - .15), ("road2", "road", L("road", 3) - .15),
         ("five", "dash", L("road", 4) - .15), ("d_eng", "dash", S("eng")), ("eng", "hero_eng", L("eng", 1) - .15),
         ("d_batt", "dash", S("batt")), ("batt", "hero_batt", L("batt", 1) - .15), ("garage", "road", L("batt", 3, 5) - .1),
         ("d_brake", "dash", S("brake")), ("lever", "lever", L("brake", 1) - .15), ("disc", "disc", L("brake", 4) - .15),
         ("d_temp", "dash", S("temp")), ("temp", "hero_temp", L("temp", 2) - .15), ("cap", "cap", L("temp", 4) - .1),
         ("d_oil", "dash", S("oil")), ("oil", "hero_oil", L("oil", 1) - .1), ("engine", "engine", L("oil", 3) - .12), ("bill", "bill", L("oil", 5) - .2), ("pull", "road", L("oil", 7) - .12),
         ("home", "board", S("home")), ("tag", "tag", S("tag"))]
    return [(n, b, a, q[i + 1][2] if i + 1 < len(q) else TOTAL) for i, (n, b, a) in enumerate(q)]
if __name__ == "__main__":
    for s in shots(): print("%-8s %-10s %6.2f %6.2f  %.2f" % (*s, s[3] - s[2]))
    print(TOTAL)
