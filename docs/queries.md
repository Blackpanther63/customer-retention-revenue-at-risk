# MySQL business results

See [the numbered SQL](../sql/analysis.sql). Full local results are in data/clean/q01.csv through q12.csv. Unless stated otherwise, the window ends 8 December 2011 and spans one year.

| Query and question | Result | Decision or interpretation |
|---|---|---|
| 01 How large is the store? | £9,389,586.49 on 510,483 lines and 18,950 orders | Separate lines from transactions. |
| 02 How did complete calendar months change? | November 2011 reached £1,427,124.54, up 34.42% from October | Plan for a seasonal peak. The incomplete December is excluded. |
| 03 Who returned? | 2,756 of 4,269 buyers, 64.56% | Review repeat buyers first. |
| 04 How common are credits? | 3,330 of 22,335 documents, 14.91% | A document ratio cannot measure the share of orders fully cancelled. |
| 05 How concentrated is sales value? | Ten leading buyers generated £1,332,375.70, 16.68% of active identified buyers’ net sales | Give major buyers an account review. |
| 06 How often do customers buy? | 14911 averaged 3.01 days over 245 gaps across available history | Uniform thresholds miss early delays. |
| 07 Do cohorts return? | 332 of 951 December 2009 buyers bought in January, 34.91% | The first observed purchase may follow true acquisition. Earlier history is missing. |
| 08 Which market leads? | UK £7,926,667.30 | Start the pilot in the largest market. |
| 09 Which SKU leads? | 22423, Regency Cakestand 3 Tier, £151,915.23 | Check availability before reorder campaigns. |
| 10 How much is anonymous? | £1,404,825.77, 14.96% | Improve attribution. |
| 11 Who leads the personal queue? | 16029, £56,098.41 | Check the current reorder plan before discounting. |
| 12 How do the lists differ? | 427 personal, £659,818.04 vs 554 simple, £565,813.08 | The larger list has lower exposure. Test outcomes before prioritizing spend. |
