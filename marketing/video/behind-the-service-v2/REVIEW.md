# Review — Behind the Service v2

Checked before the delivery render, with `npx hyperframes check` and snapshots across all ten scenes (the 3D world, tracked labels, overlays, progress rail and logo all render inside HyperFrames).

## Check

- Lint, runtime, layout, motion, contrast and audio: no errors.
- Runtime warning `KHR_parallel_shader_compile not supported`: a harmless message from software WebGL on this machine.
- Type size: reading text raised to 28 px. Left at 26 px on purpose: letter-spaced capital kickers, chapter numbers and 3D tags (wide tracking makes them read larger than their size).
- Two info notes where a label's leader line crosses its own text edge for a moment: accepted.

## Fixed in this pass

- **Scene 8:** the calendar, odometer and schedule panels stayed on screen under the Sri Lanka tiles. They now leave as "In Sri Lanka…" begins.
- **Scenes 2 and 7:** panels appeared empty for several seconds before their first item. Each panel now arrives just before its first item.
- **Scene 5:** the animation ran 3–5 s ahead of the voice. The tester, terminals, lights, indicators, horn and wipers are now timed to the words, and the labels follow.
- **Scene 5:** the battery was hidden behind the inner wing and strut top, and the tester covered it. The camera now looks down into the bay, the tester sits higher, and the battery glows softly while it is tested.
- **Text size:** small list and label text raised (18–24 px to 26–28 px).

## Sound

- Voice at about -25 dBFS while speaking; music about 12.6 dB under it, sound effects about 15.6 dB under. The mix is normalised to -16 LUFS with a true peak of -1.5 dB, YouTube's range.
- Sound effects follow the words they illustrate (filter clunk, pressure hiss, tread ping, pad clamp, tester beeps, indicator clicks, coolant gurgles, road bumps, question ticks, logo).

## Known limits

- Real-time, code-built 3D: clean and accurate in shape, not photoreal.
- Sri Lankan conditions are drawn panels; photo sites refused downloads here.
- The transition reference video has not arrived yet; transitions are camera moves for now.
