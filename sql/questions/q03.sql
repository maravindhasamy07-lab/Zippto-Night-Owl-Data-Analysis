SELECT round(100.0*count(*) FILTER (daypart='night')/count(*),2) AS night_share_pct
FROM orders_clean WHERE since_launch;
