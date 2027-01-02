"""The film's clock, timed to the recorded voice (assets/vo/master/narration-v2.mp3).
film(r): a moment in the recording -> in the film; the reader's own pauses are kept and a few are opened up (GAP).
The scenes, headings and sounds are written in their own "scene time"; warp(shot, u) turns seconds since the shot began into scene time, inv() goes back. That is how each picture waits for its words."""
import math
FPS = 30; X = {"cut": 0, "soft": .45, "push": .45, "whip": .4, "whipup": .4, "iris": .5}; LEAD = .15
GAP = [(16.1, .35), (22.6, .30), (33.2, .20), (35.8, .35), (47.5, .20), (52.1, .35), (69.0, .70), (70.05, .80), (71.7, .35), (73.1, .40), (79.8, .40), (84.5, .35), (107.7, .25)]      # recording time of a pause, extra silence put there
film = lambda r: LEAD + r + sum(g for c, g in GAP if r >= c)
# shot, how it comes in, its length in scene time, then (recording start, recording end, scene time the picture was made for, words)
S_ = [("nye", "cut", 4.3, [(1.14, 4.42, .9, "Tired after all those Christmas and New Year celebrations?")]),
 ("beach", "soft", 3.5, [(4.86, 8.93, .3, "And now, all you want is one calm, quiet getaway?")]),
 ("cal", "whipup", 3.9, [(9.45, 10.76, .2, "Well, good news!"), (11.10, 13.18, 1.3, "January has two long weekends.")]),
 ("bootpack", "whip", 5.9, [(13.56, 15.89, .2, "So you’ve marked the dates, you’ve packed the boot..."), (16.38, 16.92, 3.3, "But wait."), (17.34, 18.52, 4.0, "Did anyone check the car?")]),
 ("go", "soft", 3.9, [(18.93, 20.22, .2, "Come on, let’s do it now."), (20.61, 22.37, 1.6, "Four quick checks, right at home.")]),
 ("press", "whip", 7.6, [(22.89, 24.30, .2, "First, tyre pressure."), (24.76, 27.69, 1.9, "Too low, and a tyre can overheat and burst."), (28.05, 30.62, 4.1, "So check it before you drive, while the tyres are cold.")]),
 ("pillar_spot", "push", 3.5, [(31.03, 32.99, .2, "Your number’s on the sticker by the driver’s door.")]),
 ("sticker", "whip", 5.6, [(33.56, 34.06, .3, "Full car?"), (34.44, 35.65, 1.4, "Use the full load one."), (35.97, 37.22, 3.5, "And don’t forget the spare!")]),
 ("tread", "whip", 2.3, [(37.80, 39.56, .2, "Now, the tyres themselves.")]),
 ("grooves", "push", 7.2, [(39.98, 43.40, .2, "Those grooves clear water away, so you can grip a wet road."), (43.92, 45.69, 3.8, "Worn down to the little bars inside?"), (46.13, 47.34, 5.4, "Time for new tyres.")]),
 ("bulge", "whip", 4.8, [(47.76, 49.56, .2, "And if you see a bulge, please,"), (49.81, 50.79, 1.5, "don’t start the trip."), (51.13, 51.86, 3.2, "Get it checked.")]),
 ("engine", "whip", 6.9, [(52.45, 53.78, .2, "Next, engine oil."), (54.21, 56.53, 1.8, "It stops the moving parts grinding together."), (57.01, 59.70, 3.7, "Run too low, and it can badly damage the engine.")]),
 ("hood", "whip", 3.3, [(60.09, 61.85, .2, "So, engine off and cold,"), (62.10, 63.40, 1.5, "car on level ground.")]),
 ("bay", "soft", 4.1, [(63.91, 65.78, .2, "Open the bonnet, and find the dipstick."), (66.14, 67.86, 2.2, "It’s usually yellow or orange.")]),
 ("pull", "push", 1.9, [(68.30, 68.91, .2, "Pull it out,")]),
 ("wipe", "whip", 5.9, [(69.14, 69.91, .2, "wipe it clean,"), (70.20, 71.56, 2.35, "push it all the way back in,"), (71.80, 72.86, 3.9, "then pull it out again.")]),
 ("oil", "push", 7.3, [(73.40, 73.90, .2, "Now look."), (74.29, 76.62, .7, "The oil should sit between these two marks."), (77.10, 77.95, 4.0, "Below the lower one?"), (78.40, 79.56, 4.9, "Top it up before you go.")]),
 ("hue", "soft", 4.6, [(80.07, 81.78, .2, "And the colour tells you something too."), (82.23, 84.20, 1.8, "That’s a separate video, coming soon.")]),
 ("heat", "whip", 7.1, [(84.76, 86.16, .2, "Last one, coolant."), (86.56, 88.49, 1.8, "It carries the heat away from your engine."), (89.01, 91.64, 3.8, "Run low, and the engine can overheat on the way.")]),
 ("cool", "push", 15.3, [(92.16, 94.90, .2, "Check it only when the engine’s completely cold."), (95.40, 98.51, 3.2, "Look for a see-through tank, marked MIN and MAX."), (98.92, 100.33, 6.4, "The level should sit between them."), (100.70, 103.18, 8.3, "No need to open it, and never when it’s hot."), (103.72, 105.84, 11.2, "Keeps dropping? There could be a leak."), (106.17, 107.49, 13.1, "Get it checked before you go.")]),
 ("away", "iris", 5.2, [(107.97, 110.52, .3, "And that’s it! Four checks, a few minutes,"), (110.78, 113.13, 2.9, "and now you can really enjoy that getaway.")]),
 ("save", "soft", 4.6, [(113.43, 114.91, .25, "But don’t go just yet."), (115.17, 117.24, 1.8, "We’ve got four more for you in Part 2.")])]
NAMES = [s[0] for s in S_] + ["tag"]; KIND = {s[0]: s[1] for s in S_}; KIND["tag"] = "cut"; EARLY = .26      # a shot starts this long before its first word
ST = {s[0]: round((film(s[3][0][0]) - EARLY) * FPS) / FPS for s in S_}; ST["nye"] = 0; ST["tag"] = round((film(117.24) + .7) * FPS) / FPS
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
