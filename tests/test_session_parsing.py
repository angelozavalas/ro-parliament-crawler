"""Tests for the transcript section parser"""
import unittest
from lxml import html
from framework.core.crawling.session import SessionContentParser

END_MARK = "Şedinţa s-a încheiat la ora 19,00."

# Example of a block that starts with a speaker line, as on cdep.ro
WITH_SPEAKER = """<table><tr><td>
<p><b><font color="#0000FF">Domnul Florin Iordache</font></b>:</p>
<p>Bună ziua, stimaţi colegi.</p>
<p>Vă rog să luaţi loc.</p>
</td></tr></table>"""

# Example of a block that starts with a note, not a speaker line
WITHOUT_SPEAKER = """<table><tr><td>
<p>În continuare, lucrările şedinţei au fost conduse de domnul X.</p>
<p>Al doilea paragraf.</p>
</td></tr></table>"""

def parse(fragment):
    # parse one HTML block and return the single section it produces
    element = html.fromstring(fragment) # turn the text into an HTML elem (same kind the crawler gets from cdep.ro)
    return SessionContentParser().parse_contents([element], END_MARK)[0]

def speaker_block(name):
    # a block with a speaker line for the given name and one paragraph
    return ('<table><tr><td><p><b><font color="#0000FF">' + name +
            '</font></b>:</p><p>Text.</p></td></tr></table>')
class SectionParsingTest(unittest.TestCase):
    def test_speaker_line_is_not_content(self):
        section = parse(WITH_SPEAKER)
        self.assertEqual(section['speaker']['full_name'], "Florin Iordache")
        texts = [c['text'] for c in section['contents']]
        self.assertEqual(texts, ["Bună ziua, stimaţi colegi.", "Vă rog să luaţi loc."])

    def test_first_paragraph_kept_without_speaker(self):
        section = parse(WITHOUT_SPEAKER)
        self.assertIsNone(section['speaker'])
        self.assertEqual(len(section['contents']), 2)
        self.assertTrue(section['contents'][0]['text'].startswith("În continuare"))

    def test_end_mark_only_block_is_dropped(self):
        # builds a block containing only the end line and checks that no section comes out of it
        block = "<table><tr><td><p>" + END_MARK + "</p></td></tr></table>"
        sections = SessionContentParser().parse_contents(
            [html.fromstring(block)], END_MARK)
        self.assertEqual(sections, [])

class SpeakerSexTest(unittest.TestCase):

    def test_domnul_is_male(self):
        self.assertEqual(parse(speaker_block("Domnul Ion Popescu"))['speaker']['sex'], 'M')

    def test_doamna_is_female(self):
        self.assertEqual(parse(speaker_block("Doamna Ana Petrescu"))['speaker']['sex'], 'F')

    def test_unknown_prefix_is_none(self):
        self.assertIsNone(parse(speaker_block("Președintele"))['speaker']['sex'])
        self.assertIsNone(parse(speaker_block("Ion Popescu"))['speaker']['sex'])


if __name__ == "__main__":
    unittest.main()