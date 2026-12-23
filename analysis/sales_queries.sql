-- name: Overall KPIs
SELECT ROUND(SUM(sales),2) AS revenue, ROUND(SUM(profit),2) AS profit,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(100.0*SUM(profit)/SUM(sales),2) AS margin_pct
FROM sales;

-- name: Profit by discount band
SELECT CASE WHEN discount = 0 THEN '1. No discount'
            WHEN discount <= 0.2 THEN '2. Up to 20%'
            ELSE '3. Above 20%' END AS discount_band,
       COUNT(*) AS line_items, ROUND(SUM(sales),0) AS revenue,
       ROUND(SUM(profit),0) AS profit
FROM sales GROUP BY discount_band ORDER BY discount_band;

-- name: Loss-making sub-categories
SELECT sub_category, ROUND(SUM(sales),0) AS revenue, ROUND(SUM(profit),0) AS profit
FROM sales GROUP BY sub_category HAVING SUM(profit) < 0 ORDER BY profit;

-- name: Month-over-month sales growth
WITH monthly AS (
  SELECT strftime('%Y-%m', order_date) AS month, SUM(sales) AS revenue
  FROM sales GROUP BY month)
SELECT month, ROUND(revenue,0) AS revenue,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month),1) AS growth_pct
FROM monthly ORDER BY month;

-- name: Top 3 products in each region
WITH ranked AS (
  SELECT region, product_name, SUM(sales) AS revenue,
         RANK() OVER (PARTITION BY region ORDER BY SUM(sales) DESC) AS rnk
  FROM sales GROUP BY region, product_id, product_name)
SELECT region, rnk, product_name, ROUND(revenue,0) AS revenue
FROM ranked WHERE rnk <= 3 ORDER BY region, rnk;
