"""Flag sections that were submitted in writing, not delivered in the chamber.

The stenographers mark them with a note such as "(Următoarele intervenţii şi
declaraţii politice au fost consemnate conform materialelor depuse de deputaţi
...)". Every section after the note is flagged until the live session resumes.
Sections are flagged until the first of the following:
-> a section without speaker
-> the chair speaking
-> the end of the session. 

A segment is the whole run of submitted sections. A section is one block.
"""

import re

# NOTE - pattern of the stenographers' note (for now, it's the exact wording from 2014)
NOTE = re.compile(r"consemnate conform materialelor depuse", re.IGNORECASE)

# HANDOVER - recognizes chair handover notes, from which we learn who chairs after a change
HANDOVER = re.compile(r"conduse de", re.IGNORECASE)

def section_texts(section):
    return [c.get("text") or "" for c in section.get("contents") or []]

def mark_submitted(sections, chairmen):
    # set section['submitted'] on every section, return the segments found
    chair_texts = [chairmen or ""]
    segments = []
    current = None # if None, the current segment is not a 'submitted' segment

    def close(last, reason):
        current["last"] = last # pos of the last 'submitted' section
        current["ended_by"] = reason # why the 'submitted' segment ended
        segments.append(current) 

    for i, section in enumerate(sections):
        texts = section_texts(section)
        speaker = section.get("speaker")

        # name is always a tring (the speaker's full name or "" when there is none)
        if speaker:
            name = speaker.get("full_name") or ""
        else:
            name = ""


        if current is not None:
            if speaker is None:
                close(i - 1, "section without speaker") # close the segment: section without speaker
                current = None
            elif name and any(name in t for t in chair_texts):
                close(i - 1, "chair spoke") # close the segment: chair spoke
                current = None

        section["submitted"] = current is not None

        # handover notes are collected into chair_texts, so that a chair who takes over later is recognized too
        if speaker is None: 
            chair_texts += [t for t in texts if HANDOVER.search(t)]

        # when the stenographers' note is found, open a new segment that starts at the next section
        note = next((t for t in texts if NOTE.search(t)), None)
        if note is not None:
            current = {"note_section": i, "note": note, "first": i + 1}

    # at the end, if a segment is still open: end of session
    if current is not None:
        close(len(sections) - 1, "end of session")

    return segments