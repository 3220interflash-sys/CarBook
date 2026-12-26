# How "Ten more minutes" is made

**Short version (95 s):** `python3 tools/cut_vo.py`, `v4/film.py all`, `tools/build.py plate`, `tools/build_audio.py`, render, then `tools/make_srt.py` for subtitles. The two new lines are in `assets/vo/master/extra.mp3` (0.6 Higgsfield credits, approved by the owner). To rebuild the 1 min 50 s version, copy the files in `docs_long/` back to `tools/`, `v4/` and `assets/vo/`.

Everything runs on this machine and is free, except the narration: 4.8 Higgsfield credits, which the owner allowed for this film. Do not record again without asking.

1. `python3 tools/cut_vo.py`: cuts the narration in `assets/vo/master/` into scenes and finds when each word is said. Needs the speech recogniser folder in `ASR_DIR`. (The earlier free voice is `docs_v4/tools_v2/build_vo_local.py`.)
2. `python3 tools/timing.py`: prints the shot clock, taken from the spoken words.
3. `python3 v4/shapes.py`: turns the flat drawings into outlines (`v4/shapes.json`).
4. `python v4/film.py all --w 720 --s 4`: renders the 3D frames (Blender's `bpy` 5.3 from PyPI, in its own Python environment; about two hours on 4 cores). Frames go to the folder in `PLATES`. One shot: `film.py disc`. One still: `film.py disc --at :0.5`. Run one job at a time: two at once are slower than one.
5. `python3 tools/build_audio.py`: music, sound effects and the mix at -14 LUFS. Engines, rain, wind, thunder and horns are real public-domain recordings (`assets/sfx/CREDITS.md`).
6. `python3 tools/build.py plate`: joins the frames into `assets/plate.mp4` and writes the words on top.
7. HyperFrames `check --safe-zone reels`, then `render --quality delivery --fps 30 -o master.mp4`.
8. Make the phone-sized file, with the mix attached directly: `ffmpeg -i master.mp4 -i assets/audio/mix.wav -map 0:v -map 1:a -vf hqdn3d=1.2:1.2:3:3 -c:v libx264 -preset medium -crf 20 -maxrate 4800k -bufsize 9600k -pix_fmt yuv420p -af "aresample=192000,alimiter=limit=0.7:attack=2:release=60:level=disabled,aresample=48000" -c:a aac -b:a 256k -movflags +faststart out/motorpal-ten-more-minutes-v2-reel.mp4`.

If the voice timing changes, the shots move with it, so render the frames again.
The first cut of this film is in `docs_v4/`. Earlier designs: "Five lights" (`tools/*_v3.py`, notes in `docs_v3/`), then `*_v2.py` and `build_v1.py`.
