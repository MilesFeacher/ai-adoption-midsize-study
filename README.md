# Do mid-size companies become more valuable after they put AI to work?

A yearly tracker of 827 mid-size public companies: which ones use AI, and how their market value, revenue and net worth compare with similar companies that do not.

## The first result

**Investors are not clearly rewarding AI at mid-size companies yet. Gaps larger than 26% are ruled out.**

This result is preliminary. The check on the AI labels scored 0.48 on agreement against a target of 0.70 (see the [codebook](CODEBOOK.md)).

| Measure | Gap between AI companies and similar companies | 95% range |
| --- | --- | --- |
| **Company value (headline)** | **+8%** | **-9% to +26%** |
| Revenue growth | +0.1 points | -3.4 to +3.8 |
| Net worth, as a share of assets | -0.8 points | -3.6 to +1.8 |

The 8% gap could easily be chance. When AI start years were assigned at random, 40% of 200 reruns gave a gap at least that large.

| Check on company value | Gap | 95% range |
| --- | --- | --- |
| Without companies whose revenue jumped more than 50% in a year | -4% | -18% to +15% |
| Value per share | -4% | -20% to +11% |
| Only companies that mention AI | +3% | -13% to +19% |
| Were AI companies already growing faster before adopting? | No clear head start | |

By these labels, 331 of the 827 companies (40%) report using AI. New adopters rose from 9 in fiscal 2022 to 43 in 2023, 69 in 2024 and 87 in 2025.

### How to read this

- "No clear gap" does not mean AI has no effect. The study can reliably detect a gap of about 24% or more, so a smaller one could be missed.
- A gap would not prove that AI caused it. It could reflect enthusiasm about AI, or stronger companies adopting first.
- Some companies use AI without reporting it, which makes any real gap look smaller.
- Most adopters have only one or two years of results so far. The study updates every year.

## How it works

1. **The companies.** Every public company with $250 million to $2 billion in fiscal 2019 revenue and a full set of annual reports. Banks, insurers and companies that sell AI, software or chips are left out.
2. **Who uses AI.** Each annual report's AI sentences are read with the company's name hidden, then judged: using now, planning to, or not using.
3. **The comparison.** Companies that start using AI are compared with companies in the same industry that have not, over the same years.
4. **The headline.** Growth in market value. Revenue growth and net worth support it.

All data comes from free, public SEC filings.

## Where things are

| Folder or file | What it holds |
| --- | --- |
| [PREREGISTRATION.md](PREREGISTRATION.md) | The full plan, set before any results were opened |
| [CODEBOOK.md](CODEBOOK.md) | How AI use is judged |
| [results](results) | The full output of the one run |
| pipeline | The code that collects and analyzes the data |
| data | Company list, report index, labels and corrections to filing errors |
| [appendix](appendix) | Earlier versions of the plan |

Independent research by Miles Feacher that began as a Kogod MBA project.
