"""Step 1: build the eligible universe and draw the sample.

Follows PREREGISTRATION.md, "Universe and sampling rule":

  1. Companies that filed a 10-K for fiscal 2019.
  2. Fiscal 2019 revenue between $250 million and $2 billion.
  3. Exclude financial firms (SIC 6000-6799).
  4. Exclude AI and semiconductor vendors (SIC 3674, 7370-7379).
  5. Require 10-K filings for fiscal 2017 to 2019. Later acquisitions and
     delistings stay in.
  6. Stratify by SIC division; draw in proportion to each division's size.
  7. Seed 20261221.

Only fiscal 2019 revenue (a baseline, used for eligibility) is read here.
No post-2019 financial data and no AI text is touched in this step.

Implementation notes (recorded in data/universe/README.md):
  * "Fiscal 2019 revenue" = the company's annual revenue in the SEC's
    CY2019 XBRL frame, the annual period the SEC aligns with calendar 2019.
    Companies report revenue under different tags, so the largest value
    across the common revenue tags is used.
  * Companies are included wherever they are headquartered: any company that
    files 10-Ks with the SEC counts (clarified 2026-12-21, see PREREGISTRATION.md).
  * A 10-K "for fiscal 2017 to 2019" = at least three 10-K filings whose
    period of report falls between 2017-01-01 and 2020-01-31 (the window
    covers retailers whose fiscal year ends in January).
  * A company with no SIC code on file is excluded and listed with that reason.

Requests identify the sender with SEC_USER_AGENT (name and email), as the SEC
requires, and stay under 10 requests per second.

Run:  SEC_USER_AGENT="Name email@example.com" python pipeline/build_universe.py
"""
import csv
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "universe"
SEED = 20261221
SAMPLE_SIZE = 100
REV_MIN, REV_MAX = 250e6, 2e9
TENK_FROM, TENK_TO = "2017-01-01", "2020-01-31"
REVENUE_TAGS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
    "SalesRevenueGoodsNet",
]
DIVISIONS = [  # SIC division letter, name, first and last 2-digit major group
    ("A", "Agriculture, forestry and fishing", 1, 9),
    ("B", "Mining", 10, 14),
    ("C", "Construction", 15, 17),
    ("D", "Manufacturing", 20, 39),
    ("E", "Transportation, communications and utilities", 40, 49),
    ("F", "Wholesale trade", 50, 51),
    ("G", "Retail trade", 52, 59),
    ("H", "Finance, insurance and real estate", 60, 67),
    ("I", "Services", 70, 89),
    ("J", "Public administration", 91, 99),
]


class Sec:
    def __init__(self, agent, get=None):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": agent, "Accept-Encoding": "gzip, deflate"})
        self.get_fn = get
        self.last = 0.0

    def get(self, url):
        if self.get_fn:
            return self.get_fn(url)
        for attempt in range(5):
            wait = 0.12 - (time.time() - self.last)  # about 8 requests per second
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            r = self.s.get(url, timeout=60)
            if r.status_code == 404:
                return None
            if r.status_code in (429, 500, 502, 503):
                time.sleep(2 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError(f"SEC kept refusing {url}")


def division(sic):
    major = sic // 100
    for letter, name, lo, hi in DIVISIONS:
        if lo <= major <= hi:
            return letter, name
    return None, None


def revenue_2019(sec):
    """CIK -> (name, location, revenue) using the largest value across tags."""
    best = {}
    for tag in REVENUE_TAGS:
        data = sec.get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY2019.json")
        for row in (data or {}).get("data", []):
            cik, val = int(row["cik"]), float(row["val"])
            if cik not in best or val > best[cik][2]:
                best[cik] = (row.get("entityName", ""), row.get("loc", ""), val)
    return best


def tenk_dates(sub, sec):
    """All 10-K period-of-report dates, from recent filings and older pages."""
    def from_block(block):
        return [d for f, d in zip(block.get("form", []), block.get("reportDate", [])) if f == "10-K" and d]

    dates = from_block(sub.get("filings", {}).get("recent", {}))
    have = {d for d in dates if TENK_FROM <= d <= TENK_TO}
    if len(have) < 3:
        for page in sub.get("filings", {}).get("files", []):
            if page.get("filingTo", "9999") < TENK_FROM:
                continue
            older = sec.get(f"https://data.sec.gov/submissions/{page['name']}")
            dates += from_block(older or {})
    return sorted(set(dates))


def screen(sec):
    revs = revenue_2019(sec)
    rows = []
    in_band = {c: v for c, v in revs.items() if REV_MIN <= v[2] <= REV_MAX}
    print(f"{len(revs)} companies report 2019 revenue; {len(in_band)} in the revenue band", flush=True)
    for i, (cik, (name, loc, rev)) in enumerate(sorted(in_band.items())):
        if i % 100 == 0:
            print(f"  checked {i} of {len(in_band)}", flush=True)
        row = dict(cik=cik, name=name, location=loc, revenue_2019=round(rev), sic="", sic_description="",
                   division="", tenk_2017_2019=0, last_10k="", tickers="", reason="")
        sub = sec.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        if not sub:
            row["reason"] = "no SEC filing record"
            rows.append(row)
            continue
        row["name"] = sub.get("name") or name
        row["tickers"] = " ".join(sub.get("tickers") or [])
        sic = int(sub["sic"]) if str(sub.get("sic") or "").isdigit() else None
        row["sic"] = sic or ""
        row["sic_description"] = sub.get("sicDescription") or ""
        dates = tenk_dates(sub, sec)
        window = [d for d in dates if TENK_FROM <= d <= TENK_TO]
        row["tenk_2017_2019"] = len(window)
        row["last_10k"] = dates[-1] if dates else ""
        if sic is None:
            row["reason"] = "no SIC code"
        elif 6000 <= sic <= 6799:
            row["reason"] = "financial firm (SIC 6000-6799)"
        elif sic == 3674 or 7370 <= sic <= 7379:
            row["reason"] = "AI or semiconductor vendor (SIC 3674, 7370-7379)"
        elif len(window) < 3:
            row["reason"] = "fewer than three 10-Ks for fiscal 2017-2019"
        else:
            letter, _ = division(sic)
            row["division"] = letter or ""
            row["reason"] = "eligible" if letter else "SIC outside divisions"
        rows.append(row)
    return rows


def allocate(counts, n):
    """Largest-remainder proportional allocation of n across divisions."""
    total = sum(counts.values())
    raw = {k: n * v / total for k, v in counts.items()}
    alloc = {k: math.floor(x) for k, x in raw.items()}
    left = n - sum(alloc.values())
    for k in sorted(raw, key=lambda k: (-(raw[k] - alloc[k]), k))[:left]:
        alloc[k] += 1
    return alloc


def draw(rows, n=SAMPLE_SIZE, seed=SEED):
    eligible = sorted((r for r in rows if r["reason"] == "eligible"), key=lambda r: int(r["cik"]))
    by_div = {}
    for r in eligible:
        by_div.setdefault(r["division"], []).append(r)
    alloc = allocate({k: len(v) for k, v in by_div.items()}, n)
    rng = random.Random(seed)
    sample = []
    for k in sorted(by_div):
        sample += rng.sample(by_div[k], alloc[k])
    return eligible, alloc, sorted(sample, key=lambda r: (r["division"], r["name"]))


def write(rows, eligible, alloc, sample):
    OUT.mkdir(parents=True, exist_ok=True)
    cols = list(rows[0].keys())
    for fname, data in [("screen.csv", rows), ("eligible.csv", eligible), ("sample.csv", sample)]:
        with open(OUT / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
    reasons = {}
    for r in rows:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    names = {d[0]: d[1] for d in DIVISIONS}
    counts = {}
    for r in eligible:
        counts[r["division"]] = counts.get(r["division"], 0) + 1
    lines = [
        "# Universe and sample",
        "",
        f"Built {time.strftime('%Y-%m-%d', time.gmtime())} by `pipeline/build_universe.py`, following PREREGISTRATION.md. Seed {SEED}.",
        "",
        "## Screening",
        "",
        "| Outcome | Companies |",
        "| --- | ---: |",
    ] + [f"| {k} | {v} |" for k, v in sorted(reasons.items(), key=lambda x: -x[1])] + [
        "",
        "## Draw by SIC division",
        "",
        "| Division | Eligible | Sampled |",
        "| --- | ---: | ---: |",
    ] + [f"| {k} {names[k]} | {counts[k]} | {alloc[k]} |" for k in sorted(counts)] + [
        f"| Total | {len(eligible)} | {sum(alloc.values())} |",
        "",
        "## How rules were applied",
        "",
        "- Fiscal 2019 revenue is each company's annual revenue in the SEC's CY2019 XBRL frame, the largest value across the common revenue tags.",
        "- Companies are included wherever they are headquartered; any 10-K filer counts. `location` shows each company's SEC location code.",
        "- The 10-K rule counts filings whose period of report falls between 2017-01-01 and 2020-01-31; three or more are required.",
        "- Companies with no SIC code are excluded and listed in `screen.csv`.",
        "- Later acquisitions and delistings are kept; `last_10k` shows each company's most recent 10-K.",
        "",
        "`screen.csv` lists every company checked and why it was kept or excluded. `eligible.csv` is the full eligible list. `sample.csv` is the 100-company sample.",
    ]
    (OUT / "README.md").write_text("\n".join(lines) + "\n")


def main():
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent or "@" not in agent:
        sys.exit("Set SEC_USER_AGENT to a name and email, as the SEC requires.")
    sec = Sec(agent)
    rows = screen(sec)
    eligible, alloc, sample = draw(rows)
    write(rows, eligible, alloc, sample)
    print(f"{len(eligible)} eligible; sampled {len(sample)}.")


if __name__ == "__main__":
    main()
