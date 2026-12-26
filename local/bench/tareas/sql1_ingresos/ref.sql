WITH RECURSIVE g AS (SELECT substr(o.created_at,1,7) m, COUNT(DISTINCT o.id) n, COALESCE(SUM(i.qty*i.unit_price_cents),0) v
 FROM orders o LEFT JOIN order_items i ON i.order_id=o.id WHERE o.status='completed' GROUP BY 1),
r AS (SELECT substr(f.refunded_at,1,7) m, SUM(f.amount_cents) v FROM refunds f JOIN orders o ON o.id=f.order_id AND o.status='completed' GROUP BY 1),
a AS (SELECT m FROM g UNION SELECT m FROM r),
c(m) AS (SELECT MIN(m) FROM a HAVING MIN(m) IS NOT NULL UNION ALL SELECT strftime('%Y-%m',m||'-01','+1 month') FROM c WHERE m<(SELECT MAX(m) FROM a)),
t AS (SELECT c.m, COALESCE(g.n,0) n, COALESCE(g.v,0) gr, COALESCE(r.v,0) re FROM c LEFT JOIN g ON g.m=c.m LEFT JOIN r ON r.m=c.m),
u AS (SELECT *, gr-re ne, LAG(gr-re) OVER (ORDER BY m) p FROM t)
SELECT m AS month, n AS orders_count, gr AS gross_cents, re AS refund_cents, ne AS net_cents,
 CASE WHEN p>0 THEN ROUND(100.0*(ne-p)/p,1) END AS growth_pct FROM u ORDER BY m
