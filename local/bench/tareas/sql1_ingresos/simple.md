Write one SQLite 3.45 SELECT (WITH RECURSIVE is allowed).

Tables:
orders(id INTEGER PRIMARY KEY, customer_id INTEGER, created_at TEXT, status TEXT)  -- created_at "YYYY-MM-DD HH:MM:SS"
order_items(order_id INTEGER, product_id INTEGER, qty INTEGER, unit_price_cents INTEGER)
refunds(order_id INTEGER, amount_cents INTEGER, refunded_at TEXT)  -- "YYYY-MM-DD HH:MM:SS"

Output columns, in order: month, orders_count, gross_cents, refund_cents, net_cents, growth_pct

Rules:
1. month is "YYYY-MM".
2. Use only orders with status = 'completed', and only refunds of those orders.
3. orders_count and gross_cents (sum of qty * unit_price_cents) go to the month of created_at. An order with no items counts, with 0 cents.
4. refund_cents goes to the month of refunded_at.
5. An order can have many items and many refunds. Sum items and refunds in separate CTEs, so amounts are not repeated.
6. net_cents = gross_cents - refund_cents.
7. growth_pct = change of net_cents from the previous month in percent, ROUND to 1 decimal. NULL if there is no previous month or its net is <= 0.
8. One row for each calendar month from the first to the last month with data. Months with no data have zeros. The range can go to the next year.
9. ORDER BY month.

Example: net 1000 in January and 1500 in February: growth_pct of February is 50.0.
