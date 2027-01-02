# Before You Hit the Road, Part 1: second version (full video first, voice last)

Changes asked for by the owner on 1 January 2027: more emotion in the voice, more character in the music, a livelier start, the clay look back for the story parts, where the oil should sit, the old logo ending and the old sound effects.

**House rule for our reels:** clay scenes tell the story; real photos and the realistic close-ups show where a part is and how it looks.

Each part has its own mood for the narrator. The first version had one direction ("conversational") for the whole recording, which is why it sounded flat.

| Part | Mood | Narrator | Picture |
| --- | --- | --- | --- |
| The morning after | tired sigh | Tired after all those Christmas and New Year celebrations? | Clay: New Year's Eve over Colombo, fireworks, a string of red crackers going off, then smoke and quiet |
| The wish | dreamy | And now all you want is one calm, quiet getaway? | Clay: sea, two palms, a hammock |
| Good news | excited | Well, good news! January has two long weekends. | Clay: both weekends circled on the calendar |
| The catch | happy, then suspicious | So you've marked the dates, you've packed the boot... but wait. Did anyone check the car? | Clay: bags drop into the boot, the lid won't shut; the music stops |
| Let's go | cheerful | Come on, let's do it now. Four quick checks, right at home. | Clay: the green car outside the house, two short beeps |
| 1. Tyre pressure | friendly, playful, a quick aside | First, tyre pressure. Check it before you drive, while the tyres are cold. Open the driver's door, and your number's right there on the sticker. Whole family coming, bags and all? Then use the full load one. Oh, and don't forget the spare! | Clay: wheel and gauge. Realistic: door and sticker (kept) |
| 2. Tyre condition | curious, then serious | Now look at the tyres. Is one side more worn? Any cuts, cracks, or nails? And if you see a bulge, please, don't start the trip. Get it checked first. | Real tread photo and bulge (kept) |
| 3. Engine oil | friendly, concerned, warm | Next, engine oil. Open the bonnet, and look for a small handle, usually yellow or orange. That's your dipstick. See the two marks at the bottom? Your oil should sit between them. Below the lower one? Sort that out before you go. There's a right way to check it, so we're making a separate video just on that. | Real engine photo (kept). Clay: the oil climbs to its place between MIN and MAX |
| 4. Coolant | friendly, firm, concerned | Last one, coolant. Only check it when the engine's completely cold. Look for a see-through tank, marked MIN and MAX. The level should sit between them, and you don't even need to open it. But if it keeps dropping, get it checked before you go. | Real engine photo and see-through tank (kept) |
| Away | relieved, happy | And that's it! Four checks, a few minutes, and now you can really enjoy that getaway. | Clay: the car, bags on the roof, through the hills |
| Save, Part 2 | playful | But don't go just yet. We've got four more for you in Part 2. | The cream wall list of the warning light reels |
| Logo | as before | MotorPal. Know your vehicle better. | The same ending as the warning light reels (recording reused) |

**Order of work (owner, 2 January 2027):** the whole video is made and approved first; the voice is recorded last. Until then `v6/timeline.py` leaves about 2.8 words a second for it.

**Cost of the voice (Higgsfield, quoted, not spent):** the same narrator on the fuller engine, 7.59 credits for everything, or 1.61 for the opening lines only. Music and sound effects are made here for free (`v6/music.py`).

**Oil wording:** the marks are at the tip of the stick; some cars use two holes, a hatched area or L and H instead of MIN and MAX. Shown on screen: "Marks differ. Check your owner's manual."

## Building it

`v6/story.py` clay scenes, `v6/render.sh` renders them all, `v6/timeline.py` the lengths and the narrator's lines, `v6/reel.py` the edit (with the realistic shots of `v5`), `v6/music.py` and `v6/sound.py` the soundtrack.

Recorded sounds in `assets/sfx`, all CC0 from freesound.org, taken from the ESC-50 collection: fireworks-near (117617, soundmary), sea (182613, Carlvus), birds (182795, keweldog). Car idle and wind: see `../dashboard-lights-part-2/assets/sfx/CREDITS.md`.
