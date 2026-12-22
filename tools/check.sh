#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build/joined
(cd evidence && shasum -a 256 -c SHA256SUMS)
python3 -B replay.py --out .build/joined | cmp - evidence/expected.txt
python3 -B tools/story.py .build/joined | cmp - index.html
for file in evidence/traces/*.json.gz; do
    python3 -B reproducer/check_trace.py "$file"
done
python3 -B tools/check-receiver.py
echo "Evidence, replay, explorer and trace checks passed."
