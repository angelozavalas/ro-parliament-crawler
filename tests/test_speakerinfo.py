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
        s = speaker("<p><b><a><font>Domnul Ştefan Cazimir (</font></a></b><i>din sală</i><b>):</b></p>")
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


class TestAnnotation(unittest.TestCase):

    def test_i_tag_holds_only_the_bracket(self):
        # the <i> inside the <font> holds only ' (', the note appears in plain text after it
        # e.g. 1996-05-21 section 306: 'Domnul Vida Iuliu (din sală):'
        s = speaker("<p><b><a><font>Domnul Vida Iuliu<i> (</i></font></a></b>din sală<b>): </b></p>")
        self.assertEqual(s["annotation"], "din sală")

    def test_no_i_tag_element(self):
        # the note appears in plain text, with no <i>
        # e.g. 1996-05-21 section 254: 'Domnul Ion Coriniţă (din bancă):'
        s = speaker("<p><b><a><font>Domnul Ion Coriniţă </font></a></b>(din bancă)<b>:</b></p>")
        self.assertEqual(s["annotation"], "din bancă")

    def test_brackets_and_colon_in_i_tag(self):
        # the <i> holds the note with its brackets and the colon, only the note is kept
        s = speaker("<p><b><font>Domnul Gheorghe Cristea</font></b><i>(din bancă):</i></p>")
        self.assertEqual(s["annotation"], "din bancă")

    def test_government_role(self):
        # a government role in brackets is considered an annotation too
        s = speaker("<p><b><font>Doamna Vasilica-Viorica Dăncilă</font></b> <i>(prim-ministrul Guvernului României)</i>:</p>")
        self.assertEqual(s["annotation"], "prim-ministrul Guvernului României")

    def test_no_annotation(self):
        # no brackets on the speaker line, so there's no annotation
        s = speaker("<p><b><font>Domnul Florin Iordache</font></b>:</p>")
        self.assertEqual(s["annotation"], None)