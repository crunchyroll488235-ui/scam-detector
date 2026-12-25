"""Clean one message. The Android app repeats these steps exactly, so they are few and simple.

The result is a list of tokens joined by single spaces, so splitting on spaces gives the words:
    "Mubarak ho!!! Aap ne Rs. 5000 jeete"  ->  "mubarak ho ! ! aap ne <AMOUNT> jeete"

Stop words are kept, and so are symbols that scams use often (! ? % * # money signs and emoji).

Run on one message:  python -m src.preprocess "Mubarak ho!!!"
"""
import re
import sys

from src.mask_pii import mask

# Arabic forms that look the same as Urdu letters but have different codes
URDU_LETTERS = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ه": "ہ", "ة": "ہ", "ۀ": "ۂ", "أ": "ا", "إ": "ا"})
URDU_MARKS = re.compile("[\u0610-\u061a\u0640\u064b-\u0652\u0656-\u065f\u0670\u06d6-\u06ed]")   # zabar, zer, pesh ...
LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
APOSTROPHES = re.compile("['`\u2018\u2019]")

# Marks made by hand never appear in the app, so the model must not see them.
HAND_MADE = re.compile(r"<NAME>|(?<![A-Za-z])[Xx]{3,}(?![A-Za-z])")

PLACEHOLDERS = "<(?:EMAIL|URL|URL_SHORT|ACCOUNT|CNIC|AMOUNT|PHONE|CODE|NUMBER)>"
WORD = "0-9A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u0620-\u064a\u066e-\u06d3\u06d5\u06fa-\u06ff\u0750-\u077f"
SYMBOLS = "!?؟%*#$£€₨\U0001f300-\U0001faff\u2600-\u27bf"
TOKEN = re.compile(f"{PLACEHOLDERS}|[{WORD}]+|[{SYMBOLS}]")
REPEATED = re.compile(r"([^0-9])\1{2,}")


def tokens(text, variants=None):
    """variants maps a Roman Urdu spelling to one chosen form, for example {"nahin": "nahi"}."""
    text = HAND_MADE.sub(" ", mask(text))
    text = URDU_MARKS.sub("", text.replace("ی\u0654", "ئ")).translate(URDU_LETTERS)
    text = APOSTROPHES.sub("", text).replace("؟", "?")
    text = REPEATED.sub(r"\1\1", text)                    # pleeeease -> pleease, !!!!! -> !!
    found = [t if t.startswith("<") else t.translate(LOWER) for t in TOKEN.findall(text)]
    return [variants.get(t, t) for t in found] if variants else found


def preprocess(text, variants=None):
    return " ".join(tokens(text, variants))


if __name__ == "__main__":
    print(preprocess(" ".join(sys.argv[1:])))
