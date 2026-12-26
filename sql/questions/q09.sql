SELECT daypart, round(100.0*sum(refund_gmv)/sum(gmv),2) AS refund_rate_pct
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
