"""Crawl one mid-year session per year and report what was saved
-> Usage: python sample_years.py 1996 2004 2010 2014
"""

import glob
import os
import shutil
import subprocess
import sys
import json

from framework.core.crawling.utils import SessionUrlsCrawler

def crawl_mid_year(year):
    # crawl mid-year sitting day; return (date, saved file or None)
    days = SessionUrlsCrawler().crawl(year)
    if not days:
        return None, None

    day = days[len(days) // 2][0]
    date = day.strftime("%Y-%m-%d") # for the crawler and file names
    date_ro = day.strftime("%d.%m.%Y") # for display only

    folder = os.path.join("data", "test-years", str(year))
    shutil.rmtree(folder, ignore_errors=True)
    print(f"{year}: crawling {date_ro} ({len(days)} sitting days in the calendar)")
    subprocess.run([sys.executable, "crawl-lower-house-sessions.py", 
                    "--date", date, "--output-dir", folder, "--log-level", "error"])
    files = sorted(glob.glob(os.path.join(folder, "*.json")))

    if not files:
        return date, None
    os.makedirs(os.path.join("data", "sample"), exist_ok=True)
    shutil.copy(files[0], os.path.join("data", "sample"))
    return date, files[0]

def summarise(path):
    # return the values for one row in the report table
    with open(path, encoding="utf8") as f:
        session = json.load(f)
    sections = session.get("sections") or []
    speakers = [s["speaker"] for s in sections if s.get("speaker")]

    formats = {}
    for sp in speakers:
        text = (sp.get("text") or "").strip()
        words = text.split()
        if words:
            pattern = words[0] + " X"
        else:
            pattern = "empty"
        if text.endswith(":"):
            pattern += ":"

        formats[pattern] = formats.get(pattern, 0) + 1

    with_profile = sum(1 for sp in speakers if sp.get("profile_url"))
    handovers = 0
    for s in sections:
        for c in s.get("contents") or []:
            if "conduse de" in (c.get("text") or ""):
                handovers += 1

    problems = []
    empty = sum(1 for s in sections if not s.get("contents")) # nr of sections without content
    if empty:
        problems.append(f"{empty} empty sections")
    no_sex = sum(1 for sp in speakers if sp.get("sex") is None) # nr of speakers with sex == None
    if no_sex:
        problems.append(f"{no_sex} speakers with sex None")

    return {
        "session_id": session.get("session_id"),
        "sections": len(sections),
        "sections_without_speaker": len(sections) - len(speakers),
        "formats": ", ".join(f'"{k}" {v}' for k, v in formats.items()),
        "profile_share": f"{with_profile / len(speakers):.0%}" if speakers else "-",
        "handovers": f"yes ({handovers})" if handovers else "no",
        "problems": "; ".join(problems) or "none",
    }

def print_table(rows):
    print("\n| Year | Date | Session id | Sections | Sections without speaker"
          "| Speaker line format | Share with profile_url "
          "| Chair-handover notes found? | Problems |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for year, date, r in rows:
        if r is None:
            print(f"| {year} | {date or '-'} | - | - | - | - | - | - | crawler saved nothing |")
        else:
            print(f"| {year} | {date} | {r['session_id']} | {r['sections']} "
                  f"| {r['sections_without_speaker']} | {r['formats']} | {r['profile_share']} "
                  f"| {r['handovers']} | {r['problems']} |")


if __name__ == "__main__":
    years = [int(y) for y in sys.argv[1:]] or [2004, 2010, 2014]
    rows = []
    for year in years:
        date, path = crawl_mid_year(year)
        rows.append((year, date, summarise(path) if path else None))
    print_table(rows)