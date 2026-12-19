#!/bin/bash
# Smoke test: crawl ONE plenary session of the Chamber of Deputies and show what came out.
# Usage: bash smoke_test.sh 2019-03-04
export PYTHONUTF8=1
DATE=${1:-2019-03-04}
OUT=data/smoke
python crawl-lower-house-sessions.py --date "$DATE" --output-dir "$OUT" --log-level info
python - "$OUT" <<'PY'
import json, sys, glob
files = sorted(glob.glob(sys.argv[1] + "/*.json"))
print(f"\n{len(files)} session file(s) saved")
for f in files:
    d = json.load(open(f, encoding="utf8"))
    secs = d.get("sections", [])
    print(f"\n{f}\n  top-level keys: {list(d)}\n  sections: {len(secs)}")
    if secs:
        print("  first section (truncated):", json.dumps(secs[0], ensure_ascii=False)[:800])
PY
