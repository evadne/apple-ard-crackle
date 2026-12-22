#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p .build
chrome=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
"$chrome" --headless --disable-background-networking --disable-sync --disable-extensions \
  --no-first-run --user-data-dir="$PWD/.build/site-check" --no-pdf-header-footer \
  --print-to-pdf="$PWD/figures/Brief.pdf" "file://$PWD/index.html"
