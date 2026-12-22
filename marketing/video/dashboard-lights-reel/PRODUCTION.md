# The junction code — MotorPal dashboard-lights reel

An Instagram Reel (1080 x 1920, 30 fps, 87 s) for Sri Lankan drivers, in answer to a reference reel the owner
shared ("Dashboard lights part 1"). Ours starts from something every Sri Lankan driver already knows, the
traffic light at a Colombo junction, and teaches the same colour code on the dashboard.

- **Output:** `out/motorpal-junction-code-reel.mp4`, captions burned in (Instagram takes no subtitle files).
- **Look (second design, December 2026):** the whole reel is seen from the driver's seat. Sri Lankan roads pass
  through the windscreen as layered, lit illustrations: a Colombo junction at dusk, a home lane at night, Nuwara Eliya
  in the morning mist, the Kandy road in afternoon traffic, and a petrol shed at night. Below is a detailed
  instrument cluster that the camera moves in on. The lessons appear on the cluster's own screen, the way a real car
  shows them, and the warning symbols are the app's own (`LIGHTS` in `app.js`), so the reel matches the app.
  The first design (flat line drawings, chips and cards on every scene, word-by-word captions) read as template-made,
  so the owner asked for this; its builder is kept as `tools/build_v1.py`.
- **Captions:** plain subtitles, a phrase at a time, centred just above the dashboard. No word-by-word highlight.
- **Voice:** local Kokoro text-to-speech, `af_heart`, the same voice as the two "Behind the Service" films (the
  owner preferred it to the British voice). No paid tools were used: no Higgsfield credits (owner's rule).
- **Safe area:** everything that matters sits inside Instagram's clear band (269 to 1248 px down, 65 to 1015 px
  across), so the app's buttons, username and caption never cover the words. Captions sit at 846 px.

## Script and scenes

| # | Scene | Voice-over |
|---|---|---|
| r01 | Colombo junction at 6:40 PM: skyline with the Lotus Tower, a three-wheeler and a car at the lights, which change green, amber, red; the camera pushes into the red lamp. Title "THE JUNCTION CODE". | You already know this code. Every junction in Colombo taught it to you. |
| r02 | The red fills the screen and clears to an instrument cluster lighting up. | And your dashboard speaks the same language. |
| r03 | "The colour code": red, amber, green / blue cards with real symbols. | Red: stop as soon as it's safe, and get help. Amber: get it checked soon. Green or blue: it's just telling you something is on. |
| r04 | "The start-up check": START button, every light on, a self-check scan, lights go out, the engine light stays; camera moves in on it, "THE ONE TO READ". | Start the car and almost every light comes on for a second. That's the car checking itself. They should go out once it's running. The one that stays on is the one to read. |
| r05 | Hybrids and electric cars: the green READY light, a hatchback, "SILENT is not OFF". | Driving a hybrid? A green READY light means the car is on and ready to move, even when it's completely silent. |
| r06 | Nuwara Eliya, 6:30 AM: misty tea hills, the blue thermometer, the gauge at C warming up, "GO EASY". | A blue thermometer on a cold morning means the engine hasn't warmed up yet. Go easy until it goes out. |
| r07 | Kandy road, traffic, AC on: cars crawling up a winding climb, the gauge climbs to H, the red thermometer; three steps. | But a red thermometer means it's running too hot. Pull over safely, switch off, and never open the radiator cap while it's hot. |
| r08 | At the petrol shed (Petrol 92, Petrol 95, Diesel; no brands): the amber engine light; Don't panic, Book a check, Ask what it means, Not just "switch it off". | An amber engine light? Don't panic. Book a check, and ask your mechanic what it means, not just to switch it off. |
| r09 | Reconditioned cars: a ship from Japan to Sri Lanka; a screen reading エンジン警告灯 ("engine warning light"); same colours, same meaning. | Many of our cars came from Japan, so some screens may even show Japanese. The warning colours still mean the same thing. |
| r10 | An owner's manual opens: "Symbols differ between models". | Symbols differ between models, so keep your owner's manual handy. |
| r11 | The app's Dashboard lights screen on a phone. | Look up any light in MotorPal. |
| r12 | The MotorPal logo builds (dial sweep, needle, name), pulse line, tagline. | Know your vehicle better. |

The advice follows the app's lights guide: red means stop safely and get help, amber means get it checked soon,
green or blue is information, never open a hot radiator cap, always check the owner's manual. It explains and
never diagnoses, and it avoids fear messaging.

## Rebuild

```bash
python3 tools/build_vo.py          # voice-over, sentence by sentence (add scene ids to redo only those)
python3 tools/build_audio.py       # music, sound design and the mix
python3 tools/build.py             # compositions and index.html (--no-captions for a clean version)
```

Then `npx hyperframes check --safe-zone reels` and `npx hyperframes render --quality delivery -o out/...`
(through the HyperFrames skill's launcher). Timings all come from the voice-over (`tools/timing.py`); word
times for the captions are estimated from each sentence's length, because the transcriber's model cannot be
downloaded in this environment.
