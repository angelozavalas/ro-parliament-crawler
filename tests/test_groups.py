import unittest
from framework.core.crawling.groups import parse_group_members

PUNR = """<html><body>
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

PRM = """<html><body>
<table><thead><tr><th></th><th>Functia</th><th>Nume si prenume</th><th>Partid</th><th>Membru din</th></tr></thead><tbody>
<tr><td>1.</td><td>Lider</td><td><b><a href="/x?idm=309&leg=1996">Furo Iuliu Ioan</a></b></td><td><a href="/x?idp=6">PRM</a></td><td></td></tr>
<tr><td>17.</td><td>&nbsp;</td><td><b><a href="/x?idm=314&leg=1996">Sonea Ioan</a></b></td><td><a href="/x?idp=1000"></a></td><td>17 oct. 2000</td></tr>
</tbody></table>
</body></html>"""

class TestPunrPage(unittest.TestCase):

    def setUp(self):
        self.members = parse_group_members(PUNR)

    def test_former_leaders_are_ignored(self):
        # Tabara is only in the former-leaders list, whose dates are role dates
        # "Fosti membri ai biroului grupului" table is skipped entirely
        self.assertEqual([m['name'] for m in self.members], ["Gavra Ioan", "Chichişan Miron", "Sonea Ioan"])

    def test_role_date_in_name_cell_is_not_read(self):
        # "din 2 sep. 1998" under Gavra's name is the date when he became leader, not when he joined
        # a role date in the name cell is skipped
        self.assertEqual(self.members[0]["date"], None)

    def test_former_member_with_end_date(self):
        sonea = self.members[2]
        self.assertEqual(sonea["listed"], "former")
        self.assertEqual(sonea["idm"], "314")
        self.assertEqual(sonea["date"], "1998-04-06")


class TestPrmPage(unittest.TestCase):

    def setUp(self):
        self.members = parse_group_members(PRM)

    def test_member_from_the_start_has_no_date(self):
        # Furo, the leader, has an empty "Membru din" cell (a member from the start of the legislature), so his date_raw is None
        self.assertEqual(self.members[0]["date_raw"], None)

    def test_late_joiner_has_a_date(self):
        # Sonea is a current member of PRM, and his "Membru din" date, 17 oct. 2000 (the date he joined), becomes 2000-10-17
        sonea = self.members[1]
        self.assertEqual(sonea["listed"], "current")
        self.assertEqual(sonea["date"], "2000-10-17")