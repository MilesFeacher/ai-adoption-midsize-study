# Labeling codebook, version 3

Versions 1 and 2 labeled single sentences and both failed the agreement check on 2026-12-21 (Cohen's kappa 0.31 and 0.30; 0.70 required). Version 3 changes what is judged: one company's annual report (10-K) for one fiscal year, using all of its AI sentences together. It was written before any outcome data was opened.

## The question

Read every AI sentence from the report, with company names masked. Is this company using AI?

| Judgment | Code | Use when |
| --- | --- | --- |
| Using now | 2 | At least one sentence says or shows the company uses AI in its business, or sells a product or service with AI in it |
| Planning to | 1 | No sentence shows current use, but at least one gives a firm plan, evaluation, pilot, partnership or investment to use AI |
| Not using | 0 | Neither. This includes every report with no AI sentences |

Pick the strongest level any sentence supports. One clear sentence is enough, however many vague ones surround it.

## Rules

1. A reference to the company's own AI counts as Using now, even inside a risk sentence: "our AI systems", "our use of AI", "AI tools we use".
2. "We may use AI", "if we adopt AI" and "failure to adopt AI could hurt us" do not show use or a plan.
3. These alone are Not using: AI laws, competitors, attackers, lawsuits, market trends, customers who buy the company's products for AI, a stake in an AI company, a course about AI, or an executive's past job at an AI company.
4. An AI brand name counts only if some sentence in the report says what the AI does.
5. Policies, training or approvals for staff use of AI are Not using unless another sentence shows company use.

## What the judgment feeds

- Adoption year: the first fiscal year judged Using now.
- Announcement year: the first fiscal year judged Planning to or Using now.
- Function tags (operations, sales, customer service, product and R&D, finance and administration, HR) are recorded by Claude for reports judged Using now, from the sentences that name a function. They are descriptive and are not part of the agreement check.

## Agreement check

Claude judges every report with at least one AI sentence. Miles judges a random 40, at most one per company, without seeing Claude's judgments, company names or financials. Cohen's kappa on the three judgments must reach 0.70.
