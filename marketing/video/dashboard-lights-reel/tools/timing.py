"""Scene timing for the dashboard-lights reel, built from the voice-over (assets/vo/timings.json).
Each scene is lead + its spoken lines + tail. Word times are estimated by spreading each
sentence's length over its words (the transcriber can't be downloaded here)."""
import json, os, re
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = json.load(open(f"{P}/assets/vo/timings.json"))
FPS = 30
def fr(x): return round(round(x * FPS) / FPS, 4)
PLAN = [("r01", 1.6, 1.1), ("r02", 0.5, 0.8), ("r03", 0.4, 1.0), ("r04", 0.5, 1.1), ("r05", 0.5, 1.0),
        ("r06", 0.6, 1.0), ("r07", 0.4, 1.3), ("r08", 0.4, 1.1), ("r09", 0.5, 1.0), ("r10", 0.4, 0.8),
        ("r11", 1.0, 0.7), ("r12", 2.5, 3.4)]
SCHED, t = {}, 0.0
for sid, lead, tail in PLAN:
    d = fr(lead + VO[sid]["duration"] + tail)
    SCHED[sid] = {"start": fr(t), "dur": d, "lead": lead}
    t += d
TOTAL = fr(t)

def _words(sent):
    ws = sent["text"].split()
    wt = [len(re.sub(r"\W", "", w)) + 1.2 + (2.2 if re.search(r"[,:;]$", w) else 0) for w in ws]
    tot, D, out, c = sum(wt), sent["end"] - sent["start"], [], 0.0
    for w, k in zip(ws, wt):
        a = sent["start"] + D * c / tot
        c += k - (2.2 if re.search(r"[,:;]$", w) else 0)
        out.append((w, a, sent["start"] + D * c / tot))
        c += 2.2 if re.search(r"[,:;]$", w) else 0
    return out

def at(sid, si, word=None):
    """Scene-local time a sentence (or a word inside it) starts."""
    s = VO[sid]["sentences"][si]
    t0 = s["start"]
    if word:
        for w, a, b in _words(s):
            if w.lower().startswith(word.lower()): t0 = a; break
        else: raise KeyError(word)
    return SCHED[sid]["lead"] + t0
def end(sid, si=-1): return SCHED[sid]["lead"] + VO[sid]["sentences"][si]["end"]
def dur(sid): return SCHED[sid]["dur"]
WORDS = []  # (sid, sentence, absolute start, absolute end, word)
for sid, _, _ in PLAN:
    for si, s in enumerate(VO[sid]["sentences"]):
        for w, a, b in _words(s):
            off = SCHED[sid]["start"] + SCHED[sid]["lead"]
            WORDS.append((sid, si, round(off + a, 3), round(off + b, 3), w))
if __name__ == "__main__":
    for k, v in SCHED.items(): print(k, v)
    print("TOTAL", TOTAL)
