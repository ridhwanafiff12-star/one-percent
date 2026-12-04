#!/usr/bin/env bash
# Install the skills and tools used by the app-workflow method into this machine.
# Safe to re-run. Never fails: a missing piece is skipped so a session can still start.
set -u
DEST="${HOME:-/root}/.claude/skills"
TMP="$(mktemp -d)"
mkdir -p "$DEST"
get() { git clone -q --depth 1 "https://github.com/$1.git" "$TMP/$2" 2>/dev/null; }
get obra/superpowers sp && cp -r "$TMP"/sp/skills/* "$DEST"/
get anthropics/skills an && cp -r "$TMP"/an/skills/frontend-design "$TMP"/an/skills/webapp-testing "$DEST"/
get trailofbits/skills tob && cp -r "$TMP"/tob/plugins/differential-review/skills/differential-review \
  "$TMP"/tob/plugins/static-analysis/skills/semgrep "$TMP"/tob/plugins/static-analysis/skills/sarif-parsing "$DEST"/
get mattpocock/skills mp && cp -r "$TMP"/mp/skills/productivity/grill-me "$TMP"/mp/skills/productivity/grilling "$DEST"/
get remotion-dev/skills rm && for s in best-practices create markup captions render elements docs license; do
  cp -r "$TMP"/rm/skills/remotion-$s "$DEST"/; done
get heygen-com/hyperframes hf && cp -r "$TMP"/hf/skills/* "$DEST"/
get kaomei/stickman-video-director sm && cp -r "$TMP"/sm/skills/directing-stickman-videos "$DEST"/ \
  && (cd "$DEST"/directing-stickman-videos && npm ci -s --no-audit --no-fund >/dev/null 2>&1)
for r in video-talkcraft anything2explainer video-shotcraft; do
  get Vincentwei1021/$r $r && rm -rf "$TMP"/$r/.git && cp -r "$TMP"/$r "$DEST"/; done
get mromidev/claude-animated-shorts cas && rm -rf "$TMP"/cas/.git && cp -r "$TMP"/cas "$DEST"/cartoon-3d-short
pip install -q 'edge-tts==7.2.8' numpy pillow scipy soundfile pypinyin sherpa-onnx requests python-dotenv faster-whisper >/dev/null 2>&1
get ridhwanafiff12-star/one-percent op && cp -r "$TMP"/op/.claude/skills/app-workflow "$DEST"/
command -v hyperframes >/dev/null || npm i -g -s hyperframes@0.10.15 >/dev/null 2>&1
command -v semgrep >/dev/null || pip install -q semgrep >/dev/null 2>&1
if ! command -v gitleaks >/dev/null; then
  curl -fsSL https://github.com/gitleaks/gitleaks/releases/download/v8.21.2/gitleaks_8.21.2_linux_x64.tar.gz \
    | tar xz -C /usr/local/bin gitleaks 2>/dev/null
fi
rm -rf "$TMP"
exit 0
