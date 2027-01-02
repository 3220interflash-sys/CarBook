# Before You Hit the Road, Part 1: second version (full video first, voice last)

Changes asked for by the owner on 1 January 2027: more emotion in the voice, more character in the music, a livelier start, the clay look back for the story parts, where the oil should sit, the old logo ending and the old sound effects.

**House rule for our reels:** clay scenes tell the story; real photos and the realistic close-ups show where a part is and how it looks.

Each part has its own mood for the narrator. The first version had one direction ("conversational") for the whole recording, which is why it sounded flat.

The owner asked (2 January 2027) for the checks to teach: what each thing does, how to check it properly, and what it means when it runs low, in everyday words. The oil's colour gets its own video later.

| Part | Mood | Narrator | Picture |
| --- | --- | --- | --- |
| New Year's Eve | cheerful | Tired after all those Christmas and New Year celebrations? | Clay: Colombo and the Lotus Tower, fireworks, a string of red crackers, smoke |
| The wish | excited | Sounds like you need a nice, calm getaway! | Clay: sea, palms, hammock |
| Good news | excited | Well, good news! January has two long weekends. | Clay: both weekends circled |
| The catch | happy, then suspicious | So you've marked the dates, you've packed the boot... but wait. Did anyone check the car? | Clay: bags drop in, the lid won't shut |
| Let's go | cheerful | Come on, let's do it now. Four quick checks, right at home. | Clay: the car outside the house |
| 1. Tyre pressure | friendly, concerned, playful | First, tyre pressure. Too low, and a tyre can overheat and burst. So check it before you drive, while the tyres are cold. Your number's on the sticker by the driver's door. Full car? Use the full load one. And don't forget the spare! | Clay: gauge in the red, then the green. Realistic: door and sticker |
| 2. Tyre condition | curious, serious | Now, the tyres themselves. Those grooves clear water away, so you can grip a wet road. Worn down to the little bars inside? Time for new tyres. And if you see a bulge, please, don't start the trip. Get it checked. | Real tread. Clay: rain in the grooves, then worn to the bars. Realistic: bulge |
| 3. Engine oil | friendly, concerned, firm, curious | Next, engine oil. It stops the moving parts grinding together. Run too low, and it can badly damage the engine. So, engine off and cold, car on level ground. Open the bonnet, and find the dipstick. It's usually yellow or orange. Remove the dipstick, and clean it with a cloth. Return it fully to its place, then take your reading. Now look. The oil should sit between these two marks. Below the lower one? Top it up before you go. And the colour tells you something too. That's a separate video, coming soon. | Clay: pistons running in oil, then hot without it; bonnet; wiping the stick; the level; the colour. Real: engine and dipstick |
| 4. Coolant | friendly, concerned, firm | Last one, coolant. It carries the heat away from your engine. Run low, and the engine can overheat on the way. Check it only when the engine's completely cold. Look for a see-through tank, marked MIN and MAX. The level should sit between them. No need to open it, and never when it's hot. Keeps dropping? There could be a leak. Get it checked before you go. | Clay: coolant going round, then the engine red and steaming. Real: engine, see-through tank |
| Away | relieved, happy | And that's it! Four checks, a few minutes, and now you can really enjoy that getaway. | Clay: the car in the hills |
| Save, Part 2 | playful | But don't go just yet. We've got four more for you in Part 2. | Four signs, four names, one line |
| Logo | as before | MotorPal. Know your vehicle better. | The warning light reels' ending (recording reused) |

**Order of work (owner, 2 January 2027):** the whole video is made and approved first; the voice is recorded last. Done in that order.

**Voice:** recorded on 2 January 2027 with the owner's approval, 6.15 Higgsfield credits: Eleven v4 Turbo, voice Imogen, the same as the warning light reels (`assets/vo/master/narration-v2.mp3`). The owner then asked for an energetic opening instead of a tired one, and for dipstick wording nobody can joke about: 1.2 credits more, also approved (`assets/vo/master/lines-v2b.mp3`, second take). `v6/splice.py` puts the two together. Do not record again without asking. `v6/hear.py` lists what is said and when; `v6/timeline.py` times the film to it. Music and sound effects are made here for free (`v6/band.py`, `v6/sound.py`).

**Oil wording:** the marks are at the tip of the stick; some cars use two holes, a hatched area or L and H instead of MIN and MAX. Shown on screen: "Marks differ between cars. Check your owner's manual." Some manuals ask for a warm engine and a few minutes' wait instead of a cold one. The mechanic who reviews the reel should confirm the wording.

## Building it

`v6/story.py` clay scenes, `v6/render.sh` renders them all, `v6/timeline.py` the lengths and the narrator's lines, `v6/reel.py` the edit (with the realistic shots of `v5`), `v6/music.py` and `v6/sound.py` the soundtrack.

Recorded sounds in `assets/sfx`, all CC0 from freesound.org, taken from the ESC-50 collection: fireworks-near (117617, soundmary), sea (182613, Carlvus), birds (182795, keweldog). Car idle and wind: see `../dashboard-lights-part-2/assets/sfx/CREDITS.md`.

## Changes of 2 January 2027

Asked for by the owner: a tyre that looks like a tyre, a thinner dipstick, a smoother wipe, and a choice of music because the first tune sounded like a nursery rhyme.

- The grooves are shown on a whole tyre rolling in the rain; then the same tyre wears down to its wear bars.
- The dipstick is a thin strip, in every clay shot of it.
- Music: three styles in `v6/band.py`, `coast`, `road` and `baila`. Make one with `STYLE=road python3 v6/sound.py out.wav`. The owner chose `coast` (option A).
- The instruments are recorded ones from the Fluid R3 sound library by Frank Wen (MIT licence), played with FluidSynth: `apt-get install fluidsynth fluid-soundfont-gm`. The tunes are our own, so there is nothing to license.
