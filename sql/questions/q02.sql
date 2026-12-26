SELECT rank() OVER (ORDER BY sum(gmv-refund_gmv) DESC) AS rnk, city,
       round(sum(gmv-refund_gmv),2) AS net_gmv
FROM orders_clean WHERE since_launch GROUP BY city ORDER BY rnk;
