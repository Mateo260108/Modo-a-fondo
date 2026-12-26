Write a Python function. Standard library only. Do not import re, sys or os.

def distinguish(r1: str, r2: str) -> str | None

r1 and r2 are patterns over the alphabet {a, b}. A pattern matches a set of whole strings. Return the shortest string that is matched by exactly one of the two patterns. If there are many shortest strings, return the first in alphabetical order. If both patterns match the same set of strings, return None.

Pattern grammar:
  expr  = inter ("|" inter)*
  inter = cat ("&" cat)*
  cat   = neg neg*
  neg   = "!" neg | star
  star  = atom "*"*
  atom  = "a" | "b" | "." | "0" | "1" | "(" expr ")"

Meaning:
1. "a" and "b" match that letter. "." matches any one letter.
2. "0" matches nothing at all. "1" matches only the empty string.
3. "xy" is x followed by y. "x*" is zero or more times x.
4. "x|y" matches strings matched by x or by y. "x&y" matches strings matched by both.
5. "!x" matches every string over {a, b} (also the empty string) that x does not match.
6. "!a*" is "!(a*)". "!ab" is "(!a)b".
7. Patterns are always correct. They have no spaces. The answer can be the empty string "".
8. Some patterns need automata with about 1000 states. Each call must take less than 20 seconds. Trying all strings one by one is too slow.

Examples: distinguish("a*", "1|aa*") is None. distinguish("(a|b)*", ".*") is None. distinguish("a*", "b*") == "a". distinguish("a*", "aa*") == "". distinguish("!a", ".*") == "a". distinguish("(aa)*", "(aa)*&(aaa)*") == "aa".
