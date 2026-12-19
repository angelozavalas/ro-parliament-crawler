#!/bin/bash
START_YEAR=$1
END_YEAR=${2:-$(date +%Y)}

years=$(seq $START_YEAR $END_YEAR)
if [ -f .venv/Scripts/activate ]; then
    source .venv/Scripts/activate   # Windows (Git Bash)
else
    source .venv/bin/activate       # Linux / macOS
fi
export PYTHONUTF8=1
for year in $years
do
    python crawl-lower-house-sessions.py --year $year --log-level info --log-file crawl-$year.log
done
deactivate
