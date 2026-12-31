import unittest

from check_links import name_words, same_person

def same(a, b):
    return same_person(name_words(a), name_words(b))

class TestSamePerson(unittest.TestCase):

    def test_case_and_order(self):
        # profile names are in capitals, sometimes with surname first
        self.assertTrue(same("Florin Iordache", "Florin IORDACHE"))
        self.assertTrue(same("István Antal", "ANTAL István"))

    def test_cedilla_and_comma_below(self):
        self.assertTrue(same("Ştefan Motreanu", "Ștefan Motreanu"))

    def test_a_and_i_inside_word(self):
        self.assertTrue(same("Simion Silviu Şomâcu", "Simion Silviu ŞOMÎCU"))

    def test_extra_first_names(self):
        self.assertTrue(same("Emil Putin", "Emil-Livius-Nicolae Putin"))

    def test_leftover_marker(self):
        # the crawler left a stray "(" behind in the speaker's name
        self.assertTrue(same("Vida Iuliu (", "Iuliu VIDA"))

    def test_only_a_first_name_in_common(self):
        self.assertFalse(same("Ion Popescu", "Ion Ionescu"))

    def test_diminutive_and_typo_are_left_for_a_person(self):
        # 2 examples from the 1992-1996 legislature: the same MP, but the rule cannot tell
        self.assertFalse(same("Dumitru Bălăeţ", "Mitică BĂLĂEŢ"))
        self.assertFalse(same("Ion Coriniţă", "Ion CORNIŢĂ"))