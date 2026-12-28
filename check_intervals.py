"""Check that each MP's party and group periods follow each other without gaps.
Usage: python check_intervals.py AFFILIATIONS_CSV
"""

import csv
import sys

def check_periods(rows):
    # one MP's rows of one kind (party or parliamentary group), in page order; returns the problems found, if any
    problems = []

    # rows are not always in chronological order on the page (e.g Sonea 1996), so sort them by start month,
    # a period with no start month sorts first, as the first period of a mandate should
    rows = sorted(rows, key=lambda r: r["from_month"])

    first, last = rows[0], rows[-1]

    # the first period has a 'from' month, so it starts later than the mandate
    if first["from_month"]:
        problems.append(f"first period starts in {first['from_month']}, not with the mandate")

    for i, row in enumerate(rows):
        # every period except the first one should say when it started
        if i > 0 and not row["from_month"]:
            problems.append(f"'{row['name']}' has no start date, but it is not the first period")
        # every period except the last one should say when it ended
        if i < len(rows) - 1 and not row["to_month"]:
            problems.append(f"'{row['name']}' has no end date, but it is not the last period")

    for before, after in zip(rows, rows[1:]):
        # both 'from' and 'to' dates appear but there's a gap or an overlap or rows out of order
        if before["to_month"] and after["from_month"] and before["to_month"] != after["from_month"]:
            problems.append(f"'{before['name']}' ends {before['to_month']}, "
                            f"but '{after['name']}' starts {after["from_month"]}")
    
    mandate_end_month = last["mandate_end"][:7] # the first 7 chars in last["mandate_end"] = YYYY-MM
    
    # the last period ends before the mandate does (a 'to' month that is not the mandate's end month)
    if last["to_month"] and last["to_month"] != mandate_end_month:
        problems.append(f"last period ends in {last['to_month']}, but the mandate ends "
                        f"{last['mandate_end'] or 'with the legislature'}")

    return problems

def main(path):
    # read all rows of the CSV, one per party or parliamentary group period
    with open(path, encoding="utf-8", newline="") as f:
        all_rows = list(csv.DictReader(f))

    periods = {}
    for row in all_rows:
        # key: mandate id (idm), legislature (leg), kind (party or parliamentary group)
        key = (row["idm"], row["leg"], row["kind"])
        periods.setdefault(key, []).append(row) # group the rows into one list per key

    total = 0

    # check each list and print its problems, counting them for the summary
    for (idm, leg, kind), rows in periods.items():
        problems = check_periods(rows)
        total += len(problems)
        for p in problems:
            print(f"{rows[0]['full_name']} idm {idm}, leg {leg}, {kind}: {p}")

    print(f"\n{len(periods)} lists checked, {total} problem(s)")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])