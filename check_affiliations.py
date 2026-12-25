"""Print the party and group rows found in saved profile pages.
Usage: python check_affiliations.py FILE [FILE ...]
"""

import sys
from framework.core.crawling.affiliations import parse_affiliations, parse_person

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        html_text = f.read()

    rows = parse_affiliations(html_text)
    person = parse_person(html_text)

    print(f"\n{path}: {person['full_name']} (idv {person['idv']}), "
          f"mandate {person['mandate_start']} to {person['mandate_end']}, {len(rows)} rows")

    print(f"  {'kind':5} {'id':>3}  {'from':10} {'from_mon':8}  {'to':10} {'to_mon':8}  name [role]")
    for r in rows:
        role = f" [{r['role']}]" if r["role"] else ""
        print(f"  {r['kind']:5} {str(r['org_id']):>3}  "
              f"{str(r['from_raw']):10} {str(r['from_month']):8}  "
              f"{str(r['to_raw']):10} {str(r['to_month']):8}  "
              f"{r['name']}{role}")