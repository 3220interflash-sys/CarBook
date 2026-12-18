# Behind the Service — Version 2, Extended Edition

A MotorPal educational film for YouTube. 1920 x 1080, 30 fps, 4 min 36.7 s. English voice-over, music, sound design and captions. Built in code: a real-time 3D car (no brand, no badges) with exploded, working and inspection demonstrations, plus motion-graphic labels in the MotorPal look.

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

- **3D:** the car, engine bay, wheels, brakes, battery, fluids and underbody are modelled in code with Three.js and rendered frame by frame inside HyperFrames. It is clean, studio-lit, real-time 3D, not photoreal film CGI. The car is deliberately generic: no make, no badges, no number plate.
- **One camera journey:** a single continuous camera travels the whole film. Scenes hand over by moving the camera, X-ray and scan effects, never by plain fades. The camera only fades out at the very end, into the logo.
- **Voice:** Kokoro `af_heart` on this machine (free, local), the same narrator as version 1, at a calmer pace with longer pauses.
- **Music and sound:** composed and synthesised in code (numpy), plus a few bundled royalty-free UI sounds. No paid services. Music ducks about 12 dB under the voice.
- **Sri Lankan conditions:** shown as drawn icon panels (traffic, short journeys, heat, humidity, heavy rain, dust, uneven roads, coastal air). Free photo sites (Unsplash, Pexels) refused downloads from this machine. If you have photos you own or have licensed, they can replace the panels.
- **No paid tools:** no Higgsfield credits or other paid generation were used (owner's rule).
- **Transition reference:** the separate transition reference video had not arrived when this was built. The current transitions are camera moves; they can be reworked to match it.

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
| 2 | Engine | 0:16.3 | Let's start under the bonnet. Engine oil lubricates moving parts, and helps reduce friction and heat. During a service, the oil is commonly replaced when due, along with the oil filter. The air filter may be inspected for dirt and blockage, and replaced when necessary. Belts, hoses and visible leaks are also commonly checked. But an oil change doesn't automatically include an engine flush, a full engine clean, or dismantling the engine for an internal inspection. Those are different jobs. |
| 3 | Tyres | 0:49.7 | Next, the tyres. They're your vehicle's only contact with the road, so their condition matters. A routine service commonly includes checking tyre pressure, tread wear, sidewalls and visible damage. But a pressure check is not wheel alignment. Alignment adjusts the angles of the wheels. Balancing corrects uneven weight in the wheel and tyre assembly. Rotation moves tyres between positions, according to the vehicle's requirements. These are separate jobs, and they're not automatically included in every service. |
| 4 | Brakes | 1:23.9 | Now, one of the most important systems: your brakes. When you press the brake pedal, the braking system pushes the brake pads against the rotating discs, to slow the vehicle down. During a service, brake pads and discs are commonly inspected for wear and visible damage. The brake fluid level and visible components may also be checked. But inspecting the brake pads doesn't mean they're replaced. Replacing discs, servicing calipers, or flushing the brake fluid are separate jobs, when they're required. |
| 5 | Battery and electrical | 1:57.6 | Your battery and electrical systems need attention too. The battery's condition, terminals and connections may be checked, along with basic functions, such as the lights, indicators, horn and wipers. A battery test can tell you about the battery's condition, but it isn't the same as testing the entire electrical system. A more detailed diagnosis may be needed if there are electrical faults, or warning lights. |
| 6 | Fluids | 2:26.1 | Then there are the fluids. Depending on the vehicle, a service may include checking the coolant, brake fluid, transmission fluid, power steering fluid and washer fluid levels, where applicable. The cooling system is particularly important. Coolant circulates through the engine and the radiator, helping to control the operating temperature, while also protecting against corrosion. But checking a fluid level, topping it up, replacing it, and flushing the system are four different things. The correct fluid, and its replacement schedule, depend on the vehicle. |
| 7 | Underbody | 3:02.9 | Finally, underneath the vehicle. Suspension, steering and visible underbody parts may be inspected for wear, damage, leaks and corrosion. Shock absorbers, suspension joints, bushes and steering components all play a role in how the vehicle handles. Potholes, uneven surfaces and speed bumps can put repeated stress on these parts. A visual inspection can identify warning signs, but some problems need further diagnosis. |
| 8 | How often (Sri Lanka) | 3:33.4 | So, how often should you service your vehicle? There's no single interval that suits every vehicle. Follow the manufacturer's recommended schedule, based on mileage or time, whichever comes first. Your driving conditions, and the vehicle's age, also matter. In Sri Lanka, stop-start traffic, frequent short journeys, high temperatures, humidity, heavy rain, dust and uneven roads can all influence maintenance needs. Coastal air can also contribute to corrosion. If your vehicle regularly operates in demanding conditions, check whether the manufacturer's schedule recommends more frequent attention to certain items. |
| 9 | Five questions | 4:14.7 | Before you leave the garage, ask: What was checked? What was replaced? Were any issues found? Which jobs were not included? And what should I plan for before my next service? A little clarity today can help you look after your vehicle tomorrow. |
| 10 | Logo | 4:31.0 | MotorPal. |

On-screen takeaways: OIL CHANGE ≠ COMPLETE ENGINE OVERHAUL (with OIL AND FILTERS — WHEN DUE UNDER THE SERVICE SCHEDULE) · A TYRE CHECK IS NOT A COMPLETE WHEEL SERVICE. · INSPECTED DOESN'T MEAN REPLACED. · A BATTERY TEST IS NOT A FULL ELECTRICAL DIAGNOSIS. · CHECKING A LEVEL ISN'T THE SAME AS CHANGING THE FLUID. · WHAT YOU CAN'T SEE CAN STILL NEED ATTENTION. · YOUR DRIVING CONDITIONS MATTER. Final line: Know your vehicle better.

## What each scene shows

1. **Opening:** lights come up on the car in a studio; a scan line passes through it, revealing the X-ray structure, then back. Title BEHIND THE SERVICE.
2. **Engine:** the bonnet opens; the engine turns to glass and oil flows through its galleries; the oil filter drops out and a new one glows in; the radiator cuts away to reveal the air filter (dirty element); belts turn; a leak drip. Panel: what an oil change doesn't include.
3. **Tyres:** wet road spray; a pressure gauge; new and worn tread side by side; a sidewall scan; a top-down X-ray with toe lines for alignment; a balance weight going on; rotation rings (no fixed pattern).
4. **Brakes:** pedal press, brake fluid flowing to the wheel, the pads clamping the disc as it slows; healthy and worn pads compared; the brake fluid reservoir; a pulse travels to the battery.
5. **Battery and electrical:** a tester clamps the terminals and reads CONDITION; the wiring harness, lights, indicators, horn and wipers light up as they are named; the full network; warning lights on the instrument cluster.
6. **Fluids:** each reservoir glows as it is named; coolant circulates through engine and radiator; the coolant level is checked, topped up, drained and refilled, then flushed.
7. **Underbody:** the car drives over bumps; the floor fades so the camera sees from below; suspension, steering and underbody parts light up; a shock absorber leak and corrosion.
8. **How often:** the studio dims; calendar, odometer and manufacturer's schedule, "whichever comes first"; then eight Sri Lankan condition panels.
9. **Five questions:** ticked one by one while the car turns, whole again.
10. **Logo:** MotorPal, then "Know your vehicle better."

## Rebuild

From this folder (`marketing/video/behind-the-service-v2/`):

1. Voice: `python3 tools/build_vo.py` (local Kokoro), then `python3 tools/timing.py`.
2. Compositions: `python3 tools/build.py` (add `--captions` to show captions in the main film).
3. Sound: `python3 tools/build_audio.py`.
4. Check: `npx hyperframes check`, then render: `npx hyperframes render --quality delivery -o out/behind-the-service-v2-clean.mp4`.
5. Captioned version: render `captions-only.html` as a transparent MOV and lay it over the clean film with ffmpeg (much faster than rendering the 3D twice).
