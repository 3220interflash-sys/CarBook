"""Shared clock, in seconds. Scene starts come from the recorded voice-over; L(scene, line, word) is an absolute time."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = json.load(open(f"{P}/assets/vo/timings.json"))
LEAD = {"hook": 1.0, "road": 2.1, "five": .15, "eng": 1.0, "batt": .9, "brake": .9, "temp": 1.0, "oil": .9, "home": .8, "next": .6, "tag": 1.9}
FPS = 24
SCHED, t = {}, 0.0
for k, v in VO.items():
    SCHED[k] = {"start": round(t, 3), "vo": round(t + LEAD[k], 3)}; t += LEAD[k] + v["duration"] + (v["after"] if k != "tag" else 1.8)
TOTAL = round(round(t * FPS) / FPS, 4)
def S(s): return SCHED[s]["start"]
def L(s, i, w=0): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["words"][w], 3)
def E(s, i): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["end"], 3)
CHAPTERS = ["eng", "batt", "brake", "temp", "oil", "home", "next", "tag"]   # each opens out of a soft fade
def BEEP(): return round(E("hook", 2) + .2, 3), S("road")               # the long warning tone: starts, stops dead
def shots():
    """name, scene builder, start, end. Cuts land just before the word they belong to."""
    q = [("hook", "dash", S("hook")), ("hook2", "dash", L("hook", 1) - .12), ("hook3", "dash", L("hook", 2) - .15), ("road1", "road", S("road")), ("lamp", "dash", L("road", 2) - .2), ("road2", "road", L("road", 3) - .2),
         ("five", "dash", L("road", 4) - .2), ("d_eng", "dash", S("eng")), ("eng", "hero_eng", L("eng", 1) - .2),
         ("d_batt", "dash", S("batt")), ("batt", "hero_batt", L("batt", 1) - .15), ("garage", "road", L("batt", 5) - .15),
         ("d_brake", "dash", S("brake")), ("lever", "lever", L("brake", 1) - .2), ("disc", "disc", L("brake", 5) - .15),
         ("climb", "road", S("temp")), ("d_temp", "dash", L("temp", 1) - .2), ("temp", "hero_temp", L("temp", 2) - .15), ("cap", "cap", L("temp", 4) - .15),
         ("d_oil", "dash", S("oil")), ("oil", "hero_oil", L("oil", 1) - .15), ("engine", "engine", L("oil", 2, 3) - .1), ("bill", "bill", L("oil", 5) - .2), ("pull", "road", L("oil", 8) - .2),
         ("home", "road", S("home")), ("next", "next", S("next")), ("tag", "tag", S("tag"))]
    return [(n, b, a, q[i + 1][2] if i + 1 < len(q) else TOTAL) for i, (n, b, a) in enumerate(q)]
if __name__ == "__main__":
    for s in shots(): print("%-8s %-10s %6.2f %6.2f  %.2f" % (*s, s[3] - s[2]))
    print(TOTAL)
