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
| Final | 80 whole reports, version 4 | 0.48 |

The final round needed 0.70 and fell short, so every result is marked preliminary. There is no further round.

Miles and Claude gave the same answer on 55 of the 80 reports (69%). On the narrower question of whether a company is using AI now, they agreed on 68 of 80 (85%), a kappa of 0.64. That narrower score was not chosen in advance and does not replace the 0.48.

## How the disagreements were settled

All 25 disagreements were settled together on December 22, 2026, before any financial results were opened. Each one is listed in data/labels/final_check.csv. Settling them does not change the score.

- **13 were "Planning to" against "Not using".** All were settled as Not using under rules 5 and 6. They do not affect any adoption year.
- **12 decided whether a company counts as using AI.** They led to the clarifications below, which were then applied to similar wording in the other reports.

| Wording | Judgment |
| --- | --- |
| "As we integrate AI", or in the first stage of adding it, with no sentence showing use | Planning to |
| "Use, or may in the future use" | Planning to |
| AI tools "being considered" or assessed before use | Planning to |
| Staff must get approval to use AI | Using now |
| Selling "intelligent automation" systems | Using now |
| Marketing a partner's product that has AI in it | Using now |
| AI used by a competitor or a company it part-owns | Not using |

Two reports, F17 and F51, were settled after looking up the original filing, so the company name was known for those two.

## How Claude read the reports

Claude mostly read the part of each sentence around the AI term, and skipped sentences repeated from a company's earlier reports. Miles saw every sentence in full, so the final check also tested this shortcut.

The final labels cover 1,050 reports. Their SHA-256 fingerprint is `087176015814309748ce4e5f6c6e628aa769e2efad121326b413650abeae8972`.
