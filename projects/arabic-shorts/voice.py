"""VoxCPM2 (Apache-2.0) narrator. python voice.py <reference.wav> <seeds e.g. 1,2,3> <short.json> [line ids]  -> vo/<id>.<seed>.wav. Needs torch, voxcpm and the model folder in $VOX (about 9 GB of memory)."""
import torch, sys, os, json, soundfile as sf
if not hasattr(torch.jit, "script"): torch.jit.script = lambda f, *a, **k: f     # removed in recent torch
from voxcpm import VoxCPM
M = VoxCPM.from_pretrained(os.environ["VOX"], load_denoiser=False, optimize=False); SR = M.tts_model.sample_rate; ref, seeds, js, *only = sys.argv[1:]; os.makedirs("vo", exist_ok=True)
if not os.path.exists(ref):     # the narrator is designed from a description, then reused as the reference for every line
    torch.manual_seed(7); sf.write(ref, M.generate(text="(A confident Arab woman news presenter, native fusha Arabic, dramatic suspenseful tone, energetic pace)ثلاثةُ رجالٍ ضاعوا في الصحراء، يومين وليلتين. مشوا أكثر من ثلاثين كيلومترًا تحت الشمس.", cfg_value=2.0, inference_timesteps=10), SR)
for l in json.load(open(js))["lines"]:
    if "real" in l or (only and l["id"] not in only): continue
    for s in map(int, seeds.split(",")): torch.manual_seed(s*11); sf.write(f"vo/{l['id']}.{s}.wav", M.generate(text=l["text"], reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10), SR); print(l["id"], s, flush=True)
