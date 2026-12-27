#!/usr/bin/env bash
# Installs voice-check and earshot into ~/.cache/voice-check (about 26 s on a cloud session, plus model downloads on first use).
set -euo pipefail
D="$HOME/.cache/voice-check"; REV=613c86743cc912c1dbbbf7a8c54ac472184b5b05
[ -x "$D/bin/python" ] || uv venv -q -p 3.11 "$D"
uv pip install -q --no-sources --python "$D/bin/python" numpy "torch>=2.6" transformers "earshot[listen] @ git+https://github.com/Leonxlnx/earshot@$REV"
echo "ready: $D/bin/python, $D/bin/earshot"
