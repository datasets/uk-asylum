"""Build UK asylum claims, initial decisions and people awaiting a decision from the Home Office
"Immigration system statistics" detailed datasets Asy_D01, Asy_D01a, Asy_D02 (claims and decisions) and Asy_D03
(awaiting a decision). The files get new addresses each quarter, so they are looked up by title through the GOV.UK content API.

"Main applicants" are asylum cases; "people" adds their dependants. The source has no dependants for 2001, so the
people and dependants columns are blank for that year.

Writes seven CSVs to data/. Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://www.gov.uk/api/content/government/statistical-data-sets/immigration-system-statistics-data-tables"
CLAIMS_TITLE = r"Asylum claims and initial decisions detailed datasets, year ending \w+ \d{4}"
WAITING_TITLE = r"Asylum claims awaiting a decision detailed datasets, year ending \w+ \d{4}"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

D01 = ["Year", "Quarter", "Nationality", "Region", "Age", "Sex", "Applicant type", "UASC", "Location of claim", "Claims"]
D01A = ["Year", "Quarter", "Nationality", "Region", "Route prior to claim group", "Route prior to claim",
        "Route prior to claim subgroup", "Claims"]
D02 = ["Year", "Quarter", "Nationality", "Region", "Case outcome group", "Case outcome", "Age", "Sex", "Applicant type",
       "UASC", "Decisions"]
D03 = ["Date (as at...)", "Nationality", "Region", "Sex", "Applicant type", "Application stage", "Duration", "Claims"]

TYPES = {"Main Applicant": "main_applicants", "Dependant": "dependants"}
GROUPS = {"Grant of Protection": "Granted protection", "Grant of Other Leave": "Granted other leave", "Refused": "Refused",
          "Withdrawn": "Withdrawn", "Administrative Outcome": "Administrative outcome"}
OUTCOMES = {"Total (pre-2010)": "All withdrawals (not split before 2010)"}
ROUTES = {"Work Visa Total (pre-2020)": "All work visas (not split before 2020)"}
DURATIONS = ["Less than 3 months", "3 months to less than 6 months", "6 months to less than 12 months", "12 months or more"]
QUARTER_END = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"})
    return urllib.request.urlopen(req, timeout=180).read()


def resolve(title):
    found = [a["url"] for a in json.loads(get(API))["details"]["attachments"] if re.fullmatch(title, a["title"].strip())]
    assert len(found) == 1, (title, found)
    return found[0]


def sheet_rows(book, sheet, header):
    """Yield the rows under `header` in one worksheet, as lists of text."""
    names = {s.get("name"): s.get(REL) for s in ET.fromstring(book.read("xl/workbook.xml")).iter(NS + "sheet")}
    targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
    strings = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    path = "xl/" + targets[names[sheet]].removeprefix("/xl/")
    seen = False
    for _, el in ET.iterparse(book.open(path)):
        if el.tag != NS + "row":
            continue
        row = [""] * len(header)
        for c in el.iter(NS + "c"):
            col = 0
            for ch in re.match(r"[A-Z]+", c.get("r"))[0]:
                col = col * 26 + ord(ch) - 64
            v = c.find(NS + "v")
            text = "" if v is None else strings[int(v.text)] if c.get("t") == "s" else v.text
            if col <= len(header):
                row[col - 1] = text.strip()
            else:
                assert not text.strip(), (sheet, c.get("r"), text)
        el.clear()
        if seen and any(row):
            assert all(row), (sheet, row)
            yield row
        elif row == header:
            seen = True
    assert seen, f"{sheet}: header row not found, the source layout has changed"


def quarter_end(q):
    m = re.fullmatch(r"(\d{4}) Q([1-4])", q)
    assert m, q
    return f"{m[1]}-{QUARTER_END[m[2]]}"


def count(text):
    n = int(float(text))
    assert n == float(text) and n >= 0, text
    return n


def split(cell, date):
    """main applicants, dependants, people; dependants are not published for 2001"""
    main = cell["main_applicants"]
    if date < "2002":
        assert cell["dependants"] == 0
        return [main, "", ""]
    return [main, cell["dependants"], main + cell["dependants"]]


def counted_from(date):
    """People waiting: up to December 2022 the source counts claims made since 1 April 2006; from March 2023, when it
    moved to a new caseworking system, claims made since 5 March 2007 (Asy_D03 note 1)."""
    return "2006-04-01" if date < "2023" else "2007-03-05"


def write(name, header, rows, keys, minimum):
    rows = sorted(rows, key=lambda r: tuple(DURATIONS.index(v) if v in DURATIONS else v for v in r[:keys]))
    assert len(rows) >= minimum, (name, len(rows))
    assert len({tuple(r[:keys]) for r in rows}) == len(rows), f"{name}: repeated keys"
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows, {rows[0][0]} to {max(r[0] for r in rows)}")


def main():
    new = lambda: defaultdict(lambda: defaultdict(int))
    region = {}

    def place(nationality, reg):
        assert region.setdefault(nationality, reg) == reg, (nationality, reg)
        return nationality

    with zipfile.ZipFile(io.BytesIO(get(resolve(CLAIMS_TITLE)))) as book:
        claims, claims_nat = new(), new()
        for _, q, nat, reg, _, _, kind, _, _, n in sheet_rows(book, "Data_Asy_D01", D01):
            d, k, n = quarter_end(q), TYPES[kind], count(n)
            claims[d][k] += n
            claims_nat[d, place(nat, reg)][k] += n
        groups, outcomes, dec_nat = new(), new(), new()
        for _, q, nat, reg, group, outcome, _, _, kind, _, n in sheet_rows(book, "Data_Asy_D02", D02):
            d, k, n, g = quarter_end(q), TYPES[kind], count(n), GROUPS[group]
            assert outcome not in OUTCOMES or (g == "Withdrawn" and d < "2010"), (d, group, outcome)
            groups[d, g][k] += n
            outcomes[d, g, OUTCOMES.get(outcome, outcome)][k] += n
            dec_nat[d, place(nat, reg)][g, k] += n
        routes = defaultdict(int)
        for _, q, _, _, group, route, detail, n in sheet_rows(book, "Data_Asy_D01a", D01A):
            routes[quarter_end(q), group, route, ROUTES.get(detail, detail)] += count(n)
    with zipfile.ZipFile(io.BytesIO(get(resolve(WAITING_TITLE)))) as book:
        waiting, waiting_nat, waiting_dur, review = new(), new(), new(), new()
        for date, nat, reg, _, kind, stage, duration, n in sheet_rows(book, "Data_Asy_D03", D03):
            d, k, n = datetime.strptime(date, "%d %b %Y").date().isoformat(), TYPES[kind], count(n)
            if stage == "Pending further review":
                review[d][k] += n
                continue
            assert stage == "Pending initial decision" and duration in DURATIONS, (stage, duration)
            waiting[d][k] += n
            waiting_nat[d, place(nat, reg)][k] += n
            waiting_dur[d, duration][k] += n

    dates = sorted(claims)
    last = int(dates[-1][:4]) * 4 + int(dates[-1][5:7]) // 3
    expected = [f"{(i - 1) // 4}-{QUARTER_END[str((i - 1) % 4 + 1)]}" for i in range(2001 * 4 + 1, last + 1)]
    assert dates == expected and len(dates) >= 103, "claims: a quarter is missing"
    assert sorted({d for d, _ in groups}) == dates, "decisions cover different quarters from claims"
    assert sorted(waiting) == [d for d in dates if d >= "2010-06-30"], "people waiting: a quarter is missing"
    assert min(d for d, *_ in routes) == "2018-03-31" and max(d for d, *_ in routes) == dates[-1]

    def rate(granted, refused):
        return round(granted / (granted + refused) * 100, 1) if granted + refused else ""

    quarterly = []
    for d in dates:
        g = {name: split(groups[d, name], d) for name in GROUPS.values()}
        add = lambda i, *names: "" if g[names[0]][i] == "" else sum(g[n][i] for n in names)
        grants, refused = ("Granted protection", "Granted other leave"), ("Refused",)
        # The source separates administrative outcomes from 2020 only
        admin = [g["Administrative outcome"][i] if d >= "2020" else "" for i in (2, 0)]
        assert d >= "2020" or not g["Administrative outcome"][0]
        w = split(waiting[d], d) if d in waiting else [""] * 3
        r = split(review[d], d)[2] if d in review else ""
        c = split(claims[d], d)
        quarterly.append([
            d, int(d[:4]), f"Q{int(d[5:7]) // 3}", c[2], c[0], add(2, *grants, *refused), add(0, *grants, *refused),
            add(2, *grants), add(0, *grants), add(2, *refused), add(0, *refused), rate(add(0, *grants), add(0, *refused)),
            g["Withdrawn"][2], g["Withdrawn"][0], *admin, w[2], w[0], counted_from(d) if d in waiting else "", r])
    write("quarterly", ["date", "year", "quarter", "claims_people", "claims_main_applicants", "decisions_people",
                        "decisions_main_applicants", "grants_people", "grants_main_applicants", "refusals_people",
                        "refusals_main_applicants", "grant_rate", "withdrawals_people", "withdrawals_main_applicants",
                        "administrative_people", "administrative_main_applicants", "waiting_people",
                        "waiting_main_applicants", "waiting_counts_claims_since", "further_review_people"], quarterly, 1, 103)

    trio = ["main_applicants", "dependants", "people"]
    write("claims-by-nationality", ["date", "nationality", "region", *trio],
          [[d, n, region[n], *split(v, d)] for (d, n), v in claims_nat.items()], 2, 9000)
    write("waiting-by-nationality", ["date", "nationality", "region", *trio, "counts_claims_since"],
          [[d, n, region[n], *split(v, d), counted_from(d)] for (d, n), v in waiting_nat.items()], 2, 6000)
    write("waiting-by-duration", ["date", "time_waiting", *trio, "counts_claims_since"],
          [[d, t, *split(waiting_dur[d, t], d), counted_from(d)] for d in waiting for t in DURATIONS], 2, 264)
    write("decisions-by-outcome", ["date", "outcome_group", "outcome", *trio],
          [[*k, *split(v, k[0])] for k, v in outcomes.items()], 3, 1000)
    write("claims-by-route", ["date", "route_group", "route", "route_detail", "people"],
          [[*k, n] for k, n in routes.items()], 4, 300)
    rows = []
    for (d, n), v in dec_nat.items():
        out = {}
        for k in ("main_applicants", "dependants"):
            granted = v["Granted protection", k] + v["Granted other leave", k]
            out[k] = [granted, v["Refused", k], v["Withdrawn", k]]
        m = out["main_applicants"]
        people = ["", "", ""] if d < "2002" else [a + b for a, b in zip(m, out["dependants"])]
        if not any(m) and not any(out["dependants"]):  # administrative outcomes only
            continue
        rows.append([d, n, region[n], *people, *m, rate(m[0], m[1])])
    write("decisions-by-nationality", ["date", "nationality", "region", "grants_people", "refusals_people",
                                       "withdrawals_people", "grants_main_applicants", "refusals_main_applicants",
                                       "withdrawals_main_applicants", "grant_rate"], rows, 2, 9000)


if __name__ == "__main__":
    main()
