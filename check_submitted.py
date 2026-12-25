import glob
import json
import sys

folder = sys.argv[1] if len(sys.argv) > 1 else "data/test-submitted"
for path in sorted(glob.glob(folder + "/*.json")):
    d = json.load(open(path, encoding="utf8"))
    flags = [s.get("submitted") for s in d["sections"]]
    print(path)

    # show the session-level summary (where each segment starts, where it ends and why)
    print(" segments:", json.dumps(d.get("submitted"), ensure_ascii=False)[:300])

    # count the sections marked as True (submitted)
    print(" submitted sections:", sum(1 for f in flags if f), "of", len(flags))