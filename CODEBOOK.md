# Labeling codebook, version 4

One company's annual report for one fiscal year gets one judgment, from all of its AI sentences read together with company names masked. No financial results had been opened when this version was written.

| Judgment | Code | Use when |
| --- | --- | --- |
| Using now | 2 | At least one sentence shows the company using AI in its business, or selling a product or service with AI in it |
| Planning to | 1 | No sentence shows current use, but at least one gives a firm plan, an evaluation, or a project underway to add AI |
| Not using | 0 | Neither. This includes every report with no AI sentences |

Pick the strongest judgment any sentence supports. One clear sentence is enough.

## Rules

1. The company's own AI counts as Using now, even in a risk sentence: "our AI systems", "our use of AI", "AI tools we use".
2. Staff using AI for their work counts as Using now. So does the company tracking, monitoring or approving specific AI use.
3. An AI policy, or training about AI, does not count by itself.
4. "Evaluating", "plan to" and "working with a partner to add AI" are Planning to.
5. "We may use AI", "if we adopt AI" and "failure to adopt AI could hurt us" are Not using.
6. These alone are Not using: AI laws, competitors, attackers, lawsuits, market trends, customers who buy the company's products for AI, a stake in an AI company, a course about AI, or an executive's past job at an AI company.
7. An AI brand name counts only if some sentence in the report says what the AI does.

Reports are read in order for each company, stopping at the first one judged Using now. That fiscal year is the adoption year.

## Agreement history

| Round | What was judged | Cohen's kappa |
| --- | --- | --- |
| 1 | 78 single sentences, version 1 | 0.31 |
| 2 | 78 single sentences, version 2 | 0.30 |
| 3 | 39 whole reports, version 3 | 0.58 |
| Final | 80 whole reports, version 4 | Not yet run |

The final round must reach 0.70. If it falls short there is no further round: disagreements are settled together, the score is published, and results are marked preliminary.
