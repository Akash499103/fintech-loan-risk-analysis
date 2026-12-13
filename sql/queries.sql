-- name: portfolio_kpi
-- Overall health of the loan book
SELECT COUNT(*) AS loans, ROUND(SUM(loan_amount)/1e7, 2) AS disbursed_cr,
       ROUND(100.0*AVG(defaulted), 2) AS default_rate_pct,
       ROUND(SUM(net_profit)/1e7, 2) AS net_profit_cr
FROM loan_master;

-- name: risk_by_score_band
-- CASE bands are already made in Python; here we group by them
SELECT score_band, COUNT(*) AS loans,
       ROUND(100.0*AVG(defaulted), 2) AS default_rate_pct,
       ROUND(SUM(net_profit)/1e5, 1) AS net_profit_lakh
FROM loan_master GROUP BY score_band ORDER BY score_band;

-- name: channel_performance
SELECT channel, COUNT(*) AS loans,
       ROUND(100.0*AVG(defaulted), 2) AS default_rate_pct,
       ROUND(SUM(net_profit)/SUM(loan_amount)*100, 2) AS profit_margin_pct
FROM loan_master GROUP BY channel ORDER BY profit_margin_pct DESC;

-- name: employment_x_score
SELECT employment_type, score_band, COUNT(*) AS loans,
       ROUND(100.0*AVG(defaulted), 2) AS default_rate_pct,
       ROUND(SUM(net_profit)/1e5, 1) AS net_profit_lakh
FROM loan_master GROUP BY employment_type, score_band
HAVING COUNT(*) >= 30 ORDER BY default_rate_pct DESC;

-- name: monthly_trend
-- CTE plus window functions: running total and month on month growth
WITH m AS (
  SELECT substr(disbursal_date, 1, 7) AS month, SUM(loan_amount) AS amt
  FROM loan_master GROUP BY 1)
SELECT month, amt,
       SUM(amt) OVER (ORDER BY month) AS running_total,
       ROUND(100.0*(amt - LAG(amt) OVER (ORDER BY month)) / LAG(amt) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m ORDER BY month;

-- name: top_customers_per_city
-- RANK inside each city
WITH c AS (
  SELECT city, customer_id, SUM(net_profit) AS profit
  FROM loan_master GROUP BY city, customer_id),
r AS (SELECT *, RANK() OVER (PARTITION BY city ORDER BY profit DESC) AS rnk FROM c)
SELECT * FROM r WHERE rnk <= 5 ORDER BY city, rnk;
