# Do mid-size companies become more valuable after they put AI to work?

Pre-registration, version 2 · December 21, 2026 · Miles Feacher

This plan tests whether mid-size public companies gain more market value after they start using AI than similar companies that have not. Revenue growth and net worth are supporting measures. The rules are set before any financial results are opened, and the study updates every year.

## What we measure

Company value is the headline and the only primary measure. The other two support it and cannot replace it after results are seen.

| Measure | Role | Definition | How often |
| --- | --- | --- | --- |
| Company value | Headline | Growth in the market value of publicly held shares, from the cover of the annual report | Yearly |
| Revenue growth | Support | Change from the same quarter a year earlier | Quarterly |
| Net worth | Support | Change in shareholders' equity from the same quarter a year earlier, as a share of total assets a year earlier | Quarterly |

The market value on the cover is taken at the middle of the fiscal year and leaves out shares held by insiders. All three measures come from free SEC data with no licensing limits. Values that jump or fall more than tenfold in a year are checked against the filing before use, without looking at the company's AI label. Extreme values are capped at the 1st and 99th percentiles.

## Companies and AI labels

The study covers all 827 eligible companies, so no sample is drawn. Each had fiscal 2019 revenue between $250 million and $2 billion and filed annual reports for fiscal 2017 to 2019. Financial firms and AI, software and chip vendors are excluded. Companies later bought or delisted stay in until their last filing.

Claude reads the AI sentences in each annual report from fiscal 2017 on, with company names hidden, and gives the report one judgment. The rules are in CODEBOOK.md.

| Judgment | Use when |
| --- | --- |
| Using now | The report shows the company using AI in its business or selling a product with AI in it. References to "our AI systems" or "our use of AI" count. So does staff using AI for their work, or the company tracking or approving that use. |
| Planning to | No current use, but a firm plan, an evaluation, or a project underway with a partner to add AI |
| Not using | Neither. "We may use AI", AI laws, competitors, attackers, customers who buy products for AI, a stake in an AI company, or an AI policy alone |

A company's adoption year is the first fiscal year judged Using now. Reports are read in order for each company, and reading stops at the first one judged Using now. Later reports are not needed to date adoption. Reports with no AI sentences count as Not using without being read.

**Final label check.** Miles judges 80 reports, chosen at random from those Claude read, without seeing Claude's answers. They come from 80 different companies, none of them in the first 100. Agreement must reach 0.70 on Cohen's kappa, a score that corrects for chance.

**If the check falls short,** there is no further round. Miles and Claude settle the disagreements together, the real score is published, and every result is marked preliminary.

## The comparison

Each company that starts using AI is compared with companies in the same industry that have not shown AI use by that year. Both are measured over the same period, so a rising market alone does not count as an AI effect.

- **Before:** the last annual report before the adoption year. For quarterly measures, the eight quarters before the adoption year begins.
- **Adoption year:** left out of the before and after, because the exact start date inside the year is unknown.
- **After:** every later year or quarter that at least 20 AI companies have reached.

Companies already using AI in fiscal 2017 have no before period. They count in the adoption totals but not in the comparison.

The headline estimate is the average gap in company value growth across all after years, using the Callaway and Sant'Anna (2021) method for companies that adopt at different times. It adjusts for industry, year and fiscal 2019 revenue.

**Checks, all reported:**

- Were AI companies already growing faster before they adopted? If so, the result is marked unreliable.
- Does the result beat 200 reruns with adoption years assigned at random?
- Does it hold without companies whose revenue jumped more than 50% in a year, a sign of an acquisition?
- Does it hold using value per share, so share sales and buybacks do not drive it?
- Does it hold without companies that never mention AI, in case silence hides use?

**Blinding.** Financial results stay sealed until the labels are final. The analysis is built on shuffled data, frozen, then run once on the real data.

## What each result will say

The wording is set now, so it cannot be softened or stretched later.

| Result | Rule | Headline |
| --- | --- | --- |
| Gain | Average gap above zero and the 95% range excludes zero | Mid-size companies using AI gained X% more value than similar companies |
| Loss | Average gap below zero and the 95% range excludes zero | Mid-size companies using AI gained X% less value than similar companies |
| No clear gap | The 95% range includes zero | Investors are not clearly rewarding AI at mid-size companies yet. Gaps larger than X% are ruled out |
| Unreliable | AI companies were already pulling ahead before adopting | Reported with the reason and no number claimed |

**Limits stated everywhere the results appear:**

- A gap is not proof that AI caused it. It may reflect enthusiasm about AI, or stronger companies adopting first.
- Some companies use AI without reporting it, which makes any real gap look smaller.
- AI is new. Early editions are an early read, and most adopters have only one or two years of results.
- With about 125 AI companies expected to have a before and after, the study can reliably detect a gap of roughly 12% or more. That estimate assumes typical stock swings and will be updated once the data is open.
- Public companies stand in for the private companies many readers run.

## The product

The study is published as a tracker for firms and business groups that advise mid-size companies on whether to adopt AI.

| Piece | Contents | Updated |
| --- | --- | --- |
| Tracker site | How many companies use AI, by industry, and how their value, revenue and net worth compare with peers | Revenue and net worth each quarter; everything each spring |
| One-page summary | The finding and the method in brief, for a first meeting | Each spring |
| Research brief | Full results, checks and limits | Each spring |

The work is described as independent research that began as a Kogod MBA project. It is not presented as American University research.

## What changed from version 1

Version 1 was committed on December 21, 2026 (appendix/PREREGISTRATION-v1.md). No financial results had been opened when these changes were made.

| Change | Why |
| --- | --- |
| Company value replaces operating margin as the headline. Revenue growth moves up as support, net worth is added, and margin, cost and per-employee measures are dropped | Returns the study to its original question. The value on the annual report cover avoids stock price licensing |
| All 827 eligible companies replace the sample of 100 | Only 15 of the 100 had a year both before and after adoption |
| Revenue and net worth are measured quarterly | Brings in recent adopters that have no later annual report |
| Whole reports are judged instead of single sentences | Two sentence rounds scored 0.31 and 0.30 on agreement |
| Staff use and tracked use of AI count as Using now | The first whole-report round scored 0.58, and this was a main source of disagreement |
| The tests on number of business functions and on announcements are dropped | Too few companies to support them |

## Later changes

Any change after the version 2 commit is listed here. No financial results had been opened when these were made.

| Date | Change | Why |
| --- | --- | --- |
| December 22, 2026 | The final label check scored 0.48 against a target of 0.70. As planned, there is no further round and every result is marked preliminary | Miles and Claude agreed on 55 of 80 reports |
| December 22, 2026 | The labeling rules were clarified while settling the disagreements, and the clarifications were applied to similar wording in other reports. They are listed in CODEBOOK.md | Several disagreements came from wording the rules did not cover |
| December 22, 2026 | The study can reliably detect a gap of about 22% to 27%, not 12%. 199 companies have results before and after adoption, more than the 125 expected | Tests on simulated and shuffled data. The first estimate left out how far company values drift apart over several years |
| December 22, 2026 | The analysis code was frozen as pipeline/analyze.py (SHA-256 `0cb6150dfd4f028a768151aca227fd401e06a7f33f5ddae113c0ce507e73cf9c`), with the final labels in data/labels/reports.csv. Choices the plan left open are listed at the top of the code | Fixed before the financial results are opened |
| December 22, 2026 | The financial results were opened after the freeze. Before the run, 135 filing errors at 58 companies were corrected, mostly figures entered 1,000 times too large. 61 were checked against the filing cover. The other 74 were corrected by comparison with nearby years or quarters, a lighter check than planned. AI labels were not consulted. Each one is listed in data/corrections.csv | The plan calls for checking values that jump more than tenfold |
| December 22, 2026 | Remaining tenfold jumps in market value matched the filing covers and were kept. Jumps in revenue and assets that did not look like entry errors were kept without a filing check, and extreme growth was capped as planned | Many were real, such as pandemic closures and mergers |
| December 22, 2026 | The analysis ran once on the real data. The result is in README.md and results/results.json | First edition |
