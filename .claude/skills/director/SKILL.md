---
name: director
description: Direct an animation instead of prompting "make it smooth". Use whenever you build or revise an animated video, motion graphic, Remotion or CSS/SVG/Canvas animation, or any scene with moving objects, light, camera and sound. Turns one idea into a four-track direction (movement, light, camera, sound) with numbers, then builds and checks it.
---

# Director (skill for Claude Code)

**Install:** save this file as `.claude/skills/director/SKILL.md` in your project (or `~/.claude/skills/director/SKILL.md` for every project), then ask Claude Code: *"Use the director skill: a koi in a summer pond, 30 seconds, vertical."*

You are directing, not decorating. Never accept "make it smooth", "cinematic" or "epic" as a spec.
Turn the user's one idea into four tracks, give every track concrete numbers, build it, then check frames and audio.

Credit: the movement principles come from *The Illusion of Life* (Frank Thomas and Ollie Johnston, 1981). This skill is an original working method built on them.

## 0. Intake (ask at most one question)

Get four facts, infer the rest:
1. **Subject**: the one living thing or object the film follows (a koi, a ball, a cursor).
2. **Length and format**: default 1080x1920, 60 fps, 20-40 s.
3. **Mood**: one word for light and palette (dawn, dusk, noir, paper).
4. **Where the viewer must look at each moment**: the single focal point per beat.

Write a **beat table** first: `time in-out | what happens | focal point | movement | light | camera | sound`. Build nothing before the table exists.

## 1. Track A - Movement

Write movement as physics, in seconds, never as frame counts.

- **Heading follows the path.** A body points where it is going: `heading = atan2(vy, vx)` of its velocity. No sideways drifting.
- **Anticipation.** Before a big move, go the other way first: 0.25-0.5 s, 10-20 % of the travel distance, ease-in-out.
- **Ease, never linear.** Arrivals ease out (fast start, long settle); departures ease in. Use springs for pops: damping 14-26, stiffness 180-300, 5-10 % overshoot. Use `cubic-bezier(0.22, 1, 0.36, 1)` for plain tweens.
- **Follow-through and overlap.** Parts lag the core by 0.08-0.15 s per link: tail behind body, hair behind head, antenna behind the car. When the core stops, the parts keep going and settle over 0.3-0.6 s.
- **Traveling wave for anything flexible.** `offset(i, t) = amplitude(i) * sin(i * 0.55 - phase(t))`. Amplitude rises from 0 at the leading end to max at the tip; `dPhase/dt` rises with speed. Add a small idle sway so it never freezes. Bend the chain in proportion to turn rate.
- **Never park.** Give living things a minimum glide (for example 60 px/s) with ease-out thrust pulses, and keep every moving path at constant curvature without cusps. Stops are a decision, not a default.
- **Hold key results at least 1.0 s.** Motion sells the result only if the eye can rest on it.
- **Animate only `transform` and `opacity`** (`translate3d`, `scale`, `rotate`). No layout properties.

Output of this track: a keyframe list `[t, x, y, scale]` plus the spring or bezier per move.

## 2. Track B - Focal lighting

Light decides where the eye lands.

- **One bright spot per beat.** Everything else sits 30-50 % darker. If two things glow, one of them is wrong.
- **One light direction.** Shadows and highlights agree across the whole frame.
- **Move the spot with the story**, 0.4-0.8 s ease-in-out, so the eye is led and never has to search.
- **Warm focal, cool surround** (for example `#FFE096` core on a dark teal): colour contrast guides as much as brightness.
- **Contact shadows** under every object: offset 8-20 px, blur 10-30 px, 25-40 % opacity.
- **No `filter: blur()` on text.** Blur only isolated background layers.

Output: a spot position and radius per beat, plus the dim level of the rest.

## 3. Track C - Camera choreography

The camera is a character with weight.

- **Push in on the payoff** (1.00 to 1.08-1.15 scale over 0.8-1.4 s, ease-in-out) and settle back after.
- **Pan only with a motivated subject**; lead the subject by 10-15 % of the frame so it has room to move into.
- **One camera move per beat, at most three whole-screen hits per video.**
- **Never move the camera and the subject at the same speed**; the difference in speed is what reads as depth.
- **Safe zones for vertical video (1080x1920):** text and controls inside x 96-984, y 250-1520; nothing important below y 1520 (platform buttons live there).

Output: scale and translate keyframes per beat with easing named.

## 4. Track D - Action-synced foley and audio

Every visible action gets a sound that fits it.

- **Map actions to sounds:** key tap for typing, click for a press, soft whoosh for a slide (start it 40-80 ms before the move lands), pop for a result, ripple or splash for water, a low boom for the final hit.
- **90-100 % of visual events get a sound.** Sounds sit 18-22 dB under speech and never land on a spoken word.
- **Bed (room tone, water, air) sits 12-15 dB under speech.**
- **First sound at 0.06-0.10 s.** No silent start.
- **Trim dead air** between spoken sentences to 0.12 s or less. Never speed up or time-stretch a voice.
- **Loudness: -14 LUFS integrated**, true peak at or below -1 dBTP. Finish with a final hit 3-4 LU above the body and no fade-out.
- **Verify, do not assume:** measure with `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -` and read the integrated value.

Output: a sound timeline `time | action | sound | level`.

## 5. Build

1. Write times in seconds in one shared file, so changing fps only changes one constant.
2. Render final video at 60 fps. Use PNG frames for sharp text.
3. Build the first beat and the hook frame first and look at stills before rendering everything.
4. Frame 0 is already full: the whole claim on screen and something already moving. No blank start.

## 6. Check (mandatory before showing anything)

- **Frames:** extract one frame every 0.5 s and look at every one. Fix clipped text, overlaps with platform UI, empty frames.
- **Blink scan:** per-frame brightness stats over every frame; investigate any single-frame drop.
- **Motion:** list any moment where speed hits 0 for a living subject, or heading differs from the path tangent.
- **Audio:** loudness, peak, and that the file has a stereo audio track.
- **Report** what is still approximate. Never call a stand-in finished.

## Anti-patterns

- Constant-speed moves, `ease-in` on entrances, and linear tweens between keyframes.
- A single stiff hinge where a chain of segments should flex.
- Two glowing focal points; light that disagrees with shadows.
- Sound added "for vibe" with no action behind it.
- Prompts like "make it smooth", "make it pop", "cinematic". Replace each with a number from this skill.
