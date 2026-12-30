"""Add day-level dates from group and party pages to an affiliations CSV.

Usage: python add-page-dates.py AFFILIATIONS_CSV PAGES_DIR OUTPUT_CSV

Group pages (structura2015.gp) and party pages (structura2015.fp) give the day a member
joined late or left. A group created during the legislature also gives its founding date
which is the start for its founding members. Each date is used only if it falls in the
month the profile gives for exactly one period, or for an end date (if it equals the mandate
end and the profile leaves the last period open). Otherwise it gets reported in source_note.
The month columns are not changed.
"""

import csv
import os
import sys

from framework.core.crawling.members import parse_members_page
from framework.core.crawling.pages import get_page

PAGES = {
    "group": ("https://www.cdep.ro/ords/pls/parlam/structura2015.gp?idg={id}&leg={leg}",
              "group-idg{id}-leg{leg}.html"),
    "party": ("https://www.cdep.ro/ords/pls/parlam/structura2015.fp?idp={id}&cam=2&leg={leg}",
              "party-idp{id}-leg{leg}.html")
}

NEW_COLUMNS = [
    "from_date", # day the period started, from the group or party page ('Membru din', "Independent din")
    "from_source", # date comes from a member list (from a group/party page) or "founding date" (group founding date)
    "to_date", # day the period ended, from the party or group page ('Membru până', 'Independent până')
    "to_source", #  "member list" (the page gives the day the MP left) or "mandate end" (the day the mandate ended)
    "source_page", # address of the page the date(s) came from
    "source_note" # page dates that matched no period or more than one, so were not used
]

def place_date(rows, date, side, source, url, problems):
    """Put a page date on one side ('from' or 'to') of a period, the one whose month matches or, for an end date 
    equal to the mandate end, the one period left open. Otherwise report it."""

    matches = [r for r in rows if r[f"{side}_month"] == date[:7]]
    if len(matches) == 1:
        matches[0][f"{side}_date"] = date
        matches[0][f"{side}_source"] = source
        matches[0]["source_page"] = url
        return

    # MP listed on group/party page among its former members with a "Membru până" date equal to the end 
    # day of the mandate, but on the MP profile the last period has no date at all because it runs to
    # the end of the mandate, so this date fills the end.
    if side == "to" and not matches: # end date on the page without match on MP profile
        open_ended = [r for r in rows if not r["to_month"] and r["mandate_end"] == date]
        if len(open_ended) == 1:
            open_ended[0]["to_date"] = date
            open_ended[0]["to_source"] = "mandate end"
            open_ended[0]["source_page"] = url
            return 

    # otherwise, the sources (profile and group/party page) disagree or the date matches several periods    
    problems.append(f"{side} {date} ({source}) matches {len(matches)} periods on the profile")

def add_dates(rows, members, founded, url):
    """rows: one MP's periods in one parliamentary group or party
       members: that MP's entries on its page
       founded: the page's founding date, or None.
       Returns the problems encountered."""

    problems = []
    for m in members:
        if m["from_date"]:
            # page date: start date for the period of an MP extracted from a member list of a group or a party page
            place_date(rows, m["from_date"], "from", "member list", url, problems)
        elif founded and m["start_column"]:
            # group founding date: an empty start in a group created during the legislature
            # in a table that has a start column, means MP is a member since the group was founded
            place_date(rows, founded, "from", "founding date", url, problems)

        if m["to_date"]:
            # page date: end date for the period of an MP extracted from a member list
            place_date(rows, m["to_date"], "to", "member list", url, problems)

    return problems

def main(affiliations_csv, pages_dir, output_csv):
    with open(affiliations_csv, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames + NEW_COLUMNS
        rows = list(reader)

    # add empty entries in rows for new columns
    for row in rows:
        row.update({c: "" for c in NEW_COLUMNS})

    # one MP's periods in one group or party, key = (kind, leg, org_id, idm)
    periods = {}
    for row in rows:
        # take only group or party entries in the csv that have an org_id
        if row["kind"] in PAGES and row["org_id"]:
            periods.setdefault((row["kind"], row["leg"], row["org_id"], row["idm"]), []).append(row)

    # every group and party in the csv, for all MPs, each once
    groups = sorted({(kind, leg, idg) for kind, leg, idg, _ in periods})

    for kind, leg, idg in groups:
        # the page's address and file name from the kind, the id and the legislature 
        url = PAGES[kind][0].format(id=idg, leg=leg) 
        path = os.path.join(pages_dir, PAGES[kind][1].format(id=idg, leg=leg))

        # every member listed on that group/party page, current and former, and its founding date
        page = parse_members_page(get_page(url, path))
        members, founded = page["members"], page["founded"]
        
        for (p_kind, p_leg, p_idg, idm), mp_rows in periods.items():
            if (p_kind, p_leg, p_idg) != (kind, leg, idg):
                continue # these periods belong to another group or party
                
            # on this page, keep the entries that belong to this MP's mandate
            member_mandate = [m for m in members if m["idm"] == idm] 

            # fill in the dates that match a period, report the ones that don't
            problems = add_dates(mp_rows, member_mandate, founded, url)
            if problems:
                mp_rows[0]["source_note"] = "; ".join(problems) # add the problem as source_note for this MP
                print(f"{mp_rows[0]['full_name']} (idm {idm}, leg {leg}, {kind} {idg}): {'; '.join(problems)}")

    with open(output_csv, "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    # count the periods that got a day-level start or end: a full date from the group or
    # party page that matches the profile's month or its mandate end
    filled = sum(1 for r in rows if r["from_date"] or r["to_date"])
    print(f"\n{filled} rows got a day-level date")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
    