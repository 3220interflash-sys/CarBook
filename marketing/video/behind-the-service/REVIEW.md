# Review: Behind the Service

Checked with `hyperframes check` and contact sheets of every scene, December 2026.

## Passes
- Contract and lint: 0 errors, 0 warnings. Runtime: no console warnings (the label helpers now skip parts a label does not have).
- Every QA frame in SPEC.md was looked at. The car draws on, the six systems light, every tag is readable, and alignment, balancing and rotation are clearly three different drawings. The pad cross-section clamps, the lights light, the harness covers the car, the four fluid stages read in order, the strut compresses on the pothole, the four questions tick in time with the voice, and the logo builds correctly.
- One focus at a time: earlier tags dim to 35% when the "not automatic" part arrives.
- Audio: the mix is -16.0 LUFS with a -1.5 dB true peak. While the voice speaks, music is about 12 dB under it and effects about 9 dB under.

## Fixed in this pass
- Tags and labels were made larger: labels are 30 px and tags 23 px (they were 26 px and 19 px).
- "FLUSH / INTERNAL INSPECTION" now appears with "engine flush" rather than half a second before the cut, and has been moved off the left edge.
- The six system icons in the hook appear earlier, so each is readable before the question dims them.
- The questions hold now carries a last sweep along the six systems instead of a still frame.

## Accepted, with reasons
- **Type under 28 px:** the check uses a phone-reading floor. This is a 16:9 YouTube film, and the small text is data marking on drawings: MIN/MAX on reservoirs, SECTION, BATTERY TEST, and the icon names under the system icons. The words the viewer must read are tags (23 px or more), labels (30 px), headlines (64 – 120 px) and questions. If a phone-first cut is made later, these markings should be enlarged or dropped.
- **Text hidden under the black fade** at the very end: this is the intended fade to black.
- **Length 95.9 s:** over the 75 – 90 s preference; see PRODUCTION.md for where to cut.
