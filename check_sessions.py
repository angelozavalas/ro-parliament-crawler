"""Check crawled session files
-> Exit with status 1 if any check fails
-> Usage: python check_sessions.py data/smoke [more folders or .json files] 
"""

import json
import os 
import glob
import sys

def session_files(paths):
    # yield every .json file: folders are expanded, files are kept
    for path in paths:
        if os.path.isdir(path):
            yield from sorted(glob.glob(os.path.join(path, "*.json")))
        else:
            yield path

def check_file(path):
    # print counts for one session, return False if a section is empty
    with open(path, encoding="utf8") as f:
        sections = json.load(f).get("sections") or []

    empty = []
    null_speaker = 0
    paragraphs = 0
    sexes = {}

    for idx, s in enumerate(sections):
        contents = s.get("contents") or []
        paragraphs += len(contents) # increment nr of paragraphs
        if not contents:
            empty.append(idx) # add the empty section position
        if s.get("speaker"):
            sex = s["speaker"].get("sex")
            sexes[sex] = sexes.get(sex, 0) + 1 # take the sex of the speaker
        else:
            null_speaker += 1

    name = os.path.basename(path)

    print(f"{name}: {len(sections)} sections, {null_speaker} without speaker, "
          f"{paragraphs} paragraphs, sex {sexes}")
    
    if empty:
        print(" ATTENTION: sections with empty contents at positions", empty)
        return False
    return True

def main(paths):
    files = list(session_files(paths)) # collect session files and turn them into a list of .json files
    if not files:
        print("No session files found in", paths)
        return 1
    results = [check_file(path) for path in files] # check if empty sections found
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))