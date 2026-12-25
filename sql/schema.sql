-- Which source lines survived, and does the star preserve every penny?
CREATE DATABASE retention CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE retention;
CREATE TABLE stage_raw(sheet TINYINT, line_no INT, invoice VARCHAR(24),sku VARCHAR(64),description VARCHAR(255),qty INT,stamp DATETIME,price DECIMAL(14,4),customer VARCHAR(12),country VARCHAR(64),PRIMARY KEY(sheet,line_no));
LOAD DATA INFILE 'C:/retail/data/clean/stage.csv' INTO TABLE stage_raw CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
SELECT sheet,COUNT(*) AS raw_lines,MIN(stamp),MAX(stamp) FROM stage_raw GROUP BY sheet;
CREATE TABLE accepted(sheet TINYINT,line_no INT,net_pence BIGINT,reversed_at DATETIME,PRIMARY KEY(sheet,line_no));
LOAD DATA INFILE 'C:/retail/data/clean/sales.csv' INTO TABLE accepted CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES
(sheet,line_no,@inv,@sku,@descr,@qty,@stamp,@price,@cust,@country,@p,net_pence,@rev)
SET reversed_at=NULLIF(@rev,'');
CREATE TABLE dim_customer(customer_key INT AUTO_INCREMENT PRIMARY KEY, customer VARCHAR(12) UNIQUE);
CREATE TABLE dim_country(country_key INT AUTO_INCREMENT PRIMARY KEY, country VARCHAR(64) UNIQUE);
CREATE TABLE dim_product(product_key INT AUTO_INCREMENT PRIMARY KEY,sku VARCHAR(64) UNIQUE,description VARCHAR(255));
CREATE TABLE dim_date(date_key DATE PRIMARY KEY, month_start DATE, yr SMALLINT, month_no TINYINT);
INSERT INTO dim_customer(customer) SELECT DISTINCT customer FROM stage_raw;
INSERT INTO dim_country(country) SELECT DISTINCT country FROM stage_raw;
INSERT INTO dim_product(sku,description) SELECT sku,MAX(description) FROM stage_raw GROUP BY sku;
INSERT INTO dim_date WITH RECURSIVE days AS (SELECT DATE('2009-12-01') d UNION ALL SELECT d+INTERVAL 1 DAY FROM days WHERE d<'2011-12-09')
SELECT d,DATE_FORMAT(d,'%Y-%m-01'),YEAR(d),MONTH(d) FROM days;
CREATE TABLE fact_sales(sheet TINYINT,line_no INT,invoice VARCHAR(24),date_key DATE,stamp DATETIME,customer_key INT,product_key INT,country_key INT,qty INT,net_pence BIGINT,reversed_at DATETIME,
PRIMARY KEY(sheet,line_no), INDEX(invoice),INDEX(customer_key,date_key),
FOREIGN KEY(customer_key) REFERENCES dim_customer(customer_key),FOREIGN KEY(product_key) REFERENCES dim_product(product_key),
FOREIGN KEY(country_key) REFERENCES dim_country(country_key),FOREIGN KEY(date_key) REFERENCES dim_date(date_key));
INSERT INTO fact_sales SELECT s.sheet,s.line_no,s.invoice,DATE(s.stamp),s.stamp,c.customer_key,p.product_key,k.country_key,s.qty,ROUND(s.qty*s.price*100),a.reversed_at
FROM stage_raw s JOIN accepted a USING(sheet,line_no) JOIN dim_customer c USING(customer)
JOIN dim_product p USING(sku) JOIN dim_country k USING(country);
SELECT COUNT(*) AS clean_lines,SUM(f.net_pence)/100 AS net_gbp,SUM(f.net_pence<>a.net_pence) AS mismatches FROM fact_sales f JOIN accepted a USING(sheet,line_no);
CREATE VIEW snapshot AS SELECT f.*,NULLIF(c.customer,'') buyer,
(qty>0 AND (reversed_at IS NULL OR reversed_at>='2011-12-09')) kept
FROM fact_sales f JOIN dim_customer c USING(customer_key) WHERE date_key BETWEEN '2010-12-09' AND '2011-12-08';
SELECT COUNT(*),SUM(net_pence)/100,COUNT(DISTINCT IF(kept,invoice,NULL)),COUNT(DISTINCT IF(kept,buyer,NULL)) FROM snapshot;
