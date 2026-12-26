Write a Python function. Use pandas and numpy.

def clean_sales(df: pd.DataFrame) -> pd.DataFrame

Input and output columns, in this order: order_id, date, customer, amount, country.

Rules:
1. customer: strip, change many spaces to one, lower case.
2. country: strip, upper case. Empty or null: "XX".
3. date: text "YYYY-MM-DD" or "DD/MM/YYYY" to datetime64. Anything else, or an impossible date: NaT.
4. amount: if it is a number, keep it. If it is text, remove spaces, € and $. "(x)" or "-x" is negative.
5. amount text: if the last "." or "," is followed by exactly 1 or 2 final digits, it is the decimal point. All other "." and "," are thousands separators: remove them.
6. amount that is not a number: NaN. Output type float64.
7. After this, drop rows with NaT date or NaN amount.
8. After this, for each order_id keep the row with the latest date. If equal, keep the last one in the input.
9. Sort by order_id as text. Index 0, 1, 2...
10. Do not change df. An empty df returns an empty df with the same columns.

Examples of amount: "1.234,56 €" is 1234.56. "1,234.56" is 1234.56. "(45,00)" is -45.0. "$1,234,567" is 1234567.0. "1.234" is 1234. "1.23" is 1.23. "n/a" is NaN.
