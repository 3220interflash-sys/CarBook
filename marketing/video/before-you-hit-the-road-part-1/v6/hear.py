"""Listens to the recording: phrases between silences, the words heard, pitch movement. Writes heard.json next to it. hear.py <mp3> <asr dir>"""
import sys, json, subprocess, numpy as np, sherpa_onnx as so
SR = 16000; raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(raw, np.float32); A = sys.argv[2] + "/"
rec = so.OfflineRecognizer.from_transducer(*[A + f"{n}-epoch-99-avg-1.onnx" for n in ("encoder", "decoder", "joiner")], tokens=A + "tokens.txt", num_threads=3)
h = 160; e = np.array([np.sqrt(np.mean(x[i:i + 320] ** 2)) for i in range(0, len(x) - 320, h)]); on = e > .012; P = []; i = 0
while i < len(on):
    if on[i]:
        j = i; gap = 0
        while j < len(on) and gap < 22: gap = 0 if on[j] else gap + 1; j += 1
        P.append([i * .01, (j - gap) * .01]); i = j
    else: i += 1
def f0(y):
    o = []
    for k in range(0, len(y) - 800, 160):
        s = y[k:k + 800] * np.hanning(800)
        if np.sqrt(np.mean(s ** 2)) < .015: continue
        a = np.fft.irfft(np.abs(np.fft.rfft(s, 2048)) ** 2); r = a[40:130]; m = r.argmax()
        if r[m] > .45 * a[0]: o.append(12 * np.log2(SR / (m + 40) / 200))
    return np.array(o) if o else np.zeros(1)
O = []
for a, b in P:
    y = x[max(0, int((a - .08) * SR)):int((b + .1) * SR)]; st = rec.create_stream(); st.accept_waveform(SR, np.concatenate([np.zeros(4800, np.float32), y, np.zeros(4800, np.float32)])); rec.decode_stream(st); W = []
    for tok, t in zip(st.result.tokens, st.result.timestamps):
        if tok.startswith((" ", "▁")) or not W: W.append([tok.strip(" ▁"), round(max(0, a - .08) + t - .3, 2)])
        else: W[-1][0] += tok
    q = f0(y); O.append({"a": round(a, 2), "b": round(b, 2), "words": W}); print("%6.2f %6.2f  spread %4.1f st  %s" % (a, b, np.percentile(q, 90) - np.percentile(q, 10), " ".join(w[0] for w in W).lower()))
print("length", len(x) / SR, "speech", round(sum(b - a for a, b in P), 1)); json.dump(O, open(sys.argv[1].rsplit(".", 1)[0] + ".json", "w"))
