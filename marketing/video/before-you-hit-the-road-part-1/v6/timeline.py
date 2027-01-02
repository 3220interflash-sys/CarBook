"""The film's clock, second version. Until the voice is recorded the lengths allow for it at about 2.8 words a second. Each shot: name, seconds on its own, how it comes in."""
import math
FPS = 30; X = {"cut": 0, "soft": .45, "push": .45, "whip": .4, "whipup": .4, "iris": .5}
SHOTS = [("nye", 4.3, "cut"), ("beach", 3.5, "soft"), ("cal", 3.9, "whipup"), ("bootpack", 5.9, "whip"), ("go", 3.9, "soft"),
         ("press", 4.5, "whip"), ("pillar_spot", 3.5, "push"), ("sticker", 7.0, "whip"), ("tread", 5.2, "whip"), ("bulge", 5.0, "push"),
         ("hood", 2.7, "whip"), ("bay", 4.0, "soft"), ("pull", 2.1, "push"), ("oil", 6.6, "whip"), ("cut", 4.0, "push"),
         ("cool", 15.9, "whip"), ("away", 5.2, "iris"), ("save", 5.4, "soft"), ("tag", 160 / 30, "cut")]
ST = {}; KIND = {}; t = 0
for n, d, k in SHOTS: ST[n] = t; KIND[n] = k; t += d
TOTAL = round(t * FPS) / FPS; NAMES = [s[0] for s in SHOTS]
def span(n): i = NAMES.index(n); return ST[n], (ST[NAMES[i + 1]] + X[SHOTS[i + 1][2]] if i + 1 < len(NAMES) else TOTAL)
# what the narrator will say, and when: shown as subtitles in the preview
SAY = [("nye", .5, 4.1, "Tired after all those Christmas and New Year celebrations?"), ("beach", .3, 3.3, "And now all you want is one calm, quiet getaway?"), ("cal", .2, 3.7, "Well, good news! January has two long weekends."),
       ("bootpack", .2, 3.0, "So you’ve marked the dates, you’ve packed the boot..."), ("bootpack", 3.3, 5.7, "But wait. Did anyone check the car?"), ("go", .2, 3.7, "Come on, let’s do it now. Four quick checks, right at home."),
       ("press", .2, 4.3, "First, tyre pressure. Check it before you drive, while the tyres are cold."), ("pillar_spot", .1, 4.2, "Open the driver’s door, and your number’s right there on the sticker."), ("sticker", 1.0, 4.4, "Whole family coming, bags and all? Then use the full load one."), ("sticker", 4.7, 6.8, "Oh, and don’t forget the spare!"),
       ("tread", .1, 2.6, "Now look at the tyres. Is one side more worn?"), ("tread", 2.8, 5.0, "Any cuts, cracks, or nails?"), ("bulge", .1, 4.8, "And if you see a bulge, please, don’t start the trip. Get it checked first."),
       ("hood", .1, 2.6, "Next, engine oil. Open the bonnet..."), ("bay", 0, 3.9, "...and look for a small handle, usually yellow or orange."), ("pull", .1, 2.0, "That’s your dipstick."), ("oil", .1, 3.3, "See the two marks at the bottom? Your oil should sit between them."), ("oil", 3.5, 6.4, "Below the lower one? Sort that out before you go."), ("cut", .1, 3.9, "There’s a right way to check it, so we’re making a separate video just on that."),
       ("cool", .1, 4.9, "Last one, coolant. Only check it when the engine’s completely cold."), ("cool", 5.3, 8.5, "Look for a see-through tank, marked MIN and MAX."), ("cool", 8.8, 12.5, "The level should sit between them, and you don’t even need to open it."), ("cool", 12.8, 15.8, "But if it keeps dropping, get it checked before you go."),
       ("away", .2, 5.0, "And that’s it! Four checks, a few minutes, and now you can really enjoy that getaway."), ("save", .2, 5.2, "But don’t go just yet. We’ve got four more for you in Part 2.")]
if __name__ == "__main__":
    for n in NAMES: a, b = span(n); print("%-12s %6.2f %6.2f  %.2f" % (n, a, b, b - a))
    print("total", TOTAL, "words", sum(len(s[3].split()) for s in SAY))
