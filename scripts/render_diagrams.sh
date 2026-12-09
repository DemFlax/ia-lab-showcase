#!/usr/bin/env bash
# Exports the two Mermaid diagrams of the README to PNG and SVG in assets/.
#
#   scripts/render_diagrams.sh
#
# Needs Node.js and a Chrome or Chromium binary. Set CHROME to its path if
# Puppeteer cannot find one, e.g. CHROME=/usr/bin/chromium scripts/render_diagrams.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PUPPETEER="$(mktemp)"
trap 'rm -f "$PUPPETEER"' EXIT
if [ -n "${CHROME:-}" ]; then
  printf '{"executablePath": "%s", "args": ["--no-sandbox"]}\n' "$CHROME" > "$PUPPETEER"
else
  printf '{"args": ["--no-sandbox"]}\n' > "$PUPPETEER"
fi
MMDC=(npx --yes @mermaid-js/mermaid-cli)
[ -z "${MMDC_BIN:-}" ] || MMDC=("$MMDC_BIN")
for NAME in architecture flow; do
  for EXT in png svg; do
    "${MMDC[@]}" -p "$PUPPETEER" -c "$ROOT/assets/src/mermaid.config.json" \
      -i "$ROOT/assets/$NAME.mmd" -o "$ROOT/assets/$NAME.$EXT" -b '#0f172a' -s 3
  done
done
