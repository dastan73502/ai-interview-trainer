"""Spot keyboard mashing without a language model. Used in demo mode only.

It is deliberately cautious: short, blunt or misspelled answers in any language should pass.
"""

import re

VOWELS = "aeiouyąęóаеёиоуыэюяіәөүұ"
KEY_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm", "йцукенгшщзхъ", "фывапролджэ", "ячсмитьбю")


def _is_mashed(token: str) -> bool:
    if "/" in token or "_" in token or any(c.isdigit() for c in token):
        return False  # links, names from code and formulas
    pieces = re.findall(r"[^\W\d_]+", token)
    if len(pieces) > 1 and re.search(r"[,;]\w", token):
        return any(len(piece) <= 2 and piece.islower() for piece in pieces)
    word = "".join(pieces)
    if len(word) < 4 or word.isupper():
        return False
    word = word.lower()
    if re.search(r"(.)\1{3}", word) or re.fullmatch(r"(.{2,4})\1{2,}.{0,3}", word):
        return True
    if re.search(rf"[^{VOWELS}]{{6}}", word) or (len(word) >= 5 and not set(word) & set(VOWELS)):
        return True
    return any(word[:4] in row for row in KEY_ROWS) and word not in ("were", "query", "property")


def looks_like_nonsense(text: str) -> bool:
    if not re.search(r"\w", text):
        return True
    tokens = text.split()
    return sum(map(_is_mashed, tokens)) * 2 >= len(tokens)
