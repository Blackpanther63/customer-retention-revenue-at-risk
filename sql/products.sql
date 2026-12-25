-- Which description is most common on paid merchandise lines?
USE retention;
CREATE TEMPORARY TABLE labels AS
WITH freq AS (SELECT s.sku,s.description,COUNT(*) n FROM stage_raw s JOIN accepted USING(sheet,line_no)
WHERE s.qty>0 AND s.description<>'' GROUP BY s.sku,s.description),
ranked AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY sku ORDER BY n DESC,description) rn FROM freq)
SELECT sku,description FROM ranked WHERE rn=1;
ALTER TABLE labels ADD PRIMARY KEY(sku);
UPDATE dim_product p JOIN labels l ON l.sku=p.sku SET p.description=l.description;
SELECT sku,description FROM dim_product WHERE sku='22423';
