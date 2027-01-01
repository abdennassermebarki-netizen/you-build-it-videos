# Sceneology
The true story behind the scene. Shorts made from public-domain films with original narration.

| # | Film | Source | Status |
|---|---|---|---|
| 1 | Sherlock Jr. (1924) | archive.org/details/sherlock-jr_202506 (original music not used) | on hold (channel covers 2020+ films only) |
| 2 | The Invisible Man (2020), series "One Clue" | Pexels clips 8764781, 8764784, 8764787, 8764789, 8764790, 6951583, 6951594, 6951597, 6753822, 7279035. No film footage; dialogue is our own wording | live, unlisted |
| 3 | The Housemaid (2025), series "One Clue" | Pexels clips 6753818, 6753820, 6753822, 8764773, 8764779, 8764784, 2070044. No film footage; dialogue is our own wording | made, waiting for approval |
| 4 | 096 (2020 short film) | Real film footage and actors' voices. "096 - SCP Short Film" by MrKlay, CC BY 3.0 (Wikimedia Commons; youtube.com/watch?v=MEOZkf4imaM). Based on SCP-096 by Dr. Dan, SCP Wiki, CC BY-SA 3.0. Credit both in the description | made, waiting for approval |

Film dialogue: a line with `"film":[start,end]` plays the actors' own sound (`FILM=` a 48 kHz wav of the film); a shot with source `"sync"` keeps the lips matched.

Build: cut the clips named in `sherlock-jr.gen.py` (`O` = start second in the film), then run voice.py, sound.py, short.py and check.py in `../shorts-engine`. Film clips are not stored here.
