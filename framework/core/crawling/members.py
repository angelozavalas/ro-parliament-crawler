"""Read the members listed on a cdep.ro group or party page (structura2015.gp, structura2015.fp)."""

import re
import lxml.html
from framework.core.crawling.affiliations import date_iso

# the 'idm=' nr in a profile link (the MP's mandate ID)
IDM = re.compile(r"\bidm=(\d+)")

# Founding date, shown only for groups created during the legislature
# Format: 'Data înfiintarii: 29.05.2019' (Data + spaces + înfiin...)
FOUNDED = re.compile(r"Data\s+înfiin\w*:\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")

# headings after which a table lists former members (group pages, party pages)
FORMER_HEADINGS = ("Fosti membri ai grupului", "Au mai fost")

# headings whose tables are skipped: former leaders, whose dates are role dates
SKIPPED_HEADINGS = ("Fosti membri ai biroului",)

# date columns categorised by which end of the membership they give
START_HEADERS = ("Membru din", "Independent din")
END_HEADERS = ("Membru până", "Independent până")

def header_texts(table):
    """The texts of a table's header cells, e.g. ['', 'Functia', 'Nume si prenume', 'Partid', 'Membru din']."""
    return [th.text_content().strip() for th in table.iter("th")]

def column(headers, names):
    """The index of the first header in date column names, or None if the table has none of them"""
    for idx, header in enumerate(headers):
        if header in names:
            return idx
    return None

def founded_date(page):
    """The page's founding date as YYYY-MM-DD, or None."""
    m = FOUNDED.search(page.text_content())
    if m is None:
        return None
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" # founding date as year-month-day

def cell_date(cells, date_col):
    """(raw text, YYYY-MM-DD converted date) tuple; (None, None) if there is no such column or it is empty."""
    if date_col is None:
        return None, None

    # take the text of the cell in the date column, or None if it is empty
    raw_date = cells[date_col].text_content().strip() or None
    
    return raw_date, date_iso(raw_date)

def parse_members_page(html_text):
    """The page's founding date and one dict per member on a group or party page, with the dates the page gives."""
    page = lxml.html.fromstring(html_text)
    members = []
    section = "current" # the first table, before any section heading, lists current members

    # loop through headings and tables in page order, with headings deciding which section the next tables belong to
    for el in page.iter("h1", "h2", "table"):
        # a heading starts a new section: <h2> on group pages, <h1> on party pages
        # other headings are ignored
        if el.tag in ("h1", "h2"):
            text = el.text_content().strip()
            if text.startswith(SKIPPED_HEADINGS):
                section = "skip"
            elif text.startswith(FORMER_HEADINGS):
                section = "former"
            continue

        headers = header_texts(el)
        if "Nume si prenume" not in headers or section == "skip":
            continue

        start_col = column(headers, START_HEADERS) # column with the start of the membership
        end_col = column(headers, END_HEADERS) # column with the end of the membership

        for tr in el.iter("tr"):
            cells = tr.findall("td")
            links = tr.xpath(".//a[contains(@href, 'idm=')]") # link containing 'idm=' -> link to the MP's profile
            if not cells or not links:
                continue # the header row, <th>, or a row without a profile link

            from_raw, from_date = cell_date(cells, start_col)
            to_raw, to_date = cell_date(cells, end_col)

            members.append({
                "idm": IDM.search(links[0].get("href")).group(1),
                "name": links[0].text_content().strip(),
                "listed": section,
                "from_raw": from_raw, "from_date": from_date,
                "to_raw": to_raw, "to_date": to_date,
                "start_column": start_col is not None, # the table has a start column ("Membru din"), even if this cell is empty
            })

    return {"founded": founded_date(page), "members": members}