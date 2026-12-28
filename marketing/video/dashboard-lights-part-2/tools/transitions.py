"""Picture transitions, baked into the plate. Two kinds only:
- morph: the lit lamp on the dashboard grows into the big sign of the next shot (same symbol, matched in place and size)
- glide: both pictures push in slightly while one dissolves into the other
The steering sign also grows into the real steering wheel. Chapters change through a soft fade in the edit."""
import math, os, cv2, numpy as np
from timing import FPS, OPENERS, shots
MORPH = {"tpms": ((94.8, 346.3, 79.8), (172.3, 295.9, 175.9)), "abs": ((180, 346.3, 79.7), (180.4, 295.1, 215.2)), "airbag": ((180, 346.3, 79.2), (164.8, 288.9, 163.9)), "esc": ((180, 346.3, 61.2), (180.1, 282.6, 134.8)), "steer": ((265.2, 346.3, 79.9), (171.9, 289.1, 208.5)),
 "wheel": ((148.8, 289.1, 162.2), (180, 359.4, 245))}   # from tools/measure.py; centre x, y and width of the symbol in a 360 px wide frame: before, after
HARD = {"hook", "hook2", "hook3", *OPENERS}
ease = lambda x: x * x * x * (x * (6 * x - 15) + 10); clip = lambda x: min(1, max(0, x))
SLIDE, TILT = {}, {}
def warp(im, c0, c1, s, k, deg=0):   # scales by s and turns by deg so that point c0 lands on c1
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((c0[0] * k, c0[1] * k), deg, s); M[0, 2] += (c1[0] - c0[0]) * k; M[1, 2] += (c1[1] - c0[1]) * k
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def bake(D, only=None):
    out = {}; os.makedirs(f"{D}/_tx", exist_ok=True); fr = lambda n, i: cv2.imread(f"{D}/{n}/{i:05d}.jpg").astype(np.float32); q = shots()
    for (na, _, a0, cut), (nb, _, _, b1) in zip(q, q[1:]):
        if nb in HARD or (only and nb not in only): continue
        c = math.ceil(cut * FPS - 1e-6); lo, hi = math.ceil(a0 * FPS - 1e-6), math.ceil(b1 * FPS - 1e-6) - 1; m = nb in MORPH; W = 10 if m else 7
        for i in range(max(lo, c - W), min(hi, c + W)):
            A, B = fr(na, min(i, c - 1)), fr(nb, max(i, c)); k = A.shape[1] / 360; acc = 0
            for d in (-.33, 0, .33):   # three slices of the frame's time: natural motion blur
                p = clip((i + .5 + d - (c - W)) / (2 * W)); e = ease(p)
                if m:
                    (ax, ay, aw), (bx, by, bw) = MORPH[nb]; sx, sy = SLIDE.get(nb, (0, 0)); bx += sx * max(0, i - c); by += sy * max(0, i - c); sz = aw * (bw / aw) ** e; ct = (ax + (bx - ax) * e, ay + (by - ay) * e); g = TILT.get(nb, 0); x = warp(A, (ax, ay), ct, sz / aw, k, g * e); y = warp(B, (bx, by), ct, sz / bw, k, g * e - g); al = ease(clip((p - .46) / .32))
                else: x, y = warp(A, (180, 330), (180, 330), 1 + .05 * e, k), warp(B, (180, 330), (180, 330), 1.05 - .05 * e, k); al = e
                acc = acc + x * (1 - al) + y * al
            p_ = f"{D}/_tx/{i:05d}.jpg"; cv2.imwrite(p_, np.clip(acc / 3, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96]); out[i] = p_
    return out
