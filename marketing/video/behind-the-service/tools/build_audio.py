"""Build the soundtrack for Behind the Service with free, local tools only.

- Music: an understated electronic bed composed here in numpy (A minor, 100 BPM).
- Sound design: synthesised mechanical, electrical, liquid and road sounds, plus a few
  bundled royalty-free UI sounds from the media-use skill (Pixabay licence, no attribution needed).
- Voice: the local Kokoro voice-over in assets/vo, placed at each scene's start + lead.

Writes assets/audio/{music,sfx,vo,mix}.wav. The mix is normalised to -16 LUFS, -1.5 dBTP.
No paid services are used.
"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lib import SCHED, TOTAL, at  # noqa: E402

SR = 44100
N = int(round(TOTAL * SR)) + SR // 2
OUT = os.path.join(ROOT, "assets", "audio")
SFXLIB = "/root/.claude/skills/media-use/audio/assets/sfx"
rng = np.random.default_rng(7)
os.makedirs(OUT, exist_ok=True)


def T(sid, local):
    return SCHED[sid]["start"] + local


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    X = np.fft.rfft(x, axis=-1)
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, x.shape[-1], axis=-1)


def bandpass(x, lo, hi):
    X = np.fft.rfft(x, axis=-1)
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    X *= (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, x.shape[-1], axis=-1)


def env(n, a, r, shape=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-shape * np.maximum(0, t - a) / max(r, 1e-4))
    return e


def place(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= buf.shape[0] or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: buf.shape[0] - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * gain * l * 1.414
    buf[i:i + len(sig), 1] += sig * gain * r * 1.414


def load(name):
    p = os.path.join(SFXLIB, name + ".mp3")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def hz(n):  # midi note to Hz
    return 440.0 * 2 ** ((n - 69) / 12)


# ================================================================ music
BPM, BEAT = 100, 0.6
BAR = 4 * BEAT
music = np.zeros((N, 2))
# Am - F - C - G, one bar each
CHORDS = [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (48, [52, 55, 60, 64]), (55, [55, 59, 62, 67])]
END = TOTAL
S08, S09 = SCHED["s08"]["start"], SCHED["s09"]["start"]
FULL_IN = SCHED["s02"]["start"]


def pad_note(f, d):
    t = t_arr(d)
    s = np.zeros_like(t)
    for det in (-0.12, 0.0, 0.12):  # cents-ish detune in Hz
        for k, a in ((1, 1.0), (2, 0.35), (3, 0.18), (4, 0.08)):
            s += a * np.sin(2 * np.pi * (f * k + det * k) * t + rng.uniform(0, 6.28))
    a = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.6)
    return s * np.clip(a, 0, 1) / 6


def pluck(f, d=0.5):
    t = t_arr(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)
    return s * env(len(t), 0.004, d, 6)


def sub_hit(f):
    t = t_arr(0.5)
    pitch = f * (1 + 1.5 * np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(pitch) / SR
    return np.sin(ph) * env(len(t), 0.003, 0.45, 5)


def hat():
    n = rng.standard_normal(int(0.08 * SR))
    return bandpass(n, 7000, 14000) * env(len(n), 0.001, 0.06, 7)


bar_i = 0
t = 0.0
while t < END:
    root, notes = CHORDS[bar_i % 4]
    is_end = t >= END - BAR * 1.6
    if is_end:
        root, notes = CHORDS[0]
    d = BAR + 0.5
    for n in notes:
        place(music, pad_note(hz(n), d), t, 0.22, pan=rng.uniform(-0.4, 0.4))
    stripped = S08 - 0.2 <= t < S09 - 0.4
    full = FULL_IN - 0.05 <= t and not stripped
    lift = t >= S09 - 0.4
    for b in range(4):
        tb = t + b * BEAT
        if tb >= END - 1.2:
            break
        if full or lift:
            place(music, sub_hit(hz(root - 24)), tb, 0.55 if b in (0, 2) else 0.32)
            place(music, hat(), tb + BEAT / 2, 0.10 if not lift else 0.13, pan=0.3)
        for s16 in range(4):
            ts = tb + s16 * BEAT / 4
            if ts >= END - 1.5:
                break
            if t < FULL_IN and t < 4.0:
                continue
            seq = [notes[0] + 12, notes[2] + 12, notes[1] + 12, notes[3] + 12]
            g = 0.075 if full else (0.05 if stripped else (0.09 if lift else 0.045))
            if stripped and s16 % 2:
                continue
            place(music, pluck(hz(seq[(b * 4 + s16) % 4])), ts, g, pan=0.35 * (-1) ** s16)
    t += BAR
    bar_i += 1

# a riser into the title and a soft swell at the close
ri = t_arr(2.2)
riser = bandpass(rng.standard_normal(len(ri)), 400, 6000) * (ri / 2.2) ** 2
place(music, riser, 6.3 - 2.2 + 0.1, 0.10)
music = lowpass(music.T, 9000).T
fade = np.ones(N)
fe = int((END - 2.0) * SR)
fade[fe:] = np.clip(1 - np.arange(N - fe) / (1.9 * SR), 0, 1)
fi = int(1.2 * SR)
fade[:fi] = np.linspace(0, 1, fi)
music *= fade[:, None]

# ================================================================ voice
vo = np.zeros((N, 2))
for sid, s in SCHED.items():
    x, sr = sf.read(os.path.join(ROOT, "assets", "vo", f"{sid}.wav"))
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        raise SystemExit(f"{sid}.wav is {sr} Hz, expected {SR}")
    place(vo, x, s["start"] + s["vo"], 0.7071)  # centre

# ================================================================ sound design
fx = np.zeros((N, 2))
L = {n: load(n) for n in ["whoosh", "whoosh-short", "whoosh-cinematic", "impact-bass-1", "impact-bass-2",
                          "click", "click-soft", "pop", "glitch-3", "sparkle", "ping", "chime", "key-press"]}


def whoosh_syn(d=0.7, lo=300, hi=3000):
    t = t_arr(d)
    n = bandpass(rng.standard_normal(len(t)), lo, hi)
    return n * np.sin(np.pi * t / d) ** 2


def clunk():
    t = t_arr(0.25)
    s = np.sin(2 * np.pi * 120 * t) * env(len(t), 0.002, 0.12, 6) + bandpass(rng.standard_normal(len(t)), 800, 4000) * env(len(t), 0.001, 0.03, 8) * 0.6
    return s


def drip():
    t = t_arr(0.3)
    f = 900 + 1400 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.12, 6)


def hiss(d=0.9):
    t = t_arr(d)
    return bandpass(rng.standard_normal(len(t)), 3000, 9000) * np.minimum(1, t / 0.05) * np.exp(-t * 3)


def zap(d=0.35):
    t = t_arr(d)
    s = np.sign(np.sin(2 * np.pi * 60 * t)) * 0.3 + bandpass(rng.standard_normal(len(t)), 2000, 8000)
    return s * env(len(t), 0.003, d, 5) * (0.6 + 0.4 * (np.sin(2 * np.pi * 37 * t) > 0))


def beep(f=1800, d=0.12):
    t = t_arr(d)
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.02)


def gurgle(d=1.0):
    t = t_arr(d)
    s = np.zeros_like(t)
    for k in range(9):
        st = rng.uniform(0, d - 0.2)
        b = drip()[: int(0.2 * SR)] * rng.uniform(0.3, 1)
        i = int(st * SR)
        s[i:i + len(b)] += b * 0.5
    return lowpass(s, 2500) + lowpass(rng.standard_normal(len(t)), 300) * 0.15 * np.sin(np.pi * t / d)


def rumble(d):
    t = t_arr(d)
    return lowpass(rng.standard_normal(len(t)), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t)) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)


def thump():
    t = t_arr(0.6)
    f = 55 * (1 + 2 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.5, 5) + lowpass(rng.standard_normal(len(t)), 400) * env(len(t), 0.001, 0.08, 6) * 0.8


def hum(d, f=100):
    t = t_arr(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)


def screech(d=0.9):
    t = t_arr(d)
    f = 2600 - 900 * t / d
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return bandpass(s + 0.3 * rng.standard_normal(len(t)), 1500, 5000) * np.sin(np.pi * t / d) ** 1.5


cues = []  # (time, signal, gain, pan)


def C(t, sig, g, pan=0.0):
    cues.append((t, sig, g, pan))


# transitions: a push into the next chapter at every scene change
for sid in ["s01", "s02", "s03", "s04", "s05", "s06", "s07"]:
    end = SCHED[sid]["start"] + SCHED[sid]["dur"]
    C(end - 0.8, L["whoosh-cinematic"] if sid == "s01" else L["whoosh"], 0.32)
C(SCHED["s08"]["start"] + SCHED["s08"]["dur"] - 0.55, L["whoosh-short"], 0.25)
# chapter cards
for sid in ["s02", "s03", "s04", "s05", "s06", "s07"]:
    C(T(sid, 0.3), L["key-press"], 0.18)

# s01: scan, draw-on, the six systems light, the title
C(T("s01", 0.25), whoosh_syn(1.5, 2000, 8000), 0.10, -0.3)
C(T("s01", 2.0), whoosh_syn(1.1, 1500, 6000), 0.07, 0.3)
for i in range(6):
    C(T("s01", 2.3 + i * 0.17), L["click-soft"], 0.16, -0.6 + i * 0.24)
C(T("s01", 6.5), L["impact-bass-2"], 0.22)

# s02 engine: a steady idle under the scene, filter swaps, scan, leak, the "not equal"
C(T("s02", 0.0), hum(SCHED["s02"]["dur"], 46) * 0.6 + lowpass(rng.standard_normal(int(SCHED["s02"]["dur"] * SR)), 220) * 0.3, 0.09)
tf = at("s02", 1, "filters")
for k in (0.35, 0.45):
    C(T("s02", tf + k), whoosh_syn(0.35, 600, 3000), 0.10)
C(T("s02", tf + 0.8), clunk(), 0.32, -0.2)
C(T("s02", tf + 0.9), clunk(), 0.28, 0.2)
tb = at("s02", 1, "belts")
C(T("s02", tb - 0.1), whoosh_syn(0.9, 2500, 9000), 0.08, 0.0)
C(T("s02", at("s02", 1, "visible leaks")), drip(), 0.28, 0.2)
C(T("s02", at("s02", 2, "engine flush")), L["glitch-3"], 0.10)
C(T("s02", at("s02", 2, "isn't automatically") + 0.45), L["impact-bass-1"], 0.20)

# s03 tyres: air, tread ping, wet road, separate jobs
C(T("s03", at("s03", 1, "Pressure")), hiss(), 0.12, -0.3)
C(T("s03", at("s03", 1, "Pressure") + 0.4), beep(1500, 0.09), 0.06)
C(T("s03", at("s03", 1, "tread")), L["ping"], 0.14, 0.3)
tdm = at("s03", 1, "visible damage")
C(T("s03", tdm - 0.2), lowpass(bandpass(rng.standard_normal(int(1.6 * SR)), 1500, 7000), 7000) * np.sin(np.pi * t_arr(1.6) / 1.6), 0.07)
for w, p in (("alignment", -0.5), ("balancing", 0.0), ("rotation", 0.5)):
    C(T("s03", at("s03", 2, w) + 0.3), L["click"], 0.20, p)
C(T("s03", at("s03", 3) + 0.2), L["impact-bass-1"], 0.14)

# s04 brakes: disc spins down, pads clamp, a squeal, the track
C(T("s04", 0.0), whoosh_syn(2.6, 200, 1200) * np.linspace(1, 0, int(2.6 * SR)), 0.20)
C(T("s04", 1.0), screech(1.2), 0.05)
C(T("s04", 1.55), clunk(), 0.32)
C(T("s04", at("s04", 1, "Pads")), L["click-soft"], 0.16)
C(T("s04", at("s04", 1, "discs")), whoosh_syn(0.8, 2500, 9000), 0.07)
C(T("s04", at("s04", 2, "replaced")), L["pop"], 0.18, 0.2)
C(T("s04", at("s04", 2, "whole system")), clunk(), 0.24, -0.2)
C(T("s04", SCHED["s04"]["dur"] - 1.0), zap(0.6), 0.06)

# s05 electrical: the pulse arrives, tester beeps, lights click on, the harness
C(T("s05", 0.05), zap(0.5), 0.14)
tbc = at("s05", 1, "Battery condition")
for k in range(3):
    C(T("s05", tbc + 0.2 + k * 0.18), beep(1900 + 200 * k, 0.07), 0.06)
C(T("s05", at("s05", 1, "terminals")), L["click"], 0.16, -0.3)
C(T("s05", at("s05", 1, "lights")), L["click"], 0.20, 0.4)
C(T("s05", at("s05", 1, "lights") + 0.05), hum(0.8, 120) * 0.4, 0.06)
for k in range(4):
    C(T("s05", at("s05", 1, "basic functions") + k * 0.35), beep(1200, 0.05), 0.04, (-1) ** k * 0.4)
C(T("s05", at("s05", 2, "every wire")), L["glitch-3"], 0.12)
C(T("s05", at("s05", 2, "every wire") + 0.2), zap(0.9), 0.08)

# s06 fluids: the coolant loop, reservoirs, top-up, the four stages
C(T("s06", 0.0), gurgle(2.5), 0.12)
C(T("s06", at("s06", 1, "Coolant")), drip(), 0.22, -0.2)
C(T("s06", at("s06", 1, "brake fluid")), drip(), 0.20, 0.2)
C(T("s06", at("s06", 1, "topped up")), gurgle(1.2), 0.16)
for w in ("draining", "flushing"):
    C(T("s06", at("s06", 2, w)), L["click-soft"], 0.16)
C(T("s06", SCHED["s06"]["dur"] - 1.1), gurgle(1.0), 0.10)

# s07 underbody: road noise, scanner, the pothole hit
C(T("s07", 0.0), rumble(3.4), 0.30)
C(T("s07", 1.55), whoosh_syn(0.9, 300, 2000), 0.12)
for w in ("suspension", "steering", "visible underbody", "leaks"):
    C(T("s07", max(at("s07", 0, w), 2.45)), L["click-soft"], 0.13)
tph = at("s07", 1)
C(T("s07", tph - 0.05), rumble(SCHED["s07"]["dur"] - tph), 0.26)
C(T("s07", tph + 1.0), thump(), 0.55)
C(T("s07", tph + 1.05), clunk(), 0.22)

# s08 questions: a tick as each box is ticked
for i in (1, 2, 3, 4):
    C(T("s08", at("s08", i) + 0.25), L["pop"], 0.16, -0.3 + 0.2 * i)
C(T("s08", at("s08", 0, "ask")), L["click-soft"], 0.14)

# s09 brand close: icons fly home, trace, logo landing, chime
for i in range(6):
    C(T("s09", 0.35 + i * 0.16 + 0.85), L["click-soft"], 0.10, -0.5 + i * 0.2)
C(T("s09", 1.55), whoosh_syn(1.25, 1500, 7000), 0.08)
tmp = at("s09", 1)
C(T("s09", tmp - 0.1), L["impact-bass-2"], 0.30)
C(T("s09", tmp + 0.05), L["sparkle"], 0.12)
C(T("s09", at("s09", 2) + 0.4), L["chime"], 0.12)

for t0, sig, g, p in cues:
    place(fx, sig, t0, g, p)

# ================================================================ mix
def rms_env(x, win=0.08):
    k = int(win * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same"))
    return e


v_env = rms_env(vo.mean(axis=1))
active = (v_env > 0.01).astype(float)
k = int(0.25 * SR)
active = np.convolve(active, np.ones(k) / k, mode="same")  # smooth attack/release
duck = 1 - 0.72 * np.clip(active * 1.6, 0, 1)                # about -11 dB under speech
music_d = music * duck[:, None]
fx_d = fx * (1 - 0.5 * np.clip(active, 0, 1))[:, None]

mix = vo * 1.0 + music_d * 0.4 + fx_d * 0.55
for name, arr in (("music", music * 0.4), ("sfx", fx * 0.55), ("vo", vo)):
    sf.write(os.path.join(OUT, f"{name}-raw.wav"), np.clip(arr, -1, 1), SR, subtype="PCM_24")
mix = mix[: int(round(TOTAL * SR))]
sf.write(os.path.join(OUT, "mix-raw.wav"), mix / max(1.0, np.abs(mix).max()), SR, subtype="PCM_24")


def loudnorm(src, dst, target=-16.0):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", src, "-af",
                        f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]
    m = json.loads(j)
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", dst], check=True)
    return m


m = loudnorm(os.path.join(OUT, "mix-raw.wav"), os.path.join(OUT, "mix.wav"))
loudnorm(os.path.join(OUT, "vo-raw.wav"), os.path.join(OUT, "vo.wav"))
loudnorm(os.path.join(OUT, "music-raw.wav"), os.path.join(OUT, "music.wav"), -20.0)
for n in ("mix-raw", "vo-raw", "music-raw", "sfx-raw"):
    os.remove(os.path.join(OUT, n + ".wav"))
sf.write(os.path.join(OUT, "sfx.wav"), np.clip(fx * 0.55, -1, 1), SR, subtype="PCM_24")
print("mix input loudness", m["input_i"], "LUFS; cues:", len(cues))

# balance report: level of each stem while the voice speaks, and in the gaps
sp = active > 0.5
def db(x, m):
    return 20 * np.log10(np.sqrt(np.mean(x[: len(m)][m] ** 2)) + 1e-9)
mm = sp[: int(round(TOTAL * SR))]
print("while speaking  vo %.1f  music %.1f  sfx %.1f dBFS" % (db(vo.mean(1), mm), db((music_d * 0.4).mean(1), mm), db((fx_d * 0.55).mean(1), mm)))
print("in the gaps     music %.1f  sfx %.1f dBFS" % (db((music_d * 0.4).mean(1), ~mm), db((fx_d * 0.55).mean(1), ~mm)))
