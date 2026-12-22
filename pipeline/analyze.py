"""Does company value grow faster after a mid-size company starts using AI?

Runs the comparison in PREREGISTRATION.md (version 2). Company value is the headline.

  python analyze.py --mode simulate   made-up data with a known effect, to prove the method finds it
  python analyze.py --mode shuffle    real figures handed to the wrong companies, so no result can show
  python analyze.py --mode flags      values that jump or fall more than tenfold, listed without AI labels
  python analyze.py --mode real       the one real run, after this file is frozen

Choices the plan left open, fixed here before the data is opened
  Industry      two-digit SIC code where it has 5 or more comparison companies, otherwise SIC division
  Growth        change in the log of value since the last report before adoption, shown as a percent
  Average       every company-year after adoption counts once, so years with more companies weigh more
  Range         95% range from 500 reweightings of companies (Bayesian bootstrap)
  Extreme caps  1st and 99th percentiles of one-year growth, applied to each year before adding up
  Head start    average yearly gap over up to three years before adoption. The result is unreliable
                if that gap is above zero and its 95% range excludes zero
  Stock splits  share counts that change by a whole-number split ratio are adjusted for value per share
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REVENUE = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
           "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet"]
EQUITY = ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"]
SPLITS = [1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50]
BOOT, PLACEBO, MIN_REACH, SEED = 500, 200, 20, 20261222


def day(s):
    return date.fromisoformat(s)


def rows(path):
    return list(csv.DictReader(open(path)))


# ---------- companies, filings and adoption ----------

def load_base():
    co = {r["cik"]: r for r in rows(ROOT / "data/universe/eligible.csv") if r["reason"] == "eligible"}
    byco = defaultdict(list)
    for r in rows(ROOT / "data/filings/index.csv"):
        byco[r["cik"]].append(r)
    fy_of, ends = {}, {}
    for c, fs in byco.items():
        fs.sort(key=lambda r: r["period_end"])
        ys = [int(f["fiscal_year"]) for f in fs]
        for i in range(len(ys) - 1):  # 52/53-week years can give two reports one label
            if ys[i] == ys[i + 1]:
                if ys[i] + 1 not in ys:
                    ys[i + 1] += 1
                elif ys[i] - 1 not in ys:
                    ys[i] -= 1
        for f, y in zip(fs, ys):
            fy_of[f["accession"]] = (c, y)
            ends[c, y] = day(f["period_end"])
    key = {r["report_id"]: r for r in rows(ROOT / "data/reports/key.csv")}
    adopt = {}
    for r in rows(ROOT / "data/labels/reports.csv"):
        if r["judgment"] == "2":
            c, y = fy_of[key[r["report_id"]]["accession"]]
            adopt[c] = min(adopt.get(c, 9999), y)
    return co, fy_of, ends, adopt, {k["cik"] for k in key.values()}


def load_facts():
    p = ROOT / "data/sealed/facts_v2.csv.gz"
    want = (ROOT / "data/sealed/SHA256_v2.txt").read_text().split()[0]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == want, "sealed file does not match its fingerprint"
    out = defaultdict(list)
    for r in csv.DictReader(io.StringIO(gzip.decompress(p.read_bytes()).decode())):
        out[r["cik"], r["tag"]].append(r)
    fix = ROOT / "data/corrections.csv"
    if fix.exists():
        new = {(r["cik"], r["tag"], r["start"], r["end"]): r["value"] for r in rows(fix)}
        for (c, t), rs in out.items():
            for r in rs:
                r["value"] = new.get((c, t, r["start"], r["end"]), r["value"])
    return out


def jumps(facts, co):
    """Values more than ten times larger or smaller than the same item a year earlier."""
    out = []
    for c in sorted(co):
        for tag in ["EntityPublicFloat", "EntityCommonStockSharesOutstanding", "Assets", *REVENUE]:
            by = defaultdict(list)
            for r in facts.get((c, tag), []):
                if r["value"] and float(r["value"]) > 0:
                    by[round(int(r["days"]) / 91) if r["days"] else 0].append(r)
            for rs in by.values():
                rs.sort(key=lambda r: r["end"])
                for i, r in enumerate(rs):
                    old = [q for q in rs[:i] if 330 <= (day(r["end"]) - day(q["end"])).days <= 400]
                    if old and not .1 <= float(r["value"]) / float(old[-1]["value"]) <= 10:
                        out.append([c, tag, r["start"], r["end"], old[-1]["value"], r["value"], r["accession"]])
    return out


# ---------- measures ----------

def yearly(facts, tag, fy_of, ends, ciks):
    """One cover-page value per company and fiscal year, matched by filing, then by date."""
    out = {}
    for c in ciks:
        for r in facts.get((c, tag), []):
            v = float(r["value"]) if r["value"] else 0
            if v <= 0:
                continue
            hit = fy_of.get(r["accession"])
            if hit and hit[0] == c:
                out[hit] = v
        for r in facts.get((c, tag), []):
            v = float(r["value"]) if r["value"] else 0
            if v <= 0 or r["accession"] in fy_of:
                continue
            e = day(r["end"])
            for y in range(2015, 2028):
                if (c, y) in ends and 0 <= (ends[c, y] - e).days < 366 and (c, y) not in out:
                    out[c, y] = v
    return out


def quarter(d):
    """Nearest calendar quarter end, as a running number, so odd fiscal calendars line up."""
    m = d.year * 12 + d.month - 1 + (d.day - 15) / 30
    return int(round((m - 2) / 3))


def flows(facts, c):
    """Quarterly revenue. The fourth quarter is the year less the first nine months."""
    for tag in REVENUE:
        q, ytd = {}, {}
        for r in facts.get((c, tag), []):
            if not r["days"] or not r["value"]:
                continue
            n, e, v = int(r["days"]), day(r["end"]), float(r["value"])
            if 75 <= n <= 105:
                q[e] = v
            elif 250 <= n <= 290:
                ytd[r["start"]] = v
            elif 345 <= n <= 380:
                ytd[r["start"], "year"] = (e, v)
        for k, val in list(ytd.items()):
            if isinstance(k, tuple) and k[0] in ytd and val[0] not in q:
                q[val[0]] = val[1] - ytd[k[0]]
        yield {quarter(e): v for e, v in q.items() if v > 0}


def stocks(facts, c, tags):
    out = {}
    for tag in reversed(tags):
        out.update({quarter(day(r["end"])): float(r["value"]) for r in facts.get((c, tag), []) if r["value"]})
    return out


def quarterly(facts, ciks):
    rev, net = {}, {}
    for c in ciks:
        g = {}
        for q in flows(facts, c):  # growth is always measured within one revenue definition
            for t, v in q.items():
                if t - 4 in q and t not in g:
                    g[t] = v / q[t - 4] - 1
        rev.update({(c, t): v for t, v in g.items()})
        eq, at = stocks(facts, c, EQUITY), stocks(facts, c, ["Assets"])
        for t in eq:
            if t - 4 in eq and at.get(t - 4, 0) > 0:
                net[c, t] = (eq[t] - eq[t - 4]) / at[t - 4]
    return rev, net


def cap(d):
    lo, hi = np.percentile(list(d.values()), [1, 99])
    return {k: float(min(max(v, lo), hi)) for k, v in d.items()}


def log_path(level):
    """Log value with each year's growth capped."""
    by = defaultdict(dict)
    for (c, y), v in level.items():
        by[c][y] = np.log(v)
    g = [(p[b] - p[a]) for p in by.values() for a, b in zip(sorted(p), sorted(p)[1:]) if b - a == 1]
    lo, hi = np.percentile(g, [1, 99])
    out = {}
    for c, p in by.items():
        ys = sorted(p)
        s = p[ys[0]]
        out[c, ys[0]] = s
        for a, b in zip(ys, ys[1:]):
            s += min(max(p[b] - p[a], lo * (b - a)), hi * (b - a))
            out[c, b] = s
    return out


def per_share(level, shares):
    out, by = {}, defaultdict(dict)
    for k, v in shares.items():
        by[k[0]][k[1]] = v
    for c, p in by.items():
        f, last = 1.0, None
        for y in sorted(p):
            if last:
                r = p[y] / last
                for s in SPLITS:
                    if abs(r / s - 1) < 0.03:
                        f *= s
                    elif abs(r * s - 1) < 0.03:
                        f /= s
            last = p[y]
            if (c, y) in level:
                out[c, y] = level[c, y] / (p[y] / f)
    return out


# ---------- the comparison ----------

class Panel:
    """Outcome by company and time. start[c] is the first adoption period, or a far-off number."""

    def __init__(self, y, co, start, base, after):
        self.ciks = sorted({c for c, _ in y})
        self.ix = {c: i for i, c in enumerate(self.ciks)}
        ts = sorted({t for _, t in y})
        self.t0, self.T = ts[0], ts[-1] - ts[0] + 1
        self.Y = np.full((len(self.ciks), self.T), np.nan)
        for (c, t), v in y.items():
            self.Y[self.ix[c], t - self.t0] = v
        self.G = np.array([start.get(c, 10 ** 6) for c in self.ciks])
        self.rev = np.log([float(co[c]["revenue_2019"]) for c in self.ciks])
        self.rev -= self.rev.mean()
        self.sic2 = np.array([co[c]["sic"].zfill(4)[:2] for c in self.ciks])
        self.div = np.array([co[c]["division"] for c in self.ciks])
        self.base, self.after = base, after

    def at(self, t):
        i = t - self.t0
        return self.Y[:, i] if 0 <= i < self.T else np.full(len(self.ciks), np.nan)

    def before(self, g):
        cols = [self.at(g - k) for k in range(1, self.base + 1)]
        a = np.vstack(cols)
        ok = ~np.isnan(a)
        n = ok.sum(0)
        need = 1 if self.base == 1 else self.base // 2
        return np.where(n >= need, np.where(ok, a, 0).sum(0) / np.maximum(n, 1), np.nan)

    def cells(self, G, lead=None):
        """Each adoption group at each later (or earlier) time, with its comparison companies."""
        out = []
        for g in sorted(set(G[G < 10 ** 5])):
            b = self.before(g)
            times = range(g + self.after, self.t0 + self.T) if lead is None else [g - k for k in lead]
            for t in times:
                d = self.at(t) - b
                if lead is not None:
                    d = -d / (g - 1 - t)  # yearly pace from then until just before adoption
                ok = ~np.isnan(d)
                tr = ok & (G == g)
                # comparison companies show no AI use by the later of the two dates
                ct = ok & (G > max(t, g))
                if not tr.any() or ct.sum() < 10:
                    continue
                s2, n2 = np.unique(self.sic2[ct], return_counts=True)
                big = set(s2[n2 >= 5])
                ind = np.array([a if a in big else "div" + v for a, v in zip(self.sic2, self.div)])
                tr &= np.isin(ind, np.unique(ind[ct]))
                if not tr.any():
                    continue
                names, code = np.unique(ind[ct], return_inverse=True)
                pos = {n: i for i, n in enumerate(names)}
                ci, ti = np.where(ct)[0], np.where(tr)[0]
                out.append((t - g, ci, code, d[ci], ti, np.array([pos[ind[i]] for i in ti]), d[ti], len(names)))
        return out

    def fit(self, cells, w=None, keep=None):
        """Gap at each distance from adoption, and the average over every company-year."""
        w = np.ones(len(self.ciks)) if w is None else w
        num, den, cnt = defaultdict(float), defaultdict(float), defaultdict(int)
        for e, ci, cc, dc, ti, tc, dt, k in cells:
            if keep is not None and e not in keep:
                continue
            wc, x = w[ci], self.rev[ci]
            sw = np.maximum(np.bincount(cc, wc, k), 1e-12)
            mx, my = np.bincount(cc, wc * x, k) / sw, np.bincount(cc, wc * dc, k) / sw
            xr, yr = x - mx[cc], dc - my[cc]
            slope = (wc * xr * yr).sum() / max((wc * xr * xr).sum(), 1e-12)
            gap = dt - (my[tc] + slope * (self.rev[ti] - mx[tc]))
            num[e] += (w[ti] * gap).sum()
            den[e] += w[ti].sum()
            cnt[e] += len(ti)
        return {e: num[e] / den[e] for e in num}, dict(cnt), sum(num.values()) / max(sum(den.values()), 1e-12)


def estimate(p, rng, boot=BOOT):
    cells = p.cells(p.G)
    _, n, _ = p.fit(cells)
    keep = {e for e, k in n.items() if k >= MIN_REACH}
    if not keep:
        return None
    path, n, gap = p.fit(cells, keep=keep)
    lead = [k for k in (2, 3, 4)] if p.base == 1 else None
    pre = p.cells(p.G, lead) if lead else []
    head = p.fit(pre)[2] if pre else None
    bs, bh, bp = [], [], []
    for _ in range(boot):
        w = rng.exponential(size=len(p.ciks))
        f, _, g = p.fit(cells, w, keep)
        bs.append(g)
        bp.append([f[e] for e in sorted(keep)])
        if pre:
            bh.append(p.fit(pre, w)[2])
    q = lambda a: [float(v) for v in np.percentile(a, [2.5, 97.5], axis=0)]
    ends = np.percentile(np.array(bp), [2.5, 97.5], axis=0)
    return {"gap": float(gap), "range": q(bs), "se": float(np.std(bs)),
            "companies": int(len({i for c in cells if c[0] in keep for i in c[4]})),
            "path": [{"after": int(e), "gap": float(path[e]), "low": float(ends[0][i]), "high": float(ends[1][i]),
                      "companies": n[e]} for i, e in enumerate(sorted(keep))],
            "head_start": None if head is None else {"gap": float(head), "range": q(bh)}}, keep


def placebo(p, keep, rng, times=PLACEBO):
    out = []
    for _ in range(times):
        out.append(p.fit(p.cells(rng.permutation(p.G)), keep=keep)[2])
    return np.array(out)


def pct(x):
    return 100 * (np.exp(x) - 1)


def headline(r):
    lo, hi = r["range"]
    h = r["head_start"]
    if h and h["gap"] > 0 and h["range"][0] > 0:
        return "Unreliable: AI companies were already pulling ahead before adopting. No number is claimed."
    if lo > 0:
        return f"Mid-size companies using AI gained {pct(r['gap']):.0f}% more value than similar companies."
    if hi < 0:
        return f"Mid-size companies using AI gained {-pct(r['gap']):.0f}% less value than similar companies."
    return ("Investors are not clearly rewarding AI at mid-size companies yet. "
            f"Gaps larger than {max(abs(pct(lo)), abs(pct(hi))):.0f}% are ruled out.")


def run(level, shares, rev_year, rev_q, net_q, co, adopt, qstart, mentions, rng):
    val = log_path(level)
    one = lambda y, keepers=None: Panel({k: v for k, v in y.items() if keepers is None or k[0] in keepers},
                                        co, adopt, 1, 1)
    p = one(val)
    main, keep = estimate(p, rng)
    fake = placebo(p, keep, rng)
    main["placebo_share_as_large"] = float((np.abs(fake) >= abs(main["gap"])).mean())
    main["smallest_gap_detectable_pct"] = float(pct(2.8 * main["se"]))
    jump = {c for (c, y), v in rev_year.items() if (c, y - 1) in rev_year and v / rev_year[c, y - 1] > 1.5}
    checks = {}
    for name, y, k in [("no big acquisitions", val, set(p.ciks) - jump),
                       ("value per share", log_path(per_share(level, shares)), None),
                       ("only companies that mention AI", val, mentions)]:
        r = estimate(one(y, k), rng)
        checks[name] = r and {a: r[0][a] for a in ("gap", "range", "companies")}
    support = {}
    for name, y in (("revenue growth", rev_q), ("net worth", net_q)):
        r = estimate(Panel(cap(y), co, qstart, 8, 4), rng)
        support[name] = r and {a: r[0][a] for a in ("gap", "range", "companies", "path")}
    return {"headline": headline(main), "value": main, "checks": checks, "support": support}


# ---------- modes ----------

def simulate(co, ends, adopt, qstart, rng, effect):
    """Made-up companies on the real calendar. Value steps up by `effect` after adoption."""
    lev, shr, ry, rq, nq = {}, {}, {}, {}, {}
    qa = {c: adopt[c] for c in adopt}
    yr = {y: rng.normal(0, .15) for y in range(2014, 2030)}
    for c in co:
        s, r = np.log(float(co[c]["revenue_2019"])), float(co[c]["revenue_2019"])
        ys = sorted(y for cc, y in ends if cc == c)
        tilt = rng.normal(0, .02)
        for y in ys:
            s += .05 + yr[y] + tilt + rng.normal(0, .42)
            on = c in qa and y > qa[c]
            lev[c, y] = np.exp(s + (np.log(1 + effect) if on else 0))
            shr[c, y] = 1e8
            r *= np.exp(rng.normal(.04, .12))
            ry[c, y] = r
            for k in range(4):
                t = quarter(ends[c, y]) - k
                rq[c, t] = rng.normal(.04, .15) + (.03 if c in qstart and t >= qstart[c] + 4 else 0)
                nq[c, t] = rng.normal(.02, .08)
    return lev, shr, ry, rq, nq


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--mode", required=True, choices=["simulate", "shuffle", "flags", "real"])
    a.add_argument("--effect", type=float, default=.20)
    a.add_argument("--seed", type=int, default=SEED)
    a = a.parse_args()
    rng = np.random.default_rng(a.seed)
    co, fy_of, ends, adopt, mentions = load_base()
    qstart = {c: quarter(ends[c, y]) - 3 for c, y in adopt.items()}
    if a.mode == "simulate":
        m = simulate(co, ends, adopt, qstart, rng, a.effect)
    else:
        facts = load_facts()
        level = yearly(facts, "EntityPublicFloat", fy_of, ends, co)
        shares = yearly(facts, "EntityCommonStockSharesOutstanding", fy_of, ends, co)
        ry = {}
        for c in co:
            for tag in reversed(REVENUE):
                for r in facts.get((c, tag), []):
                    if r["days"] and 345 <= int(r["days"]) <= 380 and float(r["value"]) > 0:
                        ry[c, date.fromordinal(day(r["end"]).toordinal() - 15).year] = float(r["value"])
        big = jumps(facts, co)
        if a.mode == "flags":
            w = csv.writer(open(ROOT / "flags.csv", "w", newline=""))
            w.writerow(["cik", "tag", "start", "end", "value_before", "value", "accession"])
            w.writerows(big)
            print(f"{len(big)} values to check, written to flags.csv")
            return
        m = [level, shares, ry, *quarterly(facts, co)]
        print(f"companies with a value: {len({c for c, _ in level})}; years: {len(level)}; "
              f"tenfold jumps to check: {len(big)}; with quarterly revenue: {len({c for c, _ in m[3]})}; "
              f"with net worth: {len({c for c, _ in m[4]})}")
        if a.mode == "shuffle":
            ids = sorted(co)
            new = dict(zip(ids, rng.permutation(ids)))
            m = [{(new[c], t): v for (c, t), v in d.items()} for d in m]
    res = run(*m, co, adopt, qstart, mentions, rng)
    if a.mode == "real":
        out = ROOT / "results/results.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
