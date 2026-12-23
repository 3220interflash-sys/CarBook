"""Voice-over for "Ten more minutes": local, free (Kokoro, voice af_bella). Every line has a FEELING. Each line is recorded in
twelve takes (the same voice leaning warmer, softer or brighter, in different deliveries); every take is measured for pitch
height, liveliness and how the sentence ends, and the take closest to the feeling is kept, then shaped lightly with Praat.
A local speech recogniser checks that each word is understandable and gives real word times.
Writes assets/vo/<scene>.wav and assets/vo/timings.json.   ASR_DIR = folder of sherpa-onnx-zipformer-small-en."""
import json, os, re, sys, difflib, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = "/root/.cache/hyperframes/tts/"
# feeling: speed, pitch height (semitones from her normal), liveliness (semitones of movement), end of line (up + / down -), pitch range x, loudness dB, colour
FEEL = {
"curious": (.92, 1.0, 3.6,  2.5, 1.20,  0.0, "bright"),   # leaning in, a real question
"ask":     (.90,  .8, 3.4,  4.0, 1.20,  0.0, "bright"),   # waiting for the answer
"story":   (.92, -.4, 3.0, -1.5, 1.10, -1.0, "warm"),     # painting the picture
"tempt":   (.97, 1.0, 3.6,  1.0, 1.20, -1.5, "soft"),     # the little voice that says keep going
"rueful":  (.90, -.6, 2.6, -2.0, 1.10, -1.5, "soft"),     # we all do it
"clear":   (.95,  .2, 2.8, -2.0, 1.10,  0.0, "bella"),    # plain teaching
"reassure":(.90,  .0, 2.8, -2.0, 1.10, -1.0, "warm"),     # it's all right
"smile":   (.99, 1.2, 3.8,  0.0, 1.20, -1.0, "bright"),   # shared joke
"alert":   (1.0, 1.0, 3.4, -1.5, 1.20,  1.2, "bella"),    # quick, eyes open
"worry":   (.92, -.6, 3.0, -2.5, 1.15,  0.0, "bella"),    # tightening
"firm":    (.86, -1.0, 2.4, -3.5, 1.05,  1.0, "bella"),   # an instruction, no argument
"plead":   (.88,  .8, 3.6, -1.5, 1.20,  0.3, "warm"),     # please, listen
"tender":  (.84, -.4, 2.8, -2.0, 1.10, -1.5, "soft"),     # someone you love
"invite":  (.96,  .9, 3.4, -.5, 1.15, -.5, "warm"),
"alarm":   (1.06, 1.6, 3.8, -1.0, 1.25,  1.5, "bella"),   # something is wrong, now
"breath":  (.88, -.8, 2.4, -3.0, 1.10, -1.0, "soft"),     # the stomach-drop
"urgent":  (1.0, 1.4, 3.8,  3.5, 1.25,  1.2, "bright"),   # a question with a clock on it
"stress":  (.74,  .6, 3.2, -3.5, 1.20,  2.2, "warm"),     # the one word that matters
"proud":   (.88,  .2, 3.0, -1.5, 1.15,  0.5, "warm"),
}
LINES = {   # text, feeling, silence after
"hook": [("Your dashboard lights up.", "alarm", .3), ("Your heart drops.", "breath", .5), ("Would you know what to do?", "urgent", .9)],
"road": [("Picture the Kandy road. Mist. Rain. It's getting late.", "story", .5), ("And a light comes on.", "worry", .6),
         ("You think, it's only ten more minutes to home.", "tempt", .6), ("So you keep driving.", "rueful", .8)],
"five": [("Here are five signs you should never guess about.", "clear", .7)],
"eng":  [("The check engine light.", "clear", .4), ("If it's steady, don't panic. Book a check soon.", "reassure", .6),
         ("But if it's flashing, slow down,", "alert", .2), ("and get it checked straight away.", "firm", .8)],
"batt": [("The battery light fools everyone.", "smile", .35), ("You may not need a new one.", "reassure", .35),
         ("It just isn't being charged.", "worry", .45), ("So turn off the AC,", "clear", .25), ("and don't go home. Go to the nearest garage.", "firm", .85)],
"brake":[("Your brakes. First, check the handbrake.", "clear", .35), ("We've all done it.", "smile", .7), ("Still on?", "ask", .5),
         ("Then don't drive. Not even ten minutes.", "firm", .55), ("Not with your family in the car.", "tender", .95)],
"temp": [("Now you're on the climb. Steep. Slow. Bumper to bumper.", "story", .45), ("And this one turns red.", "worry", .5), ("Your engine is overheating.", "alert", .45),
         ("Stop. Switch off. Let it cool.", "firm", .6), ("And please, never open the radiator cap while it's hot.", "plead", .9)],
"oil":  [("And this is the one you never ignore.", "worry", .4), ("Oil pressure.", "firm", .5), ("Ten more minutes without oil, and metal grinds on metal.", "alert", .45), ("The bearings go. The engine seizes.", "firm", .6),
         ("Now it's not an oil top up. It's a rebuild, or a whole new engine.", "worry", .45), ("That can cost you lakhs.", "firm", .8),
         ("Pull over, somewhere safe. Switch off.", "firm", .4), ("And call for help.", "reassure", .95)],
"home": [("Home will still be there.", "tender", .5), ("Just get there safely.", "tender", 1.0)],
"next": [("And there's more.", "curious", .35), ("A B S brakes.", "clear", .2), ("Air bags.", "clear", .2), ("Power steering.", "worry", .5),
         ("Check out our next video for more signs.", "invite", .8)],
"tag":  [("MotorPal.", "proud", .75), ("Know your vehicle", "proud", .62), ("better.", "stress", .4)],
}
SAY = {"That can cost you lakhs.": "That can cost you lahks.", "better.": "Better!"}   # spelled the way it should sound
ORDER = list(LINES)
SR = 44100
k = Kokoro(C + "models/kokoro-v1.0.onnx", C + "voices/voices-v1.0.bin")
def act(x, sr, rng, st, tail=0):   # tail: lifts or drops the last quarter of the line, in semitones
    s = parselmouth.Sound(x.astype(float), sr); m = call(s, "To Manipulation", .01, 90, 420)
    t = call(m, "Extract pitch tier"); f = s.to_pitch(.01, 90, 420).selected_array["frequency"]; med = float(np.median(f[f > 0]))
    call(t, "Formula", f"{med}*exp({rng}*ln(self/{med}))*2^({st}/12)"); D = len(x) / sr; call(t, "Formula", f"self*2^(({tail}*max(0,(x-{.72*D})/{.28*D}))/12)"); call([t, m], "Replace pitch tier")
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
V = {n: k.get_voice_style(n) for n in ("af_bella", "af_heart", "af_nicole", "af_sarah")}
MIX = {"bella": [("af_bella", 1)], "warm": [("af_bella", .72), ("af_heart", .28)], "soft": [("af_bella", .78), ("af_nicole", .22)], "bright": [("af_bella", .75), ("af_sarah", .25)]}
def voice(c, off):   # Kokoro keeps one delivery per sentence length; borrowing a neighbour's delivery gives a different read
    v = sum(V[n] * w for n, w in MIX[c]); return v[np.clip(np.arange(len(v)) + off, 0, len(v) - 1)]
def measure(x, sr):
    f = parselmouth.Sound(x.astype(float), sr).to_pitch(.01, 90, 420).selected_array["frequency"]; f = 12 * np.log2(f[f > 0] / BASE)
    if len(f) < 8: return 9, 9, 9
    m = float(np.median(f)); return m, float(np.std(f)), float(np.mean(f[-max(4, len(f) // 5):]) - m)
def casting(text, feel):
    sp, h, live, end, rng, g, c = FEEL[feel]; best = None; ws = [norm(w) for w in text.split()]
    for col in dict.fromkeys((c, "bella")):
        for off in (-8, 0, 25, 60, 110, 180):
            x, sr = k.create(SAY.get(text, text), voice=voice(col, off), speed=sp * 1.04, lang="en-us"); m = measure(x, sr); heard = words(x, sr)
            ok = difflib.SequenceMatcher(a=ws, b=[norm(q[0]) for q in heard]).ratio(); sps = len(x) / sr
            cost = .5 * abs(m[0] - h) + .9 * abs(m[1] - live) + .45 * abs(m[2] - end) + 12 * (1 - ok) + (.5 if col != c else 0)
            if best is None or cost < best[0]: best = (cost, x, sr, m, col, off)
    _, x, sr, m, col, off = best; print(f"  {feel:9s} {col:6s} {off:4d}  height {m[0]:+.1f} lively {m[1]:.1f} end {m[2]:+.1f} | {text}", flush=True)
    return act(x, sr, rng, float(np.clip(h + .5 - m[0], -1.7, 1.2)), float(np.clip((end - m[2]) * .6, -1.6, 3.2))), sr, sp, g
_x, _sr = k.create("Here are five signs you will often see, and what to do.", voice="af_bella", speed=1, lang="en-us")
_f = parselmouth.Sound(_x.astype(float), _sr).to_pitch(.01, 90, 420).selected_array["frequency"]; BASE = float(np.median(_f[_f > 0]))
if __name__ == "__main__" and len(sys.argv) > 1: LINES = {q: LINES[q] for q in sys.argv[1:]}
T = {}
for sid, lines in LINES.items():
    t, buf, info = 0.0, [], []
    for text, feel, gap in lines:
        gap *= .88
        x, sr, sp, g = casting(text, feel); x = trim(x, sr)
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
        info.append({"text": text, "feel": feel, "start": round(t, 3), "end": round(t + d, 3), "words": wt})
        buf += [x, np.zeros(int(gap * sr))]; t += d + gap
    y = np.concatenate(buf[:-1]); y = res(y, sr, SR)
    sf.write(f"{P}/assets/vo/{sid}.wav", np.clip(y, -.98, .98), SR, subtype="PCM_16")
    T[sid] = {"duration": round(len(y) / SR, 3), "after": lines[-1][2], "lines": info}; print(sid, T[sid]["duration"])
F_ = f"{P}/assets/vo/parts"; os.makedirs(F_, exist_ok=True)
for q in T: json.dump(T[q], open(f"{F_}/{q}.json", "w"))
print("speech total", round(sum(v["duration"] + v["after"] for v in T.values()), 2))

if all(os.path.exists(f"{F_}/{q}.json") for q in ORDER): json.dump({q: json.load(open(f"{F_}/{q}.json")) for q in ORDER}, open(f"{P}/assets/vo/timings.json", "w"), indent=1)
