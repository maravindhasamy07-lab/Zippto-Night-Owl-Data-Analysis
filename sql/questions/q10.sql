SELECT count(*) - count(DISTINCT order_id) AS duplicate_rows_removed,
       count(*) FILTER (status<>'REFUNDED')
         - count(DISTINCT order_id) FILTER (status<>'REFUNDED') AS of_which_order_rows,
       count(*) FILTER (status='REFUNDED')
         - count(DISTINCT order_id) FILTER (status='REFUNDED') AS of_which_refund_rows
FROM raw_orders;
