WITH u AS (SELECT p.id, p.name product, CASE WHEN p.category_id IS NULL THEN 'Sin categoría' ELSE c.name END category, SUM(s.qty) units
 FROM products p JOIN sales s ON s.product_id=p.id LEFT JOIN categories c ON c.id=p.category_id GROUP BY p.id HAVING SUM(s.qty)>0),
r AS (SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY units DESC) rk, SUM(units) OVER (PARTITION BY category) t FROM u)
SELECT category, product, units, rk AS rank, ROUND(100.0*units/t,1) AS share_pct FROM r WHERE rk<=3 ORDER BY category, rk, product
