Write one SQLite 3.45 SELECT (WITH is allowed).

Table:
movements(id INTEGER PRIMARY KEY, product TEXT, ts TEXT, kind TEXT, qty INTEGER, unit_cents INTEGER)  -- kind "IN" (buy, unit_cents = cost) or "OUT" (sale, unit_cents = price)

Output columns, in order: out_id, product, qty, cogs_cents, margin_cents

Rules:
1. One row for each OUT movement. out_id is its id.
2. cogs_cents = cost of the units sold, FIFO: each sale takes the oldest units of that product that are not used yet. A sale can take units from many buys.
3. margin_cents = qty * unit_cents of the sale - cogs_cents.
4. Time order is ts, then id. The order of id can be different from the order of ts.
5. Each product is separate. There is always enough stock.
6. ORDER BY out_id.

Tip: give each movement a unit range (start, end] with a running SUM(qty) by product and kind, ordered by ts, id. Join each OUT with the IN ranges that overlap. Overlap units = MIN(ends) - MAX(starts).

Example: IN 10 at 100, IN 10 at 200, OUT 5, OUT 10: cogs are 500 and 5*100 + 5*200 = 1500.
