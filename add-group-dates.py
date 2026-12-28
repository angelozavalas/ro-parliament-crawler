"""Add day-level dates from group pages to the group rows of an affiliations CSV.

Usage: python add-group-dates.py AFFILIATIONS_CSV PAGES_DIR OUTPUT_CSV

A group page gives one date per member: when a current member joined late ('Membru din')
or when a former member left ('Membru până'). Each date is used only if it falls in the 
month the profile gives us for that period. Otherwise it is reported.
"""

import csv
import os
import sys

from framework.core.crawling.groups import parse_group_members
from framework.core.crawling.pages import get_page

GROUP_URL = "https://www.cdep.ro/ords/pls/parlam/structura2015.gp?idg={idg}&leg={leg}"
NEW_COLUMNS = [
    "from_date", # day the period started, from the group page ('Membru din')
    "to_date", # day the period ended, from the group page ('Membru până')
    "group_page", # URL of the group page the date came from
    "group_page_note" # page dates that matched no period or more than one, so were not used
]

# a current member's date is when they joined (the period's start)
# a former member's date is when they left (the period's end)
DATE_KINDS = [("current", "from_month", "from_date"), ("former", "to_month", "to_date")]

def add_dates(rows, members, url):
    """rows: one MP's periods in one parliamentary group
       members: that MP's entries on the group page

       Fills from_date / to_date where a page date matches a period's month. Returns the problems encountered."""

    problems = []
    for listed, month_key, date_key in DATE_KINDS:
        for m in members:
            # in this pass, check only entries from this list ('current' or 'former') that have a date 
            # (a date means they either joined late, for current members, or left, for former members)
            if m["listed"] != listed or not m["date"]:
                continue

            # keep the profile periods whose start (or end) month is the month of the group page date
            matches = [r for r in rows if r[month_key] == m["date"][:7]]

            if len(matches) == 1:
                # 1 match -> we know which profile period the date belongs to
                matches[0][date_key] = m["date"]
                matches[0]["group_page"] = url
            else:
                # 0 matches: the sources disagree, or the period has no month on the profile
                # 2 or more: e.g. left a group and rejoined in the same month, we can't tell which period it is
                # either way the date is not used, but it is reported
                problems.append(f"{listed} date {m['date']} matches {len(matches)} periods on the profile")
            
    return problems 

def main(affiliations_csv, pages_dir, output_csv):
    with open(affiliations_csv, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames + NEW_COLUMNS
        rows = list(reader)

    # add empty entries in rows for new columns
    for row in rows:
        row.update({c: "" for c in NEW_COLUMNS})

    # one MP's group rows, grouped by (leg, idg, idm): the same group can appear twice
    periods = {}
    for row in rows:
        # take only parliamentary group entries in the csv that have an org_id
        if row["kind"] == "group" and row["org_id"]:
            periods.setdefault((row["leg"], row["org_id"], row["idm"]), []).append(row)

    # every group in the csv, for all MPs, each once
    groups = sorted({(leg, idg) for leg, idg, _ in periods})

    for leg, idg in groups:
        # build the group's page address based on idg and leg 
        url = GROUP_URL.format(idg=idg, leg=leg) 

        # every member listed on that group page, current and former
        members = parse_group_members(get_page(url, os.path.join(pages_dir, f"group-idg{idg}-leg{leg}.html")))
        
        for (p_leg, p_idg, idm), mp_rows in periods.items():
            if (p_leg, p_idg) != (leg, idg):
                continue # these periods belong to another group
                
            # on a group's page, keep the entries that belong to this MP, in this legislature 
            member_mandate = [m for m in members if m["idm"] == idm] 

            # fill in the dates that match a period, report the ones that don't
            problems = add_dates(mp_rows, member_mandate, url)
            if problems:
                mp_rows[0]["group_page_note"] = "; ".join(problems) # add the problem as group_page_note for this mp
                print(f"{mp_rows[0]['full_name']} (idm {idm}, leg {leg}, idg {idg}): {'; '.join(problems)}")

    with open(output_csv, "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    # count the periods that got a day-level start or end: a full date from the group page
    # that falls in the month the profile gives (the two sources agree)
    filled = sum(1 for r in rows if r["from_date"] or r["to_date"])
    print(f"\n{filled} rows got a day-level date")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
    