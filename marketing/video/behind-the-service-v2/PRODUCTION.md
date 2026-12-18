# Behind the Service — Version 2, Extended Edition

A MotorPal educational film for YouTube. 1920 x 1080, 30 fps, 4 min 36.7 s. English voice-over, music, sound design and captions. Built in code in the same 2D look as version 1: an engineer's line drawing lit on a dark bench (faint grid, vignette, grain), one part in mint at a time, and the three service tags CHECKED / REPLACED WHEN DUE / SEPARATE JOB.

## Files

| What | Where |
| --- | --- |
| Final video, clean (YouTube 16:9) | `out/behind-the-service-v2-clean.mp4` |
| Final video, with captions burned in | `out/behind-the-service-v2-captioned.mp4` |
| YouTube subtitle file (upload with the clean version) | `out/behind-the-service-v2.en.srt` |
| Voice-over, music, sound effects on their own | `assets/audio/vo.wav`, `music.wav`, `sfx.wav` (per-scene voice in `assets/vo/`) |
| Final mix | `assets/audio/mix.wav` (-16 LUFS, true peak -1.5 dB) |
| Review notes | `REVIEW.md` |

## How it is made (honest notes)

- **Look (owner's choice, December 2026):** the 2D motion-graphics look of version 1, extended to the new script. A 3D version (solid, holographic and cinematic looks) was tried first and set aside because it felt cartoonish; its code is still in `assets/world/` for reference but is not used.
- **Drawings:** every part is drawn in code as SVG (no stock art): the car side profile, belt drive and engine, tyre, brake disc and section view, battery and tester, reservoirs and cooling loop, the underside plan and the corner cut-away. The car is generic: no make, no badges, no number plate.
- **One camera journey:** each scene hands over through an object, never a plain fade: the camera pushes under the bonnet, into the crank pulley (which becomes the tyre), through the rim to the brake disc, a pulse runs along the brake line to the battery, the pulse becomes coolant, the cooling system shrinks into the front of the car, the car drives on into the frequency scene and on to sit beside the five questions.
- **Voice:** Kokoro `af_heart` on this machine (free, local), the same narrator as version 1, at a calmer pace with longer pauses.
- **Music and sound:** composed and synthesised in code (numpy), plus a few bundled royalty-free UI sounds. No paid services. Music ducks about 12 dB under the voice.
- **Sri Lankan conditions:** shown as drawn icon panels (traffic, short journeys, heat, humidity, heavy rain, dust, uneven roads, coastal air). Free photo sites (Unsplash, Pexels) refused downloads from this machine. If you have photos you own or have licensed, they can replace the panels.
- **No paid tools:** no Higgsfield credits or other paid generation were used (owner's rule).
- **Transition reference:** the separate transition reference video had not arrived when this was built. The current transitions are object-led camera moves; they can be reworked to match it.

## Facts kept in line with the brief

- No universal checklist. The film says "commonly checked", "may be inspected", "when due", "not automatically included".
- Inspect, adjust, top up, replace, flush and repair are kept separate (the four fluid stages are shown one by one).
- No service intervals, no rotation pattern (rotation "depends on the vehicle"), alignment and balancing shown as different jobs.
- Pads are inspected, not automatically replaced. A battery test is not a full electrical diagnosis.
- No brands, no revenue licence or emission test, no fear messaging. Sri Lankan conditions "can influence" needs and coastal air "can contribute" to corrosion; the advice is to check the manufacturer's schedule.

## Script

| # | Scene | Starts | Voice-over |
| --- | --- | --- | --- |
| 1 | Opening | 0:00.0 | When you take your vehicle for a service, you probably expect the important things to be taken care of. But what does a service actually include? What gets checked, what gets replaced, and what might need a separate job? Let's take a closer look. |
| 2 | Engine | 0:17.8 | Let's start under the bonnet. Engine oil lubricates moving parts, and helps reduce friction and heat. During a service, the oil is commonly replaced when due, along with the oil filter. The air filter may be inspected for dirt and blockage, and replaced when necessary. Belts, hoses and visible leaks are also commonly checked. But an oil change doesn't automatically include an engine flush, a full engine clean, or dismantling the engine for an internal inspection. Those are different jobs. |
| 3 | Tyres | 0:56.3 | Next, the tyres. They're your vehicle's only contact with the road, so their condition matters. A routine service commonly includes checking tyre pressure, tread wear, sidewalls and visible damage. But a pressure check is not wheel alignment. Alignment adjusts the angles of the wheels. Balancing corrects uneven weight in the wheel and tyre assembly. Rotation moves tyres between positions, according to the vehicle's requirements. These are separate jobs, and they're not automatically included in every service. |
| 4 | Brakes | 1:34.5 | Now, one of the most important systems: your brakes. When you press the brake pedal, the braking system pushes the brake pads against the rotating discs, to slow the vehicle down. During a service, brake pads and discs are commonly inspected for wear and visible damage. The brake fluid level and visible components may also be checked. But inspecting the brake pads doesn't mean they're replaced. Replacing discs, servicing calipers, or flushing the brake fluid are separate jobs, when they're required. |
| 5 | Battery and electrical | 2:11.8 | Your battery and electrical systems need attention too. The battery's condition, terminals and connections may be checked, along with basic functions, such as the lights, indicators, horn and wipers. A battery test can tell you about the battery's condition, but it isn't the same as testing the entire electrical system. A more detailed diagnosis may be needed if there are electrical faults, or warning lights. |
| 6 | Fluids | 2:43.3 | Then there are the fluids. Depending on the vehicle, a service may include checking the coolant, brake fluid, transmission fluid, power steering fluid and washer fluid levels, where applicable. The cooling system is particularly important. Coolant circulates through the engine and the radiator, helping to control the operating temperature, while also protecting against corrosion. But checking a fluid level, topping it up, replacing it, and flushing the system are four different things. The correct fluid, and its replacement schedule, depend on the vehicle. |
| 7 | Underbody | 3:24.0 | Finally, underneath the vehicle. Suspension, steering and visible underbody parts may be inspected for wear, damage, leaks and corrosion. Shock absorbers, suspension joints, bushes and steering components all play a role in how the vehicle handles. Potholes, uneven surfaces and speed bumps can put repeated stress on these parts. A visual inspection can identify warning signs, but some problems need further diagnosis. |
| 8 | How often (Sri Lanka) | 3:57.9 | So, how often should you service your vehicle? There's no single interval that suits every vehicle. Follow the manufacturer's recommended schedule, based on mileage or time, whichever comes first. Your driving conditions, and the vehicle's age, also matter. In Sri Lanka, stop-start traffic, frequent short journeys, high temperatures, humidity, heavy rain, dust and uneven roads can all influence maintenance needs. Coastal air can also contribute to corrosion. If your vehicle regularly operates in demanding conditions, check whether the manufacturer's schedule recommends more frequent attention to certain items. |
| 9 | Five questions | 4:43.4 | Before you leave the garage, ask: What was checked? What was replaced? Were any issues found? Which jobs were not included? And what should I plan for before my next service? A little clarity today can help you look after your vehicle tomorrow. |
| 10 | Logo | 5:02.8 | MotorPal. (pause) Know your vehicle better. |

On-screen takeaways: OIL CHANGE ≠ COMPLETE ENGINE OVERHAUL (with OIL AND FILTERS — WHEN DUE UNDER THE SERVICE SCHEDULE) · A TYRE CHECK IS NOT A COMPLETE WHEEL SERVICE. · INSPECTED DOESN'T MEAN REPLACED. · A BATTERY TEST IS NOT A FULL ELECTRICAL DIAGNOSIS. · CHECKING A LEVEL ISN'T THE SAME AS CHANGING THE FLUID. · WHAT YOU CAN'T SEE CAN STILL NEED ATTENTION. · YOUR DRIVING CONDITIONS MATTER. Final line: Know your vehicle better.

Voice pace: Kokoro af_heart at speed 0.98, 0.62 s between sentences and 1.25 s between paragraphs, so nothing feels rushed. Each scene opens with 2 s of picture before the voice and holds about 3 s after it (4 s in the engine scene, so its takeaway can be read).

**Ending (scene 10, about 10.6 s):** the four dial segments of the logo build one by one with soft ticks, the needle sweeps up into place, the name wipes in as the voice says "MotorPal", a low hit lands it; the logo lifts, a mint pulse line draws under it with one heartbeat blip, then the voice says "Know your vehicle better." as the words rise in, "better." in mint, with a chime; it holds on the full end card.

## What each scene shows

1. **Opening:** a scan line finds the car; six systems light up above it; the question; three pings over the car for checked, replaced and separate job; the camera pushes under the bonnet.
2. **Engine:** the belt drive turns the whole time. Oil runs round the pistons (friction and heat); old oil drains and fresh oil fills, the oil filter is swapped; the air filter is scanned (dirt shows) and replaced; belts, hoses and a leak drip light up. For "doesn't automatically include", the engine moves aside for the list: a flush runs through, a wipe passes over, the head lifts off.
3. **Tyres:** the contact patch on the road; pressure gauge, tread-depth probe, sidewall scan and a damage mark. Then the separate jobs one at a time, each drawn large beside its card: alignment (wheels toe in, then straighten), balancing (a weight goes on and the wobble flattens), rotation (one pattern, then a different one, because it depends on the vehicle); the three side by side at the end.
4. **Brakes:** the pedal is pressed, pressure runs down the brake line, the pads clamp the disc in a section view and the disc slows to a stop. Pads (wear bar) and discs (scan, damage mark) inspected; fluid level and visible components; the pads are NOT swapped. For the separate jobs: a new disc outline waits beside the old one, the caliper comes away, the brake line flushes.
5. **Battery and electrical:** a tester reads the battery; terminals ring; a pulse runs out to the car and the lights, indicators, horn and wipers work as they are named; the drawing steps back for the two cards; then the whole wiring network, a fault, and warning lights on the cluster.
6. **Fluids:** five reservoirs (coolant, brake fluid, transmission, power steering, washer) each checked as named; the two "where applicable" ones turn dashed. The coolant reservoir moves onto the cooling loop: coolant circulates through engine and radiator, a temperature needle settles mid-scale (no numbers). Then on the same reservoir: level check, top-up, drain and refill, system flush.
7. **Underneath:** the car drives over a rough road; the camera drops underneath; suspension, steering and underbody light up with wear, damage, leak and corrosion marks. A cut-away of the front corner names shock absorbers, suspension joints, bushes and steering components; a pothole, uneven surface and speed bump roll under the wheel; a leak and a cracked bush are the warning signs.
8. **How often:** the car keeps driving under the calendar, odometer and manufacturer's schedule panels, then the eight Sri Lankan condition tiles.
9. **Five questions:** the car sits beside the list with the six systems linked below it; each question lights the row; at the end the six systems fold back into the car and a mint line runs round it.
10. **Logo:** MotorPal, then "Know your vehicle better."

## Rebuild

From this folder (`marketing/video/behind-the-service-v2/`):

1. Voice: `python3 tools/build_vo.py` (local Kokoro), then `python3 tools/timing.py`.
2. Compositions: `python3 tools/build.py` (add `--captions` to show captions in the main film). The drawings are in `tools/draw_a.py` (scenes 1-3), `draw_b.py` (4-6) and `draw_c.py` (7-9), sharing `tools/lib2d.py`; the titles, takeaways and panels on top are in `tools/build.py`.
3. Sound: `python3 tools/build_audio.py`.
4. Check: `npx hyperframes check`, then render: `npx hyperframes render --quality delivery -o out/behind-the-service-v2-clean.mp4`.
5. Captioned version: `python3 tools/build.py --captions`, then `npx hyperframes render --quality delivery -o out/behind-the-service-v2-captioned.mp4` (about 20 minutes on this machine).
