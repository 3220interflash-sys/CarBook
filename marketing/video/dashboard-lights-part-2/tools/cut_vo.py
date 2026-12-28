"""Second cut: a few lines were re-recorded in the same voice (master/lines2.mp3, 1.35 credits, allowed by the owner on 28 December 2026).
Cuts the recorded narration (assets/vo/master: Eleven v4 Turbo, voice Imogen, 4.8 Higgsfield credits, approved by the owner on 23 December 2026)
into one file per scene and finds when each word is said. The reader's own pauses are kept; a few are opened up where a picture needs the time.
Writes assets/vo/<scene>.wav and assets/vo/timings.json.   ASR_DIR = folder of sherpa-onnx-zipformer-small-en."""
import json, os, re, subprocess, difflib, numpy as np, soundfile as sf, sherpa_onnx as so
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{P}/assets/vo/master"; SR = 44100
# text, start and end in the recording (cut inside silences), silence after it
N, N2, P1 = "narration", "lines2", "part1"
LINES = {
"hook": [N2, ("One of these lights could mean your airbags won't open in a crash.", 0, 3.85, .32), ("Do you know which one?", 3.95, 5.2, 0)],
"tpms": [N, (N2, "You're driving home from work, and this one comes up.", 5.3, 8.4, .45), ("The horseshoe is your tyre pressure light.", 8.5, 11.0, .32), ("One or more tyres may be low, so they wear out faster, and grip less.", 11.0, 15.35, .32), ("Check all four against the sticker on your driver's door.", 15.4, 18.3, .5), ("Don't just reset the light.", 18.35, 20.2, 0)],
"abs":  [N, (N2, "Then you're stuck in traffic, and the ABS light stays on.", 8.45, 12.05, .45), ("ABS stops your wheels from locking when you brake hard, so you can still steer.", 24.0, 28.7, .42), ("Your normal brakes may still work, but that extra help may not.", 28.75, 32.55, .35), ("So keep your distance, and get it checked soon.", 32.6, 35.4, 0)],
"srs":  [N, (N2, "You pick up dinner, start the car again, and the airbag light won't go off.", 12.1, 16.65, .32), (N2, "That's the one.", 16.7, 17.72, .4), (N2, "It means your airbags may not work in a crash.", 17.75, 20.65, .32), ("So get a qualified technician to look at it.", 43.0, 45.75, 0)],
"esc":  [N, (N2, "You take a bend a little too fast, and this one starts flashing.", 20.7, 24.9, .45), ("That's stability control, helping your car hold the road.", 49.25, 52.85, .38), ("So slow down, and steer smoothly.", 52.9, 55.55, .35), ("But if it stays on, it may be switched off, or it may need a check.", 55.6, 59.7, 0)],
"eps":  [N, ("You're almost home, and the steering feels heavy.", 59.8, 63.1, .42), ("That's the power steering light.", 63.15, 65.0, .35), ("You can still steer, it just takes more effort.", 65.05, 67.9, .38), ("So stop somewhere safe, and get it checked.", 67.95, 70.8, 0)],
"home": [N, ("So the next time your dashboard talks, you'll know what it's saying.", 70.85, 74.8, .45), ("Follow MotorPal, and we'll show you what else your car is trying to tell you.", 74.85, 79.3, 0)],
"tag":  [P1, ("MotorPal.", 86.14, 87.44, .35), ("Know your vehicle", 87.44, 88.85, .35), ("better.", 88.85, 89.73, 0)],
}
AFTER = {"hook": .85, "tpms": .7, "abs": .3, "srs": .25, "esc": .25, "eps": .25, "home": .3, "tag": .4}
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
for n in (N, N2, P1): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{M}/{n}.mp3", "-ac", "1", "-ar", str(SR), f"/tmp/p2-{n}.wav"], check=True); x = sf.read(f"/tmp/p2-{n}.wav")[0]; SRC[n] = x * .115 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
T = {}
for s, (src, *lines) in LINES.items():
    buf, info, t = [], [], 0.0
    for ln in lines:
        sc, (text, a, b, gap, *keep) = (ln[0], ln[1:]) if ln[0] in (N2, P1) else (src, ln)
        ws = text.split()
        if a is None: info.append({"text": "", "start": round(t, 3), "end": round(t, 3), "words": [round(t, 3)] * len(ws)}); continue
        k0, k1 = keep[0] if keep else (0, len(ws)); x = SRC[sc][int(a * SR):int(b * SR)].copy(); on = np.where(np.abs(x) > .02)[0]; lo, hi = max(0, on[0] - int(.05 * SR)), min(len(x), on[-1] + int(.12 * SR))
        x = x[lo:hi]; n = min(int(.015 * SR), len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); d = len(x) / SR; said = ws[k0:k1]; h = words(x)
        sm = difflib.SequenceMatcher(a=[norm(w) for w in said], b=[norm(q[0]) for q in h]); tm = {m.a + k: h[m.b + k][1] for m in sm.get_matching_blocks() for k in range(m.size)}
        tm[0] = min(tm.get(0, .05), .05); tm[len(said)] = d; ks = sorted(tm); wt = [round(t + float(np.interp(k, ks, [tm[q] for q in ks])), 3) for k in range(len(said))]
        if sm.ratio() < .99: print("  heard", " ".join(q[0] for q in h), "| wrote", " ".join(said))
        info.append({"text": " ".join(said), "start": round(t, 3), "end": round(t + d, 3), "words": [wt[0]] * k0 + wt + [round(t + d, 3)] * (len(ws) - k1)}); g = int(gap * SR); buf += [x, np.zeros(g)]; t += d + g / SR
    y = np.concatenate(buf); sf.write(f"{P}/assets/vo/{s}.wav", np.clip(y, -.98, .98), SR, subtype="PCM_16"); T[s] = {"duration": round(len(y) / SR, 3), "after": AFTER[s], "lines": info}
json.dump(T, open(f"{P}/assets/vo/timings.json", "w"), indent=1)
json.dump({k: [l["text"] for l in v["lines"] if l["text"]] for k, v in T.items()}, open(f"{P}/vo-script.json", "w"), indent=1)
