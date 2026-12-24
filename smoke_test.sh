#!/bin/bash
# Smoke test: crawl ONE plenary session of the Chamber of Deputies and show what came out.
# Usage: bash smoke_test.sh 2019-03-04
export PYTHONUTF8=1
DATE=${1:-2019-03-04}
OUT=data/smoke
rm -rf "$OUT" # always start from a clean folder
python -m unittest -q tests.test_session_parsing || exit 1 # if the tests fail, stop the script here
python crawl-lower-house-sessions.py --date "$DATE" --output-dir "$OUT" --log-level info
echo
python check_sessions.py "$OUT"
