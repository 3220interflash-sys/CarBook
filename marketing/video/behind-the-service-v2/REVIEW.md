# Review — Behind the Service v2 (2D, extended)

Checked before the delivery render, with `npx hyperframes check` and snapshots across all ten scenes: the drawings, labels, titles, takeaways, panels, progress rail and logo.

## Second pass (owner's notes: ending, pace, labels over the drawings)

- **Ending:** the voice now says "MotorPal", pauses, then the tagline "Know your vehicle better." The logo builds piece by piece (dial, needle, name), a pulse line draws, and the tagline lands with "better." in mint.
- **Pace:** the voice is a little slower with longer pauses, and every scene has more picture before and after the voice. The film is now 5 min 13 s.
- **Takeaways over the drawings (scenes 2, 4, 6, 7):** while a takeaway headline shows, the drawing eases down and slightly smaller to make room, then returns for the move into the next scene.
- **Scene 2:** the lower hose was re-routed so it no longer runs through the "Engine oil" label.
- **Scene 4:** "Brake fluid level" ran into "Brake pads"; the pads label now leaves first.
- **Scene 6:** "Also protects against corrosion" ran off the right edge; it is now two lines. "Drained and refilled" was cut off in its stage card; the tag text is a size smaller.
- **Scene 7:** the warning-sign labels sat on the shock absorber and body line; they moved up and right, with shorter wording ("Spotted in a visual check").
- **Scene 8:** the schedule cards and the "whichever comes first" tags sat on the car's roof; they moved up.
- **Logo (third pass):** the dial segments, needle and centre dot were turned and scaled into place, which left each piece slightly out of position, so the logo never came together. Now nothing in the logo is moved: the dial is revealed by a sweep from its low end over the top, the needle is redrawn at each angle as it rises and settles, and the dot grows in place. The final frame matches the logo file exactly.
- Checked by looking at a frame every 1.5 s across the whole film, then again at each fixed moment.

## Check

- Lint, runtime, layout, motion, contrast and audio: no errors.
- Rolling odometer digits in scene 8 are on screen for under half a second each: they are meant to roll, not to be read.
- Type size: labels are 30 px and tags 26 px, as in version 1. Smaller text is left on purpose in the drawings themselves (MAX/MIN marks, the tester and cluster markings, the plan view's FRONT): those are part of the drawing, not reading text.

## Fixed in this pass

- **Scene 2:** the oil, air filter and belt labels were placed so the chapter title, list panel and takeaway never sit on them; the engine moves aside while the "doesn't automatically include" list is read.
- **Scene 3:** the tyre was lowered clear of the chapter title; the separate-job drawings sit on the right while their cards are read on the left.
- **Scene 4:** "Visible components" overlapped "Brake pads"; it moved to the top left. The pad label leaves before the takeaway arrives. Short-lived labels ("Brake fluid level", "Not automatically replaced") now stay long enough to read.
- **Scene 5:** a wiper blade showed before the car arrived; it now appears with the car.
- **Scene 6:** the stage cards were widened so "Drained and refilled" is not cut off; the corrosion note stays long enough to read.
- **Scene 7:** a handling note collided with the warning-sign labels and was removed (the voice says it). The pothole, uneven-surface and speed-bump hits no longer overlap.
- **Root:** the old caption-only page was moved into `dev/` so the project has a single entry point.

## Sound

- Voice at about -25 dBFS while speaking; music about 12.6 dB under it, sound effects about 15.6 dB under. The mix is normalised to -16 LUFS with a true peak of -1.5 dB, YouTube's range.
- Sound effects follow the 2D animation: the oil drain and filter clunk, the head lifting and settling, the pad clamp and squeal when the pedal is pressed, tester beeps, indicator clicks, coolant gurgles, and a thump for the pothole, small knocks for the uneven surface and a rise and drop for the speed bump.

## Known limits

- Sri Lankan conditions are drawn tiles; photo sites refused downloads here.
- The transition reference video has not arrived yet; transitions are object-led camera moves for now.
