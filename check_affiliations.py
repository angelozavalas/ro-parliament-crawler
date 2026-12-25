"""Print the party and group rowns found in saved profile pages.
Usage: python check_affiliations.py FILE [FILE ...]
"""

import sys
from framework.core.crawling.affiliations import parse_affiliations

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        rows = parse_affiliations(f.read())

    print(f"\n{path}: {len(rows)} rows")
    print(f"  {'kind':5} {'id':>3}  {'from':10} {'from_mon':8}  {'to':10} {'to_mon':8}  name [role]")
    for r in rows:
        role = f" [{r['role']}]" if r["role"] else ""
        print(f"  {r['kind']:5} {str(r['org_id']):>3}  "
              f"{str(r['from_raw']):10} {str(r['from_month']):8}  "
              f"{str(r['to_raw']):10} {str(r['to_month']):8}  "
              f"{r['name']}{role}")