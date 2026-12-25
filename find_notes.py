"""Search crawled sessions for wordings of the note about submitted declarations.
Usage: python find_notes.py data/test-years
"""

import glob
import json
import re
import sys

# wordings of the stenographers' note about declarations submitted in writing
# deliberately wider than NOTE in submitted.py to find variants
pattern = re.compile(r"materialelor depuse|depuse (în scris|la secretariat)|consemnate conform|în scris", re.IGNORECASE)
folder = sys.argv[1] if len(sys.argv) > 1 else "data/test-years" # test sessions provided as param or data/test-years otherwise

session_files = sorted(glob.glob(folder + "/**/*.json", recursive=True))
for path in session_files:
    with open(path, encoding="utf8") as f:
        sections = json.load(f)["sections"] or [] 

    hits = [] # (section position, start of the paragraph) for every match
    for idx, s in enumerate(sections):
        for c in s.get("contents") or []:
            match = pattern.search(c.get("text") or "")
            if match:
                hits.append((idx, c["text"][:140])) # first 140 chars of the paragraph 


    print(path, len(hits))

    for idx, text in hits:
        print(f"  {idx}: {text}")