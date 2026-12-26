WITH c AS (
  SELECT customer_id, count(*) n FROM orders_clean
  WHERE since_launch AND daypart='night' GROUP BY 1)
SELECT count(*) AS night_customers, count(*) FILTER (n>=2) AS repeaters,
       round(100.0*count(*) FILTER (n>=2)/count(*),2) AS night_repeat_pct
FROM c;
