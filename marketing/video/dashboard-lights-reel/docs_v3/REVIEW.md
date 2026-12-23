# Review: The junction code reel

Checked with `npx hyperframes check --safe-zone reels` (passes) and frame snapshots across every scene.

Fixed during review:
- Instagram's clear band ends at 1248 px down, so captions moved up from 1270 to 1112 px and all scene art was fitted
  into the band (scaled to 86% from the top of the band); the junction scene's sky and road were extended so it still fills the frame.
- Captions were falling back to a serif font: they now use Plus Jakarta Sans.
- Chips on the hybrid and petrol-shed scenes were hidden behind their panels; moved apart.
- The mist over the tea hills was a hard grey band; now soft and blurred, with tea rows on the front hill.
- "THE ONE TO READ" overlapped the second row of lights after the zoom; the zoom now frames the engine light higher.
- The READY symbol's word was clipped at the edges in the brand font; made a little smaller.
- Caption groups briefly overlapped at handovers; each now clears before the next appears.

Known and accepted:
- Small gauge numbers and the phone screen's tiny labels sit under the 28 px reading floor: they are scenery, not reading text.
- Word timing in captions is estimated from sentence length (the transcriber can't be downloaded here), so a highlighted
  word can lead or trail the voice slightly.

## Second design (December 2026)
The owner found the first version looked AI-made: the synthetic British voice, karaoke captions, the same chip,
title and card on every scene, and basic line drawings. Rebuilt as a driver's-seat film (see PRODUCTION.md).
Checked with snapshots across every scene. Fixed during review: warning symbols sat on the gauge numbers (moved into
the empty bottom of each dial), red tail-light reflections read as solid bars (softened), the Lotus Tower was hidden
behind the buildings (moved over the end of the road), phone tiles were clipped at the screen edge, and caption
phrases briefly overlapped at handovers. Accepted: `check` flags the needle resting on "0" and the unlit symbols'
low contrast; both are how a real cluster looks.

## Third design, "Five lights" (December 2026)
The owner found the second version's opening random, the voice flat, graphics overlapping, and wanted specific signs explained. New script, voice direction, pictures and score (see SPEC.md).
Checked: every half-second of the finished file, brightness of every frame, text width of every line, -14.1 LUFS and -1.3 dBTP. Fixed on review: pulley spokes drawn across the screen, two lines too wide, words overlapping at handovers, logo off centre.
Accepted: words sit slightly below the tool's strict Reels zone but above Instagram's own caption area.
