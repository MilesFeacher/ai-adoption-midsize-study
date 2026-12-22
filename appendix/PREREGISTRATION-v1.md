> Version 1, committed December 21, 2026 and replaced the same day by version 2 (PREREGISTRATION.md). Kept as a record.

# Pre-registration: AI adoption and financial performance in mid-size US companies

Committed December 21, 2026 · Miles Feacher

## Purpose and research questions

This study measures when mid-size US companies put AI into operation and what happened to their financial results in the fiscal years that followed. The audience is firms and business groups that advise companies deciding whether to adopt.

All rules below are fixed before any data is pulled. The file is committed to a public repository with a date, so anyone can confirm the rules came first.

Research questions:

1. After a mid-size company first reports AI as implemented in its operations, how does its operating margin change in the fiscal years that follow, compared with similar companies that have not yet adopted?
2. How long does any gain take to appear, and do costs rise first?
3. Does the effect grow with the number of business functions using AI?
4. Do companies that only announce or plan AI show the same pattern as companies that implement it?

## Hypotheses

Each hypothesis is stated so that the data can contradict it.

| ID | Hypothesis | Main test |
| --- | --- | --- |
| H1 | Operating margin is higher from year 2 after implementation onward than for not-yet-adopters | Staggered difference-in-differences, year 2 onward |
| H2 | Operating margin dips in the adoption year before it rises | Year 0 estimate below zero, year 2 onward above it |
| H3 | Gains grow with the number of functions using AI | Interaction of effect with function count |
| H4 | Announcement without implementation shows no lasting margin gain | Same model, announcement year as the event |

H1 is the primary hypothesis. H2 to H4 are secondary and reported whatever their result.

## Universe and sampling rule

The sample is drawn at random, by a rule anyone can rerun, from every eligible mid-size US public company as it stood in fiscal 2019.

1. Start with every company that filed a 10-K with the SEC for fiscal 2019.
2. Keep companies with fiscal 2019 revenue between $250 million and $2 billion. Size is set before the study period so AI cannot move a company in or out.
3. Exclude financial firms (SIC 6000 to 6799), because their margins are not comparable.
4. Exclude AI and semiconductor vendors (SIC 3674, 7370 to 7379), so the study measures companies that use AI, not companies that sell it.
5. Require 10-K filings for fiscal 2017 to 2019, so every company has a before period. Companies later acquired or delisted stay in, with their last year marked, so the study does not count only survivors.
6. Group the remaining companies by SIC division and draw a random sample from each group in proportion to its size.
7. The random seed is 20261221, the date this document was first committed. The draw script and the full eligible list are published with the results.

Sample size: 100 companies.

## Measuring AI adoption

Adoption is read from each company’s annual 10-K text, one fiscal year at a time, from fiscal 2017 to the latest year filed.

**Finding the passages.** A fixed keyword list pulls every sentence that mentions artificial intelligence, AI, machine learning, generative AI, large language models, predictive analytics, computer vision or intelligent automation. The list is published and frozen with this document.

**Labeling each passage.** Every passage gets one of three labels:

| Label | Meaning | Example wording |
| --- | --- | --- |
| Not use | Risk factors, industry trends, competitors, generic mentions | “AI may disrupt our industry” |
| Announced | Plans, pilots, partnerships, investments not yet in operation | “We are piloting AI tools in our call centers” |
| Implemented | AI in use in a named operation, or results attributed to it | “Our AI demand forecasting now runs in all distribution centers” |

Implemented passages are also tagged with the business function they name: operations and supply chain, sales and marketing, customer service, product and R&D, finance and administration, or HR.

**Adoption year** is the first fiscal year with at least one Implemented passage. **Adoption level** in a year is the number of distinct functions tagged Implemented that year (0 to 6). **Announcement year** is the first year with an Announced passage, tracked separately.

**Checking the labels.** Claude applies the codebook to all passages in working sessions, once a year after 10-K filing season, and every label is saved to the repository. Miles then hand-labels a random 10% sample without seeing company names or financials. Agreement between his labels and Claude’s is reported as Cohen’s kappa. Below 0.70, the codebook is revised and the full labeling rerun before any outcome data is opened.

## Outcomes

Operating margin is the single primary outcome. Every other measure is secondary and cannot replace it after results are seen.

| Role | Outcome | Definition | Why |
| --- | --- | --- | --- |
| Primary | Operating margin | Operating income ÷ revenue, fiscal year | Where efficiency gains show; less noisy than net income |
| Secondary | Revenue per employee | Revenue ÷ year-end employees | Productivity a decision-maker can benchmark |
| Secondary | SG&A ratio | Selling, general and administrative expense ÷ revenue | Captures back-office and marketing savings |
| Secondary | Revenue growth | Year-over-year change in revenue | Tests whether AI drives sales, not only cost |

Stock price and valuation are not used. Free price data usually bars commercial use, and the audience decides on operating results.

All outcomes come from SEC financial-statement data. Employee counts come from the 10-K where the structured data lacks them. Values are winsorized at the 1st and 99th percentiles to limit the pull of one-off years.

## Analysis plan

The main estimate compares each adopter’s results before and after its adoption year with companies in the same industry that have not yet adopted.

**Main model.** A staggered difference-in-differences estimator (Callaway and Sant’Anna, 2021), with not-yet-adopted companies as the comparison group. Each company is followed from two years before its first AI announcement through the latest fiscal year filed. Effects are estimated for every year after implementation that at least 20 companies have reached.

**Adjustments.** Company and fiscal-year effects; industry-by-year effects at the SIC division level; fiscal 2019 revenue and operating margin as baseline covariates. Standard errors are clustered by company.

**Reading the result.** H1 is judged on the average effect from event year +2 onward. H2 on event year 0. H3 adds adoption level as an interaction. H4 reruns the main model with the announcement year as the event, among companies that never implement.

**Pre-trend check.** Event years −2 and −1 should be close to zero. If they are not, adopters were already diverging and the main result is reported as unreliable.

**Robustness checks, all reported:**

- Adoption defined by two Implemented passages instead of one
- Companies that never mention AI dropped, in case silence hides use
- Revenue band widened to $100 million to $5 billion
- A simple two-way fixed effects model, for comparison with older studies

## Blinding and safeguards against bias

Every step that involves judgment happens before the real results can be seen.

1. **This document is committed first.** Any later change is logged with its date and reason, and the published results list every deviation.
2. **Labeling is blind.** Passages are labeled with company names, tickers and financial figures removed.
3. **Analysis is blind until the code is frozen.** While the models are built and debugged, each company’s outcome series is randomly shuffled to another company. The code is committed, then run once on the real data.
4. **Placebo test.** The main model is rerun 200 times with adoption years assigned at random. The real effect is reported alongside the share of placebo runs that match or beat it.
5. **No sample changes after unblinding.** Companies are not added or dropped once real outcomes are seen.

The project is meant for pitching to firms, which creates pressure to find a positive result. These steps exist to make that pressure irrelevant.

## What counts as a finding

A result is reported the same way whichever direction it points.

| Result | Rule | How it is reported |
| --- | --- | --- |
| Gain | Year +2 onward average above zero, 95% interval excludes zero, pre-trend passes | “Adopters’ margins rose by X points relative to similar companies” |
| Loss | Same, below zero | “Adopters’ margins fell by X points relative to similar companies” |
| No measurable effect | 95% interval includes zero | “No effect detected; effects larger than X points are ruled out” |
| Unreliable | Pre-trend check fails or label agreement below 0.70 after revision | Reported with the reason; no effect size claimed |

Every result is described as what happened to comparable companies, never as what AI will do for a reader’s company. Findings for secondary outcomes and hypotheses are labeled exploratory.

## Data sources and licensing

Every data input is public SEC data, free to use commercially.

| Need | Source | Access |
| --- | --- | --- |
| Company list, industry codes, filing history | [SEC EDGAR submissions API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | Free, no API key |
| Revenue, operating income, SG&A | SEC financial-statement (XBRL) data, same API | Free, no API key |
| 10-K text for adoption labels | [SEC EDGAR filing archive](https://www.sec.gov/os/accessing-edgar-data) | Free, no API key |
| Adoption labeling | Claude | No API key; labeled with Claude in an annual working session |

The SEC asks every automated request to identify its sender with a name and email, and limits traffic to 10 requests per second. The pipeline follows both rules.

Data is pulled through GitHub Actions and refreshed once a year after 10-K season, with each year’s raw pull archived so any result can be reproduced.

## Deliverables and credit

The study produces four pieces, built for firms and business groups that advise mid-size companies.

| Deliverable | Contents |
| --- | --- |
| Research brief, 8 to 12 pages | Main finding, year-by-year effect, results by function and industry, limits |
| Benchmark site | Pick an industry and size band; see what happened to comparable adopters |
| One-page summary | The finding and the method in brief, for a first meeting |
| Methods appendix | This pre-registration, the codebook, label agreement, all robustness checks, every deviation |

**Credit.** The work is described as independent research that began as a Kogod MBA project. It is not presented as American University or Kogod research.

**Limits stated in every deliverable.** Public companies stand in for the private mid-size companies most readers run. Adopters may differ from non-adopters in ways the data cannot see. Results describe what happened to comparable companies, not what AI will do for a specific one.

## Decisions

All design decisions were settled on 2026-12-21: a 100-company sample, a $250 million to $2 billion revenue band, Miles as the only hand-labeler, annual labeling sessions with Claude, and an event window from each company’s first AI announcement to the latest fiscal year. The document is ready to commit before any data is pulled.

## Clarifications and deviations

| Date | Change | Why | Data seen before the change |
| --- | --- | --- | --- |
| 2026-12-21 | "US public company" means any company that files 10-Ks with the SEC, wherever it is headquartered. The first draw had also excluded 147 companies headquartered outside the US; the sample was redrawn with them included, same seed. | The numbered sampling rules never required US headquarters; that filter was added by interpretation. | Company names and fiscal 2019 revenue only. No AI text or outcome data. |
| 2026-12-21 | Labeling round 1 failed the agreement check: Cohen’s kappa 0.31 on 77 of 78 sentences (one marked unsure), below the 0.70 threshold. The codebook was revised (CODEBOOK.md, version 2), all 776 sentences were relabeled, and a new random 78 was drawn from the sentences not used in round 1. | Required by "Checking the labels". Version 1 did not say how to treat speculative, descriptive or individual-employee sentences, or risk sentences that state current use. | Masked 10-K sentences and labels only. No outcome data. |
| 2026-12-21 | Labeling round 2 also failed: Cohen’s kappa 0.30 on 78 sentences. The unit of judgment changed from the single sentence to the annual report: all AI sentences from one company’s 10-K for one fiscal year are judged together as Not using, Planning to or Using now (CODEBOOK.md, version 3). Adoption year is now the first fiscal year judged Using now. The hand check is a random 40 of the 160 reports that mention AI, at most one per company. The 0.70 threshold is unchanged. | Two rounds with different rules scored the same, which points to the unit and not the rules: a single sentence often cannot show whether the company uses AI, and the study needs a company-year answer. | Masked 10-K sentences and labels only. No outcome data. |
