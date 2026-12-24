# "Ten more minutes", short cut (75 s): what differs from the shot plan below

The project now builds this version. The 1 min 50 s version's scripts and voice timings are kept in `docs_long/`.

- **Hook (0-4 s):** all five lamps are lit and the headline is up on frame 1. Beep, 0.2 s of black, straight to the road.
- **Voice:** same recording. Eight phrases left out, pauses tightened (`tools/cut_vo.py`; a line with no times is left out but keeps its place, so cues still find their words).
- **Gone:** the uphill traffic shot, the drive-home shot and the next-video teaser.
- **Battery:** bars drain in about 2 s. **Handbrake:** drops on "check your handbrake". **Costs:** first block reads OIL CHECK.
- **New summary (66-70 s):** the five signs in a column with what to do, held still so it can be read and saved.
- **Text:** 84 px bold and 50 px thin (was 72 and 44), 60 px lower. Amber means soon, red means stop.
- **Logo:** complete in about 0.7 s.

# "Ten more minutes", second cut: shot plan

**Idea:** panic first, then the story, then the answers. One wet drive on the Kandy road, and the thought "it's only ten more minutes".
**Format:** 1080 x 1920, 30 fps, 1 min 50 s. The first cut's code and notes are in `docs_v4/`.

| Part | Pictures | Sound |
| --- | --- | --- |
| Hook | Every lamp flashing, red light, shaking picture, needle dropping: "Your dashboard lights up. You panic. Do you know what to do?" Then one long rising beep, cut dead to black and silence | alarm on every flash, heartbeat, engine labouring, thunder, rain |
| Kandy road | Dark misty hills, tea rows, pines, rain, headlights, painted kerb stones | real engine, rain and wind |
| Check engine | Steady, then flashing | relay and chime on every flash |
| Battery | Six bars fall to two | soft power-down drops, no beeps |
| Brakes | Handbrake with ON and OFF; the lamp goes out, then comes back; disc grips | ratchet, clunk, pad squeal, tyres |
| Temperature | Climb behind a bus, sign, radiator cap | diesel bus, three-wheeler, horn, steam |
| Oil pressure | Oil drips; an engine cut open grinds, glows and seizes; three blocks: oil top up, rebuild, new engine: "That can cost you lakhs." | knock and grind that slow down, a bang, then silence |
| Home, next video | House in the rain; ABS, airbags, power steering | calm |
| MotorPal | The dial comes to the centre and moves aside, the name slides out: one straight logo. "Know your vehicle ... better." | three rising notes, then the hit on "better" |

**Safety:** the lamps flash 2.5 times a second, below the 3-a-second limit used for photosensitive viewers.
**The cost line:** "lakhs", with no exact figure. A Sri Lankan classifieds page (riyasewana.com, seen in search results in December 2026) showed used engines asking Rs. 185,000 and Rs. 275,000 before labour. No reliable local price for a rebuild was found; get a garage quote before ever printing a number.
**Logo:** `motorpal-logo-light.svg` proportions and colours, unchanged.

**Voice rules (owner, December 2026):** talk like a person explaining something to a friend, in full, grammatical sentences; nothing poetic, nothing that sounds like a list being read out. Let the reader's own pauses stand. Not rushed, but never slow for its own sake: 1 min 50 s, not 3 min.
**Voice:** Eleven v4 Turbo, "Imogen", 4.8 Higgsfield credits (owner allowed up to 5 for this film on 23 December 2026). Recordings in `assets/vo/master/`, cut by `tools/cut_vo.py`.
**Motion:** 30 frames a second.

## Finish rules (owner, 23 December 2026: smooth, no stuck or glitchy frames, professional alignment, fonts, transitions and morphs)
- **Headlines:** Plus Jakarta Sans, thin line 44 px, bold line 72 px, always on the same two baselines, centred. Only "LAKHS." is bigger. Words rise in reading order; each word is parked below its mask before the card shows.
- **Progress:** five short bars above the headline, one per light, in MotorPal green.
- **Transitions (`tools/transitions.py`):** two kinds. The lit lamp grows into the big sign of the next shot (same symbol, matched in place, size and tilt), or both pictures push in gently while one dissolves into the other. The three opening cuts are hard on purpose; chapters change through a soft fade.
- **Camera:** one slow drift that starts each shot where the last one ended. Shake is a smooth tremble set on every frame, never random jumps.
- No generated video clips: they would not match the set.
