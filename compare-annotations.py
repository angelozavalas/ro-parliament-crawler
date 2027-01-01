"""Print the old and new speaker annotations side by side, to check a re-crawl by hand

For each session, print the number of sections in both folders, then each section whose
annotation differs: its position, the old value and the new value.

Usage: python compare-annotations.py before_dir after_dir
       before_dir: the sessions crawled before the parser change
       after_dir: the same sessions re-crawled after it
"""

import glob
import json
import os
import sys


def load(path):
    # load one crawled session from its json file
    with open(path, encoding="utf-8") as f:
        return json.load(f)


before_dir, after_dir = sys.argv[1], sys.argv[2]

# sorted paths, so the sessions always come out in chronological order
before_paths = sorted(glob.glob(os.path.join(before_dir, "*.json")))

for path in before_paths:
    name = os.path.basename(path)
    after_path = os.path.join(after_dir, name)
    if not os.path.exists(after_path):
        print(name, "missing in", after_dir)
        continue

    before_sections = load(path)["sections"]
    after_sections = load(after_path)["sections"]

    # the counts must be the same after the changes, otherwise the sections below are not paired correctly
    print(name, " sections:", len(before_sections), "->", len(after_sections))

    for idx, (before, after) in enumerate(zip(before_sections, after_sections)):
        # a section w/o a speaker has no annotation -> None
        before_annotation = (before.get("speaker") or {}).get("annotation")
        after_annotation = (after.get("speaker") or {}).get("annotation")
        if before_annotation != after_annotation:
            print(f"  {idx} {repr(before_annotation)} -> {repr(after_annotation)}")