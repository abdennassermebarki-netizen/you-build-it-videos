# Which country actually builds the world's ships?

60s map film. Run from an empty data directory (needs faster-whisper, opencv-python-headless, pillow, numpy, scipy, cairosvg, ffmpeg):

1. Save Natural Earth `ne_10m_admin_0_countries.geojson` there as `ne.geojson`, then `python tiles.py` (NASA Blue Marble mosaics).
2. `transcribe.py` reads `vo16.wav` (voice.mp3 at 16 kHz mono) and writes `words.json`.
3. `python render.py . part p0.mp4 1080 1920 0 4` (parts 0-3; swap the size for 16:9), `python audio.py mix.wav`, then concat and mux.

Logos belong to their owners and come from their official sites or Wikimedia. The CSSC card is plain text, not its logo.
