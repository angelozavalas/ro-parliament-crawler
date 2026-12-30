import unittest
from framework.core.crawling.members import parse_members_page

PUNR_GROUP_PAGE = """<html><body>
<h1>Grupul parlamentar al Partidului Unităţii Naţionale Române</h1>
<table><thead><tr><th></th><th>Functia</th><th>Nume si prenume</th></tr></thead><tbody>
<tr><td>1.</td><td>Lider</td><td><b><a href="/x?idm=316&leg=1996">Gavra Ioan</a></b><br>din  2 sep. 1998</td></tr>
<tr><td>4.</td><td>Membri</td><td><b><a href="/x?idm=325&leg=1996">Chichişan Miron</a></b></td></tr>
</tbody></table>
<h2 class="page-subtitle2025">Fosti membri ai biroului grupului:</h2>
<table><thead><tr><th></th><th>Functia</th><th>Nume si prenume</th></tr></thead><tbody>
<tr><td>1.</td><td>Lider</td><td><b><a href="/x?idm=327&leg=1996">Tabără Valeriu</a></b><br>până în  11 mar. 1997</td></tr>
</tbody></table>
<h2 class="page-subtitle2025">Fosti membri ai grupului:</h2>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Membru până</th></tr></thead><tbody>
<tr><td>6.</td><td><b><a href="/x?idm=314&leg=1996">Sonea Ioan</a></b></td><td align="center">6 apr. 1998</td></tr>
</tbody></table>
</body></html>"""

PRM_GROUP_PAGE = """<html><body>
<table><thead><tr><th></th><th>Functia</th><th>Nume si prenume</th><th>Partid</th><th>Membru din</th></tr></thead><tbody>
<tr><td>1.</td><td>Lider</td><td><b><a href="/x?idm=309&leg=1996">Furo Iuliu Ioan</a></b></td><td><a href="/x?idp=6">PRM</a></td><td></td></tr>
<tr><td>17.</td><td>&nbsp;</td><td><b><a href="/x?idm=314&leg=1996">Sonea Ioan</a></b></td><td><a href="/x?idp=1000"></a></td><td>17 oct. 2000</td></tr>
</tbody></table>
</body></html>"""

PRO_GROUP_PAGE = """<html><body>
<div class="gp-link-item2025">Data înfiintarii: 29.05.2019</div>
<table><thead><tr><th></th><th>Functia</th><th>Nume si prenume</th><th>Partid</th><th>Membru din</th></tr></thead><tbody>
<tr><td>1.</td><td>Lider</td><td><b><a href="/x?idm=226&leg=2016">Ponta Victor-Viorel</a></b></td><td></td><td></td></tr>
</tbody></table>
</body></html>"""

PUNR_PARTY_PAGE = """<html><body>
<h1>Partidul Unităţii Naţionale Române</h1>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Circumscriptia<br>electorala</th></tr></thead><tbody>
<tr><td>12.</td><td><a href="/x?idm=326&leg=1996">Vâlcu Mircea</a></td><td><a href="/x?cir=33">SIBIU</a></td></tr>
</tbody></table>
<div class="boxTitle"><h1>Au mai fost deputati PUNR</h1></div>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Circumscriptia<br>electorala</th><th>Membru până</th></tr></thead><tbody>
<tr><td>2.</td><td><a href="/x?idm=314&leg=1996">Sonea Ioan</a></td><td><a href="/x?cir=6">BISTRIŢA-NĂSĂUD</a></td><td>6 apr. 1998</td></tr>
</tbody></table>
</body></html>"""

UNPR_PARTY_PAGE = """<html><body>
<div class="boxTitle"><h1>Au mai fost deputati UNPR</h1></div>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Circumscriptia<br>electorala</th><th>Membru din</th><th>Membru până</th></tr></thead><tbody>
<tr><td>7.</td><td><a href="/x?idm=73&leg=2012">Ciuhodaru Tudor</a></td><td><a href="/x?cir=38">VASLUI</a></td><td>29 apr. 2015</td><td>9 mar. 2016</td></tr>
</tbody></table>
</body></html>"""

# the former independent's dates are made up for the test; the other rows are real
INDEPENDENTS = """<html><body>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Circumscriptia<br>electorala</th><th>Grup</th><th>Independent din</th></tr></thead><tbody>
<tr><td>16.</td><td><a href="/x?idm=311&leg=1996">Dărămuş Nicolae Octavian</a></td><td><a href="/x?cir=1">ALBA</a></td><td>-</td><td>27 apr. 1998</td></tr>
<tr><td>44.</td><td><a href="/x?idm=314&leg=1996">Sonea Ioan</a></td><td><a href="/x?cir=6">BISTRIŢA-NĂSĂUD</a></td><td><a href="/x?idg=6">PRM</a></td><td></td></tr>
</tbody></table>
<div class="boxTitle"><h1>Au mai fost deputati independenti</h1></div>
<table><thead><tr><th></th><th>Nume si prenume</th><th>Circumscriptia<br>electorala</th><th>Independent din</th><th>Independent până</th></tr></thead><tbody>
<tr><td>1.</td><td><a href="/x?idm=233&leg=1996">Mazăre Radu Ştefan</a></td><td><a href="/x?cir=14">CONSTANŢA</a></td><td>3 mar. 1997</td><td>9 feb. 1998</td></tr>
</tbody></table>
</body></html>"""

class TestGroupPages(unittest.TestCase):

    def setUp(self):
        self.punr = parse_members_page(PUNR_GROUP_PAGE)["members"]
        self.prm = parse_members_page(PRM_GROUP_PAGE)["members"]

    def test_former_leaders_are_ignored(self):
        # checks that Tabără, listed only among the former leaders, is not read
        self.assertEqual([m["name"] for m in self.punr], ["Gavra Ioan", "Chichişan Miron", "Sonea Ioan"])

    def test_role_date_in_name_cell_is_not_read(self):
        # checks that "din 2 sep. 1998" under Gavra's name (day when he became leader) is not a membership date
        self.assertEqual((self.punr[0]["from_date"], self.punr[0]["to_date"]), (None, None))

    def test_former_member_end_date(self):
        # checks that "Membru până" is read as the end of the membership
        sonea = self.punr[2] # Sonea is the third MP mentioned in the PUNR html snippet
        self.assertEqual((sonea["listed"], sonea["to_date"]), ("former", "1998-04-06"))

    def test_late_joiner_start_date(self):
        # check that "Membru din" is read as the start of the membership
        self.assertEqual(self.prm[1]["from_date"], "2000-10-17")

    def test_no_founding_date_for_groups_from_the_start(self):
        self.assertEqual(parse_members_page(PUNR_GROUP_PAGE)["founded"], None)

    def test_start_column_is_recorded(self):
        # check that the parser records whether the table has a start column:
        # PRM's current members have one, PUNR's former members do not
        self.assertTrue(self.prm[0]["start_column"]) # self.prm[0] -> Furo
        self.assertFalse(self.punr[2]["start_column"]) # self.punr[2] -> Sonea

class TestFoundingDate(unittest.TestCase):

    def test_founding_date(self):
        # checks that PRO România group's founding date is read
        self.assertEqual(parse_members_page(PRO_GROUP_PAGE)["founded"], "2019-05-29")


class TestPartyPages(unittest.TestCase):

    def setUp(self):
        self.members = parse_members_page(PUNR_PARTY_PAGE)["members"]

    def test_page_title_does_not_hide_current_members(self):
        # check that the <h1> title before the first table does not make the parser skip it
        self.assertEqual(self.members[0]["listed"], "current")

    def test_former_party_member_end_date(self):
        # check that "Au mai fost deputati PUNR" starts the former members, with their departure date
        sonea = self.members[1]
        self.assertEqual((sonea["listed"], sonea["to_date"]), ("former", "1998-04-06"))

    def test_former_party_members_both_ends(self):
        # check that a party's former members table can give both the join and leave date (UNPR, 2012)
        ciuhodaru = parse_members_page(UNPR_PARTY_PAGE)["members"][0]
        self.assertEqual((ciuhodaru["listed"], ciuhodaru["from_date"], ciuhodaru["to_date"]),
                         ("former", "2015-04-29", "2016-03-09"))

class TestIndependentsPage(unittest.TestCase):

    def setUp(self):
        self.members = parse_members_page(INDEPENDENTS)["members"]

    def test_independent_since(self):
        # check that "Independent din" is read as the start of the independent period
        self.assertEqual(self.members[0]["from_date"], "1998-04-27")

    def test_empty_independent_since(self):
        # check that Sonea's empty "Independent din" gives no date
        sonea = self.members[1]
        self.assertEqual(sonea["from_date"], None)

    def test_former_independent_both_ends(self):
        # check that a former independent gets both "Independent din" and "Independent până"
        mazare = self.members[2]
        self.assertEqual((mazare["from_date"], mazare["to_date"]), ("1997-03-03", "1998-02-09"))