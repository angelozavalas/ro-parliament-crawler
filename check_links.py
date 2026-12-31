"""Check that the speakers' profile links in session files lead to the right MP.
Usage: python check_links.py SESSIONS_DIR PAGES_DIR OUTPUT_CSV

For every speaker with a profile_url, the (idm, leg) in the link is inspected:
the profile must exist and its name must be the speaker's name. IDs come first,
names second. Names are compared as sets of words without diacritics, case or
hyphens, and with "î" and "â" inside words treated as the same letter.

OUTPUT_CSV has one row for each name a session uses for a linked profile (with its
status and the profile's idv = the person ID across legislatures) and one per speaker
without a profile link, with their speaker line (e.g. ministru).
"""

import csv
import glob
import json
import os 
import re
import sys
import unicodedata
from urllib.parse import parse_qs, urlparse

import requests

from framework.core.crawling.affiliations import parse_person
from framework.core.crawling.pages import get_page

def name_words(name):
    # a name as a set of lowercase words, without diacritics and without a leftover "(..." marker
    # 'Dan-Ştefan Motreanu' -> {'dan', 'stefan', 'motreanu'}

    # remove a leftover marker: everything from "(" to the end
    name = re.sub(r"\s*\(.*$", "", name or "") # zero or more spaces, open bracket, any char until the end of the line

    # the 1993 spelling reform turned "î" into "â" inside words, so old and new transcripts spell
    # names both ways (e.g. Şomâcu / ŞOMÎCU)
    name = unicodedata.normalize("NFC", name) # one char per letter, so the regex sees every "î/Î"
    name = re.sub(r"\B[îÎ]\B", "â", name) # replace only î/Î inside a word (letters on both sides)

    base_chars = []
    for c in unicodedata.normalize("NFKD", name):
        if not unicodedata.combining(c): # keep the chars that aren't combining marks (drop the cedillas, breves etc.)
            base_chars.append(c)

    folded = "".join(base_chars) # text in a single, simplified form, used only for comparing names
    return {w for w in re.split(r"[\s\-.]+", folded.casefold()) if w}

def same_person(name_a, name_b):
    # compare the name in the transcript with the name on the profile: one name's
    # set of words must contain the other's and they share at least two words   
    return len(name_a & name_b) >= 2 and (name_a.issubset(name_b) or name_b.issubset(name_a))

def profile_ids(url):
    # extract idm and leg values from the profile link
    query = parse_qs(urlparse(url).query)
    idm, leg = query.get("idm", [None])[0], query.get("leg", [None])[0]
    return idm, leg

def get_speaker_line(stored, line):
    # of two speaker lines for the same person, get the one that gives their role in brackets
    return line if "(" in line and "(" not in stored else stored
 
def group_unlinked(unlinked_speakers):
    # one entry per (session, name): nr of turns and the speaker line that gives the unlinked speaker role
    unlinked_counts = {}
    for session, name, line in unlinked_speakers:
        entry = unlinked_counts.setdefault((session, name), {"turns": 0, "line": line})
        entry["turns"] += 1
        entry["line"] = get_speaker_line(entry["line"], line) # the stored speaker line is compared with each subsequent speaker line
                                                              # the one with the speaker role is kept 
    return unlinked_counts

def main(sessions_dir, pages_dir, output_csv):
    turns = [] # every speaker turn with a profile link: (session file, idm, leg, name in the transcript, link)
    unlinked_turns = {} # per session: nr of turns by speakers without a profile link (non-MPs, e.g. ministers)
    unlinked_speakers = []

    for path in sorted(glob.glob(os.path.join(sessions_dir, "*.json"))):
        session_file = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            session = json.load(f) # load the session's json file

        unlinked_turns[session_file] = 0
        for section in session.get("sections", []):
            speaker = section.get("speaker") or {}
            if speaker.get("profile_url"):
                idm, leg = profile_ids(speaker["profile_url"])
                turns.append((session_file, idm, leg, speaker.get("full_name") or "", speaker["profile_url"]))
            elif speaker:
                unlinked_turns[session_file] += 1 # nr of sections with a speaker but no link
                unlinked_speakers.append((session_file, speaker.get("full_name") or "", speaker.get("text") or ""))

    # each distinct profile once: (idm, leg) -> the (name, idv) on the profile, or (None, None) if it can not be read
    profiles = {}
    for _, idm, leg, _, url in turns:
        if (idm, leg) not in profiles:
            try:
                page = get_page(url, os.path.join(pages_dir, f"idm{idm}-leg{leg}.html"))
                person = parse_person(page)
                profiles[(idm, leg)] = (person["full_name"], person["idv"]) # the name and the person ID (idv) on the profile
            except requests.exceptions.RequestException as e: 
                print(f"Request error for idm {idm} leg {leg}:", e)
                profiles[(idm, leg)] = (None, None) # report as "no profile" when encountering request error

    # count the number of turns an MP has in a session (one row per MP/name a session uses for a profile)
    counts = {}
    for session, idm, leg, name, _ in turns:
        counts[(session, idm, leg, name)] = counts.get((session, idm, leg, name), 0) + 1

    # one row per name used for a linked profile
    session_reports = []
    for (session, idm, leg, name), ctr in counts.items():
        profile_name, idv = profiles[(idm, leg)]
        if profile_name is None:
            status = "no profile"
        elif same_person(name_words(name), name_words(profile_name)):
            status = "match"
        else:
            status = "name differs"

        session_reports.append({
            "session": session,
            "idm": idm,
            "leg": leg,
            "idv": idv or "", # the MPs ID across legislatures, from the profile
            "transcript_name": name, # MP name used in the current session
            "profile_name": profile_name or "", # MP profile name or "" if profile page doesn't exist
            "status": status,
            "turns": ctr,
            "speaker_line": "",
        })

    # add an entry for each speaker without a profile link, one row per speaker and session
    for (session, name), entry in group_unlinked(unlinked_speakers).items():
        session_reports.append({"session": session, "idm": "", "leg": "", "idv": "", "transcript_name": name,
                                "profile_name": "", "status": "no profile link", "turns": entry["turns"],
                                "speaker_line": entry["line"]})

    # all linked and unlinked speaker entries are added to the CSV file
    with open(output_csv, "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(session_reports[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(session_reports) # the csv contains all the speakers in the samples, the 'status' column says which need checking 

    # one summary line per session, for the linked speakers
    for session in sorted({sr["session"] for sr in session_reports}): # session file names start with the date -> chronological order
        session_rows = [sr for sr in session_reports if sr["session"] == session and sr["status"] != "no profile link"]
        profile_matched = [sr for sr in session_rows if sr["status"] == "match"]
        print(f"{session}: {len(profile_matched)}/{len(session_rows)} speaker names match, "
              f"{sum(r['turns'] for r in profile_matched)}/{sum(r['turns'] for r in session_rows)} turn(s), "
              f"{unlinked_turns[session]} turns by speakers without a profile link")

    # every case that needs checking: name that differs between transcript and profile, unreadable profile page, speaker without profile 
    for sr in session_reports:
        if sr["status"] == "match":
            continue

        if sr["status"] == "no profile link":
            # speakers with no profile: the speaker line tells us who they are (e.g. a minister)
            print(f" no profile link: {sr['session']}: '{sr['speaker_line']}' ({sr['turns']} turn(s))")
        else:
            # a profile name that differs from the transcript name or a profile page that can't be read
            print(f" {sr['status']}: {sr['session']}, idm {sr['idm']}, leg {sr['leg']}: "
                  f"'{sr['transcript_name']}' / '{sr['profile_name']}' ({sr['turns']} turn(s))")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])