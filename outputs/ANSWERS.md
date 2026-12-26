# Answer table

Shared cleaning logic: [`sql/01_clean.sql`](../sql/01_clean.sql)

## Q1. Delivered orders after cleaning (16 weeks)

**Answer:** delivered_orders=316981

```sql
SELECT count(*) AS delivered_orders FROM orders_clean;
```

## Q2. Net GMV by city since launch (INR)

**Answer:** rnk=1, city=Bengaluru, net_gmv=32123771.74; rnk=2, city=Mumbai, net_gmv=29164027.49; rnk=3, city=Gurugram, net_gmv=17017372.66; rnk=4, city=Hyderabad, net_gmv=16815852.52

```sql
SELECT rank() OVER (ORDER BY sum(gmv-refund_gmv) DESC) AS rnk, city,
       round(sum(gmv-refund_gmv),2) AS net_gmv
FROM orders_clean WHERE since_launch GROUP BY city ORDER BY rnk;
```

## Q3. Night share of orders since launch

**Answer:** night_share_pct=16.89

```sql
SELECT round(100.0*count(*) FILTER (daypart='night')/count(*),2) AS night_share_pct
FROM orders_clean WHERE since_launch;
```

## Q4. AOV since launch (INR)

**Answer:** daypart=night, aov=475.08; daypart=day, aov=575.3

```sql
SELECT daypart, round(avg(gmv),2) AS aov
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
```

## Q5. On-time % since launch

**Answer:** daypart=night, on_time_pct=80.31; daypart=day, on_time_pct=66.58

```sql
SELECT daypart, round(100.0*avg((delivered_minutes <= promised_minutes)::INT),2) AS on_time_pct
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
```

## Q6. Contribution margin per order since launch (INR)

**Answer:** daypart=night, cm_per_order=-21.52; daypart=day, cm_per_order=97.17

```sql
WITH o AS (
  SELECT daypart, count(*) n, sum(net_revenue - rider_cost - packaging_cost) AS cm_before_store
  FROM orders_clean WHERE since_launch GROUP BY daypart)
SELECT daypart,
       round((cm_before_store - CASE WHEN daypart='night'
              THEN (SELECT sum(store_cost) FROM store_nights) ELSE 0 END)/n, 2) AS cm_per_order
FROM o ORDER BY daypart DESC;
```

## Q7. City with most negative CM per night order

**Answer:** city=Hyderabad, cm_per_night_order=-52.14; city=Gurugram, cm_per_night_order=-50.65; city=Mumbai, cm_per_night_order=-9.41; city=Bengaluru, cm_per_night_order=-1.77

```sql
WITH o AS (
  SELECT city, count(*) n, sum(net_revenue - rider_cost - packaging_cost) AS cm
  FROM orders_clean WHERE since_launch AND daypart='night' GROUP BY city),
s AS (SELECT city, sum(store_cost) AS store_cost FROM store_nights GROUP BY city)
SELECT city, round((cm-store_cost)/n,2) AS cm_per_night_order
FROM o JOIN s USING (city) ORDER BY cm_per_night_order;
```

## Q8. Night repeat rate

**Answer:** night_customers=8968, repeaters=7687, night_repeat_pct=85.72

```sql
WITH c AS (
  SELECT customer_id, count(*) n FROM orders_clean
  WHERE since_launch AND daypart='night' GROUP BY 1)
SELECT count(*) AS night_customers, count(*) FILTER (n>=2) AS repeaters,
       round(100.0*count(*) FILTER (n>=2)/count(*),2) AS night_repeat_pct
FROM c;
```

## Q9. Refund rate since launch

**Answer:** daypart=night, refund_rate_pct=2.72; daypart=day, refund_rate_pct=1.81

```sql
SELECT daypart, round(100.0*sum(refund_gmv)/sum(gmv),2) AS refund_rate_pct
FROM orders_clean WHERE since_launch GROUP BY daypart ORDER BY daypart DESC;
```

## Q10. Duplicate rows removed

**Answer:** duplicate_rows_removed=3702, of_which_order_rows=3579, of_which_refund_rows=123

```sql
SELECT count(*) - count(DISTINCT order_id) AS duplicate_rows_removed,
       count(*) FILTER (status<>'REFUNDED')
         - count(DISTINCT order_id) FILTER (status<>'REFUNDED') AS of_which_order_rows,
       count(*) FILTER (status='REFUNDED')
         - count(DISTINCT order_id) FILTER (status='REFUNDED') AS of_which_refund_rows
FROM raw_orders;
```

## Q11. Raw rows stamped in UTC

**Answer:** utc_rows=102224

```sql
SELECT count(*) AS utc_rows FROM raw_orders WHERE ends_with(created_at,'Z');
```

## Q12. Night orders per assigned user, and lift

**Answer:** experiment_group=control, users=20902, orders=13589, night_orders_per_user=0.6501, lift_pct=0.0; experiment_group=free_delivery, users=21098, orders=15754, night_orders_per_user=0.7467, lift_pct=14.85

```sql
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
```

