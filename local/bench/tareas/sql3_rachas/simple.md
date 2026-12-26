Write one SQLite 3.45 SELECT (WITH is allowed).

Tables:
users(id INTEGER PRIMARY KEY, name TEXT)
logins(user_id INTEGER, ts TEXT)  -- "YYYY-MM-DD HH:MM:SS", can be many per day

Output columns, in order: name, longest_streak, streak_start, streak_end, current_streak

Rules:
1. A streak is consecutive calendar days with 1 or more logins.
2. longest_streak = days in the longest streak of the user. streak_start and streak_end are its dates, "YYYY-MM-DD". If two are equal, use the most recent.
3. The reference day is the day of the last login in the whole logins table, also logins of users that are not in users.
4. current_streak = length of the user's streak that ends on the reference day. 0 if there is none.
5. One row per user in users. A user with no logins has 0, NULL, NULL, 0.
6. ORDER BY longest_streak DESC, name.

Tip: take distinct days, then group by user and julianday(day) - ROW_NUMBER().

Example: logins on days 1, 2, 3 and 5: longest_streak is 3, from day 1 to day 3.
