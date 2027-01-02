"""Subtitles timed from the recording. python3 srt.py <out.srt>"""
import sys; from timeline import SAY, ST
f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, min(999, round(t % 1 * 1000)))
def wrap(t):
    if len(t) <= 34: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return " ".join(w[:k]) + "\n" + " ".join(w[k:])
S = [(a, b, w[0].upper() + w[1:] if i == 0 or SAY[i - 1][2][-1] in ".?!" else w) for i, (a, b, w) in enumerate(SAY)] + [(ST["tag"] + .75, ST["tag"] + 1.8, "MotorPal."), (ST["tag"] + 1.9, ST["tag"] + 4.6, "Know your vehicle better.")]; o = ""
for i, (a, b, w) in enumerate(S):
    e = min(b + .35, S[i + 1][0] - .04) if i + 1 < len(S) else b; o += f"{i + 1}\n{f(a)} --> {f(e)}\n{wrap(w)}\n\n"
    if len(w) / (e - a) > 21: print("fast", round(len(w) / (e - a)), w)
open(sys.argv[1], "w").write(o); print(len(S), "subtitles")
