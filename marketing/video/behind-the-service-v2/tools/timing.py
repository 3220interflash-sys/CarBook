"""The film's clock. Each scene: a visual lead-in, the voice, then a hold for its takeaway.
Writes assets/world/timing.js (for the 3D world) and returns SCHED for the overlay builder."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
VO = json.load(open(f"{P}/assets/vo/timings.json"))
#        scene  lead  tail
PLAN = [("s01", 2.6, 1.3), ("s02", 2.0, 4.0), ("s03", 2.0, 2.8), ("s04", 2.0, 2.8), ("s05", 2.0, 2.8),
        ("s06", 2.0, 2.8), ("s07", 2.0, 2.8), ("s08", 2.0, 2.8), ("s09", 1.4, 2.0), ("s10", 2.4, 4.8)]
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

# Takeaway cards: (in, out), scene-local. Scenes in ROOM move their drawing down while the card shows.
def _tk():
    d = lambda sid: SCHED[sid]["dur"]
    return {
        "s02": (at("s02", 6) - 0.2, d("s02") - 1.9),
        "s03": (at("s03", 7), d("s03") - 0.9),
        "s04": (at("s04", 4), d("s04") - 2.1),
        "s05": (at("s05", 2, "but it isn't") + 1.4, at("s05", 3) + 0.4),
        "s06": (at("s06", 5) - 0.2, d("s06") - 1.5),
        "s07": (at("s07", 4, "but some") - 0.3, d("s07") - 1.5),
        "s08": (at("s08", 6), d("s08") - 0.8),
    }
TK = _tk()
ROOM = {"s02": (70, 0.86, "50% 92%"), "s04": (70, 0.86, "50% 92%"), "s06": (30, 0.9, "50% 100%"), "s07": (70, 0.86, "50% 92%")}

if __name__ == "__main__":
    out = {"total": TOTAL, "sched": SCHED, "vo": VO}
    open(f"{P}/assets/world/timing.js", "w").write("export const TIMING = " + json.dumps(out) + ";\n")
    for k, v in SCHED.items(): print(k, v)
    print("TOTAL", TOTAL, "=", f"{int(TOTAL//60)}:{TOTAL%60:04.1f}")
