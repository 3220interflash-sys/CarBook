"""The film's clock, second version. Until the voice is recorded the lengths allow for it at about 2.8 words a second. Each shot: name, seconds on its own, how it comes in."""
import math
FPS = 30; X = {"cut": 0, "soft": .45, "push": .45, "whip": .4, "whipup": .4, "iris": .5}
SHOTS = [("nye", 4.3, "cut"), ("beach", 3.5, "soft"), ("cal", 3.9, "whipup"), ("bootpack", 5.9, "whip"), ("go", 3.9, "soft"),
         ("press", 7.6, "whip"), ("pillar_spot", 3.5, "push"), ("sticker", 5.6, "whip"), ("tread", 2.3, "whip"), ("grooves", 7.2, "push"), ("bulge", 4.8, "whip"),
         ("engine", 6.9, "whip"), ("hood", 3.3, "whip"), ("bay", 4.1, "soft"), ("pull", 1.9, "push"), ("wipe", 5.9, "whip"), ("oil", 7.3, "push"), ("hue", 4.6, "soft"),
         ("heat", 7.1, "whip"), ("cool", 15.3, "push"), ("away", 5.2, "iris"), ("save", 4.6, "soft"), ("tag", 160 / 30, "cut")]
ST = {}; KIND = {}; t = 0
for n, d, k in SHOTS: ST[n] = t; KIND[n] = k; t += d
TOTAL = round(t * FPS) / FPS; NAMES = [s[0] for s in SHOTS]
def span(n): i = NAMES.index(n); return ST[n], (ST[NAMES[i + 1]] + X[SHOTS[i + 1][2]] if i + 1 < len(NAMES) else TOTAL)
COOL = [(0, 59.0), (3.0, 61.4), (4.0, 62.6), (6.3, 65.28), (11.0, 69.15), (15.8, 72.35)]      # the coolant shot: its time here -> time in the first version's recording
# what the narrator will say, and when: shown as subtitles in the preview
SAY = [("nye", .5, 4.1, "Tired after all those Christmas and New Year celebrations?"), ("beach", .3, 3.3, "And now all you want is one calm, quiet getaway?"), ("cal", .2, 3.7, "Well, good news! January has two long weekends."),
       ("bootpack", .2, 3.0, "So you’ve marked the dates, you’ve packed the boot..."), ("bootpack", 3.3, 5.7, "But wait. Did anyone check the car?"), ("go", .2, 3.7, "Come on, let’s do it now. Four quick checks, right at home."),
       ("press", .2, 3.9, "First, tyre pressure. Too low, and a tyre can overheat and burst."), ("press", 4.1, 7.4, "So check it before you drive, while the tyres are cold."), ("pillar_spot", .1, 3.5, "Your number’s on the sticker by the driver’s door."), ("sticker", .3, 3.3, "Full car? Use the full load one."), ("sticker", 3.5, 5.5, "And don’t forget the spare!"),
       ("tread", .1, 2.2, "Now, the tyres themselves."), ("grooves", 0, 3.5, "Those grooves clear water away, so you can grip a wet road."), ("grooves", 3.8, 7.1, "Worn down to the little bars inside? Time for new tyres."), ("bulge", .1, 4.7, "And if you see a bulge, please, don’t start the trip. Get it checked."),
       ("engine", .1, 3.5, "Next, engine oil. It stops the moving parts grinding together."), ("engine", 3.7, 6.7, "Run too low, and it can badly damage the engine."), ("hood", .1, 3.2, "So, engine off and cold, car on level ground."), ("bay", 0, 4.0, "Open the bonnet, and find the dipstick. It’s usually yellow or orange."), ("pull", .1, 1.5, "Pull it out..."), ("wipe", -.3, 5.5, "...wipe it clean, push it all the way back in, then pull it out again."),
       ("oil", .1, 3.8, "Now look. The oil should sit between these two marks."), ("oil", 4.0, 7.1, "Below the lower one? Top it up before you go."), ("hue", .1, 4.4, "And the colour tells you something too. That’s a separate video, coming soon."),
       ("heat", .1, 3.6, "Last one, coolant. It carries the heat away from your engine."), ("heat", 3.8, 6.9, "Run low, and the engine can overheat on the way."), ("cool", .1, 3.0, "Check it only when the engine’s completely cold."), ("cool", 3.2, 6.1, "Look for a see-through tank, marked MIN and MAX."), ("cool", 6.4, 10.9, "The level should sit between them. No need to open it, and never when it’s hot."), ("cool", 11.2, 15.1, "Keeps dropping? There could be a leak. Get it checked before you go."),
       ("away", .2, 5.0, "And that’s it! Four checks, a few minutes, and now you can really enjoy that getaway."), ("save", .2, 4.4, "But don’t go just yet. We’ve got four more for you in Part 2.")]
if __name__ == "__main__":
    for n in NAMES: a, b = span(n); print("%-12s %6.2f %6.2f  %.2f" % (n, a, b, b - a))
    print("total", TOTAL, "words", sum(len(s[3].split()) for s in SAY))
