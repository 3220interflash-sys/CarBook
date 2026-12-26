"""Subtitles for the short reel, timed from the recorded voice. python3 tools/make_srt.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timing import VO, SCHED, P
q = [(SCHED[s]["vo"] + l["start"], SCHED[s]["vo"] + l["end"], l["text"]) for s, v in VO.items() for l in v["lines"] if l["text"]]
TX = {"So you're probably thinking, I'm ten minutes away, I'll just keep driving.": "So you're probably thinking, “I'm ten minutes away, I'll just keep driving.”"}
f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
def wrap(t):
    if len(t) <= 34: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return " ".join(w[:k]) + "\n" + " ".join(w[k:])
o = "".join(f"{i+1}\n{f(a)} --> {f(min(b + .25, q[i+1][0] - .04) if i + 1 < len(q) else b + .5)}\n{wrap(TX.get(t, t))}\n\n" for i, (a, b, t) in enumerate(q))
open(f"{P}/out/motorpal-ten-more-minutes-short.srt", "w").write(o); print(o[:260])
