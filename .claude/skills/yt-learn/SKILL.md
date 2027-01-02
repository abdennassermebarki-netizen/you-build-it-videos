---
name: yt-learn
description: Keep a scoreboard of the channel's own videos on YouTube, TikTok and Instagram, and say which type of video is winning and what to make next. Use for "how are my videos doing", "which video is best", "what should I make next", the weekly report, or "does no music work better".
---

# Learn from our own numbers

1. Read the numbers (free, read only): Buffer `list_posts` with `status: ["sent"]` and `includeMetrics: true` for YouTube and TikTok; Uplika `get_insights` for Instagram. Use fitness videos only.
2. Add one reading per video and platform to `.claude/youtube/numbers.json`. Never edit or guess an old reading. A number the platform doesn't give is left out, not written as 0. `at` is the time the platform measured it.
3. Run `python3 .claude/skills/yt-learn/learn.py`.
4. Tell the owner in plain words: the best video, the weakest video, what we know, what we don't know yet, and one suggestion. Changing the plan or posting anything is the owner's decision.

Rules, adapted from the learning engine of github.com/darkzOGx/youtube-automation-agent (commit 81e0d54, MIT, see LICENSE):
- Compare videos only on the same platform and at the same age (about one day, or about one week).
- Under 100 views is too little to judge.
- A type wins only when each side has at least 2 videos and the gap is at least 25%. With 4 or more on each side it is strong; before that it is a hint.
- Average watch time shows how much people watched, not the second they left. For the exact second, ask for the retention chart from YouTube Studio and use yt-retention.

The rest of that program (its own video maker, dashboard and automatic posting) is not installed: its setup switches automatic posting on, and here the owner watches every video first.
