# Customer Retention and Revenue at Risk

Personal portfolio study of a UK gift retailer using public 2009–2011 data. The manager request is fictional.

**Decision.** Pilot a 90-day inactivity rule for positive-net repeat buyers. It identified 554 customers with £565,813.08 in past annual net sales. A personal buying-gap rule identified 427 with £659,818.04. Of these lists, 361 customers overlap. Exposure does not predict loss.

[Open Giftline in Power BI Desktop](dashboard/Giftline.pbip)

Giftline is a fictional brand for this study. Download the repository and follow the reproduction steps below to generate local data. For a quick preview, open the screenshots below. The three report pages use native Power BI visuals over custom backgrounds. Use Market to filter the report page and scroll the cohort matrix to compare later months.

[Power BI](#power-bi) | [Excel](#excel) | [MySQL](#mysql) | [Offline gallery with 12 images](docs/gallery.html) | [Manager decision](docs/summary.md) | [Business brief](docs/brief.md) | [Validation](docs/checks.md)

## Power BI

### Sales overview

![Sales overview](images/giftline-sales.jpg)

The UK generated £7.93 million of £9.39 million in annual net sales (84.4%). November reached £1.43 million, up 34.42% from October. Start a small UK pilot and compare equivalent weeks when evaluating it. Both December bars cover partial months, so the final drop cannot establish a fall in demand.

### Customer retention

![Customer retention](images/giftline-retention.jpg)

Of 4,269 known buyers, 2,756 placed at least two orders during the year (64.56%). The other 1,513 made one purchase. In a different time window, 332 of 951 buyers first observed in December 2009 returned the next month (34.91%). Compare cohorts at equal ages and test a separate second-order reminder for one-time buyers.

### Revenue at risk

![Revenue at risk](images/giftline-risk.jpg)

The personal rule flagged 427 buyers with £659,818.04 in past sales. The 90-day rule flagged 554 with £565,813.08. The smaller group accounts for £94,004.96 more because the rules select different buyers. Review frequent buyers who have missed their usual reorder date even if fewer than 90 days have passed.

## Excel

The four views follow the same workbook from the annual summary to the high-value pilot group.

### Manager summary

![Manager summary](images/excel-summary.jpg)

Excel reconciles £9,389,586.49 in net sales, 18,950 orders and 4,269 known buyers with MySQL and Power BI. Query 10 also shows £1,404,825.77 of sales lacked a buyer ID. Keep these transactions in store totals and exclude them from customer targeting.

### Both slicers cleared

![Both slicers cleared](images/excel-pivot.jpg)

With both slicers cleared, the queue contains 620 unique buyers with £822,990.03 in past sales. The two rules share 361 buyers, so adding the two lists would double-count those accounts. Use the combined queue to assign each buyer to one reviewer.

### 90-day pilot

![90-day pilot](images/excel-pilot.jpg)

Selecting Yes under 90 days retains 554 buyers with £565,813.08 in past sales. The remaining 66 buyers account for £257,176.95 and appear only under the personal rule. Keep them on a separate review list so the 90-day pilot can be evaluated consistently.

### High-value pilot buyers

![High-value pilot buyers](images/excel-high-value.jpg)

Adding the High value filter leaves 191 of the 554 pilot buyers (34.5%). They account for £394,898.55, or 69.8% of pilot sales exposure. Start manual checks here. Within this segment, randomly hold back a comparison group to measure whether outreach improves net sales after costs.

## MySQL

This screenshot shows a formatted report of the actual MySQL 8.0.39 output. [Query definitions](sql/analysis.sql) | [All 12 business results](docs/queries.md)

### MySQL repeat rate and risk rules

![MySQL repeat rate and risk rules](images/sql-results.png)

Query 03 confirms the 64.56% repeat rate. Query 12 compares the personal rule with the 90-day baseline. The baseline reached 127 more buyers, and its September recall was 58.1% versus 45.9% in a separate historical test. Pilot the baseline for wider coverage and track net sales against a holdout. Exposure measures previous purchases, not guaranteed losses.

## Power BI validation

<details>
<summary>View the original data model, country roles and France drill-through</summary>

### Model relationships

![Model relationships](images/model.jpg)

Market filters sales, buyers and cohorts through different country definitions. A buyer who changes country can contribute sales to multiple markets while appearing under one latest market in the buyer table. Use transaction country for sales planning and check the latest market before assigning an account.

### France only

![France only](images/france.jpg)

The France role returned £177,810.46 from 372 orders and showed 85 known buyers. The sales total matches MySQL query 8. Use this as a check that the country restriction reaches the sales cards before reviewing individual accounts.

### United Kingdom only

![United Kingdom only](images/uk.jpg)

The UK role returned 17,142 of 18,950 orders (90.5%) and 84.4% of net sales. The UK accounts for a larger share of orders than revenue. Evaluate the pilot using both order frequency and net sales so that small repeat purchases do not distort the conclusion.

### France review queue

![France review queue](images/drill-france.jpg)

Drilling through from France narrowed the combined list to 10 buyers with £9,202.25 in past net sales. This is the amount associated with flagged accounts within France. Review those ten histories before considering outreach and keep the market filter in place when checking the total.

</details>

## Method

1. Read two sheets in a working copy workflow. Compare every field and occurrence count in the shared December 2010 window. Remove 22,523 overlapping lines, 11,812 repeated lines, 6,019 nonpositive prices and 5,765 codes outside the merchandise rule. Keep 1,021,252 lines with signed credits. Keep anonymous revenue at store level.
2. Pair known buyers’ opposite quantities with the latest unused matching SKU, price and lot within 24 hours. Exclude reversed activity as of each cutoff. Keep both money movements. Compare the resulting MySQL star with Python in pence.
3. At 8 December 2011, count orders and net sales over the preceding 12 months. Score recency, frequency and monetary value in five bands with average ranks for ties. Single-order buyers are separate. Champions score at least four across all dimensions. Remaining buyers are grouped by high monetary score, then frequency, then other repeats.
4. For positive repeat buyers with at least three observed purchase dates, flag a delay exceeding twice the median gap across all observed dates. Use at least 90 days with fewer dates. Compare against 90 days for everyone eligible. Rank the pilot first, then additional flags, by revenue and recency.
5. Predict no retained purchase in the next 90 days. June precision/recall was 72.7%/55.8% for the simple rule and 70.9%/47.7% for the personal rule. September results were 51.3%/58.1% and 50.1%/45.9%. Use a holdout before estimating incremental revenue.

## Reproduce locally

Use Python 3.12 with requirements.txt and a fresh project directory. Download [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), extract online_retail_II.xlsx into data/raw and keep it unchanged. Run from the project root.

```
python notebooks/load.py
python notebooks/audit.py
python notebooks/clean.py
python sql/local.py sql/schema.sql sql/products.sql sql/analysis.sql
python notebooks/risk.py
python notebooks/prepare.py
python notebooks/book.py
python powerbi/build.py
node excel/report.mjs
```

The SQL launcher uses the installed Windows MySQL 8.0 binaries, creates a dedicated blank-password local sandbox in .local/mysql with TCP disabled and shuts it down. Only use on a trusted single-user machine. For reruns on the same database skip schema.sql. The notebook assumes SQL results are available. The Excel builder requires the bundled @oai/artifact-tool on NODE_PATH. Local extracts and the generated manager workbook stay outside Git. Use the public source under its licence and review screenshots before sharing.

[Notebook](notebooks/retention.ipynb) · [SQL](sql/analysis.sql) · [Original Power BI project](powerbi/Retention.pbip) · [DAX](powerbi/measures.dax)

The role and drill-through screenshots document the original report. Power BI Desktop refreshed the three report pages. The France and UK roles matched the country totals in MySQL. The France drill-through returned ten customers with £9,202.25 in historical sales. [France test](images/france.jpg) · [UK test](images/uk.jpg) · [Drill-through](images/drill-france.jpg)

The original workbook stays local. To follow the verification steps with a rebuilt workbook, save a copy at excel/outputs/retention/retention.xlsx. The final Pivot Analysis sheet has two native Excel slicers. The builder writes to a separate rebuilt folder to protect those controls. To recreate them, select the pivot and choose Analyze → Insert Slicer → Group and 90 days. Run python notebooks/verify.py with the final workbook and screenshots present. The check compares captured Desktop figures with the current extracts and saved Excel values. Repeat the visual tests whenever the source changes.

Keep the Power BI project folders together. If the workspace moves, update File.Contents paths to the new data/clean folder or rebuild in a fresh directory. On the cohort page, compare individual cohort rows at equal ages. Later cohorts have less follow-up. The matrix total includes cohorts without a full observation period.

## Limitations

Exact repeats can be genuine. Merchandise codes are a screening rule. Reversal matching is approximate. The top 1% by spend is a wholesale proxy. Q4 concentration of at least 75% of purchase dates is a seasonality screen. The short history cannot establish permanent churn or causal uplift.

## Source

Chen, D. (2012). [Online Retail II](https://doi.org/10.24432/C5CG6D). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include cleaning, segmentation and aggregation.

## Resume bullets

- Reconciled 1,067,371 source lines to 1,021,252 merchandise lines using Python and MySQL, resolving a 22,523-line overlap.
- Built a MySQL star schema and 12 business queries covering repeat purchases, cohorts, concentration and revenue trends.
- Compared two retention rules across two historical holdouts and built a 620-buyer Excel review queue with £565,813 in historical exposure under the recommended pilot rule.
