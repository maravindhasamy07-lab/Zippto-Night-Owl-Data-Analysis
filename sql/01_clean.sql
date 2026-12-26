-- Cleaning layer (DuckDB). All timestamps end up in IST.
CREATE OR REPLACE TABLE raw_orders AS
  SELECT * FROM read_csv('{data}/orders.csv', header=true, all_varchar=true);
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('{data}/stores.csv');
CREATE OR REPLACE TABLE assignment AS SELECT * FROM read_csv_auto('{data}/experiment_assignment.csv');
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv_auto('{data}/cost_rider_by_hour.csv');

-- 1) Type the columns and convert UTC (trailing 'Z', legacy_pos) to IST (+5:30)
CREATE OR REPLACE VIEW typed AS
SELECT order_id, customer_id, store_id, rider_id, status,
       CASE WHEN ends_with(created_at,'Z')
            THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE
            ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ts_ist,
       CAST(gmv AS DECIMAL(12,2))              AS gmv,
       CAST(discount AS DECIMAL(12,2))         AS discount,
       CAST(delivery_fee AS DECIMAL(12,2))     AS delivery_fee,
       promo_code,
       CAST(promised_minutes AS INT)           AS promised_minutes,
       TRY_CAST(delivered_minutes AS DOUBLE)   AS delivered_minutes,
       lower(is_test) = 'true'                 AS is_test,
       source_system
FROM raw_orders;

-- 2) One row per order_id (the same order arrives from both app and legacy_pos)
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM typed
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system) = 1;

-- 3) Refunds: negative rows "<order_id>-R", rolled up to the parent order
CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refund_gmv
FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;

-- 4) Delivered, non-test orders. City comes from the store master (fixes spellings).
--    Night/day and launch period follow the ORDER time, including for its refund.
CREATE OR REPLACE TABLE orders_clean AS
SELECT o.order_id, o.customer_id, o.store_id, s.city, s.night_enabled, o.ts_ist,
       hour(o.ts_ist) AS hr,
       CASE WHEN hour(o.ts_ist) < 4 THEN 'night' ELSE 'day' END AS daypart,
       o.ts_ist >= TIMESTAMP '2026-09-28' AS since_launch,
       o.gmv, o.discount, o.delivery_fee, o.promo_code,
       o.promised_minutes, o.delivered_minutes,
       coalesce(r.refund_gmv,0) AS refund_gmv,
       0.22*(o.gmv-o.discount) + o.delivery_fee AS net_revenue,
       c.rider_cost_per_order AS rider_cost,
       7.0 AS packaging_cost
FROM dedup o
JOIN stores s USING (store_id)
JOIN rider_cost c ON c.hour = hour(o.ts_ist)
LEFT JOIN refunds r USING (order_id)
WHERE o.status='DELIVERED' AND NOT o.is_test;

-- 5) Night store cost: every night-enabled store, every night since launch, orders or not
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, CAST(d.range AS DATE) AS night, 2300.0 AS store_cost
FROM stores s,
     range(TIMESTAMP '2026-09-28',
           (SELECT date_trunc('day',max(ts_ist)) + INTERVAL 1 DAY FROM orders_clean),
           INTERVAL 1 DAY) d
WHERE s.night_enabled;
