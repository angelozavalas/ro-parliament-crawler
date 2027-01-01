import unittest
import lxml.html

from framework.core.crawling.speakerinfo import SpeakerInfoParser

def speaker(html):
    # parse one speaker line, given as HTML
    return SpeakerInfoParser().parse(lxml.html.fragment_fromstring(html))


class TestFullName(unittest.TestCase):

    def test_font_tag_ends_inside_the_note(self):
        # the <font> holds 'Domnul/Doamna first_name last_name (', the note is outside it
        # e.g. 1996-05-21 section 111: 'Domnul Ştefan Cazimir ('
        s = speaker("<p><b><font>Domnul Ştefan Cazimir (</font></b><i>din sală</i>):</p>")
        self.assertEqual(s["full_name"], "Ştefan Cazimir")

    def test_plain_speaker_line(self):
        s = speaker("<p><b><font>Domnul Florin Iordache</font></b>:</p>")
        self.assertEqual(s["full_name"], "Florin Iordache")

    def test_role_in_brackets(self):
        # a minister role appears after the name
        s = speaker("<p><b><font>Domnul Florin-Nicolae Jianu</font></b> (ministru delegat pentru turism):</p>")
        self.assertEqual(s["full_name"], "Florin-Nicolae Jianu")

    def test_doamna(self):
        # a woman speaker: 'Doamna' is removed too
        s = speaker("<p><b><font>Doamna Laura Marin</font></b>:</p>")
        self.assertEqual(s["full_name"], "Laura Marin")

    def test_mistyped_domnule(self):
        # made up: check whether 'domnule' instead of 'domnul' is parsed correctly (no sample has it, but the original
        # authors noted this typo as a TODO)
        s = speaker("<p><b><font>Domnule Ion Popescu</font></b>:</p>")
        self.assertEqual(s["full_name"], "Ion Popescu")