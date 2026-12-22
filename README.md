# Do mid-size companies become more valuable after they put AI to work?

A yearly tracker of 827 mid-size public companies: which ones use AI, and how their market value, revenue and net worth compare with similar companies that do not.

**Status:** labeling is done and the analysis is being built. Financial results stay sealed until the analysis is frozen. The first results will be marked preliminary, because the check on the AI labels scored 0.48 on agreement and the target was 0.70. Details are in the [codebook](CODEBOOK.md).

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
| pipeline | The code that collects the data |
| data | Company list, report index and labels |
| [appendix](appendix) | Earlier versions of the plan |

Independent research by Miles Feacher that began as a Kogod MBA project.
