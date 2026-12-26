WITH c AS (SELECT *, SUM(qty) OVER (PARTITION BY product, kind ORDER BY ts, id ROWS UNBOUNDED PRECEDING) h FROM movements)
SELECT o.id AS out_id, o.product, o.qty, SUM((MIN(o.h,i.h)-MAX(o.h-o.qty,i.h-i.qty))*i.unit_cents) AS cogs_cents,
 o.qty*o.unit_cents-SUM((MIN(o.h,i.h)-MAX(o.h-o.qty,i.h-i.qty))*i.unit_cents) AS margin_cents
FROM c o JOIN c i ON i.product=o.product AND i.kind='IN' AND i.h>o.h-o.qty AND i.h-i.qty<o.h WHERE o.kind='OUT' GROUP BY o.id ORDER BY o.id
