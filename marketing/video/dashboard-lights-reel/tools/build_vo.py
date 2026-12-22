"""Build the MotorPal voice-over locally with Kokoro (free, on this machine).
Each scene line is spoken sentence by sentence, so we know exactly when each
sentence starts. Writes assets/vo/sNN.wav and assets/vo/timings.json."""
import json, re, subprocess, os, sys, wave
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]
VOICE, SPEED, GAP, PARA = "af_heart", 0.98, 0.5, 0.9
PARA_AT = {}
script = json.load(open(f"{P}/vo-script.json"))
ONLY = sys.argv[1:]
out = json.load(open(f"{P}/assets/vo/timings.json")) if ONLY else {}
def dur(f):
    with wave.open(f) as w: return w.getnframes() / w.getframerate()
for key, text in script:
    if ONLY and key not in ONLY: continue
    para = PARA_AT.get(key, PARA)
    sents, paras = [], []
    for pi, ptxt in enumerate(text.split("|")):
        for s in re.split(r"(?<=[.?!])\s+(?=[A-Z])", ptxt.strip()):
            if s.strip(): sents.append(s.strip()); paras.append(pi)
    parts, t, info = [], 0.0, []
    for i, s in enumerate(sents):
        raw, clean = f"/tmp/vo_{key}_{i}_raw.wav", f"/tmp/vo_{key}_{i}.wav"
        subprocess.run(HF + ["tts", s, "--voice", VOICE, "--speed", str(SPEED), "--output", raw, "--json"],
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af",
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
            "-ar", "44100", "-ac", "1", clean], check=True)
        d = dur(clean)
        info.append({"text": s, "start": round(t, 3), "end": round(t + d, 3)})
        parts.append(clean)
        nxt = para if i + 1 < len(sents) and paras[i + 1] != paras[i] else GAP
        t += d + nxt
    # join with GAP seconds of silence between sentences
    for g in (GAP, para):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(g), f"/tmp/vo_gap_{g}.wav"], check=True)
    seq = []
    for i, p in enumerate(parts):
        seq.append(p)
        if i < len(parts) - 1:
            seq.append(f"/tmp/vo_gap_{para if paras[i + 1] != paras[i] else GAP}.wav")
    lst = f"/tmp/vo_{key}.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in seq))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-ac", "1", f"{P}/assets/vo/{key}.wav"], check=True)
    out[key] = {"duration": round(dur(f"{P}/assets/vo/{key}.wav"), 3), "sentences": info}
    print(key, out[key]["duration"], len(sents))
out = {k: out[k] for k, _ in script}
json.dump(out, open(f"{P}/assets/vo/timings.json", "w"), indent=1)
print("total", round(sum(v["duration"] for v in out.values()), 2))
