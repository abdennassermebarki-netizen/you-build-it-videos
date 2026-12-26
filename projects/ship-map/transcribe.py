from faster_whisper import WhisperModel
import json,wave,numpy as np
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=3)
s,_=m.transcribe(np.frombuffer(wave.open("vo16.wav").readframes(10**9),np.int16).astype("float32")/32768,word_timestamps=True,beam_size=5,initial_prompt="Fincantieri, Imabari, Japan Marine United, HD Hyundai, Samsung Heavy, Hanwha Ocean, CSSC, Yangzijiang.")
w=[[x.word.strip(),round(x.start,3),round(x.end,3)] for g in s for x in g.words]
json.dump(w,open("words.json","w"));print(" ".join(f"{a}@{b}-{c}" for a,b,c in w))
