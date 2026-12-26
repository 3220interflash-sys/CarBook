# "Ten more minutes", short cut (95 s): what differs from the shot plan below

The project builds this version. The 1 min 50 s version's scripts and voice timings are kept in `docs_long/`. A first short cut (75 s) felt rushed to the owner; this one breathes.

- **Hook:** all five lamps lit and the headline up on frame 1. The long beep climbs, then falls away into rain, engine and music while the picture sinks to dark and the road rises out of it.
- **Voice:** longer pauses. Two new lines (0.6 Higgsfield credits, approved by the owner): "Number four, the temperature light." and "So the next time a light comes up, don't panic, and don't guess. Know what it means, and you'll know what to do."
- **Moving to the next light:** the last lamp goes out, the view slides along the dashboard, the next one lights up with its number.
- **Check engine:** the sign blinks from the word "flashing".
- **Brake disc sound:** wet tyres and engine slowing, pads rubbing, a soft settle. No squeal.
- **Summary:** the five signs in a column with what to do, held still so it can be read and saved.
- **Logo:** tagline directly under it, no line between.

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
