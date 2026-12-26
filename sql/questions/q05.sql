SELECT daypart, round(100.0*avg((delivered_minutes <= promised_minutes)::INT),2) AS on_time_pct
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
