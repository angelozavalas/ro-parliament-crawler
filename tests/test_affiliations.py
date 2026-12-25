import unittest
from framework.core.crawling.affiliations import month_iso, parse_period, parse_affiliations

PONTA = """<html><body>
<div class="mp-info-box2025"><h4>Formaţiunea politică:</h4>
<p><table><tr><td><img src="/aleg/psd2016.jpg"></td><td><a href="/x?idp=40&leg=2016">Partidul Social Democrat</a> - până în  sep. 2017</td></tr></table></p></div>
<div class="mp-info-box2025"><h4>Grupul parlamentar:</h4>
<p><table>
<tr><td><a href="/x?idg=1&leg=2016">Grupul parlamentar al Partidului Social Democrat</a> - membru până în  sep. 2017</td></tr>
<tr><td><a href="/x?idg=0&leg=2016">Deputaţi neafiliaţi</a> - membru din  sep. 2017 - membru până în  mai 2019</td><td><img src="/img/spacer.gif"></td><td>Reprezentant în Comitetul liderilor grupurilor parlamentare</td></tr>
<tr><td><a href="/x?idg=8&leg=2016">Grupul parlamentar PRO România</a> - membru din  mai 2019</td><td><img src="/img/spacer.gif"></td><td>Lider</td></tr>
</table></p></div>
<div class="mp-info-box2025"><h4>Comisii permanente</h4>
<p><a href="/x?idc=11">Comisia juridică</a> - Preşedinte (Până În  Ian. 2017)</p></div>
</body></html>"""

class TestParsePeriod(unittest.TestCase):

    def test_until_only(self):
        p = parse_period(" - membru până în  sep. 2017") # end date only
        self.assertEqual(p["from_raw"], None)
        self.assertEqual(p["to_raw"], "sep. 2017")
        self.assertEqual(p["to_month"], "2017-09")

    def test_from_and_until(self):
        p = parse_period(" - membru din  sep. 2017 - membru până în  mai 2019") # start and end date
        self.assertEqual(p["from_month"], "2017-09")
        self.assertEqual(p["to_month"], "2019-05")

    def test_from_only(self):
        p = parse_period(" - membru din  mai 2019") # start date only
        self.assertEqual(p["from_month"], "2019-05")
        self.assertEqual(p["to_raw"], None)

    def test_party_row_without_membru(self):
        p = parse_period(" - până în  sep. 2017") # end date only + without 'membru'
        self.assertEqual(p["to_month"], "2017-09")

    def test_no_dates(self):
        p = parse_period("") # empty date string
        self.assertEqual(p, {"from_raw": None, "to_raw": None,
                             "from_month": None, "to_month": None})

    def test_capitalised(self):
        # capitalised "Până În" and "Ian." (as in the committees box)
        self.assertEqual(parse_period("(Până În  Ian. 2017)")["to_month"], "2017-01")

    def test_unknown_month_keeps_raw(self):
        # unknown month name: keep the raw text, leave the month empty
        p = parse_period(" - membru din  xyz 2017")
        self.assertEqual(p["from_raw"], "xyz 2017")
        self.assertEqual(p["from_month"], None)

    def test_full_month_name(self):
        # month written in full: only the first 3 letters are looked up
        self.assertEqual(month_iso("septembrie 2017"), "2017-09")


class TestParseAffiliations(unittest.TestCase):
    def setUp(self):
        self.rows = parse_affiliations(PONTA)

    def test_one_party_and_three_groups(self):
        # the commitee box is ignored
        self.assertEqual([r["kind"] for r in self.rows], ["party", "group", "group", "group"])

    def test_party_row(self):
        party = self.rows[0] # first row: the party box (PSD)
        self.assertEqual(party["name"], "Partidul Social Democrat")
        self.assertEqual(party["org_id"], "40")
        self.assertEqual(party["to_month"], "2017-09")

    def test_unaffiliated_row(self):
        row = self.rows[2] # self.rows[2] = "Deputaţi neafiliaţi"
        self.assertEqual(row["org_id"], "0")
        self.assertEqual(row["from_month"], "2017-09")
        self.assertEqual(row["to_month"], "2019-05")

    def test_role(self):
        self.assertEqual(self.rows[3]["role"], "Lider") # role
        self.assertEqual(self.rows[1]["role"], None)
    
if __name__ == "__main__":
    unittest.main()