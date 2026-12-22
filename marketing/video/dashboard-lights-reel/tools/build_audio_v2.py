"""Soundtrack for the MotorPal dashboard-lights reel, made with free, local tools only.
- Music: a short electronic bed composed here in numpy (A minor, 112 BPM): street ambience under the hook,
  the beat drops when the dashboard appears, it thins out for the logo.
- Sound design: synthesised street, engine, gauge and UI sounds, plus bundled royalty-free UI sounds
  from the media-use skill (Pixabay licence, no attribution needed).
- Voice: the local Kokoro voice-over (British English, bf_emma) in assets/vo.
Writes assets/audio/{music,sfx,vo,mix}.wav, the mix normalised to -16 LUFS, -1.5 dBTP. No paid services."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from timing import SCHED, TOTAL, at, end, dur  # noqa: E402

SR = 44100
N = int(round(TOTAL * SR)) + SR // 2
OUT = os.path.join(ROOT, "assets", "audio")
SFXLIB = "/root/.claude/skills/media-use/audio/assets/sfx"
rng = np.random.default_rng(11)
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
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
music = np.zeros((N, 2))
CHORDS = [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (48, [52, 55, 60, 64]), (55, [55, 59, 62, 67])]
END = TOTAL
DROP = SCHED["r02"]["start"]
LOGO = SCHED["r12"]["start"]


def pad_note(f, d):
    t = t_arr(d)
    s = np.zeros_like(t)
    for det in (-0.12, 0.0, 0.12):
        for k, a in ((1, 1.0), (2, 0.35), (3, 0.18), (4, 0.08)):
            s += a * np.sin(2 * np.pi * (f * k + det * k) * t + rng.uniform(0, 6.28))
    a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5)
    return s * np.clip(a, 0, 1) / 6


def pluck(f, d=0.4):
    t = t_arr(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)
    return s * env(len(t), 0.004, d, 7)


def kick():
    t = t_arr(0.4)
    f = 50 * (1 + 2.2 * np.exp(-t * 35))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.35, 5)


def hat(d=0.06):
    n = rng.standard_normal(int(d * SR))
    return bandpass(n, 7000, 14000) * env(len(n), 0.001, d, 7)


# bars run on a fixed grid from the drop, so the beat lands on the dashboard reveal
t = DROP - 2 * BAR
bar_i = 0
while t < END:
    root, notes = CHORDS[bar_i % 4]
    if t >= LOGO - 0.1:
        root, notes = CHORDS[0]
    for n in notes:
        place(music, pad_note(hz(n), BAR + 0.4), t, 0.2, pan=rng.uniform(-0.4, 0.4))
    full = DROP - 0.01 <= t < LOGO - 0.3
    for b in range(4):
        tb = t + b * BEAT
        if tb >= END - 1.0:
            break
        if full:
            place(music, kick(), tb, 0.5 if b in (0, 2) else 0.34)
            place(music, hat(), tb + BEAT / 2, 0.09, pan=0.3)
            if b % 2:
                place(music, hat(0.12), tb, 0.05, pan=-0.3)
        for s16 in range(4):
            ts = tb + s16 * BEAT / 4
            if ts >= END - 1.5 or ts < 0:
                continue
            seq = [notes[0] + 12, notes[2] + 12, notes[1] + 12, notes[3] + 12]
            g = 0.07 if full else 0.04
            if not full and s16 % 2:
                continue
            place(music, pluck(hz(seq[(b * 4 + s16) % 4])), ts, g, pan=0.35 * (-1) ** s16)
    t += BAR
    bar_i += 1
music[: int(max(DROP - 2 * BAR, 0) * SR)] *= 0
music = lowpass(music.T, 9000).T
fade = np.ones(N)
fe = int((END - 2.2) * SR)
fade[fe:] = np.clip(1 - np.arange(N - fe) / (2.1 * SR), 0, 1)
music *= fade[:, None]

# ================================================================ voice
vo = np.zeros((N, 2))
for sid, s in SCHED.items():
    x, sr = sf.read(os.path.join(ROOT, "assets", "vo", f"{sid}.wav"))
    if x.ndim > 1:
        x = x.mean(axis=1)
    place(vo, x, s["start"] + s["lead"], 0.7071)

# ================================================================ sound design
fx = np.zeros((N, 2))
L = {n: load(n) for n in ["whoosh", "whoosh-short", "whoosh-cinematic", "impact-bass-1", "impact-bass-2", "riser",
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


cues = []


def C(t, sig, g, pan=0.0):
    cues.append((t, sig, g, pan))


def A(sid, si, w=None):
    return T(sid, at(sid, si, w))


def putter(d):  # a three-wheeler idling
    t = t_arr(d)
    pulses = (np.sin(2 * np.pi * 22 * t) > 0.55).astype(float)
    s = lowpass(pulses * rng.standard_normal(len(t)), 900) + 0.4 * lowpass(pulses, 200)
    return s * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)


def horn(f=420, d=0.35):
    t = t_arr(d)
    s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.26 * t))
    return lowpass(s, 2500) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.04)


# r01: an evening junction in Colombo
d1 = dur("r01")
C(0.0, rumble(d1 - 0.6), 0.35)
C(0.0, putter(d1 - 0.8), 0.12, -0.3)
C(0.0, bandpass(rng.standard_normal(int((d1 - 0.5) * SR)), 300, 2500) * 0.25, 0.25)
C(0.7, horn(440, 0.25), 0.03, 0.6)
C(2.9, horn(380, 0.18), 0.025, -0.7); C(3.1, horn(380, 0.3), 0.025, -0.7)
C(1.05, L["click-soft"], 0.16, 0.6); C(1.93, L["click-soft"], 0.18, 0.6)
C(1.95, beep(660, 0.1), 0.03, 0.6)
C(d1 - 2.2, L["riser"], 0.16)
C(d1 - 1.0, L["whoosh-cinematic"], 0.22)
C(T("r02", 0) - 0.02, L["impact-bass-2"], 0.42)
# r02: the dashboard lights up
for j in range(6):
    C(A("r02", 0, "same") + 0.07 * j, L["click-soft"], 0.08, -0.4 + 0.16 * j)
# r03: three colour cards
for i in range(3):
    C(A("r03", i) - 0.2, L["whoosh-short"], 0.12)
    C(A("r03", i) + 0.08, L["pop"], 0.14)
# r04: the start-up check
C(A("r04", 0) + 0.05, L["click"], 0.22); C(A("r04", 0) + 0.08, thump(), 0.25)
t_on = A("r04", 0, "almost")
C(t_on, zap(0.25), 0.05); C(t_on, L["glitch-3"], 0.05)
C(A("r04", 1), whoosh_syn(1.2, 800, 5000), 0.12)
t_go = A("r04", 2, "go")
C(t_go - 0.1, hum(T("r04", dur("r04")) - t_go + 0.1, 32), 0.1)
for j in range(11):
    C(t_go + 0.07 * j, L["click-soft"], 0.06, 0.5 - 0.1 * j)
C(A("r04", 3) - 0.3, whoosh_syn(1.0, 200, 2000), 0.12)
C(A("r04", 3) + 0.5, L["ping"], 0.1)
# r05: READY, silent
C(A("r05", 1, "READY") - 0.05, L["ping"], 0.13)
C(A("r05", 1, "silent") - 0.1, L["whoosh-short"], 0.08)
# r06: a cold morning
C(T("r06", 0), whoosh_syn(3.0, 200, 1200), 0.1)
C(A("r06", 0, "blue") - 0.1, L["sparkle"], 0.08)
# r07: overheating on the climb
C(T("r07", 0), rumble(dur("r07") - 0.5), 0.2)
C(A("r07", 0) + 0.1, whoosh_syn(2.2, 300, 3000) * np.linspace(0.2, 1, int(2.2 * SR)), 0.08)
C(A("r07", 0, "red") - 0.05, beep(880, 0.1), 0.06); C(A("r07", 0, "red") + 0.15, beep(880, 0.1), 0.06)
for w in ("Pull", "switch", "never"):
    C(A("r07", 1, w) - 0.15, L["pop"], 0.13)
# r08: petrol shed
C(A("r08", 0, "amber") - 0.1, L["ping"], 0.12)
for (si, w) in ((1, "Don't"), (2, "Book"), (2, "ask"), (2, "not")):
    C(A("r08", si, w) - 0.12, L["click-soft"], 0.12)
# r09: from Japan
C(T("r09", 0) + 0.4, whoosh_syn(2.4, 150, 1500), 0.12)
C(A("r09", 0, "screens") - 0.3, L["key-press"], 0.12)
C(A("r09", 1, "colours") - 0.1, L["pop"], 0.1)
# r10: the manual
C(T("r10", 0), L["whoosh-short"], 0.12)
# r11: the app
C(T("r11", 0), L["whoosh"], 0.14)
C(A("r11", 0, "MotorPal") - 0.2, L["click"], 0.14)
# r12: the logo builds
T0 = T("r12", at("r12", 0) - 0.95 - 1.6)
for i in range(4):
    C(T0 + 0.22 * i, L["click-soft"], 0.1)
C(T0 + 0.5, whoosh_syn(0.9, 400, 4000), 0.12)
t_name = T("r12", at("r12", 0) - 0.95)
C(t_name - 0.12, L["impact-bass-2"], 0.35)
C(t_name, L["sparkle"], 0.08)
C(t_name + 0.7 + 0.6, beep(1320, 0.09), 0.06)
C(A("r12", 0, "better"), L["chime"], 0.12)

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
