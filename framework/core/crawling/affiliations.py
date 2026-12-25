"""Read party and group affiliations from a cdep.ro MP profile page"""

import re
import lxml.html

# map Romanian month abbreviations to month numbers
MONTHS = {"ian": 1, "feb": 2, "mar": 3, "apr": 4, "mai": 5, "iun": 6,
          "iul": 7, "aug": 8, "sep": 9, "oct": 10, "noi": 11, "dec": 12}

# map html box titles we read and the kind of affiliation each one holds
BOXES = {"Forma": "party", "Grupul parlamentar": "group"} # since this page writes ţ with a cedilla but another page might use
                                                          # the comma form ț; match only the start to avoid the problem

# the party link has idp, the group link has idg
ORG_ID = re.compile(r"\bid[pg]=(\d+)") # idp/idg=(int) (ID of the party or of the parliamentary group an MP is part of)

# date formats on MP profile pages: 
# 1. membru până în TO (end only)
# 2. membru din FROM (start only)
# 3. membru din FROM - membru până în TO (both)
# 4. până în TO (party, without "membru")

FROM = re.compile(r"\bdin\s+(\S+\s+\d{4})", re.IGNORECASE) # "din" + one or more spaces + a word, spaces, 4 digits
TO = re.compile(r"până\s+în\s+(\S+\s+\d{4})", re.IGNORECASE) # "până în" + one or more spaces + a word, spaces, 4 digits

# in the party and group boxes of the profiles checked so far, dates are only month and year
MONTH_YEAR = re.compile(r"^(\w+)\.?\s+(\d{4})$") # word, optional dot, spaces, year

def month_iso(raw):
    """'sep. 2017' -> '2017-09'. None if the text is not a known month and year."""
    if raw is None:
        return None
    m = MONTH_YEAR.match(raw.strip())
    if m is None:
        return None
    month = MONTHS.get(m.group(1).lower()[:3])
    if month is None:
        return None
    return f"{m.group(2)}-{month:02d}" # month written with two digits ('9'->'09')


def parse_period(text):
    """Find the 'din ...' and 'până în ...' dates in the text after the link."""
    found_from = FROM.search(text or "") # if there's no text after the link, found_from=None
    found_to = TO.search(text or "")
    from_raw = found_from.group(1) if found_from else None
    to_raw = found_to.group(1) if found_to else None

    return {"from_raw": from_raw, "to_raw": to_raw, 
            "from_month": month_iso(from_raw), "to_month": month_iso(to_raw)}

def box_kind(title):
    """Title starting with 'Forma' -> 'party', with 'Grupul parlamentar:' -> 'group', anything else -> None."""
    for start, kind in BOXES.items():
        if title.startswith(start):
            return kind
    return None

def parse_affiliations(html_text):
    """Return one dict per party or group row on a profile page"""
    page = lxml.html.fromstring(html_text)
    rows = []

    # loop through every <h4> on the page and keep only "Formaţiunea politică:" and "Grupul parlamentar:"
    for h4 in page.iter("h4"):
        kind = box_kind(h4.text_content().strip())
        if kind is None:
            continue # skip items that are not useful

        # go up to the box that contains the desired header
        box = h4.getparent() 

        # take each tr (one affiliation per row)
        for tr in box.iter("tr"):
            # starting from this row, extract every <a> that has a link
            links = tr.xpath(".//a[@href]") 
            
            if not links:
                continue

            link = links[0] # first link gives the name and the ID (idp/idg)
            cell = link.getparent() # <td>, parent of <a>, holds the link
            found_id = ORG_ID.search(link.get("href")) # find the idp/idg nr in the link's href

            # search 'role' info among the cells after the link's cell in the same row
            role = " ".join(td.text_content().strip() for td in cell.itersiblings()).strip()
            
            row = {
                "kind": kind,
                "name": link.text_content().strip(),
                "org_id": found_id.group(1) if found_id else None,
                "role": role or None
            }

            row.update(parse_period(link.tail)) # link.tail -> period text after </a>, up to the next tag
            rows.append(row)

    return rows
