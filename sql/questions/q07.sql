WITH o AS (
  SELECT city, count(*) n, sum(net_revenue - rider_cost - packaging_cost) AS cm
  FROM orders_clean WHERE since_launch AND daypart='night' GROUP BY city),
s AS (SELECT city, sum(store_cost) AS store_cost FROM store_nights GROUP BY city)
SELECT city, round((cm-store_cost)/n,2) AS cm_per_night_order
FROM o JOIN s USING (city) ORDER BY cm_per_night_order;
