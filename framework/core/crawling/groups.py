"""Read the members of a parliamentary group from its cdep.ro page (structura2015.gp)."""

import re
import lxml.html
from framework.core.crawling.affiliations import date_iso

# the 'idm=' nr in a profile link (the MP's mandate ID)
IDM = re.compile(r"\bidm=(\d+)")

# the only section heading whose table we read; "Fosti membri ai biroului grupului" (former leaders) holds role dates
FORMER_MEMBERS = "Fosti membri ai grupului"

def header_texts(table):
    """The texts of a table's header cells, e.g. ['', 'Functia', 'Nume si prenume', 'Partid', 'Membru din']."""
    return [th.text_content().strip() for th in table.iter("th")]

def parse_group_members(html_text):
    """One dict per member on a group page: current members and former members, with their membership date."""
    page = lxml.html.fromstring(html_text)
    members = []
    heading = None # the last section heading passed, None means we are still in the 'current members'

    for el in page.iter("h2", "table"):
        # former members and former leaders each come after an <h2 class="page-subtitle2025"> heading
        # current members come first, with no heading
        if el.tag == "h2":
            if "page-subtitle2025" in (el.get("class") or ""):
                heading = el.text_content().strip()
            continue

        headers = header_texts(el)
        if "Nume si prenume" not in headers:
            continue # a table without members

        if heading is None:
            # no heading before -> current members of the group
            listed, date_header = "current", "Membru din"
        elif heading.startswith(FORMER_MEMBERS):
            # heading before -> former members of the group
            listed, date_header = "former", "Membru până"
        else:
            # former leaders -> their dates are role dates, not membership
            continue

        # the date column is found by its header; some tables have none (PUNR's current members)
        date_col = headers.index(date_header) if date_header in headers else None
        
        for tr in el.iter("tr"):
            cells = tr.findall("td")
            links = tr.xpath(".//a[contains(@href, 'idm=')]") # link containing 'idm=' -> link to the MP's profile

            if not cells or not links:
                continue

            # if a table has a date column, take the text of the cell else ""
            date_raw = cells[date_col].text_content().strip() if date_col is not None else ""

            members.append({
                "idm": IDM.search(links[0].get("href")).group(1),
                "name": links[0].text_content().strip(),
                "listed": listed,
                "date_raw": date_raw or None,
                "date": date_iso(date_raw or None),
            })

    return members