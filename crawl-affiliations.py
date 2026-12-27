"""Download MP profile pages and write their party and group affiliations to a CSV file.
Usage: python crawl-affiliations.py MPS_CSV PAGES_DIR OUTPUT_CSV

MPS_CSV has the columns idm, leg (one mandate per row).
Pages already saved in PAGES_DIR are not downloaded again.
"""

import csv
import os
import sys
import time
import requests

from framework.core.crawling.affiliations import parse_affiliations, parse_person

# extract mandate ID and legislature from the profile url
PROFILE_URL = "https://www.cdep.ro/ords/pls/parlam/structura2015.mp?idm={idm}&cam=2&leg={leg}"
PAUSE_SECONDS = 1 # never lower this

COLUMNS = ["idv", "idm", "leg", "full_name",
           "mandate_start_raw", "mandate_start", "mandate_end_raw", "mandate_end",
           "kind", "org_id", "name", "role", "former_name_raw",
           "from_raw", "to_raw", "from_month", "to_month", "profile_url"]

def get_page(url, path):
    # return the page's text, downloading it only if it is not saved yet.
    if not os.path.exists(path):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        with open(path, "wb") as f:
            f.write(response.content) # the raw page, as cdep.ro sent it
        time.sleep(PAUSE_SECONDS) # pause only after a download

    with open(path, encoding="utf-8") as f:
        return f.read()

def main(mps_csv, pages_dir, output_csv):
    os.makedirs(pages_dir, exist_ok=True)
    with open(mps_csv, encoding="utf-8") as f:
        mandates = list(csv.DictReader(f)) # list of dicts (idm,leg pairs) from mps_csv, one dict per row 

    with open(output_csv, "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=COLUMNS) # write dicts as CSV rows, cols in the order of COLUMNS
        writer.writeheader()
        for m in mandates:
            url = PROFILE_URL.format(idm=m["idm"], leg=m["leg"]) # fill in this mandate's idm and leg
            path = os.path.join(pages_dir, f"idm{m['idm']}-leg{m['leg']}.html")
            html_text = get_page(url, path)
            person = parse_person(html_text)
            rows = parse_affiliations(html_text)

            print(f"{person['full_name']} (idm {m['idm']}, leg {m['leg']}): {len(rows)} rows")
            for row in rows:
                # merge dictionaries into one: MP data, affiliation data, idm, leg and profile url
                writer.writerow({**person, **row,
                                "idm": m["idm"], "leg": m["leg"], "profile_url": url})

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])