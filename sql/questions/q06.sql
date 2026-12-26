WITH o AS (
  SELECT daypart, count(*) n, sum(net_revenue - rider_cost - packaging_cost) AS cm_before_store
  FROM orders_clean WHERE since_launch GROUP BY daypart)
SELECT daypart,
       round((cm_before_store - CASE WHEN daypart='night'
              THEN (SELECT sum(store_cost) FROM store_nights) ELSE 0 END)/n, 2) AS cm_per_order
FROM o ORDER BY daypart DESC;
