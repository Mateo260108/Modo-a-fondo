WITH d AS (SELECT DISTINCT user_id, date(ts) d FROM logins),
g AS (SELECT user_id, d, julianday(d)-ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY d) k FROM d),
s AS (SELECT user_id, MIN(d) a, MAX(d) b, COUNT(*) n FROM g GROUP BY user_id, k),
r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY n DESC, b DESC) o FROM s)
SELECT u.name, COALESCE(r.n,0) AS longest_streak, r.a AS streak_start, r.b AS streak_end,
 COALESCE((SELECT n FROM s WHERE s.user_id=u.id AND s.b=(SELECT MAX(d) FROM d)),0) AS current_streak
FROM users u LEFT JOIN r ON r.user_id=u.id AND r.o=1 ORDER BY 2 DESC, 1
