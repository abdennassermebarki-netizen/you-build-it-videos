"""frames + captions + sound -> mp4.   finish.py FRAMES_DIR FONT.ttf SOUND.wav OUT.mp4"""
import sys, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
import timing as T
D, FONT, WAV, OUT = sys.argv[1:]; F = sorted(glob.glob(D + "/[0-9]*.png")); F = [f for f in F if ".tmp" not in f]; n = int(T.DUR * T.FPS); assert len(F) == n, f"{len(F)} of {n} frames"
W, H = Image.open(F[0]).size; tall = H > W; cues = []
for who, s, ps in T.LINES:
    ws = T.WORDS[who]
    for i, (w, k, hi) in enumerate(ws): cues.append((s + k * T.SYL, s + ws[i + 1][1] * T.SYL if i + 1 < len(ws) else s + len(ps) * T.SYL + .35, w, hi))
def cap(im, t):
    for a, b, w, hi in cues:
        if a <= t < b:
            u = min(1, (t - a) / .10); sz = round((W * .115 if tall else H * .115) * (.78 + .22 * u * (2 - u))); f = ImageFont.truetype(FONT, sz); d = ImageDraw.Draw(im); p = (W / 2, H * (.72 if tall else .88))
            d.text((p[0], p[1] + sz * .07), w, font=f, anchor="mm", fill="#2a1838", stroke_width=round(sz * .13), stroke_fill="#2a1838"); d.text(p, w, font=f, anchor="mm", fill="#ffd34d" if hi else "#fffaf0", stroke_width=round(sz * .13), stroke_fill="#2a1838")
    return im
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(T.FPS), "-i", "-", "-i", WAV, "-vf", f"scale={720 if tall else 1280}:{1280 if tall else 720}:flags=lanczos,eq=contrast=1.08:brightness=0.03:gamma=1.10:saturation=1.22,vignette=PI/14,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
for i, f in enumerate(F): ff.stdin.write(cap(Image.open(f).convert("RGB"), i / T.FPS).tobytes())
ff.stdin.close(); sys.exit(ff.wait())
