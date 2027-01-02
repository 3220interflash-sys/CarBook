"""The narration as used: the recording with the owner's new opening and dipstick lines put in (pieces cut inside silences). Writes assets/vo/narration-cut.flac"""
import os, subprocess, numpy as np, soundfile as sf
M = os.path.dirname(os.path.abspath(__file__)) + "/../assets/vo/"; SR = 44100
ld = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", M + "master/" + f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
A, B = ld("narration-v2.mp3"), ld("lines-v2b.mp3") * 1.15; o = []
for x, a, b in ((B, 6.20, 12.25), (A, 9.20, 68.10), (B, 12.35, 18.30), (A, 73.15, 117.55)):
    y = x[round(a * SR):round(b * SR)].copy(); n = 400; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); o.append(y)
sf.write(M + "narration-cut.flac", np.clip(np.concatenate(o), -.99, .99), SR); print(sum(map(len, o)) / SR)
