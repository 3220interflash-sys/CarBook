"""Three soundtracks played on recorded instruments (Fluid R3 sound library, MIT licence, through FluidSynth). band(style) gives one stereo track that follows the film.
coast: laid-back electric piano, clean guitar, bass and drums    road: driving indie guitars    baila: a Sri Lankan 6/8 party band"""
import os, struct, subprocess, tempfile, numpy as np
from music import SR, lowpass, bandpass
from timeline import ST, TOTAL, NAMES, inv
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
def smf(notes, prog, ch):   # a minimal MIDI file: 1920 ticks a second
    E_ = [(0, 0, bytes([0xC0 | ch, prog])), (0, 0, bytes([0xB0 | ch, 91, 30])), (0, 0, bytes([0xB0 | ch, 93, 0]))]
    for t, d, m, v in notes: a = max(0, int(t * 1920)); E_ += [(a, 2, bytes([0x90 | ch, m, max(1, min(127, int(v)))])), (a + max(20, int(d * 1920)), 1, bytes([0x80 | ch, m, 0]))]
    def vl(n): o = [n & 127]; n >>= 7; return bytes(o) if not n else vl2(n, o)
    def vl2(n, o):
        while n: o.append((n & 127) | 128); n >>= 7
        return bytes(o[::-1])
    b, p = b"\0\xff\x51\x03" + (500000).to_bytes(3, "big"), 0
    for t, _, e in sorted(E_, key=lambda q: q[:2]): b += vl(t - p) + e; p = t
    b += b"\0\xff\x2f\0"; return b"MThd" + struct.pack(">IHHH", 6, 0, 1, 960) + b"MTrk" + struct.pack(">I", len(b)) + b
def play(notes, prog, drums=False):
    import soundfile as sf
    if not notes: return np.zeros((int((TOTAL + 3) * SR), 2))
    d = tempfile.mkdtemp(); open(d + "/a.mid", "wb").write(smf(notes, prog, 9 if drums else 0)); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-F", d + "/a.wav", SF2, d + "/a.mid"], check=True, capture_output=True); x, _ = sf.read(d + "/a.wav"); n = int((TOTAL + 3) * SR); o = np.zeros((n, 2)); k = min(n, len(x)); o[:k] = x[:k]; return o
rg = np.random.default_rng(7); J = lambda s=.006: float(rg.normal(0, s))
# how full the band plays under each shot: 0 chords alone, 1 with bass and light time, 2 the full kit, 3 with the tune on top
LV = {"cal": 3, "bootpack": 3, "go": 3, "press": 1, "pillar_spot": 2, "sticker": 2, "tread": 2, "grooves": 2, "bulge": 0, "engine": 2, "hood": 2, "bay": 1, "pull": 2, "wipe": 3, "oil": 1, "hue": 1, "heat": 2, "cool": 1, "away": 3, "save": 2}
STOP = ST["bootpack"] + inv("bootpack", 3.09)
def plan(bar):   # (start, length of a bar, level, number, fill?) for both stretches of music
    o = []
    for a, e in ((ST["cal"], STOP), (ST["go"], ST["tag"])):
        n = round((e - a) / bar); b = (e - a) / n
        for k in range(n): t = a + k * b; s = [q for q in NAMES if t >= ST[q] - b * .45][-1]; nx = [q for q in NAMES if t + b >= ST[q] - b * .45][-1]; o.append((t, b, LV.get(s, 2), (k + (-n % 8 if a == ST["go"] else 0)) , LV.get(nx, 2) > LV.get(s, 2) or k == n - 1))
    return o
def coast():
    T = {k: [] for k in ("keys", "gtr", "bass", "lead", "kit")}; C = [([53, 57, 60, 64], 38), ([53, 57, 59, 64], 43), ([52, 55, 59, 62], 36), ([55, 59, 60, 64], 45)]
    L_ = [[(.5, 69, .3), (.75, 72, .3), (1, 74, .9), (2, 72, .3), (2.5, 69, .6)], [(0, 67, .5), (.75, 69, .3), (1.5, 64, 1.6)], [(.5, 64, .3), (.75, 67, .3), (1, 71, .9), (2.25, 69, .3), (2.5, 67, .6)], [(.5, 72, .3), (1, 71, .5), (1.75, 67, 1.5)]]
    for t0, b, lv, k, fill in plan(4 * 60 / 92):
        q = b / 4; sw = lambda x: t0 + (x + (.07 if abs((x * 4) % 2 - 1) < .01 else 0)) * q; ch, r = C[k % 4]; nr = C[(k + 1) % 4][1]
        for x, d, v in ((0, 1.5, 62), (1.75, .6, 50), (2.75, 1.1, 56)): T["keys"] += [(sw(x) + .008 * i + J(.003), d * q, m, v + J(4)) for i, m in enumerate(ch)]
        if lv >= 1:
            T["bass"] += [(sw(x) + J(.004), d * q, m, v) for x, d, m, v in ((0, .65, r, 96), (.75, .2, r, 74), (1.5, .45, r + 7, 84), (2.5, .3, r + 12, 82), (3, .4, r + 7, 80), (3.5, .4, nr - 1 if nr > r else nr + 1, 78))]
            T["kit"] += [(sw(x / 4), .05, 42, (58 if x % 4 == 0 else 46 if x % 2 == 0 else 26) + J(5)) for x in range(16) if x % 2 == 0 or lv >= 2]
            T["kit"] += [(sw(1), .1, 37, 78), (sw(3), .1, 37, 82)] if lv == 1 else []
        if lv >= 2:
            T["kit"] += [(sw(x), .1, 36, v) for x, v in ((0, 100), (.75, 62), (2.5, 92))] + [(sw(x), .1, 38, v + J(4)) for x, v in ((1, 92), (3, 96), (1.75, 26), (3.75, 30), (2.25, 24))]
            T["gtr"] += [(sw(x) + .01 * i + J(), d * q, m + 12, v + J(6)) for x, d, v in ((.5, .18, 60), (1.25, .16, 48), (1.5, .3, 64), (2.75, .18, 54), (3.5, .3, 62)) for i, m in enumerate(ch[1:])]
        if lv >= 3: T["lead"] += [(sw(x) + J(), d * q, m, 84 + J(6)) for x, m, d in L_[k % 4]]
        if fill: T["kit"] += [(sw(x), .1, n_, v) for x, n_, v in ((3.25, 38, 60), (3.5, 45, 84), (3.75, 43, 92))]
    a = ST["beach"]; T["keys"] += [(a + .25 + .05 * i, 1.7, m, 58) for i, m in enumerate((53, 57, 60, 64, 67))] + [(a + 1.95 + .05 * i, 1.7, m, 54) for i, m in enumerate((52, 55, 59, 62, 66))]; T["lead"] += [(a + x, d, m, 66) for x, d, m in ((.9, .5, 72), (1.3, .5, 76), (1.7, 1.2, 79), (2.6, 1.1, 74))]
    T["bass"] += [(STOP + .75, .5, 43, 70), (STOP + 1.15, .9, 42, 74)]
    return T, {"keys": (4, 1.0, -.15), "gtr": (27, .55, .45), "bass": (33, .95, 0), "lead": (26, .8, .1), "kit": (8, 1.05, 0)}
def road():
    T = {k: [] for k in ("mute", "arp", "bass", "lead", "kit")}; C = [([52, 59, 64, 67], 40), ([48, 55, 64, 67], 36), ([55, 59, 62, 67], 43), ([50, 57, 62, 66], 38)]; L_ = [[(0, 71, 1.4), (1.5, 74, .5), (2, 76, 1.8)], [(0, 74, .9), (1, 71, .5), (1.5, 67, 2.2)], [(0, 71, 1.4), (1.5, 74, .5), (2, 79, 1.8)], [(0, 78, .9), (1, 74, .5), (1.5, 76, 2.3)]]
    for t0, b, lv, k, fill in plan(4 * 60 / 118):
        q = b / 4; sw = lambda x: t0 + x * q; ch, r = C[k % 4]; P = (0, 2, 3, 2, 1, 2, 3, 1)
        T["arp"] += [(sw(x / 2) + J(.004), .9 * q, ch[P[x]] + (12 if P[x] == 1 and x == 4 else 0), (72 if x % 4 == 0 else 56) + J(5)) for x in range(8)]
        if lv >= 1:
            T["mute"] += [(sw(x / 2) + J(.003), .30 * q, m, (84 if x in (0, 3, 6) else 62) + J(5)) for x in range(8) for m in (r + 12, r + 19)]; T["bass"] += [(sw(x / 2) + J(.003), .44 * q, r + (12 if x == 7 else 0), (98 if x % 4 == 0 else 82) + J(4)) for x in range(8)]
            T["kit"] += [(sw(x / 2), .05, 42, (72 if x % 2 == 0 else 50) + J(5)) for x in range(7 if lv > 1 else 8)] + [(sw(0), .1, 36, 90 if lv < 2 else 108)]
        if lv >= 2: T["kit"] += [(sw(x), .1, 36, 100) for x in (1.5, 2.5)] + [(sw(x), .1, 38, 108 + J(3)) for x in (1, 3)] + [(sw(3.5), .2, 46, 74)] + ([(sw(0), 1, 49, 84)] if k % 8 == 0 else [])
        if lv >= 3: T["lead"] += [(sw(x) + J(), d * q, m, 88) for x, m, d in L_[k % 4]]
        if fill: T["kit"] += [(sw(3 + .25 * i), .1, n_, 84 + 7 * i) for i, n_ in enumerate((38, 38, 45, 43))]
    a = ST["beach"]; T["arp"] += [(a + .2 + .24 * i, 1.6, m, 62 - i % 3 * 5) for i, m in enumerate((55, 62, 67, 71, 74, 71, 67, 52, 59, 64, 67, 71))]
    T["mute"] += [(STOP + .75, .25, 40, 84), (STOP + 1.05, .25, 40, 78), (STOP + 1.4, .9, 39, 86)]
    return T, {"mute": (28, .85, -.45), "arp": (27, .85, .40), "bass": (34, .9, 0), "lead": (27, .75, 0), "kit": (16, 1.1, 0)}
def baila():
    T = {k: [] for k in ("gtr", "bass", "brass", "brass2", "kit")}; AM, DM, E7 = ([57, 60, 64, 69], 45), ([57, 62, 65, 69], 38), ([56, 59, 62, 64], 40); C = [AM, AM, DM, AM, E7, E7, AM, AM]
    L_ = {0: [(0, 76, 1), (2, 76, 1), (3, 77, 1), (4, 76, 1), (5, 74, 1)], 1: [(0, 72, 2), (3, 69, 2)], 2: [(0, 74, 1), (2, 74, 1), (3, 77, 2), (5, 74, 1)], 3: [(0, 72, 3)], 4: [(0, 71, 1), (2, 71, 1), (3, 74, 2), (5, 71, 1)], 5: [(0, 68, 2), (3, 71, 2)], 6: [(0, 72, 1), (2, 71, 1), (3, 69, 3)], 7: []}
    for t0, b, lv, k, fill in plan(1.04):
        q = b / 6; sw = lambda x: t0 + x * q; ch, r = C[k % 8]
        T["gtr"] += [(sw(x) + .006 * i * (1 if x in (0, 3) else -1) + .03 * (x in (2, 5)) * 0 + J(.003), d * q, m, v + J(5)) for x, d, v in ((0, .9, 74), (2, .7, 62), (3, .9, 78), (5, .7, 62)) for i, m in enumerate(ch)]
        if lv >= 1: T["bass"] += [(sw(0) + J(.003), 1.7 * q, r, 98), (sw(3) + J(.003), 1.2 * q, r + 7 if r < 44 else r - 5, 90)] + ([(sw(5), .6 * q, r, 72)] if k % 2 else []); T["kit"] += [(sw(x), .1, n_, v + J(6)) for x, n_, v in ((0, 64, 88), (2, 62, 62), (3, 63, 92), (4, 62, 48), (5, 63, 74), (0, 70, 50), (2, 70, 40), (3, 70, 54), (5, 70, 42))]
        if lv >= 2: T["kit"] += [(sw(0), .1, 36, 104), (sw(3), .1, 38, 76), (sw(3), .1, 39, 74), (sw(5), .1, 36, 70)] + [(sw(x), .05, 42, v) for x, v in ((0, 62), (2, 50), (3, 66), (5, 50))]
        if lv >= 3: [T[s].extend([(sw(x) + J(), .85 * d * q, m - o, 92 - o) for x, m, d in L_[k % 8]]) for s, o in (("brass", 0), ("brass2", 12))]
        if fill: T["kit"] += [(sw(x), .1, n_, v) for x, n_, v in ((3, 65, 92), (3.5, 65, 80), (4, 65, 96), (4.5, 66, 86), (5, 66, 100), (5.5, 66, 104))]
    a = ST["beach"]; T["gtr"] += [(a + .2 + .22 * i, 1.5, m, 66 - i % 3 * 6) for i, m in enumerate((45, 57, 60, 64, 69, 64, 38, 57, 62, 65, 69, 65, 64))]; T["bass"] += [(STOP + .75, .4, 45, 78), (STOP + 1.05, .4, 45, 72), (STOP + 1.4, .9, 44, 80)]
    return T, {"gtr": (25, 1.0, -.3), "bass": (32, .95, 0), "brass": (56, .62, .25), "brass2": (57, .45, .35), "kit": (0, 1.0, 0)}
def party():   # the dance floor next door on New Year's Eve, heard through the wall
    N = []; B = []; b = 60 / 124
    for i in range(int(3.3 / b)): N += [(i * b, .1, 36, 115), (i * b + b / 2, .05, 46, 80)] + ([(i * b, .1, 39, 92)] if i % 2 else []); B += [(i * b + b * x, b * .2, 33 + (0, 0, 3, 5)[i % 4], 100) for x in (.25, .5, .75)]
    x = play(N, 25, True) + .8 * play(B, 38); t = np.arange(len(x)) / SR; x = np.stack([lowpass(x[:, c], 1100) for c in (0, 1)], 1); return x * np.clip((3.2 - t) / 1.1, 0, 1)[:, None]
def band(style):
    T, I = globals()[style](); out = 0; S_ = {}
    for k, (p, g, pan) in I.items():
        x = play(T[k], p, k == "kit"); r = np.sqrt(np.mean(x[np.abs(x).max(1) > .004] ** 2)) + 1e-9; x = x / r * .09 * g; m = x.mean(1); w = x * .6 + .4 * np.stack([m, m], 1); w[:, 0] *= 1 - max(0, pan); w[:, 1] *= 1 + min(0, pan)
        if k == "bass": h = bandpass(np.tanh(w.mean(1) * 6), 160, 900) * .22; w = w * .75 + h[:, None]      # so the bass line is heard on a phone
        if style == "road" and k in ("lead", "arp"): d = int(.381 * SR); e = np.zeros_like(w); e[d:] += w[:-d] * .32; e[2 * d:] += w[:-2 * d] * .14; w = w + e[:, ::-1]
        out = out + w
    t = np.arange(len(out)) / SR; g = np.ones(len(t)); g *= np.where((t > STOP) & (t < STOP + .6), np.clip(1 - (t - STOP) / .04, 0, 1), 1); g *= np.where((t > ST["go"] - .12) & (t < ST["go"]), .0, 1); return out * g[:, None]
