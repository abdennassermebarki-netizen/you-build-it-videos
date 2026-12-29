---
name: voice-check
description: Score how lively and expressive recorded or AI voices sound compared with a reference clip - energy, pitch movement, pauses, and which seconds are flat. Use before sending any video with a new voiceover, when choosing between voice takes, or when someone says a voice is flat, boring or unlike a video they like. For sound effects, music and mix, use the earshot skill.
---

# voice-check

Claude cannot hear. This turns voices into numbers that can be compared with a clip the person already likes.

```
bash .agents/skills/voice-check/scripts/setup.sh        # once per machine
~/.cache/voice-check/bin/python .agents/skills/voice-check/scripts/check.py REFERENCE voice.wav [more...]
```

| Column | Meaning | Better |
|---|---|---|
| lively | share of happy or intense emotion, 0 to 1, averaged over 3 s windows | near the reference |
| pitch | how far the voice moves up and down, in semitones | near the reference |
| sound% | share of time that is not silence | near the reference |
| pause | longest silence in seconds | near the reference, or shorter |
| music% | share of 10 s windows with music | 0; otherwise the scores mislead |

1. Run it on the reference, the previous version and the new one together.
2. Re-record the lines in the flat windows, choose the best takes, run it again.
3. Check the words with Whisper too: lively takes are often the garbled ones.
4. Tell the person the numbers and the limits.

The setup also installs earshot at `~/.cache/voice-check/bin/earshot`, for the earshot skill. Do not use its `llm` command: it sends audio to Google.

## Limits
- It does not know whether a joke is funny, a laugh sounds fake or a voice is annoying. A person has to listen; never claim to have heard it.
- "Intense" includes anger. Small differences (under about 0.05) mean nothing.
- Always score the voice track alone, before music and effects. Even quiet music moved the same flat voice from 0.29 to 0.73.
- It does not detect laughter: the tagger that was tried missed real laughs.
- Never copy a real person's voice without their permission. Matching energy is fine; matching identity is not.
