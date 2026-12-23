"""Shared clock, in seconds. Scene starts come from the recorded voice-over; L(scene, line, word) is an absolute time."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = json.load(open(f"{P}/assets/vo/timings.json"))
LEAD = {"hook": .4, "oil": .35, "temp": .75, "brake": .75, "batt": .75, "eng": .75, "close": .7, "tag": 2.1}
SCHED, t = {}, 0.0
for k, v in VO.items():
    SCHED[k] = {"start": round(t, 3), "vo": round(t + LEAD[k], 3)}; t += LEAD[k] + v["duration"] + (v["after"] if k != "tag" else 2.6)
TOTAL = round(round(t * 30) / 30, 4)
def S(s): return SCHED[s]["start"]
def L(s, i, w=0): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["words"][w], 3)
def E(s, i): return round(SCHED[s]["vo"] + VO[s]["lines"][i]["end"], 3)
if __name__ == "__main__":
    for k in SCHED: print(k, SCHED[k], [L(k, i) for i in range(len(VO[k]["lines"]))])
    print(TOTAL)
