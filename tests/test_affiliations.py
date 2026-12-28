import unittest
from framework.core.crawling.affiliations import month_iso, date_iso, parse_period, parse_affiliations, parse_person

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

IORDACHE = """<html><body>
<a href="/x?idv=3320&leg=2016">Luări de cuvânt în plen</a>
<h1 class="mp-profile-name2025">Florin IORDACHE
</h1>
<ul>
<li>ales deputat în circumscriptia electorala nr.30 <a href="/x">OLT</a></li>
<li>data validării: 21 decembrie  2016 - <a href="/x">HCD nr.122/2016</a></li>
<li>data încetării mandatului: 23 noiembrie  2020 - demisie - <a href="/x">HCD nr.68/2020</a></li>
</ul>
</body></html>"""

CIUHODARU = """<html><body>
<div class="mp-info-box2025"><h4>Grupul parlamentar:</h4>
<p><table border=0 width="100%">
<tr valign="top"><td rowspan=2><a href="/x?idg=4&leg=2012">Grupul parlamentar Democrat Popular</a><li><i>fost Grupul parlamentar al Partidului Poporului - Dan Diaconescu (până în  mar. 2015)</i></td><td nowrap>&nbsp;- membru până în  apr. 2015</td><td><img src="/img/spacer.gif"></td><td>Vicelider</td><td colspan=2 nowrap>&nbsp;- din  feb. 2013<br>&nbsp;- până în  sep. 2014</td>
</tr>
<tr valign="top"><td><img src="/img/spacer.gif"></td><td>Vicelider</td><td colspan=2 nowrap>&nbsp;- din  feb. 2015<br>&nbsp;- până în  apr. 2015</td>
</tr></table></p></div>
</body></html>"""

SONEA = """<html><body>
<div class="mp-info-box2025"><h4>Grupul parlamentar:</h4>
<p><table border=0 width="100%">
<tr valign="top"><td><a href="/x?idg=0&leg=1996">Deputat neafiliat</a></td><td nowrap>&nbsp;- din  apr. 1998 - până în  oct. 2000<br></td></tr>
</table></p></div>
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
        row = self.rows[2] # third row ("Deputaţi neafiliaţi")
        self.assertEqual(row["org_id"], "0")
        self.assertEqual(row["from_month"], "2017-09")
        self.assertEqual(row["to_month"], "2019-05")

    def test_role(self):
        self.assertEqual(self.rows[3]["role"], "Lider") # PRO România group row
        self.assertEqual(self.rows[1]["role"], None) # PSD group row, no role cell

    def test_no_former_name(self):
        # checks that a group without a note on a former name gets None (Ponta's page has no such notes)
        self.assertEqual([r["former_name_raw"] for r in self.rows], [None, None, None, None])
    

class TestParsePerson(unittest.TestCase):

    def test_iordache(self):
        # sample cut down from Iordache's real 2016 profile
        p = parse_person(IORDACHE)
        self.assertEqual(p["idv"], "3320") # same idv found by hand on his 2012 and 2020 pages
        self.assertEqual(p["full_name"], "Florin IORDACHE")
        self.assertEqual(p["mandate_start"], "2016-12-21")
        self.assertEqual(p["mandate_end"], "2020-11-23")

        # the raw text keeps the reason and the decision nr as evidence
        self.assertEqual(p["mandate_end_raw"], "23 noiembrie  2020 - demisie - HCD nr.68/2020")

    def test_no_end_line(self):
        # expected for an MP who served until the end of the legislature
        # here, there's no "data încetării" line, so the end stays empty
        p = parse_person(IORDACHE.replace("data încetării", "altceva"))
        self.assertEqual(p["mandate_end_raw"], None)
        self.assertEqual(p["mandate_end"], None)

    def test_no_idv_link(self):
        # a page without any idv= link gives None instead of an error
        p = parse_person(IORDACHE.replace("idv=3320", "x=1"))
        self.assertEqual(p["idv"], None)

    def test_one_digit_day(self):
        # a single-digit day is padded: 1 -> 01
        self.assertEqual(date_iso("1 mai 2019"), "2019-05-01")

    def test_abbreviated_month_with_dot(self):
        # group pages write dates as 6 apr. 1998'
        self.assertEqual(date_iso("6 apr. 1998"), "1998-04-06")
        self.assertEqual(date_iso("17 oct. 2000"), "2000-10-17")


class TestDatesInNextCell(unittest.TestCase):

    def setUp(self):
        self.rows = parse_affiliations(CIUHODARU)

    def test_one_row(self):
        # the second <tr> (rowspan) has no link, so it is not a separate affiliation
        self.assertEqual(len(self.rows), 1)

    def test_membership_date_from_next_cell(self):
        # the end of membership is found in the next cell
        self.assertEqual(self.rows[0]["to_raw"], "apr. 2015")
        self.assertEqual(self.rows[0]["to_month"], "2015-04")

    def test_role_dates_not_taken_as_membership(self):
        # "din feb. 2013" is when Ciuhodaru became vice-leader, not when he joined the group
        self.assertEqual(self.rows[0]["from_raw"], None)
        self.assertTrue(self.rows[0]["role"].startswith("Vicelider"))

    def test_former_name_kept(self):
        # checks that a renamed group's note with its former name is kept as raw text (formerly the PP-DD group)
        self.assertEqual(self.rows[0]["former_name_raw"], 
                         "fost Grupul parlamentar al Partidului Poporului - Dan Diaconescu (până în  mar. 2015)")


class TestDatesInNextCellWithoutMembru(unittest.TestCase):

    def setUp(self):
        self.row = parse_affiliations(SONEA)[0]

    def test_dates_read_as_membership(self):
        # checks that dates right after the link's cell are membership dates, even without "membru"
        self.assertEqual(self.row["from_month"], "1998-04")
        self.assertEqual(self.row["to_month"], "2000-10")

    def test_dates_not_in_role(self):
        # dates must not end up in the role column
        self.assertEqual(self.row["role"], None)

if __name__ == "__main__":
    unittest.main()