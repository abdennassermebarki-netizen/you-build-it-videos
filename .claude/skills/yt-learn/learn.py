#!/usr/bin/env python3
"""learn.py: compare our videos fairly. Reads .claude/youtube/numbers.json; see SKILL.md for the rules."""
import json, sys
from datetime import datetime
from pathlib import Path
from statistics import median

MIN_VIEWS, MIN_GAP = 100, 25
WINDOWS = {"one day": (12, 60), "one week": (144, 240)}
when = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "youtube" / "numbers.json"
videos = json.loads(path.read_text())["videos"]
rows = []
for v in videos:
    for platform, post in v["posts"].items():
        for r in post["readings"]:
            age = (when(r["at"]) - when(post["published"])).total_seconds() / 3600
            assert age >= 0, f'{v["name"]} on {platform}: read before it was posted'
            rows.append({**r, "video": v, "platform": platform, "age": age})

def pct(a, b): return 100 * a / b if b else 0

print("LATEST NUMBERS")
for platform in sorted({r["platform"] for r in rows}):
    print(f"\n{platform}")
    latest = {}
    for r in rows:
        if r["platform"] == platform and (r["video"]["name"] not in latest or r["age"] > latest[r["video"]["name"]]["age"]): latest[r["video"]["name"]] = r
    for r in sorted(latest.values(), key=lambda r: -r["views"]):
        extra = f', watched {r["watch"]:.0f} of {r["video"]["seconds"]:.0f} s ({pct(r["watch"], r["video"]["seconds"]):.0f}%)' if "watch" in r else ""
        small = "  [too few views to judge]" if r["views"] < MIN_VIEWS else ""
        print(f'  {r["video"]["name"]:<16} {r["views"]:>7} views, {pct(r["likes"], r["views"]):.1f}% liked, {r["comments"]} comments{extra}, after {r["age"]:.0f} h{small}')

print("\nFAIR COMPARISONS")
found = 0
for platform in sorted({r["platform"] for r in rows}):
    for label, (lo, hi) in WINDOWS.items():
        pool, mid = {}, 24 if label == "one day" else 168
        for r in rows:
            if r["platform"] != platform or not lo <= r["age"] <= hi: continue
            n = r["video"]["name"]
            if n not in pool or abs(r["age"] - mid) < abs(pool[n]["age"] - mid): pool[n] = r
        pool = [r for r in pool.values() if r["views"] >= MIN_VIEWS]
        if len(pool) < 2: continue
        base = median(r["views"] for r in pool)
        print(f"\n{platform}, after about {label} (middle: {base:.0f} views)")
        for r in sorted(pool, key=lambda r: -r["views"]): print(f'  {r["video"]["name"]:<16} {r["views"]:>7} views  {pct(r["views"] - base, base):+.0f}%')
        for key in ("type", "music"):
            groups = {}
            for r in pool: groups.setdefault(str(r["video"][key]), []).append(r["views"])
            ranked = sorted(((median(x), len(x), g) for g, x in groups.items() if len(x) >= 2), reverse=True)
            if len(ranked) < 2: continue
            best, worst = ranked[0], ranked[-1]
            gap = pct(best[0] - worst[0], worst[0])
            if gap < MIN_GAP: print(f"  {key}: no clear winner yet"); continue
            found += 1
            print(f'  {key}: {best[2]} beats {worst[2]} by {gap:.0f}% ({"strong" if min(best[1], worst[1]) >= 4 else "a hint"}: {best[1]} against {worst[1]} videos)')
if not found: print("\nNo type has won yet: each side needs at least 2 videos of the same age on the same platform.")
