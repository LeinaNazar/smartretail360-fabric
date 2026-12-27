-- Run read-only queries from the SQL analytics endpoint of the lab lakehouse.
-- This script assumes a schema-enabled Lakehouse with dbo as default.
-- Metadata synchronization can take time after the notebook writes tables.

SELECT 'bronze' AS stage, COUNT_BIG(*) AS row_count FROM dbo.sr360_bronze_sales
UNION ALL
SELECT 'silver', COUNT_BIG(*) FROM dbo.sr360_silver_sales
UNION ALL
SELECT 'rejected', COUNT_BIG(*) FROM dbo.sr360_rejected_sales
UNION ALL
SELECT 'gold', COUNT_BIG(*) FROM dbo.sr360_gold_month_region;

SELECT source_row_id, order_line_id, reject_reasons
FROM dbo.sr360_rejected_sales
ORDER BY source_row_id;

SELECT year_month, region, sales_lines, units_sold, revenue_sar
FROM dbo.sr360_gold_month_region
ORDER BY year_month, region;

SELECT year_month, SUM(sales_lines) AS sales_lines,
       SUM(units_sold) AS units_sold, SUM(revenue_sar) AS revenue_sar
FROM dbo.sr360_gold_month_region
GROUP BY year_month
ORDER BY year_month;

SELECT SUM(revenue_sar) AS revenue_sar,
       SUM(sales_lines) AS sales_lines, SUM(units_sold) AS units_sold
FROM dbo.sr360_gold_month_region;
