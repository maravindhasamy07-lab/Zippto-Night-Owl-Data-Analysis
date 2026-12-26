SELECT count(*) AS utc_rows FROM raw_orders WHERE ends_with(created_at,'Z');
