# Voice

`arNN.wav` / `enNN.wav`: the spoken blessing for count NN in Arabic and English. Both are generated speech, not a real
person, and never Qur'an recitation: turn on the platform's AI label when posting.

- Arabic: [SILMA TTS v1](https://huggingface.co/silma-ai/silma-tts) (Apache 2.0), bundled reference voice, trimmed and gently time-fitted.
- English: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), voice `am_fenrir`, with "Alhamdulillah" spelled out phonetically.

`timing.json`: seconds after each landing at which the English line starts.
