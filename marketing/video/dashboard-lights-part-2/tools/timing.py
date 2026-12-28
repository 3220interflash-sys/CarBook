"""Shared clock, in seconds. Scene starts come from the recorded voice-over; L(scene, line, word) is an absolute time."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = json.load(open(f"{P}/assets/vo/timings.json"))
LEAD = {"hook": .45, "tpms": .35, "abs": .35, "srs": .45, "esc": .4, "eps": .4, "home": .45, "tag": .8}
FPS = 30
SCHED, t = {}, 0.0
for k, v in VO.items():
    SCHED[k] = {"start": round(t, 3), "vo": round(t + LEAD[k], 3)}; t += LEAD[k] + v["duration"] + (v["after"] if k != "tag" else 1.3)
TOTAL = round(round(t * FPS) / FPS, 6)
def S(s): return SCHED[s]["start"]
def L(s, i, w=0): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["words"][w], 3)
def E(s, i): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["end"], 3)
CHAPTERS = ["tpms", "abs", "srs", "esc", "eps", "home", "tag"]                     # each opens out of a soft fade
OPENERS = {"t_road", "a_road", "dinner", "bends", "home_rd", "board", "tag"}          # the first shot of each chapter
def FLASH(): return round(L("esc", 0, 12) - .1, 3)                                   # the stability light starts blinking on the word
def shots():
    """name, scene builder, start, end. Cuts land just before the word they belong to."""
    q = [("hook", "dash", S("hook")), ("hook2", "bag", L("hook", 0, 6) - .1), ("hook3", "dash", L("hook", 1) - .2),
         ("t_road", "road", S("tpms")), ("d_tpms", "dash", L("tpms", 0, 5) - .15), ("tpms", "hero", L("tpms", 1) - .15), ("tyre", "tyre", L("tpms", 2) - .15), ("sticker", "sticker", L("tpms", 3) - .25), ("pump", "tyre", L("tpms", 4) - .5),
         ("a_road", "road", S("abs")), ("d_abs", "dash", L("abs", 0, 5) - .1), ("abs", "hero", L("abs", 1) - .4), ("swerve", "swerve", L("abs", 1, 3) - .1), ("disc", "disc", L("abs", 2) - .15), ("gap", "road", L("abs", 3) - .15),
         ("dinner", "road", S("srs")), ("d_airbag", "dash", L("srs", 0, 4) - .1), ("airbag", "hero", L("srs", 0, 12) - .1), ("bag", "bag", L("srs", 2, 2) - .1), ("garage", "road", L("srs", 3) - .15),
         ("bends", "bends", S("esc")), ("d_esc", "dash", L("esc", 0, 8) - .1), ("esc", "hero", L("esc", 1) - .2), ("hold", "bends", L("esc", 1, 3) - .1), ("escoff", "escoff", L("esc", 3) - .2),
         ("home_rd", "road", S("eps")), ("d_steer", "dash", L("eps", 0, 3) - .1), ("steer", "hero", L("eps", 1) - .15), ("wheel", "wheel", L("eps", 2) - .15), ("pull", "road", L("eps", 3) - .15),
         ("board", "board", S("home")), ("tag", "tag", S("tag"))]
    return [(n, b, a, q[i + 1][2] if i + 1 < len(q) else TOTAL) for i, (n, b, a) in enumerate(q)]
if __name__ == "__main__":
    for s in shots(): print("%-8s %-10s %6.2f %6.2f  %.2f" % (*s, s[3] - s[2]))
    print(TOTAL)
