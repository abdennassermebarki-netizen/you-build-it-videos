"""Records takes of script.json with Chatterbox Turbo (pip install chatterbox-tts). Usage: takes.py <dir with ref_clock/max/blanket.wav> <takes dir> [takes per line]
References must be synthetic voices, or people who agreed to it. Then choose a take per line in picks.json and run cut.py."""
import json, pathlib, sys, torch, soundfile as sf
from chatterbox.tts_turbo import ChatterboxTurboTTS
ref, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); m = ChatterboxTurboTTS.from_pretrained(device="cpu")
for i, ln in enumerate(json.loads((pathlib.Path(__file__).parent / "script.json").read_text())):
    for k in range(int(sys.argv[3]) if len(sys.argv) > 3 else 5):
        torch.manual_seed(100 * k + i)
        w = m.generate(ln["text"], audio_prompt_path=str(ref / f"ref_{ln['who']}.wav"), temperature=0.7 if ln["who"] == "clock" else 0.95, norm_loudness=False)
        sf.write(out / f"{ln['id']}_{k}.wav", w.squeeze().numpy(), m.sr)
