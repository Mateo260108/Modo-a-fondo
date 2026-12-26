Write one SQLite 3.45 SELECT (WITH is allowed).

Tables:
categories(id INTEGER PRIMARY KEY, name TEXT)
products(id INTEGER PRIMARY KEY, name TEXT, category_id INTEGER)  -- category_id can be NULL
sales(product_id INTEGER, qty INTEGER)  -- negative qty = return

Output columns, in order: category, product, units, rank, share_pct

Rules:
1. units = sum of qty of the product.
2. Remove products with units <= 0 or with no sales. They do not count in anything.
3. category is the category name. If category_id is NULL, it is 'Sin categoría'.
4. rank = DENSE_RANK by units descending in each category. Show only ranks 1, 2, 3, with all ties.
5. share_pct = 100 * units / total units of the category, ROUND to 1 decimal. The total also counts products that are not in the top 3. Compute it before the rank filter.
6. Two products can have the same name. They are different rows: group by product id.
7. ORDER BY category, rank, product.

Example: units 10, 10, 7, 5, 1 have ranks 1, 1, 2, 3. The last one is not shown.
