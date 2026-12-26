Write a Python function that evaluates a math expression. Standard library only. Do not use eval, exec, compile or ast.

def evaluate(expr: str, variables: dict[str, float] | None = None) -> float

Use a tokenizer and a recursive descent parser with this grammar:
  add   = mul (("+" | "-") mul)*
  mul   = unary (("*" | "/" | "//" | "%") unary)*
  unary = ("+" | "-") unary | power
  power = atom ("^" unary)?
  atom  = number | name | name "(" add ("," add)* ")" | "(" add ")"

Rules:
1. "^" is power. "//" and "%" work like in Python.
2. Numbers: 12, 3.5, .5, 2., 1e-3, 1.5E+2.
3. Names: [A-Za-z_][A-Za-z0-9_]*. A name followed by "(" is a function. If not, it is a variable.
4. Functions: min and max (1 or more arguments), abs and sqrt (exactly 1).
5. Ignore spaces between tokens. Always return float.
6. Raise ValueError for: bad syntax, empty text, unknown variable or function, wrong number of arguments, extra text at the end, sqrt of a negative number.
7. Division, // or % by zero: ZeroDivisionError.

Examples: evaluate("2^3^2") == 512.0. evaluate("-2^2") == -4.0. evaluate("2^-1") == 0.5. evaluate("max(1, x*2, 3)", {"x": 5}) == 10.0. "2(3)", "2x" and "1 2" raise ValueError.
