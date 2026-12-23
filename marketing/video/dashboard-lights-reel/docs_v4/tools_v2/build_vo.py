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
"urgent2": (.94,  .6, 3.2, -2.5, 1.20,  1.0, "bella"),   # flat, wide-eyed
"warm":    (.93,  .3, 3.0, -2.0, 1.08, -.5, "warm"),     # a friend saying goodbye
"breath":  (.88, -.8, 2.4, -3.0, 1.10, -1.0, "soft"),     # the stomach-drop
"urgent":  (1.0, 1.4, 3.8,  3.5, 1.25,  1.2, "bright"),   # a question with a clock on it
"stress":  (.74,  .6, 3.2, -3.5, 1.20,  2.2, "warm"),     # the one word that matters
"proud":   (.88,  .2, 3.0, -1.5, 1.15,  0.5, "warm"),
}
LINES = {   # text, feeling, silence after. Plain spoken English: nothing poetic, one idea per line, and room to take it in
"hook": [("Your dashboard lights up.", "alarm", .45), ("You panic.", "urgent2", .55), ("Do you know what to do?", "ask", 3.0)],
"road": [("Let's say you're driving home to Kandy.", "story", .55), ("It's misty, it's raining really hard, and you're running late.", "story", .8), ("Then a light comes up on your dashboard.", "worry", 1.0),
         ("So you're probably thinking, I'm only ten minutes away, I'll just keep driving.", "tempt", .9), ("But is that actually safe? Well, it depends on which light it is.", "curious", .8)],
"five": [("So let's go through five of them, one by one.", "reassure", .8)],
"eng":  [("The first one is the check engine light.", "clear", .6), ("If it stays on, but the car feels normal, there's no need to panic. Just get it checked soon.", "reassure", .8),
         ("But if it's flashing, that's a lot more serious.", "worry", .5), ("You'll want to slow down, and get it checked straight away.", "clear", .8)],
"batt": [("Next up is the battery light.", "clear", .6), ("Now, most people think this means they need a new battery.", "smile", .5), ("But a lot of the time, the battery just isn't being charged while you drive.", "clear", .6),
         ("And once it runs out, your car will stop.", "worry", .8), ("So turn off the AC,", "clear", .2), ("and head to the nearest garage instead of going home.", "clear", .8)],
"brake":[("Number three is the brake warning light.", "clear", .6), ("Before anything else, check your handbrake.", "clear", .4), ("Sometimes it just hasn't been pushed all the way down.", "smile", .8), ("If the light goes off, that's all it was.", "reassure", .9),
         ("But if the light stays on,", "worry", .25), ("please don't drive the car.", "firm", .7), ("It could mean that your brakes won't stop you in time.", "worry", .8)],
"temp": [("Now let's say you're going uphill, stuck in slow traffic,", "story", .5), ("and this light comes up in red.", "worry", .7), ("That means your engine is overheating.", "clear", .6),
         ("So pull over somewhere safe, switch off the engine, and let it cool down.", "clear", .9), ("And don't open the radiator cap while it's hot, because the steam can burn you badly.", "plead", .8)],
"oil":  [("And the last one is the most serious of them all.", "worry", .6), ("It's the oil pressure light.", "clear", .7), ("Oil is what stops the metal parts inside your engine from rubbing together.", "clear", .6),
         ("Without enough oil, they start grinding against each other, and get extremely hot.", "worry", .6), ("And if you keep driving, the engine can lock up completely.", "worry", 1.4),
         ("At that point, it's not just an oil top up anymore.", "clear", .4), ("You might have to rebuild the engine, or even replace it.", "worry", .7), ("And that can cost you lakhs.", "firm", 1.1),
         ("So if you ever see this light, pull over, switch off the engine, and call for help.", "clear", .8)],
"home": [("So the next time a light comes up, don't panic, and don't just guess.", "reassure", .6), ("Find out what it means first, and get home safely.", "warm", .8)],
"next": [("There are other lights too, like A B S, air bags, and power steering.", "clear", .7), ("So check out our next video for more signs.", "invite", .6)],
"tag":  [("MotorPal.", "proud", .75), ("Know your vehicle", "proud", .62), ("better.", "stress", .4)],
}
COMMA, STOP = .20, .50   # how long the voice rests at a comma and at a full stop inside a line
SAY = {"And that can cost you lakhs.": "And that can cost you lahks.", "better.": "Better!"}   # spelled the way it should sound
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
rec = so.OfflineRecognizer.from_transducer(*[A + f"{n}-epoch-99-avg-1.onnx" for n in ("encoder", "decoder", "joiner")], tokens=A + "tokens.txt", num_threads=1)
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
def breaks(text, x, sr, heard):   # where the voice rests at each comma: (start, end) of the quiet stretch, in samples
    ws = text.split(); sm = difflib.SequenceMatcher(a=[norm(w) for w in ws], b=[norm(h[0]) for h in heard]); tm = {b.a + i: heard[b.b + i][1] for b in sm.get_matching_blocks() for i in range(b.size)}
    h = int(.01 * sr); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); q = e < max(.012, .13 * np.percentile(e, 80)); runs, s0 = [], None
    for i, v in enumerate(list(q) + [False]):
        if v and s0 is None: s0 = i
        elif not v and s0 is not None:
            if i - s0 >= 4: runs.append((s0 * h, i * h))
            s0 = None
    out = []
    for i, w in enumerate(ws[:-1]):
        if w[-1] not in ",.?!" or i + 1 not in tm: continue
        c = [r for r in runs if abs(r[1] / sr - tm[i + 1]) < .3 and r not in [o[:2] for o in out]]
        if c: z = max(c, key=lambda r: (r[1] - r[0]) - abs(r[1] / sr - tm[i + 1]) * sr * .3); out.append((z[0], z[1], w[-1]))
    return out
def rest(text, x, sr):   # opens every comma up to a proper breath
    for a, b, ch in sorted(breaks(text, x, sr, words(x, sr)), reverse=True):
        need = int((COMMA if ch == "," else STOP) * sr) - (b - a)
        if need > 0:
            m = (a + b) // 2; n = min(m - a, b - m, int(.01 * sr)); y0, y1 = x[:m].copy(), x[m:].copy(); y0[-n:] *= np.linspace(1, 0, n); y1[:n] *= np.linspace(0, 1, n); x = np.concatenate([y0, np.zeros(need), y1])
    return x
def casting(text, feel):
    sp, h, live, end, rng, g, c = FEEL[feel]; best = None; ws = [norm(w) for w in text.split()]
    for col in dict.fromkeys((c, "bella")):
        for off in (-8, 0, 40, 110):
            x, sr = k.create(SAY.get(text, text), voice=voice(col, off), speed=min(1.0, sp * 1.05), lang="en-us"); m = measure(x, sr); heard = words(x, sr)
            ok = difflib.SequenceMatcher(a=ws, b=[norm(q[0]) for q in heard]).ratio(); sps = len(x) / sr
            cost = .5 * abs(m[0] - h) + .9 * abs(m[1] - live) + .45 * abs(m[2] - end) + 12 * (1 - ok) + (.5 if col != c else 0) + .8 * (sum(w[-1] in ",.?!" for w in text.split()[:-1]) - len(breaks(text, x, sr, heard)))
            if best is None or cost < best[0]: best = (cost, x, sr, m, col, off)
    _, x, sr, m, col, off = best; print(f"  {feel:9s} {col:6s} {off:4d}  height {m[0]:+.1f} lively {m[1]:.1f} end {m[2]:+.1f} | {text}", flush=True)
    return act(x, sr, 1 + (rng - 1) * .5, float(np.clip(h + .5 - m[0], -.9, .8)), float(np.clip((end - m[2]) * .4, -.9, 1.5))), sr, sp, g
_x, _sr = k.create("Here are five signs you will often see, and what to do.", voice="af_bella", speed=1, lang="en-us")
_f = parselmouth.Sound(_x.astype(float), _sr).to_pitch(.01, 90, 420).selected_array["frequency"]; BASE = float(np.median(_f[_f > 0]))
if __name__ == "__main__" and len(sys.argv) > 1: LINES = {q: LINES[q] for q in sys.argv[1:]}
T = {}
for sid, lines in LINES.items():
    t, buf, info = 0.0, [], []
    for text, feel, gap in lines:
        bits, heard, o = [], [], 0.0
        x, sr, sp, g = casting(text, feel); x = trim(x, sr); n_ = sum(w[-1] in ",.?!" for w in text.split()[:-1]) - len(breaks(text, x, sr, words(x, sr)))   # one breath, one thought: the whole line is read in one go
        if n_: print("  mark without a rest:", n_, text)
        x = rest(text, x, sr); bits.append(x); heard = words(x, sr)
        x = np.concatenate(bits); ws = text.split(); d = len(x) / sr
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
        x = x * 10 ** (g / 20) * (.115 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)))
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
