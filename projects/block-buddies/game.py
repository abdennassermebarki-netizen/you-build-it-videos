"""Graphics of the "Guess the word!" game: the puzzle card that always stays on screen, the guesses with a cross or a tick, and the last question for the viewer.
lesson_finish.py calls overlay() for a story that has GAME. Emoji pictures in game01/pic: Noto Emoji, Apache 2.0."""
import os, math
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = {}
def pic(n, s):
    s = max(2, round(s))
    if (n, s) not in CACHE: CACHE[n, s] = Image.open(f"{HERE}/game01/pic/{n}.png").convert("RGBA").resize((s, s), Image.LANCZOS)
    return CACHE[n, s]
def mark(n, s, ink):
    """the tick or the cross as a sticker: white edge, dark line around it, so that it stands out on any background"""
    s = max(8, round(s)); key = ("mark", n, s)
    if key not in CACHE:
        p = round(s * .2); im = Image.new("RGBA", (s + 2 * p, s + 2 * p)); a = Image.new("L", im.size); a.paste(pic(n, s).getchannel("A"), (p, p))
        for r, c in ((.17, ink), (.10, "#ffffff")): im.paste(Image.new("RGBA", im.size, c), (0, 0), a.filter(ImageFilter.MaxFilter(2 * max(1, round(s * r)) + 1)))
        im.alpha_composite(pic(n, s), (p, p)); CACHE[key] = im
    return CACHE[key]
def card(G, what):
    """the puzzle on white paper, drawn once"""
    if what in CACHE: return CACHE[what]
    w, h = 800, 400; im = Image.new("RGBA", (w + 24, h + 24)); d = ImageDraw.Draw(im); f = G["font"]; ink = G["DARK"]
    d.rounded_rectangle((0, 0, w + 23, h + 23), 54, fill=ink); d.rounded_rectangle((12, 12, w + 11, h + 11), 44, fill="#ffffff"); cx, cy = w / 2 + 12, h / 2 + 12
    if what[0] == "=":
        L = what[1:].split("/"); z = 185 if len(L) == 1 else 150; gap = 158 if len(L) == 2 else 112
        for i, s in enumerate(L):
            y = cy + (i - (len(L) - 1) / 2) * gap
            if s == "_": d.rounded_rectangle((cx - 250, y - 8, cx + 250, y + 8), 8, fill=ink)
            else: d.text((cx, y), s, font=f(z), anchor="mm", fill=ink)
        if len(L) == 2: d.rounded_rectangle((cx - 230, cy - 7, cx + 230, cy + 7), 7, fill=G["PINK"])
    else:
        a, b = what.split(" + "); [im.alpha_composite(pic(n, 285), (round(cx + x - 142), round(cy - 142))) for n, x in ((a, -220), (b, 220))]; d.text((cx, cy - 6), "+", font=f(190), anchor="mm", fill=G["PINK"])
    CACHE[what] = im; return im
def paste(im, o, x, y, k=1.):
    if k != 1: o = o.resize((max(2, round(o.width * k)), max(2, round(o.height * k))), Image.LANCZOS)
    im.paste(o, (round(x - o.width / 2), round(y - o.height / 2)), o)
def guess(im, d, G, kind, s, k):
    if kind == "-": G["words"](d, 540, 420, s, 130, k); return
    z = 118; f = G["font"]; w = f(z).getlength(s); z *= min(1, 800 / w); w = min(w, 800); G["words"](d, 540 - 62, 420, f"*{s}*" if kind == "v" else s, z, k); paste(im, mark("check-mark-button" if kind == "v" else "cross-mark", 104 * k, G["DARK"]), 540 + w / 2 + 24, 420)
def overlay(im, t, T, G):
    d = ImageDraw.Draw(im); ease = G["ease"]; i, (a, b, right, what) = [(i, g) for i, g in enumerate(T.GAME) if g[0] <= t + 1e-6][-1]
    G["pill"](d, 54, 118, [("GUESS THE WORD!", G["YEL"], G["DARK"]), (f"{i + 1}/{len(T.GAME)}", G["CREAM"], G["DARK"])], 50)
    k = ease((t - a) / .24) if i else 1.; hit = math.exp(-7 * (t - right)) * .10 if right and t >= right else 0; end = t >= T.END; paste(im, card(G, what), 540, 1430, (.6 + .4 * k) * (1 + hit + (.015 * math.sin(t * 5) if end else 0)))
    for q, (n, who, s, _, _, c, _) in enumerate(T.LINES):
        cs, sg = [x.strip() for x in c.split("/")], T.M[n]["segs"]; last = T.LINES[q + 1][2] - .04 if q + 1 < len(T.LINES) else 1e9
        for j, (x, (u, w)) in enumerate(zip(cs, sg)):
            x = x.lstrip("-xv ") if c[0:1] in "-xv" and j == 0 else x; e = s + sg[j + 1][0] - .03 if j + 1 < len(sg) else min(s + w + .75, last, b)
            if x and not end and s + u - .03 <= t < e: guess(im, d, G, c[0], x, .7 + .3 * ease((t - s - u + .03) / .16))
    if end:
        k = .6 + .4 * ease((t - T.END) / .22); G["words"](d, 540, 375, "WRITE YOUR|*ANSWER!*", 138, k); [paste(im, pic("backhand-index-pointing-down", 130), x, 1745 + 14 * math.sin(t * 8)) for x in (300, 540, 780)]
    return im
