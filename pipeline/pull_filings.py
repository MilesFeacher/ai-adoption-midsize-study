"""Step 2: pull each sampled company's 10-Ks and financial data.

Follows PREREGISTRATION.md, "Measuring AI adoption" and "Outcomes".

For every 10-K (fiscal 2017 to the latest filed) of the 100 sampled companies:
  * Download the main 10-K document and extract every sentence that matches
    the frozen keyword list below.
  * Mask the company's name and tickers in each sentence, so labeling is blind.
  * Pull the employee count stated in the 10-K text ("approximately 1,200
    employees"), used only as an outcome.

Outputs
  data/filings/index.csv          one row per 10-K: company, fiscal year, period end,
                                  accession, document URL, AI sentences found
  data/passages/passages_blind.csv  unique AI sentences, masked, in random order,
                                  with blank label columns. No company, no year.
  data/passages/key.csv           which passage came from which 10-K
  data/sealed/outcomes.csv.gz     revenue, operating income, SG&A, employees by
                                  company-year. SEALED: not opened until the
                                  analysis code is frozen.
  data/sealed/SHA256.txt          hash of the sealed file, so any later change shows

Run:  SEC_USER_AGENT="Name email@example.com" python pipeline/pull_filings.py
"""
import csv
import gzip
import hashlib
import html
import io
import os
import random
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "universe" / "sample.csv"
FIRST_PERIOD = "2017-01-01"
SEED = 20261221

# Frozen keyword list (PREREGISTRATION.md). "AI" is matched as a capitalized
# whole word; everything else in any case.
KEYWORDS_ANY_CASE = [
    r"artificial intelligence",
    r"machine learning",
    r"generative AI",
    r"large language models?",
    r"predictive analytics",
    r"computer vision",
    r"intelligent automation",
]
KW = re.compile(r"\b(" + "|".join(KEYWORDS_ANY_CASE) + r")\b", re.I)
KW_AI = re.compile(r"(?<![A-Za-z])AI(?![A-Za-z])")
EMPLOYEES = re.compile(
    r"(?:approximately|about|had|employed|employ)\s+([0-9]{1,3}(?:,[0-9]{3})+|[0-9]{2,6})\s+"
    r"(?:full[- ]time\s+|total\s+|global\s+)?(?:employees|associates|team members|people|personnel)",
    re.I,
)
GENERIC_NAME_WORDS = {
    "inc", "corp", "corporation", "co", "company", "companies", "holdings", "holding", "group",
    "international", "industries", "technologies", "technology", "the", "and", "lp", "llc", "plc",
    "ltd", "limited", "partners", "systems", "services", "resources", "products", "global", "de",
    "new", "american", "energy", "brands", "health", "enterprises", "infrastructure", "trust",
}
REVENUE_TAGS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
    "SalesRevenueGoodsNet",
]
OUTCOME_TAGS = {
    "operating_income": ["OperatingIncomeLoss"],
    "sga": ["SellingGeneralAndAdministrativeExpense"],
}


class Sec:
    def __init__(self, agent):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": agent, "Accept-Encoding": "gzip, deflate"})
        self.last = 0.0

    def get(self, url, as_json=True):
        for attempt in range(6):
            wait = 0.12 - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            r = self.s.get(url, timeout=120)
            if r.status_code == 404:
                return None
            if r.status_code in (403, 429, 500, 502, 503):
                time.sleep(3 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json() if as_json else r.text
        raise RuntimeError(f"SEC kept refusing {url}")


def fiscal_year(period_end):
    """Fiscal year named for the year it mostly covers: a January or
    February year-end counts toward the previous year."""
    y, m = int(period_end[:4]), int(period_end[5:7])
    return y - 1 if m <= 2 else y


def tenk_filings(sec, cik):
    sub = sec.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json") or {}
    blocks = [sub.get("filings", {}).get("recent", {})]
    for page in sub.get("filings", {}).get("files", []):
        if page.get("filingTo", "9999") >= FIRST_PERIOD:
            blocks.append(sec.get(f"https://data.sec.gov/submissions/{page['name']}") or {})
    seen, out = set(), []
    for b in blocks:
        for form, acc, rep, filed, doc in zip(b.get("form", []), b.get("accessionNumber", []),
                                              b.get("reportDate", []), b.get("filingDate", []),
                                              b.get("primaryDocument", [])):
            if form != "10-K" or not rep or rep < FIRST_PERIOD or rep in seen:
                continue
            seen.add(rep)
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"
            out.append(dict(period_end=rep, fiscal_year=fiscal_year(rep), accession=acc, filed=filed, url=url))
    return sorted(out, key=lambda r: r["period_end"])


def to_text(raw):
    raw = re.sub(r"(?is)<(script|style|ix:header)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h[1-6])>", ". ", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = html.unescape(raw).replace("\xa0", " ")
    return re.sub(r"\s+", " ", raw)


def sentences(text):
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"\u201c])", text):
        s = s.strip(" .")
        if 20 <= len(s) <= 1500:
            yield s


def masker(name, tickers):
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'&.-]+", name) if w.lower().strip(".") not in GENERIC_NAME_WORDS
             and len(w) > 2]
    words += [t for t in tickers.split() if len(t) > 1]
    if not words:
        return lambda s: s
    def alt(w):
        w = w.strip(".")
        if w.lower().endswith("s") and "'" not in w:
            return re.escape(w[:-1]) + r"['\u2019]?s"
        return re.escape(w).replace("'", "['\u2019]")
    pat = re.compile(r"\b(" + "|".join(alt(w) for w in words) + r")\b", re.I)
    return lambda s: pat.sub("[COMPANY]", s)


def employees(text):
    """Largest employee count stated in the business section, if any."""
    vals = [int(m.group(1).replace(",", "")) for m in EMPLOYEES.finditer(text)]
    vals = [v for v in vals if 10 <= v <= 500000]
    return max(vals) if vals else ""


def annual_values(facts, tags, period_ends):
    """Value for each 10-K period end from the company's XBRL facts."""
    out = {}
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in tags:
        for u in gaap.get(tag, {}).get("units", {}).get("USD", []):
            if u.get("form") not in ("10-K", "10-K/A") or not u.get("start"):
                continue
            days = (time.mktime(time.strptime(u["end"], "%Y-%m-%d")) - time.mktime(time.strptime(u["start"], "%Y-%m-%d"))) / 86400
            if not 330 <= days <= 380 or u["end"] not in period_ends:
                continue
            prev = out.get(u["end"])
            if prev is None or (tag in REVENUE_TAGS and u["val"] > prev):
                out[u["end"]] = u["val"]
    return out


def main():
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent or "@" not in agent:
        sys.exit("Set SEC_USER_AGENT to a name and email, as the SEC requires.")
    sec = Sec(agent)
    sample = list(csv.DictReader(open(SAMPLE)))
    index, key, outcomes = [], [], []
    text_ids = {}
    for n, co in enumerate(sample, 1):
        cik = int(co["cik"])
        print(f"[{n}/{len(sample)}] {co['name']}", flush=True)
        mask = masker(co["name"], co["tickers"])
        filings = tenk_filings(sec, cik)
        facts = sec.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json") or {}
        ends = {f["period_end"] for f in filings}
        rev = annual_values(facts, REVENUE_TAGS, ends)
        opi = annual_values(facts, OUTCOME_TAGS["operating_income"], ends)
        sga = annual_values(facts, OUTCOME_TAGS["sga"], ends)
        for f in filings:
            raw = sec.get(f["url"], as_json=False) or ""
            text = to_text(raw)
            found = []
            for s in sentences(text):
                if KW.search(s) or KW_AI.search(s):
                    found.append(mask(s))
            for s in dict.fromkeys(found):
                if s not in text_ids:
                    text_ids[s] = None
                key.append(dict(text=s, cik=cik, fiscal_year=f["fiscal_year"], accession=f["accession"]))
            index.append(dict(cik=cik, name=co["name"], fiscal_year=f["fiscal_year"], period_end=f["period_end"],
                              filed=f["filed"], accession=f["accession"], url=f["url"], ai_sentences=len(set(found)),
                              doc_sha256=hashlib.sha256(raw.encode()).hexdigest()))
            outcomes.append(dict(cik=cik, fiscal_year=f["fiscal_year"], period_end=f["period_end"],
                                 revenue=rev.get(f["period_end"], ""), operating_income=opi.get(f["period_end"], ""),
                                 sga=sga.get(f["period_end"], ""), employees=employees(text)))

    # Blind passage file: unique sentences, random order, random ids.
    rng = random.Random(SEED)
    texts = list(text_ids)
    rng.shuffle(texts)
    ids = {t: f"P{i + 1:05d}" for i, t in enumerate(texts)}

    (ROOT / "data" / "filings").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "passages").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "sealed").mkdir(parents=True, exist_ok=True)

    with open(ROOT / "data" / "filings" / "index.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(index[0].keys()))
        w.writeheader()
        w.writerows(index)
    with open(ROOT / "data" / "passages" / "passages_blind.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["passage_id", "text", "label", "functions", "labeler", "note"])
        for t in texts:
            w.writerow([ids[t], t, "", "", "", ""])
    with open(ROOT / "data" / "passages" / "key.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["passage_id", "cik", "fiscal_year", "accession"])
        for k in key:
            w.writerow([ids[k["text"]], k["cik"], k["fiscal_year"], k["accession"]])

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(outcomes[0].keys()))
    w.writeheader()
    w.writerows(outcomes)
    sealed = ROOT / "data" / "sealed" / "outcomes.csv.gz"
    with gzip.GzipFile(sealed, "wb", mtime=0) as gz:
        gz.write(buf.getvalue().encode())
    digest = hashlib.sha256(sealed.read_bytes()).hexdigest()
    (ROOT / "data" / "sealed" / "SHA256.txt").write_text(
        f"{digest}  outcomes.csv.gz\n\nSealed {time.strftime('%Y-%m-%d', time.gmtime())}. Not to be opened until the "
        "analysis code is frozen (PREREGISTRATION.md, Blinding step 3).\n")

    print(f"{len(index)} 10-Ks; {len(texts)} unique AI sentences; {len(key)} sentence-filing pairs.")


if __name__ == "__main__":
    main()
