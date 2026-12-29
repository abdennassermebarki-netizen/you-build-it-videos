#!/usr/bin/env bash
# Installs the third-party video tools used with this project, pinned to reviewed commits.
# Nothing here is copied into the repository; everything goes in ~/video-tools and ~/.claude/skills.
# Apify is not here: it is a claude.ai connector. Safe to run again.
set -u
V="${VIDEO_TOOLS:-$HOME/video-tools}"; K="$HOME/.claude/skills"; mkdir -p "$V" "$K"; export GIT_LFS_SKIP_SMUDGE=1 GIT_TERMINAL_PROMPT=0
PINS="01-claude-video bradautomates/claude-video 03ceb42f7fa2c4439aca01752118044baabffb8f
03-youtube-mcp ZubeidHendricks/youtube-mcp-server 36142e30de15841139ae9613c568e0bd09aef372
04-notebooklm joeseesun/qiaomu-anything-to-notebooklm cea6ceee8cdcd01a573af5ae75c2d3cffc20650b
05-youtube Jakeschincariol/youtube-agent-skill a2feb2104981a375ffd4f87ee04f4f5344ac43c6
06-instagram Jakeschincariol/instagram-agent-skill d03c56bb598be770c60b201f94237e5d1a4268a6
07-shotcraft Vincentwei1021/video-shotcraft 7c8f06b6720833a48809f2201d8085b78fa4a486
08-openmotion nexu-io/openmotion 7390abc9237e80bf1846d5975f00a532c5c5466c
09-stickman doorlessai/stickman-video-director a51dfdf12ddbdf48eae3a9bed0aaaccbf0b2bb88
10-remotion remotion-dev/skills f5a5c35113cc558a1cadb5c2c1201adbdba368e3
11-ffmpeg kajisho5/ffmpeg-skill a0b5294b21bf27597a87bb6cdf97932bee4f09b7
12-herk nateherkai/herk-edit-kit 10511e5af86fc47756ea89803b397422e2d89284
13-shorts AgriciDaniel/claude-shorts a369fad9d84287edbb8fa3ab515f268e770f683b
14-openmontage OpenMontageInc/OpenMontage cdf36a075870201b164c1d865c00dbf7243c9ac0"
get() { # name repo commit
  [ "$(git -C "$V/$1" rev-parse HEAD 2>/dev/null)" = "$3" ] && return 0
  git init -q "$V/$1" && cd "$V/$1" && { git remote add origin "https://github.com/$2.git" 2>/dev/null || true; } &&
    git config remote.origin.promisor true && git config remote.origin.partialclonefilter blob:limit=2m &&
    git fetch -q --depth 1 --filter=blob:limit=2m origin "$3" && git checkout -q --detach FETCH_HEAD || echo "FAILED download: $1"
}
while read -r n r c; do get "$n" "$r" "$c" & done <<< "$PINS"; wait
link() { # folder holding SKILL.md, optional name; never replaces something that is not our own link
  local d="$K/${2:-$(basename "$1")}"; [ -f "$1/SKILL.md" ] || { echo "FAILED skill: $1"; return; }
  if [ -e "$d" ] && [ ! -L "$d" ]; then echo "kept existing skill: $d"; else ln -sfn "$1" "$d"; fi
}
link "$V/01-claude-video/skills/watch"
link "$V/04-notebooklm" anything-to-notebooklm
for s in "$V"/05-youtube/skills/*/ "$V"/06-instagram/skills/*/ "$V"/10-remotion/skills/*/; do link "${s%/}"; done
link "$V/07-shotcraft" video-shotcraft
link "$V/08-openmotion/skills/openmotion"
link "$V/09-stickman/skills/directing-stickman-videos"
link "$V/11-ffmpeg/skills/ffmpeg-skill"
link "$V/13-shorts" shorts
# 12-herk and 14-openmontage are whole workspaces: open them in ~/video-tools rather than as single skills
run() { local n=$1; shift; "$@" > "$V/$n.log" 2>&1 && echo "ready $n" || echo "FAILED $n (see $V/$n.log)"; }
py() { python3 -m venv "$1/.venv" && "$1/.venv/bin/pip" install -q "${@:2}"; }
yt() { cd "$V/03-youtube-mcp" && npm ci --ignore-scripts --no-audit --no-fund && npm run build; }
sm() { cd "$V/09-stickman/skills/directing-stickman-videos" && npm ci --no-audit --no-fund; }
hk() { cd "$V/12-herk" && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --no-audit --no-fund; }
ff() { cd "$V/11-ffmpeg" && cargo install --locked --path . --root "$V/ffmpeg-bin" && ln -sf "$V/ffmpeg-bin/bin/ffmpeg-skill" /usr/local/bin/ffmpeg-skill; }
sh_() { py "$V/13-shorts" -r "$V/13-shorts/requirements.txt" && cd "$V/13-shorts/remotion" && if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi; }
om() { py "$V/14-openmontage" -r "$V/14-openmontage/requirements.txt" && cd "$V/14-openmontage/remotion-composer" && npm ci --no-audit --no-fund; }
run youtube-mcp yt & run stickman sm & run herk hk & wait
run ffmpeg-skill ff & run openmontage om & wait
run notebooklm py "$V/04-notebooklm" notebooklm-py & run shorts sh_ & wait
