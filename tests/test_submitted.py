"""Offline tests for mark_submitted, on sections shaped like the 2014-06-11 session."""

import unittest
from framework.core.crawling.submitted import mark_submitted

CHAIRMEN = "Lucrările şedinţei au fost conduse de domnul deputat Dan-Ştefan Motreanu."
NOTE_TEXT = ("(Următoarele intervenţii şi declaraţii politice au fost consemnate "
             "conform materialelor depuse de deputaţi.)")

def section(name, text):
    speaker = {"full_name": name} if name else None
    return {"speaker": speaker, "contents": [{"text": text, "annotations": []}]}

class MarkSubmittedTest(unittest.TestCase):

    def test_segment_ends_at_section_without_speaker(self):
        # first section is live (before the note), second one is the stenographers' note, the third one is the first section after the note,
        # the fourth one is still in the same submitted segment, the fifth one is a section with no speaker that closes the segment, the sixth
        # one is live again, after the pause
        sections = [
            section("Dan-Ştefan Motreanu", "Mulţumesc şi eu."),
            section(None, NOTE_TEXT),
            section("Alexandru Nazare", "Declaraţia mea."),
            section("Maria-Andreea Paul", "Altă declaraţie."),
            section(None, "După pauză"),
            section("Viorel Hrebenciuc", "Stimaţi colegi,"),
        ]

        segments = mark_submitted(sections, CHAIRMEN)

        # which sections were submitted in writing
        self.assertEqual([s["submitted"] for s in sections], [False, False, True, True, False, False])
        
        # position of the first section in the segment
        self.assertEqual(segments[0]["first"], 2)

        # position of the last section in the segment
        self.assertEqual(segments[0]["last"], 3)

        # why the segment ended
        self.assertEqual(segments[0]["ended_by"], "section without speaker")

    def test_segment_ends_when_chair_speaks(self):
        sections = [
            section(None, NOTE_TEXT), # stenographers' note -> 'submitted' segment starts
            section("Alexandru Nazare", "Declaraţia mea."), # first section after the note 
            section("Dan-Ştefan Motreanu", "Trecem la ordinea de zi."), # the chair speaks -> segment closes
        ]

        segments = mark_submitted(sections, CHAIRMEN)

        self.assertEqual([s["submitted"] for s in sections], [False, True, False])
        self.assertEqual(segments[0]["ended_by"], "chair spoke")

    def test_segment_until_end_of_session(self):
        # stenographers' note, first section after the note -> 'submitted' segment ends at end of session
        sections = [section(None, NOTE_TEXT), section("Alexandru Nazare", "Declaraţia mea.")]
        
        segments = mark_submitted(sections, CHAIRMEN)
        self.assertEqual(segments[0]["ended_by"], "end of session")
        self.assertEqual(segments[0]["last"], 1)

    def test_no_note_no_flags(self):
        # a session without the note: no section is flagged and no segment is found
        sections = [section("Alexandru Nazare", "Declaraţia mea.")]
        self.assertEqual(mark_submitted(sections, CHAIRMEN), [])
        self.assertFalse(sections[0]["submitted"])

if __name__ == "__main__":
    unittest.main()