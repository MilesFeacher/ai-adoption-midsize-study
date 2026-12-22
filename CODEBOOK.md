# Labeling codebook, version 2

Applies the labels in PREREGISTRATION.md ("Measuring AI adoption"). Version 1 failed its agreement check on 2026-12-21 (Cohen's kappa 0.31 on 77 of 78 sentences; one was marked unsure). This version replaces it. It was written before any outcome data was opened.

## Labels

Judge the sentence alone. Pick the first label that fits, reading from the top.

| Label | Code | Use when | Counts in the study as |
| --- | --- | --- | --- |
| Implemented | I | The sentence plainly says the company uses AI now, or sells a product with AI in it now | Implemented |
| Announced | A | A firm plan, evaluation, pilot, partnership or investment to use AI that is not in operation yet ("we plan to", "we are assessing", "we are investing in") | Announced |
| Individual use | U | Employees use AI tools, or the company has policies, training, monitoring or approvals for staff use, with no company-wide adoption described | Not use |
| Speculative | S | What AI may, could or might do, good or bad, including "if we use AI" and "we may use AI" | Not use |
| Descriptive | D | Facts about AI outside the company's own use: competitors, regulators, attackers, the market, lawsuits, board oversight, or what AI is | Not use |

The agreement check uses the three study labels (Not use, Announced, Implemented), so splitting Not use cannot raise the score.

## Edge rules

1. Risk sentences count as Implemented when their main statement is current use: "we use generative AI tools that may raise risks", "our use of AI depends on skilled staff", "our use of AI presents risks".
2. If the main statement is a may, could, might or if, the sentence is Speculative, even when it mentions "our use of AI": "our use of AI could expose us to liability". Exception: it names a specific AI tool already launched, which is Implemented.
3. "PINC AI" and other AI brand names count only when the sentence says what the AI does. Otherwise Descriptive.
4. AI inside a product or service sold today is Implemented.
5. AI as a source of demand for the company's products (data centers, power, optical parts) is Descriptive.
6. Owning a stake in an AI company, or teaching a course about AI, is Descriptive.
7. A sentence that mixes current use and plans is Implemented. "Expanding our use of AI" counts as current use.
8. Between Speculative and Descriptive, a may, could, might, would or if makes it Speculative.

## Function codes

Tagged on Announced and Implemented only, when the sentence names the function.

| Code | Function |
| --- | --- |
| ops | Operations and supply chain |
| sales | Sales and marketing |
| cs | Customer service |
| rd | Product and R&D |
| fin | Finance and administration |
| hr | Human resources |
