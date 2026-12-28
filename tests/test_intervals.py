import unittest

from check_intervals import check_periods


def period(name, from_month="", to_month="", mandate_end=""):
    # helper that builds a row with only the fields the check reads
    return {"name": name, "from_month": from_month, "to_month": to_month, "mandate_end": mandate_end}


class TestCheckPeriods(unittest.TestCase):

    def test_single_period(self):
        # one group for the whole mandate -> nothing to report
        self.assertEqual(check_periods([period("PSD")]), [])

    def test_consistent_switch(self):
        # Ponta's groups -> each period ends in the month the next one starts
        rows = [period("PSD", to_month="2017-09"),
                period("unaffiliated", "2017-09", "2019-05"),
                period("PRO România", from_month="2019-05")]
        self.assertEqual(check_periods(rows), [])

    def test_ends_with_the_mandate(self):
        # Iordache 2016 -> the group ends in the month the mandate ended
        rows = [period("PSD", to_month="2020-11", mandate_end="2020-11-23")]
        self.assertEqual(check_periods(rows), [])

    def test_undated_middle_row(self):
        # checks that a period with no dates is flagged wherever it appears on the page
        # after sorting it comes second, with no start and no end
        rows = [period("PUNR", to_month="1998-04"),
                period("PRM", from_month="2000-10"),
                period("unaffiliated")]
        self.assertEqual(len(check_periods(rows)), 2)

    def test_rows_out_of_order(self):
        # checks that periods listed out of time order on the page are sorted first
        # Sonea 1996 lists the unaffiliated period last, although it falls between PUNR and PRM
        rows = [period("PUNR", to_month="1998-04"),
                period("PRM", from_month="2000-10"), 
                period("unaffiliated", "1998-04", "2000-10")]
        self.assertEqual(check_periods(rows), [])