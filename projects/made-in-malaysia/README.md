# Made in Malaysia: 35 brands (Short, 42.6 s)

Uses the ship-map engine. `python render.py DATA still OUT.jpg 1080 1920 0 6 34` makes a contact sheet,
`python render.py DATA part OUT.mp4 1080 1920 0 4` renders one quarter, `python audio.py OUT.wav` builds the mix.
DATA needs `world`, `se7` and `my8` mosaics, `map_my.json` and `ne.geojson` (see `tiles.py`; my8 = z8, lon 96..122, lat -6..14; se7 = z7, lon 88..128, lat -20..26).
Voice: Kokoro `am_michael`. Brands without a file in `logos/` show their name as styled text.
