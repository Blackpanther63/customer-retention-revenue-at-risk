# Customer Retention and Revenue at Risk

Personal portfolio project using public 2009–2011 data. The manager request is fictional.

## Decision for the gift store

Sales totals can hide a regular buyer who is late placing an order. The retention team needs a ranked list before the next outreach round.

1. Which valuable buyers have slowed down or stopped ordering?
2. How much net revenue did they generate in the past 12 months?
3. Who should the team contact first, why and with what action?

## KPI definitions

Use the 12 months ending on the last complete trading day T. Include T and exclude the same date one year earlier. Confirm T after inspecting the workbook.

| KPI | Calculation |
| --- | --- |
| Net revenue (£) | Sum of signed quantity × unit price for valid merchandise lines, counting each credit once |
| Orders | Distinct purchase invoices with goods retained after matched credits as of T |
| Customers | Distinct known buyers with at least one such order |
| Repeat rate | Buyers with at least two orders ÷ customers × 100 |
| Days overdue | Days since last order − median days between the buyer’s consecutive orders |
| Revenue exposed (£) | Sum of 12-month net revenue for distinct flagged buyers |

## Working assumptions to test

- Start with identified buyers who placed at least two orders and generated positive net revenue in the window. Rank flagged buyers by net revenue, then by days since last order.
- With at least three purchase dates through T, flag a gap above twice the buyer’s median gap. With fewer dates, use 90 days or more and mark confidence low. Review one-time buyers separately.
- Include anonymous sales in store revenue only. Review possible wholesale and Christmas patterns before recommending a personal check-in or a timed reorder reminder.
- Compare both rules with actual purchases over the next 90 days at an earlier cutoff. Exposure measures past sales. It cannot establish permanent churn or predict losses.

Chen, D. (2012). [Online Retail II](https://doi.org/10.24432/C5CG6D). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
