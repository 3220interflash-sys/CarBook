"""The film's clock. Each scene: a visual lead-in, the voice, then a hold for its takeaway.
Writes assets/world/timing.js (for the 3D world) and returns SCHED for the overlay builder."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
VO = json.load(open(f"{P}/assets/vo/timings.json"))
#        scene  lead  tail
PLAN = [("s01", 2.6, 0.9), ("s02", 1.4, 2.0), ("s03", 1.4, 2.0), ("s04", 1.4, 2.0), ("s05", 1.4, 2.0),
        ("s06", 1.4, 2.0), ("s07", 1.4, 2.0), ("s08", 1.4, 2.0), ("s09", 1.0, 1.2), ("s10", 0.6, 4.4)]
def fr(x): return round(round(x * FPS) / FPS, 4)
SCHED, t = {}, 0.0
for sid, lead, tail in PLAN:
    d = VO[sid]["duration"]
    dur = fr(lead + d + tail)
    SCHED[sid] = {"start": fr(t), "dur": dur, "vo": lead, "vodur": d}
    t += dur
TOTAL = fr(t)

def at(sid, si, word=None, frac=None):
    """Scene-local time of sentence si (or of a word inside it, estimated by character position)."""
    s = VO[sid]["sentences"][si]; lead = SCHED[sid]["vo"]
    if word is None and frac is None: return round(lead + s["start"], 3)
    if frac is None:
        i = s["text"].lower().find(word.lower())
        if i < 0: raise KeyError(f"{word!r} not in {sid}[{si}]: {s['text']}")
        frac = i / max(1, len(s["text"]))
    return round(lead + s["start"] + (s["end"] - s["start"]) * frac, 3)

def G(sid, si, word=None, frac=None):  # global time
    return round(SCHED[sid]["start"] + at(sid, si, word, frac), 3)

if __name__ == "__main__":
    out = {"total": TOTAL, "sched": SCHED, "vo": VO}
    open(f"{P}/assets/world/timing.js", "w").write("export const TIMING = " + json.dumps(out) + ";\n")
    for k, v in SCHED.items(): print(k, v)
    print("TOTAL", TOTAL, "=", f"{int(TOTAL//60)}:{TOTAL%60:04.1f}")
