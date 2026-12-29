#!/usr/bin/env bash
# Downloads the video tools that are too large, or have no licence file, to copy into this repository.
# Each is pinned to the commit that was looked at when it was added. Usage: install.sh [shotcraft|stickman|remotion|openmontage|herk|all]
set -euo pipefail
SKILLS="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; TOOLS="${CREATOR_TOOLS_DIR:-$HOME/creator-tools}"
mkdir -p "$SKILLS" "$TOOLS"
get() { # repo commit folder
  local d="$TOOLS/$3"
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null || true)" = "$2" ]; then echo "$3: already here"; return; fi
  if [ -e "$d" ]; then echo "$3: $d exists at another version; move it away first" >&2; return 1; fi
  git init -q "$d"; git -C "$d" remote add origin "https://github.com/$1"
  git -C "$d" fetch -q --depth 1 origin "$2"; git -C "$d" checkout -q FETCH_HEAD; echo "$3: downloaded"
}
link() { # source name
  if [ -e "$SKILLS/$2" ]; then echo "skill $2: already there, left alone"; else ln -s "$1" "$SKILLS/$2"; echo "skill $2: added"; fi
}
one() { case "$1" in
  shotcraft) get Vincentwei1021/video-shotcraft 7c8f06b6720833a48809f2201d8085b78fa4a486 shotcraft; link "$TOOLS/shotcraft" video-shotcraft;;
  stickman) get doorlessai/stickman-video-director a51dfdf12ddbdf48eae3a9bed0aaaccbf0b2bb88 stickman; link "$TOOLS/stickman/skills/directing-stickman-videos" directing-stickman-videos;;
  remotion) get remotion-dev/skills f5a5c35113cc558a1cadb5c2c1201adbdba368e3 remotion; link "$TOOLS/remotion/skills/remotion-best-practices" remotion-best-practices;;
  openmontage) get OpenMontageInc/OpenMontage cdf36a075870201b164c1d865c00dbf7243c9ac0 openmontage;;
  herk) get nateherkai/herk-edit-kit 10511e5af86fc47756ea89803b397422e2d89284 herk;;
  *) echo "unknown tool: $1" >&2; exit 2;; esac; }
if [ "${1:-all}" = all ]; then for t in shotcraft stickman remotion openmontage herk; do one "$t"; done; else for t in "$@"; do one "$t"; done; fi
