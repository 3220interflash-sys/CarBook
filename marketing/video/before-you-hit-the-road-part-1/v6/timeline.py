"""The film's clock, timed to the recorded voice (assets/vo/narration-cut.flac, made by splice.py).
film(r): a moment in the recording -> in the film; the reader's own pauses are kept and a few are opened up (GAP).
The scenes, headings and sounds are written in their own "scene time"; warp(shot, u) turns seconds since the shot began into scene time, inv() goes back. That is how each picture waits for its words."""
import math
FPS = 30; X = {"cut": 0, "soft": .45, "push": .45, "whip": .4, "whipup": .4, "iris": .5}; LEAD = .35
GAP = [(12.95, .35), (19.45, .30), (30.05, .20), (32.65, .35), (44.35, .20), (48.95, .35), (66.28, .30), (67.65, .50), (69.58, .35), (70.95, .40), (77.55, .40), (82.25, .35), (105.45, .25)]      # recording time of a pause, extra silence put there
film = lambda r: LEAD + r + sum(g for c, g in GAP if r >= c)
# shot, how it comes in, its length in scene time, then (recording start, recording end, scene time the picture was made for, words)
S_ = [("nye", "cut", 4.3, [(.13, 3.08, .2, "Tired after all those Christmas and New Year celebrations?")]),
 ("beach", "soft", 3.5, [(3.41, 5.89, .3, "Sounds like you need a nice, calm getaway!")]),
 ("cal", "whipup", 3.9, [(6.30, 7.61, .2, "Well, good news!"), (7.95, 10.03, 1.3, "January has two long weekends.")]),
 ("bootpack", "whip", 5.9, [(10.41, 12.74, .2, "So you’ve marked the dates, you’ve packed the boot..."), (13.23, 13.77, 3.3, "But wait."), (14.19, 15.37, 4.0, "Did anyone check the car?")]),
 ("go", "soft", 3.9, [(15.78, 17.07, .2, "Come on, let’s do it now."), (17.46, 19.22, 1.6, "Four quick checks, right at home.")]),
 ("press", "whip", 7.6, [(19.74, 21.15, .2, "First, tyre pressure."), (21.61, 24.54, 1.9, "Too low, and a tyre can overheat and burst."), (24.90, 27.47, 4.1, "So check it before you drive, while the tyres are cold.")]),
 ("pillar_spot", "push", 3.5, [(27.88, 29.84, .2, "Your number’s on the sticker by the driver’s door.")]),
 ("sticker", "whip", 5.6, [(30.41, 30.91, .3, "Full car?"), (31.29, 32.50, 1.4, "Use the full load one."), (32.82, 34.07, 3.5, "And don’t forget the spare!")]),
 ("tread", "whip", 2.3, [(34.65, 36.41, .2, "Now, the tyres themselves.")]),
 ("grooves", "push", 7.2, [(36.83, 40.25, .2, "Those grooves clear water away, so you can grip a wet road."), (40.77, 42.54, 3.8, "Worn down to the little bars inside?"), (42.98, 44.19, 5.4, "Time for new tyres.")]),
 ("bulge", "whip", 4.8, [(44.61, 46.41, .2, "And if you see a bulge, please,"), (46.66, 47.64, 1.5, "don’t start the trip."), (47.98, 48.71, 3.2, "Get it checked.")]),
 ("engine", "whip", 6.9, [(49.30, 50.63, .2, "Next, engine oil."), (51.06, 53.38, 1.8, "It stops the moving parts grinding together."), (53.86, 56.55, 3.7, "Run too low, and it can badly damage the engine.")]),
 ("hood", "whip", 3.3, [(56.94, 58.70, .2, "So, engine off and cold,"), (58.95, 60.25, 1.5, "car on level ground.")]),
 ("bay", "soft", 4.1, [(60.76, 62.63, .2, "Open the bonnet, and find the dipstick."), (62.99, 64.71, 2.2, "It’s usually yellow or orange.")]),
 ("pull", "push", 1.9, [(65.14, 66.22, .2, "Remove the dipstick,")]),
 ("wipe", "whip", 5.9, [(66.34, 67.43, .2, "and clean it with a cloth."), (67.89, 69.44, 2.35, "Return it fully to its place,"), (69.73, 70.77, 3.9, "then take your reading.")]),
 ("oil", "push", 7.3, [(71.15, 71.65, .2, "Now look."), (72.04, 74.37, .7, "The oil should sit between these two marks."), (74.85, 75.70, 4.0, "Below the lower one?"), (76.15, 77.31, 4.9, "Top it up before you go.")]),
 ("hue", "soft", 4.6, [(77.82, 79.53, .2, "And the colour tells you something too."), (79.98, 81.95, 1.8, "That’s a separate video, coming soon.")]),
 ("heat", "whip", 7.1, [(82.51, 83.91, .2, "Last one, coolant."), (84.31, 86.24, 1.8, "It carries the heat away from your engine."), (86.76, 89.39, 3.8, "Run low, and the engine can overheat on the way.")]),
 ("cool", "push", 15.3, [(89.91, 92.65, .2, "Check it only when the engine’s completely cold."), (93.15, 96.26, 3.2, "Look for a see-through tank, marked MIN and MAX."), (96.67, 98.08, 6.4, "The level should sit between them."), (98.45, 100.93, 8.3, "No need to open it, and never when it’s hot."), (101.47, 103.59, 11.2, "Keeps dropping? There could be a leak."), (103.92, 105.24, 13.1, "Get it checked before you go.")]),
 ("away", "iris", 5.2, [(105.72, 108.27, .3, "And that’s it! Four checks, a few minutes,"), (108.53, 110.88, 2.9, "and now you can really enjoy that getaway.")]),
 ("save", "soft", 4.6, [(111.18, 112.66, .25, "But don’t go just yet."), (112.92, 114.99, 1.8, "We’ve got four more for you in Part 2.")])]
NAMES = [s[0] for s in S_] + ["tag"]; KIND = {s[0]: s[1] for s in S_}; KIND["tag"] = "cut"; EARLY = .26      # a shot starts this long before its first word
ST = {s[0]: round((film(s[3][0][0]) - EARLY) * FPS) / FPS for s in S_}; ST["nye"] = 0; ST["tag"] = round((film(114.99) + .7) * FPS) / FPS
TOTAL = ST["tag"] + 160 / FPS
SHOTS = [(n, (ST[NAMES[i + 1]] if i + 1 < len(NAMES) else TOTAL) - ST[n], KIND[n]) for i, n in enumerate(NAMES)]; LEN = {n: d for n, d, _ in SHOTS}
def span(n): i = NAMES.index(n); return ST[n], (ST[NAMES[i + 1]] + X[KIND[NAMES[i + 1]]] if i + 1 < len(NAMES) else TOTAL)
WK = {n: [(0, 0)] + [(film(a) - ST[n], v) for a, _, v, _ in ls if v > .6] + [(LEN[n], D)] for n, _, D, ls in S_}; WK["tag"] = [(0, 0), (1, 1)]
def curve(K, u):   # through the knots without kinks or overshoot, straight on at the ends
    d = [(q - p) / (b - a) for (a, p), (b, q) in zip(K, K[1:])]; m = [d[0]] + [2 * p * q / (p + q) for p, q in zip(d, d[1:])] + [d[-1]]
    if u <= 0: return u * m[0]
    if u >= K[-1][0]: return K[-1][1] + (u - K[-1][0]) * m[-1]
    i = max(k for k in range(len(d)) if u >= K[k][0]); (a, p), (b, q) = K[i], K[i + 1]; l = b - a; x = (u - a) / l
    return (2 * x ** 3 - 3 * x * x + 1) * p + (x ** 3 - 2 * x * x + x) * l * m[i] + (3 * x * x - 2 * x ** 3) * q + (x ** 3 - x * x) * l * m[i + 1]
def warp(n, u): return curve(WK[n], u)
def inv(n, v):
    lo, hi = -2.0, LEN[n] + 8
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if warp(n, m) < v else (lo, m)
    return (lo + hi) / 2
COOL = [(0, 59.0), (3.0, 61.4), (4.0, 62.6), (6.3, 65.28), (11.0, 69.15), (15.8, 72.35)]      # the coolant shot: scene time -> time in the first version's recording
SAY = [(film(a), film(b), w) for s in S_ for a, b, _, w in s[3]]
if __name__ == "__main__":
    for n in NAMES: a, b = span(n); print("%-12s %6.2f  len %5.2f" % (n, a, LEN[n]), " speed", " ".join("%.2f" % ((q - p) / (d - c)) for (c, p), (d, q) in zip(WK[n], WK[n][1:])))
    print("total", TOTAL, "words", sum(len(s[2].split()) for s in SAY))
