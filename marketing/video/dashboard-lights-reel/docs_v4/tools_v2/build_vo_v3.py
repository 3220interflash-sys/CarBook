"""Voice-over for the reel: local, free (Kokoro, voice af_bella). Every line is directed like an actor's read:
speed, how wide the pitch moves, how high it sits, how loud, and the silence after it. Pitch is reshaped with Praat.
Real word times come from a local speech recogniser, which also checks that every word is understandable.
Writes assets/vo/<scene>.wav and assets/vo/timings.json.   ASR_DIR = folder of sherpa-onnx-zipformer-small-en."""
import json, os, re, difflib, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = "/root/.cache/hyperframes/tts/"
#  text, speed, pitch range x, pitch shift (semitones), gain dB, silence after
LINES = {
"hook": [("If this light comes on,", .90, 1.15, -.6, 0, .28), ("don't try to make it home.", .86, 1.2, -1.0, .5, .75),
         ("Most of us do.", .92, 1.15, -.3, -1.5, .38), ("We think, it's only ten more minutes.", .98, 1.3, .4, -1.5, .9)],
"oil":  [("This is your oil pressure.", .95, 1.15, 0, 0, .4), ("Without it, metal grinds on metal,", .94, 1.2, -.4, .5, .2),
         ("and an engine can be ruined in minutes.", .92, 1.25, -.6, .5, .65),
         ("So pull over, somewhere safe.", .94, 1.15, 0, 0, .42), ("Switch off.", .88, 1.1, -.6, 0, .42), ("And call for help.", .92, 1.15, -.2, -.5, .9)],
"temp": [("Now picture the climb to Kandy.", .98, 1.3, .5, 0, .35), ("Hot afternoon.", .92, 1.2, .1, -.5, .28), ("Bumper to bumper.", .94, 1.2, 0, -.5, .45),
         ("And this one turns red.", .88, 1.2, -.7, .5, .55), ("Your engine is overheating.", .96, 1.2, 0, .5, .4),
         ("Stop. Switch off. Let it cool.", .84, 1.1, -.4, 0, .6), ("And please, never open the radiator cap while it's hot.", .93, 1.35, .3, .5, .95)],
"brake":[("This one is your brakes.", .95, 1.15, -.2, 0, .4), ("First, check the handbrake.", .98, 1.15, .1, 0, .35), ("We've all done it.", 1.0, 1.35, .7, -1.5, .75),
         ("Still on?", .88, 1.35, .2, 0, .5), ("Then don't drive.", .82, 1.1, -1.1, .5, .65),
         ("Your brake fluid could be low,", .95, 1.15, -.2, 0, .22), ("and that's not a chance you take with your family in the car.", .91, 1.25, -.5, 0, .95)],
"batt": [("The battery light fools everyone.", .98, 1.3, .5, 0, .4), ("It doesn't always mean you need a new battery.", 1.0, 1.2, .2, -.5, .45),
         ("It means your battery isn't being charged.", .95, 1.2, -.2, .5, .45), ("You're running on what's left.", .88, 1.2, -.7, 0, .65),
         ("Turn off the AC,", .96, 1.15, 0, 0, .2), ("and go straight to the nearest garage.", .95, 1.15, -.2, 0, .9)],
"eng":  [("And the amber one,", .92, 1.2, .1, 0, .3), ("the one we all learn to ignore.", .94, 1.35, .3, -1, .65),
         ("If it's steady, book a check soon.", .95, 1.15, 0, 0, .6), ("If it's flashing, slow down,", .97, 1.25, .2, 1, .2), ("and get it checked straight away.", .94, 1.2, -.2, .5, 1.0)],
"close":[("You don't need to be a mechanic.", .93, 1.25, .2, -1, .5), ("You just need to know", .92, 1.2, 0, -.5, .1), ("what your car is telling you.", .86, 1.25, -.4, -.5, .8)],
"tag":  [("MotorPal.", .88, 1.15, -.2, .5, .75), ("Know your vehicle better.", .84, 1.25, -.4, 0, .4)],
}
SR = 44100
k = Kokoro(C + "models/kokoro-v1.0.onnx", C + "voices/voices-v1.0.bin")
def act(x, sr, rng, st):
    s = parselmouth.Sound(x.astype(float), sr); m = call(s, "To Manipulation", .01, 90, 420)
    t = call(m, "Extract pitch tier"); f = s.to_pitch(.01, 90, 420).selected_array["frequency"]; med = float(np.median(f[f > 0]))
    call(t, "Formula", f"{med}*exp({rng}*ln(self/{med}))*2^({st}/12)"); call([t, m], "Replace pitch tier")
    return call(m, "Get resynthesis (overlap-add)").values[0]
def trim(x, sr):
    e = np.abs(x) > .008; i = np.where(e)[0]; return x[max(0, i[0] - int(.02 * sr)):i[-1] + int(.06 * sr)]
def res(x, a, b): return np.interp(np.arange(int(len(x) * b / a)) * a / b, np.arange(len(x)), x)
import sherpa_onnx as so
A = os.environ.get("ASR_DIR", "/tmp/claude-0/s/491817284118/scratchpad/tts/sherpa-onnx-zipformer-small-en-2023-06-26") + "/"
rec = so.OfflineRecognizer.from_transducer(*[A + f"{n}-epoch-99-avg-1.onnx" for n in ("encoder", "decoder", "joiner")], tokens=A + "tokens.txt", num_threads=4)
def words(x, sr):
    st = rec.create_stream(); st.accept_waveform(16000, np.concatenate([np.zeros(4800), res(x, sr, 16000), np.zeros(4800)]).astype(np.float32)); rec.decode_stream(st)
    out = []
    for tok, t in zip(st.result.tokens, st.result.timestamps):
        if tok.startswith((" ", "▁")) or not out: out.append([tok.strip(" ▁"), t - .3])
        else: out[-1][0] += tok
    return out
norm = lambda w: re.sub(r"[^a-z]", "", w.lower())
T = {}
for sid, lines in LINES.items():
    t, buf, info = 0.0, [], []
    for text, sp, rng, st, g, gap in lines:
        x, sr = k.create(text, voice="af_bella", speed=sp, lang="en-us"); x = trim(act(x, sr, rng, st), sr)
        heard = words(x, sr); ws = text.split(); d = len(x) / sr
        sm = difflib.SequenceMatcher(a=[norm(w) for w in ws], b=[norm(h[0]) for h in heard]); tm = {}
        for b in sm.get_matching_blocks():
            for i in range(b.size): tm[b.a + i] = max(0, heard[b.b + i][1])
        tm.setdefault(0, 0.0); ks = sorted(tm); wt = []
        for i in range(len(ws)):
            if i not in tm:
                lo = max(q for q in ks if q < i); hi = min([q for q in ks if q > i] or [len(ws)]); a, b = tm[lo], tm.get(hi, d); tm_i = a + (b - a) * (i - lo) / (hi - lo)
            else: tm_i = tm[i]
            wt.append(round(t + tm_i, 3))
        if sm.ratio() < 1: print("  heard:", " ".join(h[0] for h in heard), "| wrote:", text)
        x = x * 10 ** (g / 20) * (.11 / np.sqrt(np.mean(x ** 2)))
        n = int(.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        info.append({"text": text, "start": round(t, 3), "end": round(t + d, 3), "words": wt})
        buf += [x, np.zeros(int(gap * sr))]; t += d + gap
    y = np.concatenate(buf[:-1]); y = res(y, sr, SR)
    sf.write(f"{P}/assets/vo/{sid}.wav", np.clip(y, -.98, .98), SR, subtype="PCM_16")
    T[sid] = {"duration": round(len(y) / SR, 3), "after": lines[-1][5], "lines": info}; print(sid, T[sid]["duration"])
json.dump(T, open(f"{P}/assets/vo/timings.json", "w"), indent=1); print("speech total", round(sum(v["duration"] + v["after"] for v in T.values()), 2))
