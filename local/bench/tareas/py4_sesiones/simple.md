Write a Python function. Use pandas and numpy.

def sessionize(events: pd.DataFrame, gap_minutes: int = 30) -> pd.DataFrame

Input columns: user (text), ts (datetime64), page (text or null). Not sorted. The index can have repeated values.
Output: one row per session. Columns in this order: user, session_id, start, end, n_events, n_pages, duration_s, bounce.

Rules:
1. gap_minutes <= 0: raise ValueError.
2. Drop rows where user or ts is null.
3. If there are no rows, return an empty DataFrame with the output columns.
4. A new session starts at the first event of a user, or when the time since the previous event is more than gap_minutes (not equal), or when the calendar day changes.
5. session_id is 1, 2, 3... for each user, in time order.
6. n_events: number of events. n_pages: number of different pages, not counting null.
7. duration_s: seconds from start to end, float. bounce: True if the session has 1 event.
8. Sort by user, then session_id. Index 0, 1, 2...
9. No Python loops over rows: 300000 events in less than 3 seconds.
10. Do not change the input.

Example: user "a" at 10:00, 10:30 and 11:01, gap 30. Session 1 is 10:00 to 10:30 with 2 events. Session 2 is 11:01, bounce True.
