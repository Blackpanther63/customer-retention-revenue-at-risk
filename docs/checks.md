# Reconciliation

| Window ending 8 Dec 2011 | Annual net GBP | Orders | Buyers | Personal exposure GBP | Pilot exposure GBP |
|---|---:|---:|---:|---:|---:|
| Python, kpi.json and buyers.csv |9,389,586.49|18,950|4,269|659,818.04|565,813.08|
| MySQL, queries 1 and 12 |9,389,586.49|18,950|4,269|659,818.04|565,813.08|
| XLSX, KPI Summary C6:C8, C11, C13 |9,389,586.49|18,950|4,269|659,818.04|565,813.08|
| Power BI Desktop |9,389,586.49|18,950|4,269|659,818.04|565,813.08|

The repeat rate was 64.56%. Personal flags numbered 427 and pilot flags numbered 554. All eight measures matched to the displayed precision. Excel and Power BI use Python extracts. MySQL recomputes sales amounts and customer flags using Python's accepted line keys. This checks consistency across tools. The cleaning assumptions still need business review.

## Desktop tests completed on 25 December 2026

| Test | Result | Evidence |
|---|---|---|
| Home → Refresh, save and reopen | Sales cards match SQL query 1. Both December bars represent partial months. | [Sales](../images/sales.jpg) |
| Model view | Market filters three tables and Calendar filters Sales. Desktop created an additional date hierarchy for Buyers[last]. | [Model](../images/model.jpg) |
| Cohorts and RFM | December 2009 month-one retention was 34.91%, matching query 7. | [Retention](../images/retention.jpg) |
| Annual personal and pilot exposure | Cards match query 12. The union of 620 customers totals £822,990.03. | [Queue](../images/risk.jpg) |
| Modeling → View as → France only | £177,810.46, 372 orders, 85 buyers. Germany accounts for £195,107.00. | [France](../images/france.jpg) |
| Modeling → View as → United Kingdom only | £7,926,667.30, 17,142 orders, 3,858 buyers. | [United Kingdom](../images/uk.jpg) |
| France bar → Drill through → Revenue at Risk | 10 customers, £9,202.25. The corrected total uses KEEPFILTERS on queue > 0. Use the Sales Overview tab to return. | [France queue](../images/drill-france.jpg) |
| Excel Desktop summary | Annual KPIs match. The workbook has seven sheets and 46 formulas with no saved error values. | [Summary](../images/excel-summary.jpg) |
| Pivot Analysis → 90 days → Yes | £565,813.08 | [Pilot](../images/excel-pilot.jpg) |
| Also choose Group → High value | £394,898.55 | [High value](../images/excel-high-value.jpg) |
| Clear both slicers | £822,990.03. The saved Excel package contains both slicer caches. | [Full queue](../images/excel-pivot.jpg) |

The Desktop role tests concern local report behavior. No service permissions were deployed. Market attribution uses transaction country for sales, latest purchase country for buyers and first purchase country for cohorts. A buyer may span several markets. Figures in the screenshots use the computer's regional digit grouping.

## Recheck after a refresh

Run python notebooks/verify.py from the project root. It verifies the files against the readings recorded from Desktop screenshots. It does not operate the Desktop UI. Test each role separately and select Stop viewing between tests. Clear temporary drill-through filters before saving. On a fresh checkout, regenerate the extracts before opening the project.

The original inspection used Python for the full raw-data profiling after the user chose the add-in-free route. Excel Desktop was used for the final report and slicer tests. MySQL ran through the CLI. No software was installed or published.
