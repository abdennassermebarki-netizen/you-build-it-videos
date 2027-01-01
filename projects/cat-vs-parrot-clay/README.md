# Cat vs Parrot (clay)
16 s vertical short: real clip, clay scene (Blender, 12 poses a second), real clip.
- `scene.py`: models, set, lights and acting. `python scene.py -- OUT 540 12 0,1,2,...,144 THREADS` (needs `bpy`; run in this folder).
- `join.py`: sound, subtitles and final join. Expects the poses in `fr/` and the real start/end clips, which are not stored here because they come from someone's video (edit the `../ex/` paths).
- `vo/`, `times.json`, `env.json`: voices, start times, mouth movement.
