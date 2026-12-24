"""Cuts the recorded narration (assets/vo/master: Eleven v4 Turbo, voice Imogen, 4.8 Higgsfield credits, approved by the owner on 23 December 2026)
into one file per scene and finds when each word is said. The reader's own pauses are kept; a few are opened up where a picture needs the time.
Writes assets/vo/<scene>.wav and assets/vo/timings.json.   ASR_DIR = folder of sherpa-onnx-zipformer-small-en."""
import json, os, re, subprocess, difflib, numpy as np, soundfile as sf, sherpa_onnx as so
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{P}/assets/vo/master"; SR = 44100
# text, start and end in the recording (cut inside silences), silence after it. A line with no times is left out of this cut but keeps its place, so every cue still finds its word.
# keep = (first, last+1) word kept, when only part of the line is used.
O, N = "opening", "narration"
X = lambda text: (text, None, None, 0)
LINES = {
"hook": [O, ("Your dashboard lights up.", 0, 1.48, .08), ("You panic.", 1.48, 2.36, .08), ("Do you know what to do?", 2.36, 3.97, 0)],
"road": [N, ("Say you're driving home to Kandy.", 0, 1.9, .28), X("It's misty, it's raining really hard, and you're running late."), ("Then a light comes up.", 5.96, 7.85, .38), ("So you're probably thinking, I'm ten minutes away, I'll just keep driving.", 9.46, 12.17, .26, (4, 12)), ("But is that safe? Well, that depends on the light.", 12.17, 13.77, 0, (0, 4))],
"eng":  [N, ("First, the check engine light.", 16.14, 18.6, .16), ("If it stays on, don't panic, just get it checked soon.", 18.6, 22.3, .18), ("But if it's flashing,", 22.3, 23.63, .14), ("slow down, and get it checked straight away.", 23.63, 26.45, 0)],
"batt": [N, ("Next, the battery light.", 26.45, 28.51, .16), ("You may not need a new battery.", 28.51, 30.44, .16), ("A lot of the time, it just isn't charging while you drive.", 30.44, 33.64, .2), ("So turn off the AC, and head to the nearest garage, not home.", 33.64, 37.95, 0)],
"brake":[N, ("Then, the brake light.", 37.95, 39.92, .16), ("First, check your handbrake.", 39.92, 41.98, .42), X("Sometimes it's just not all the way down."), ("But if the light stays on,", 44.43, 45.98, .14), ("please don't drive.", 45.98, 47.75, 0)],
"temp": [N, X("Now you're going uphill, in slow traffic,"), X("and this one turns red."), ("Your engine is overheating.", 52.55, 54.51, .16), ("So pull over, switch off, and let it cool down.", 54.51, 57.95, .18), ("And don't open the radiator cap while it's hot.", 57.95, 60.87, 0)],
"oil":  [N, X("And the last one is the most serious."), ("The oil pressure light.", 63.7, 65.53, .16), ("Without oil,", 65.53, 66.66, .08), ("the parts inside your engine grind together,", 66.66, 69.25, .1), ("until the engine locks up.", 69.25, 71.0, .45),
         ("Then you might need a rebuild, or a whole new engine,", 71.0, 74.31, .1), ("and that can cost you lakhs.", 74.31, 76.34, .28), ("So pull over, switch off, and call for help.", 76.34, 79.98, 0)],
"home": [N, ("So the next time a light comes up, don't guess.", 79.98, 83.17, 0)],
"tag":  [N, ("MotorPal.", 86.14, 87.44, .2), ("Know your vehicle", 87.44, 88.85, .28), ("better.", 88.85, 89.73, 0)],
}
AFTER = {"hook": .95, "road": .15, "eng": .2, "batt": .45, "brake": .42, "temp": .12, "oil": .25, "home": 1.25, "tag": .4}
A = os.environ.get("ASR_DIR", "/tmp/claude-0/s/491817284118/scratchpad/tts/sherpa-onnx-zipformer-small-en-2023-06-26") + "/"
rec = so.OfflineRecognizer.from_transducer(*[A + f"{n}-epoch-99-avg-1.onnx" for n in ("encoder", "decoder", "joiner")], tokens=A + "tokens.txt", num_threads=3)
norm = lambda w: re.sub(r"[^a-z]", "", w.lower())
def words(x):
    y = np.concatenate([np.zeros(4800), np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x), np.zeros(4800)]).astype(np.float32); st = rec.create_stream(); st.accept_waveform(16000, y); rec.decode_stream(st); out = []
    for tok, t in zip(st.result.tokens, st.result.timestamps):
        if tok.startswith((" ", "▁")) or not out: out.append([tok.strip(" ▁"), max(0, t - .3)])
        else: out[-1][0] += tok
    return out
SRC = {}
for n in (O, N): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{M}/{n}.mp3", "-ac", "1", "-ar", str(SR), f"/tmp/{n}.wav"], check=True); x = sf.read(f"/tmp/{n}.wav")[0]; SRC[n] = x * .115 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
T = {}
for s, (src, *lines) in LINES.items():
    buf, info, t = [], [], 0.0
    for text, a, b, gap, *keep in lines:
        ws = text.split()
        if a is None: info.append({"text": "", "start": round(t, 3), "end": round(t, 3), "words": [round(t, 3)] * len(ws)}); continue
        k0, k1 = keep[0] if keep else (0, len(ws)); x = SRC[src][int(a * SR):int(b * SR)].copy(); on = np.where(np.abs(x) > .02)[0]; lo, hi = max(0, on[0] - int(.05 * SR)), min(len(x), on[-1] + int(.12 * SR))
        x = x[lo:hi]; n = min(int(.015 * SR), len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); d = len(x) / SR; said = ws[k0:k1]; h = words(x)
        sm = difflib.SequenceMatcher(a=[norm(w) for w in said], b=[norm(q[0]) for q in h]); tm = {m.a + k: h[m.b + k][1] for m in sm.get_matching_blocks() for k in range(m.size)}
        tm[0] = min(tm.get(0, .05), .05); tm[len(said)] = d; ks = sorted(tm); wt = [round(t + float(np.interp(k, ks, [tm[q] for q in ks])), 3) for k in range(len(said))]
        if sm.ratio() < .99: print("  heard", " ".join(q[0] for q in h), "| wrote", " ".join(said))
        info.append({"text": " ".join(said), "start": round(t, 3), "end": round(t + d, 3), "words": [wt[0]] * k0 + wt + [round(t + d, 3)] * (len(ws) - k1)}); g = int(gap * SR); buf += [x, np.zeros(g)]; t += d + g / SR
    y = np.concatenate(buf); sf.write(f"{P}/assets/vo/{s}.wav", np.clip(y, -.98, .98), SR, subtype="PCM_16"); T[s] = {"duration": round(len(y) / SR, 3), "after": AFTER[s], "lines": info}
json.dump(T, open(f"{P}/assets/vo/timings.json", "w"), indent=1)
json.dump({k: [l["text"] for l in v["lines"] if l["text"]] for k, v in T.items()}, open(f"{P}/vo-script.json", "w"), indent=1)
