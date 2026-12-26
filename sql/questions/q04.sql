SELECT daypart, round(avg(gmv),2) AS aov
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
