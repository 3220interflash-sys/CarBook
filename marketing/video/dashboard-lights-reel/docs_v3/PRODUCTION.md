# Five lights (dashboard lights reel)

`out/motorpal-five-lights-reel.mp4`: 1080 x 1920, 30 fps, 91 s. Shot plan: `SPEC.md`. Script: `vo-script.json`.

- **Idea:** five signs worth knowing by heart (oil pressure, engine temperature, brakes, battery, check engine): what each means and what to do. The lit sign is the only lamp in the room and lights the part it is worried about. At the end the five signs become the MotorPal gauge: four segments and the needle.
- **Advice** follows the app's own wording (`light_*` in `strings.js`): never diagnoses, and ends with "check your owner's manual".
- **Voice:** Kokoro `af_bella`, on this machine, free. Each line has its own speed, pitch range, loudness and pause (`tools/build_vo.py`). A local speech recogniser checks the words and gives real word times.
- **Music and sound:** composed and synthesised in `tools/build_audio.py`. -14 LUFS.
- **No paid tools** (owner's rule).

## Rebuild
```bash
python3 tools/build_vo.py      # needs kokoro-onnx, praat-parselmouth, sherpa-onnx and the zipformer-small-en model (ASR_DIR)
python3 tools/build.py
python3 tools/build_audio.py
node /root/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality delivery -o out/motorpal-five-lights-reel.mp4
```
Earlier designs are kept for reference: `tools/build_v1.py` (cards), `tools/build_v2.py` (driver's seat), with `timing_v2.py`, `build_vo_v2.py`, `build_audio_v2.py`.
