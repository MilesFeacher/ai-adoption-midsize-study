# Universe and sample

Built 2026-12-21 by `pipeline/build_universe.py`, following PREREGISTRATION.md. Seed 20261221.

## Screening

| Outcome | Companies |
| --- | ---: |
| eligible | 827 |
| financial firm (SIC 6000-6799) | 297 |
| AI or semiconductor vendor (SIC 3674, 7370-7379) | 225 |
| fewer than three 10-Ks for fiscal 2017-2019 | 204 |

## Draw by SIC division

| Division | Eligible | Sampled |
| --- | ---: | ---: |
| A Agriculture, forestry and fishing | 3 | 0 |
| B Mining | 72 | 9 |
| C Construction | 14 | 2 |
| D Manufacturing | 372 | 45 |
| E Transportation, communications and utilities | 122 | 15 |
| F Wholesale trade | 27 | 3 |
| G Retail trade | 71 | 8 |
| I Services | 146 | 18 |
| Total | 827 | 100 |

## How rules were applied

- Fiscal 2019 revenue is each company's annual revenue in the SEC's CY2019 XBRL frame, the largest value across the common revenue tags.
- Companies are included wherever they are headquartered; any 10-K filer counts. `location` shows each company's SEC location code.
- The 10-K rule counts filings whose period of report falls between 2017-01-01 and 2020-01-31; three or more are required.
- Companies with no SIC code are excluded and listed in `screen.csv`.
- Later acquisitions and delistings are kept; `last_10k` shows each company's most recent 10-K.

`screen.csv` lists every company checked and why it was kept or excluded. `eligible.csv` is the full eligible list. `sample.csv` is the 100-company sample.
