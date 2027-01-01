# Kitten vs Giant Dog: "Final Boss"

**Length:** about 30 seconds · **Size:** 1080×1920, 24 fps
**Real clip:** "A Dog and a Cat Playing", Pexels, https://www.pexels.com/video/a-dog-and-a-cat-playing-9400102/ (free to edit and post)

**Story:** A tiny kitten believes she is fighting the final boss. The dog thinks they are cuddling.

**Finished video:** `final-boss.mp4` (29 seconds). The whole anime part is animated in code in `anim/`: `chars.js` is the kitten and dog, `scene.js` the room and effects, `film.js` the acting and timing. `node anim/render.mjs <folder>` draws the frames; `join.py` adds the real clips and sound (kept for reference, it needs the source clip and voices).

## Characters (keep these the same in every shot)

- **Kitten, the warrior.** Small calico-tabby: dark brown tabby and orange head, white chest and legs, grey-black patches, amber eyes, pink and white harness. Voice: fierce, dramatic, very small.
- **Dog, the boss.** Huge, fluffy, red-brown, with a thick lion-like mane, dark muzzle, dark brown eyes, dark collar. Voice: deep, slow, sleepy, kind.
- **Place.** White wall, dark red-brown wooden skirting board, olive-green blanket. Warm afternoon light in the anime.

## The script

| # | Time | Picture | Words (subtitle) | Sound |
|---|---|---|---|---|
| 1 | 0:00–0:01.8 | **REAL.** `real-open.mp4`. The kitten sits up and swings her paw at the dog's face. | none | Real room sound, soft blanket rustle |
| T1 | 0:01.8–0:02.1 | **Transition 1:** real melts into anime on the same pose | none | Low "whoomp" and a rising shimmer |
| 2 | 0:02.1–0:04.3 | Same view, now anime. Her paw finishes the swing. The camera pushes in over her shoulder and the dog towers above. | Kitten: "So. You are the final boss." | Wind, one deep drum |
| 3 | 0:04.3–0:06.3 | Low angle, looking up at the dog. He slowly looks down and blinks. | Dog: "I'm the dog." | Drum stops dead. Silence. |
| 4 | 0:06.3–0:09.3 | Side view. She strikes with a storm of fast paw hits into his chest fur. The fur only wobbles. | Kitten: "Hundred Paw Storm!" | Fast whooshes, tiny soft "pof pof pof" |
| 5 | 0:09.3–0:11.3 | Close-up of the dog, eyes closed, smiling. | Dog: "Lower. A little to the left." | One happy sigh |
| 6 | 0:11.3–0:13.3 | Extreme close-up of her eye. The dog's reflection is inside it. | Kitten: "He feels nothing?!" | Heartbeat |
| 7 | 0:13.3–0:16.8 | She leaps up in slow motion, light behind her, one paw glowing gold. | Kitten: "My Secret Art... Heaven's Tiny Claw!" | Music climbs, then cuts out |
| 8 | 0:16.8–0:17.6 | Black-and-white ink frame: her paw touches his nose. | none | Silence, then one small "boop" |
| 9 | 0:17.6–0:20.0 | Wide shot. Nothing happens. A single tuft of fur floats down between them. | none | One cricket |
| 10 | 0:20.0–0:22.5 | The dog slowly opens his huge mouth. His shadow covers her. Her ears go flat. | Kitten: "So this is how it ends..." | Deep rumble building |
| 11 | 0:22.5–0:24.5 | One giant, gentle lick, bottom to top. She tips over onto her back. | Dog: "Bath time." | Big wet "shlorp", soft thump |
| 12 | 0:24.5–0:27.5 | Anime, same view as the real ending. She lies on her back with her paws up, fur sticking up. The dog walks off. | Kitten: "He fled. I win." | Gentle, silly victory flute |
| T2 | 0:27.5 | **Transition 2:** hard cut to real on the same pose | subtitle stays on for a moment | Music stops on the cut |
| 13 | 0:27.5–0:29.1 | **REAL.** `real-end.mp4`. The real kitten is on her back, paws up, as the dog leaves. | none | Real room sound |

The last real shot cuts straight back to the first one, so the video loops.

## The two transitions

Both copy what your example videos do.

**Transition 1, the melt (snake video, about 3.4–4.3 s).**
The real frame dissolves in about 0.3 seconds into an anime drawing of the *same frame*. The new subtitle appears just after. Then the camera moves into the anime world.
1. Redraw `frame-A-open.jpg` as anime using prompt A below.
2. Use that picture as the **first frame** of shot 2.
3. Dissolve for 7 frames from the end of `real-open.mp4` to shot 2.

**Transition 2, the snap (parrot video, at about 31.2 s).**
There is no dissolve. The anime cuts straight to the real clip with everyone in the same place, and the subtitle stays on for a moment.
1. Redraw `frame-B-end.jpg` as anime using prompt B below.
2. Use that picture as the **last frame** of shot 12.
3. Cut directly to `real-end.mp4`.

**Most important rule:** in both redraws, nothing may move. Same positions, same crop, same camera angle.

## Picture prompts for the two match frames

Upload the frame as the reference image.

**A (`frame-A-open.jpg`):**
> Redraw this exact photo as a hand-drawn anime film frame. Keep the composition, crop, camera angle and every animal's position and pose identical. Clean ink outlines, soft cel shading, painted background, warm golden afternoon light. Huge fluffy red-brown dog with open mouth above, small calico-tabby kitten with pink and white harness below, swinging her paw. White wall, dark red wooden skirting board, olive-green blanket. Remove the motion blur. No text.

**B (`frame-B-end.jpg`):**
> Redraw this exact photo as a hand-drawn anime film frame. Keep the composition, crop, camera angle and every position identical. The small calico-tabby kitten lies on her back, white belly up, paws in the air, pink and white harness. The red-brown fluffy dog is walking away above her. Clean ink outlines, soft cel shading, olive-green blanket, warm golden light. Remove the motion blur. No text.

## Video prompts, shot by shot

Add this to the end of **every** prompt:
> Hand-drawn anime film style, clean ink outlines, soft cel shading, painted background, warm golden afternoon light. Vertical 9:16. Same small calico-tabby kitten with pink and white harness, same huge fluffy red-brown dog with a dark collar. White wall, dark red wooden skirting board, olive-green blanket. No text, no subtitles, no blood, no injuries.

Use pictures A and B as character references in every shot. Make 4–5 second clips and trim them.

- **Shot 2** (first frame = anime picture A): The kitten finishes her paw swing, then holds a fighting pose. The camera pushes slowly in over her shoulder as the huge dog towers above her. A light wind moves the fur.
- **Shot 3:** Low angle from the kitten's height, looking up at the gigantic dog. He slowly lowers his head, looks at the camera and blinks once, calm and sleepy.
- **Shot 4:** Side view. The kitten stands on her back legs and hits the dog's fluffy chest with very fast paw strikes, leaving motion-blur afterimages and speed lines. The fur wobbles softly. The dog does not move.
- **Shot 5:** Close-up of the dog's face. His eyes are closed and he smiles with pleasure, leaning slightly into a scratch. Tiny blurred paws at the bottom of the frame.
- **Shot 6:** Extreme close-up of the kitten's wide amber eye, trembling. The smiling dog is reflected in it. Slow push in.
- **Shot 7:** The kitten leaps high in slow motion, back-lit by golden light, one front paw raised and glowing gold, dust sparkling around her. Dramatic low angle.
- **Shot 8:** Black ink brush drawing on pure white. The kitten in mid-air touches her paw to the big dog's nose. Almost still, with ink splashes.
- **Shot 9:** Wide, still shot. The kitten stands frozen with her paw on the dog's nose. Nothing happens. One small tuft of red-brown fur floats slowly down.
- **Shot 10:** From behind the kitten. The dog slowly opens his mouth wide and his shadow slides over her. Her ears flatten and she shrinks down.
- **Shot 11:** The dog gives the kitten one huge, gentle lick from bottom to top. Her fur sticks straight up and she tips over onto her back. Funny and affectionate.
- **Shot 12** (last frame = anime picture B): The kitten lies on her back with wet messy fur and paws in the air, looking proud. The dog walks away above her. The camera is still.

## Editing notes

- **Subtitles:** white bold text with a black outline, in the lower-middle, about 64 px high. That is bigger than in the examples and keeps clear of the app buttons.
- **Rhythm:** loud and fast before each joke, then silence on the joke. Shots 3, 8 and 9 need real silence.
- **Keep it kind:** the dog is never hurt or angry. That is the joke.

## Posting text

**Title:** She Thought He Was the Final Boss 😭🐱
**Caption:** He thought it was a massage. Who really won? 👇
**Hashtags:** #cat #dog #anime #funnyanimals #shorts

Turn on the AI-content label when you post, because the anime shots are AI-made.
