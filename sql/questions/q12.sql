WITH users AS (SELECT experiment_group, count(*) users FROM assignment GROUP BY 1),
ord AS (
  SELECT a.experiment_group, count(*) orders
  FROM orders_clean o JOIN assignment a USING (customer_id)
  WHERE o.since_launch AND o.daypart='night' GROUP BY 1),
g AS (SELECT experiment_group, users, orders, orders::DOUBLE/users AS per_user
      FROM users JOIN ord USING (experiment_group))
SELECT experiment_group, users, orders, round(per_user,4) AS night_orders_per_user,
       round(100*(per_user/(SELECT per_user FROM g WHERE experiment_group='control')-1),2) AS lift_pct
FROM g ORDER BY experiment_group;
