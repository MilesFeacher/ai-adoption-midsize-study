"""Pull every eligible company's 10-Ks and financial data (plan version 2).

Uses the frozen keyword list, text cleaning and name masking in pull_filings.py.

Outputs
  data/filings/index.csv            one row per 10-K
  data/reports/reports_blind.csv    AI sentences by report, names masked. Companies carry
                                    random codes; "order" is the report's place in time.
  data/reports/key.csv              which report is which company and year
  data/sealed/facts_v2.csv.gz       market value, shares, revenue, equity and assets.
                                    SEALED until the labels are final and the code is frozen.
  data/sealed/SHA256_v2.txt         hash of the sealed file
  data/filings/problems.csv         anything that could not be read

Only counts of what was found are printed, never a financial value.
"""
import csv
import gzip
import hashlib
import io
import os
import random
import sys
import time
from collections import Counter
from datetime import date

import requests

from pull_filings import KW, KW_AI, REVENUE_TAGS, ROOT, Sec, masker, sentences, tenk_filings, to_text

SEED = 20261221
FACTS = [("us-gaap", t, "USD") for t in REVENUE_TAGS + [
    "StockholdersEquity",
    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
    "Assets",
]] + [("dei", "EntityPublicFloat", "USD"), ("dei", "EntityCommonStockSharesOutstanding", "shares")]
FORMS = {"10-K", "10-K/A", "10-Q", "10-Q/A", "10-KT"}


def fetch(sec, url, as_json=True):
    for attempt in range(4):
        try:
            return sec.get(url, as_json)
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def fact_rows(facts, cik):
    """Each value as first reported, for periods ending in 2016 or later."""
    for space, tag, unit in FACTS:
        first = {}
        for u in facts.get("facts", {}).get(space, {}).get(tag, {}).get("units", {}).get(unit, []):
            if u.get("form") not in FORMS or u["end"] < "2016-01-01":
                continue
            k = (u.get("start", ""), u["end"])
            if k not in first or u["filed"] < first[k]["filed"]:
                first[k] = u
        for (start, end), u in sorted(first.items()):
            days = (date.fromisoformat(end) - date.fromisoformat(start)).days if start else ""
            yield [cik, tag, start, end, days, u["val"], u["form"], u["filed"], u["accn"]]


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main():
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent or "@" not in agent:
        sys.exit("Set SEC_USER_AGENT to a name and email, as the SEC requires.")
    sec = Sec(agent)
    companies = [c for c in csv.DictReader(open(ROOT / "data" / "universe" / "eligible.csv")) if c["reason"] == "eligible"]
    codes = [f"C{i + 1:03d}" for i in range(len(companies))]
    random.Random(SEED).shuffle(codes)
    index, blind, key, facts_out, problems, have = [], [], [], [], [], Counter()
    for n, (co, code) in enumerate(zip(companies, codes), 1):
        cik = int(co["cik"])
        print(f"[{n}/{len(companies)}] {co['name']}", flush=True)
        try:
            filings = tenk_filings(sec, cik)
            facts = fetch(sec, f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json") or {}
        except Exception as e:
            problems.append([cik, "", type(e).__name__])
            continue
        rows = list(fact_rows(facts, cik))
        facts_out += rows
        have.update({r[1] for r in rows})
        order = 0
        mask = masker(co["name"], co["tickers"])
        for f in filings:
            try:
                raw = fetch(sec, f["url"], False)
            except Exception as e:
                raw = None
                problems.append([cik, f["accession"], type(e).__name__])
            if not raw:
                problems.append([cik, f["accession"], "empty"])
                continue
            found = list(dict.fromkeys(mask(s) for s in sentences(to_text(raw)) if KW.search(s) or KW_AI.search(s)))
            index.append([cik, co["name"], f["fiscal_year"], f["period_end"], f["filed"], f["accession"], f["url"],
                          len(found), hashlib.sha256(raw.encode()).hexdigest()])
            if found:
                order += 1
                rid = f"{code}-{order}"
                key.append([rid, cik, f["fiscal_year"], f["accession"]])
                blind += [[code, order, rid, s] for s in found]

    blind.sort(key=lambda r: (r[0], r[1]))
    key.sort()
    data = ROOT / "data"
    write(data / "filings" / "index.csv", ["cik", "name", "fiscal_year", "period_end", "filed", "accession", "url",
                                           "ai_sentences", "doc_sha256"], index)
    write(data / "filings" / "problems.csv", ["cik", "accession", "problem"], problems)
    write(data / "reports" / "reports_blind.csv", ["company", "order", "report_id", "text"], blind)
    write(data / "reports" / "key.csv", ["report_id", "cik", "fiscal_year", "accession"], key)

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["cik", "tag", "start", "end", "days", "value", "form", "filed", "accession"])
    w.writerows(facts_out)
    sealed = data / "sealed" / "facts_v2.csv.gz"
    sealed.parent.mkdir(parents=True, exist_ok=True)
    with open(sealed, "wb") as fh, gzip.GzipFile(filename="", fileobj=fh, mode="wb", mtime=0) as gz:
        gz.write(buf.getvalue().encode())
    digest = hashlib.sha256(sealed.read_bytes()).hexdigest()
    (data / "sealed" / "SHA256_v2.txt").write_text(
        f"{digest}  facts_v2.csv.gz\n\nSealed {time.strftime('%Y-%m-%d', time.gmtime())}. Not to be opened until the "
        "labels are final and the analysis code is frozen (PREREGISTRATION.md, Blinding).\n")
    print(f"{len(index)} 10-Ks; {len(key)} mention AI; {len(blind)} sentences; {len(problems)} problems.")
    print("Companies with each measure on file:", dict(have))


if __name__ == "__main__":
    main()
