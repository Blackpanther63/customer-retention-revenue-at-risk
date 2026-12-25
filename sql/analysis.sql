USE retention;
-- Prepare the fixed reporting window and observed purchase days.
CREATE TEMPORARY TABLE period_sales AS SELECT * FROM snapshot;
CREATE TEMPORARY TABLE buyers AS
SELECT buyer,COUNT(DISTINCT IF(kept,invoice,NULL)) orders, SUM(net_pence) pence,
MAX(IF(kept,date_key,NULL)) last_day FROM period_sales WHERE buyer IS NOT NULL GROUP BY buyer HAVING orders>0;
CREATE TEMPORARY TABLE visits AS
SELECT DISTINCT c.customer buyer,date_key d FROM fact_sales f JOIN dim_customer c USING(customer_key)
WHERE c.customer<>'' AND qty>0 AND date_key<'2011-12-09' AND (reversed_at IS NULL OR reversed_at>='2011-12-09');
CREATE TEMPORARY TABLE gaps AS SELECT buyer,d,DATEDIFF(d,LAG(d) OVER(PARTITION BY buyer ORDER BY d)) gap_days FROM visits;
CREATE TEMPORARY TABLE scores AS WITH ranked AS (
SELECT *,ROW_NUMBER() OVER(PARTITION BY buyer ORDER BY gap_days,d) rn,COUNT(*) OVER(PARTITION BY buyer) n FROM gaps WHERE gap_days IS NOT NULL),
med AS (SELECT buyer,MAX(n) intervals_seen,AVG(gap_days) typical FROM ranked WHERE rn BETWEEN FLOOR((n+1)/2) AND FLOOR((n+2)/2) GROUP BY buyer),
rfm AS (SELECT b.*,DATEDIFF('2011-12-08',last_day) recency,intervals_seen,typical,
NTILE(5) OVER(ORDER BY last_day,b.buyer) r5,NTILE(5) OVER(ORDER BY orders,b.buyer) f5,NTILE(5) OVER(ORDER BY pence,b.buyer) m5 FROM buyers b LEFT JOIN med USING(buyer))
SELECT *,orders>=2 AND pence>0 AND IF(intervals_seen>=2,recency>2*typical,recency>=90) flagged FROM rfm;
-- 01 How large is the annual business?
SELECT COUNT(*) line_count,SUM(net_pence)/100 revenue,COUNT(DISTINCT IF(kept,invoice,NULL)) orders,COUNT(DISTINCT IF(kept,buyer,NULL)) customers FROM period_sales;
-- 02 How did complete monthly net sales change?
WITH m AS (SELECT month_start,SUM(net_pence)/100 gbp FROM fact_sales JOIN dim_date USING(date_key) WHERE date_key<'2011-12-01' GROUP BY month_start),
trend AS (SELECT *,LAG(gbp) OVER(ORDER BY month_start) prev,SUM(gbp) OVER(ORDER BY month_start) cumulative FROM m)
SELECT month_start,gbp,cumulative,ROUND(100*(gbp/NULLIF(prev,0)-1),2) mom_pct FROM trend ORDER BY month_start;
-- 03 How many known customers returned?
SELECT COUNT(*) buyers,SUM(orders>=2) repeaters,ROUND(100*AVG(orders>=2),2) repeat_pct FROM buyers;
-- 04 What share of merchandise documents are cancellations?
SELECT COUNT(DISTINCT invoice) documents,COUNT(DISTINCT IF(invoice LIKE 'C%',invoice,NULL)) credits,
ROUND(100*COUNT(DISTINCT IF(invoice LIKE 'C%',invoice,NULL))/COUNT(DISTINCT invoice),2) credit_pct FROM period_sales;
-- 05 How concentrated is buyer revenue?
WITH ranked AS (SELECT *,ROW_NUMBER() OVER(ORDER BY pence DESC,buyer) rn FROM buyers)
SELECT SUM(IF(rn<=10,pence,0))/100 top10,ROUND(100*SUM(IF(rn<=10,pence,0))/SUM(pence),2) share_pct FROM ranked;
-- 06 How long do buyers wait between observed purchase days?
SELECT buyer,COUNT(gap_days) gaps,ROUND(AVG(gap_days),2) mean_days,MAX(gap_days) longest FROM gaps GROUP BY buyer HAVING COUNT(gap_days)>0 ORDER BY gaps DESC,buyer;
-- 07 Which first-observed cohorts came back?
WITH m AS (SELECT DISTINCT buyer,CAST(DATE_FORMAT(d,'%Y-%m-01') AS DATE) mon FROM visits WHERE d<'2011-12-01'),
co AS (SELECT *,MIN(mon) OVER(PARTITION BY buyer) cohort FROM m),
counts AS (SELECT cohort,TIMESTAMPDIFF(MONTH,cohort,mon) age_month,COUNT(*) active_buyers FROM co GROUP BY cohort,age_month)
SELECT *,ROUND(100*active_buyers/MAX(active_buyers) OVER(PARTITION BY cohort),2) retention_pct FROM counts ORDER BY cohort,age_month;
-- 08 Where is revenue recorded?
SELECT country,SUM(net_pence)/100 gbp FROM period_sales JOIN dim_country USING(country_key) GROUP BY country ORDER BY gbp DESC;
-- 09 Which products generated the most net revenue?
SELECT sku,MAX(description) product,SUM(net_pence)/100 gbp FROM period_sales JOIN dim_product USING(product_key) GROUP BY sku ORDER BY gbp DESC LIMIT 10;
-- 10 How much revenue lacks an ID?
SELECT SUM(IF(buyer IS NULL,net_pence,0))/100 anonymous_gbp,ROUND(100*SUM(IF(buyer IS NULL,net_pence,0))/SUM(net_pence),2) anonymous_pct FROM period_sales;
-- 11 Which buyers need review in order of exposure?
SELECT ROW_NUMBER() OVER(ORDER BY pence DESC,recency DESC,buyer) priority,buyer,last_day,recency,typical,orders,pence/100 gbp,r5,f5,m5 FROM scores WHERE flagged ORDER BY priority;
-- 12 How much revenue is exposed under each rule?
SELECT SUM(flagged) flagged_buyers,SUM(IF(flagged,pence,0))/100 exposed_gbp,SUM(orders>=2 AND pence>0 AND recency>=90) baseline_buyers,SUM(IF(orders>=2 AND pence>0 AND recency>=90,pence,0))/100 baseline_gbp FROM scores;
