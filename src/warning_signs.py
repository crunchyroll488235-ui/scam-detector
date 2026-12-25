"""Find warning signs in a message, such as a shortened link or a request for an OTP.

These are fixed rules that anyone can read, not the machine learning model. They explain, they do not decide.
The rules are in android/app/src/main/assets/warning_signs.json, and the app reads the same file.

Try one message:       python -m src.warning_signs "Your account is blocked"
Measure on real data:  python -m src.warning_signs
"""
import json
import re
import sys
import unicodedata
from functools import lru_cache

import pandas as pd

from src import config
from src.mask_pii import ARABIC_DIGITS, INVISIBLE
from src.preprocess import LOWER, URDU_LETTERS, URDU_MARKS

RULES_FILE = config.ROOT / "android" / "app" / "src" / "main" / "assets" / "warning_signs.json"

LETTER = "a-z0-9\u0620-\u06ff"                # used instead of \\w, which differs between Python and Android
JOINED = {"ا\u0653": "آ", "و\u0654": "ؤ", "ی\u0654": "ئ"}      # a letter and its mark typed separately
SENTENCE_END = ".!?\n۔؟"


def fold(text):
    """Make text uniform for matching, and remember where every character came from.

    Hidden characters and Urdu marks are skipped, so "O\u200bTP" still matches "otp".
    """
    letters, places = [], []
    for place, original in enumerate(text):
        if INVISIBLE.match(original):
            continue
        for c in unicodedata.normalize("NFKC", original):
            c = c.translate(URDU_LETTERS).translate(ARABIC_DIGITS).translate(LOWER)
            if letters and letters[-1] + c in JOINED:
                letters[-1] = JOINED[letters[-1] + c]
            elif not URDU_MARKS.match(c) and c not in "'\u2018\u2019`":
                letters.append(c)
                places.append(place)
    return "".join(letters), places


def to_pattern(phrase):
    """Turn a readable phrase from the rules file into a regular expression."""
    gap = f"[^{LETTER}]+"
    pattern = phrase.replace(" ... ", "\0").replace("(", "(?:").replace(" ", gap)
    pattern = pattern.replace("\0", f"(?:{gap}|{gap}[^{SENTENCE_END}]{{0,60}}?{gap})")
    return re.compile(f"(?<![{LETTER}]){pattern}(?![{LETTER}])")


@lru_cache
def load_rules():
    rules = []
    for sign in json.loads(RULES_FILE.read_text(encoding="utf-8"))["signs"]:
        phrases = sign.get("english", []) + sign.get("roman_urdu", []) + sign.get("urdu", [])
        rules.append((sign["id"], [re.compile(p) for p in sign.get("raw", [])] + [to_pattern(p) for p in phrases],
                      [to_pattern(p) for p in sign.get("unless", [])]))
    return rules


def sentence_around(text, start, end):
    while start > 0 and text[start - 1] not in SENTENCE_END:
        start -= 1
    while end < len(text) and text[end] not in SENTENCE_END:
        end += 1
    return text[start:end]


def find_signs(text):
    """Return a list of (sign id, start, end). The positions refer to the original text."""
    folded, places = fold(text)
    found, taken = [], []
    for sign, patterns, unless in load_rules():
        for pattern in patterns:
            for match in pattern.finditer(folded):
                start, end = match.span()
                if any(p.search(sentence_around(folded, start, end)) for p in unless):
                    continue
                if sign == "link" and any(start < e and s < end for s, e in taken):
                    continue                    # already reported as a shortened link
                if sign in ("short_link", "link"):
                    taken.append((start, end))
                # Go up to the next kept character, so a mark after the last letter is included.
                found.append((sign, places[start], places[end] if end < len(places) else len(text)))
    return found


def write_parity_file(texts):
    """Lets WarningSignsTest in the app check that Kotlin finds exactly the same signs. Git ignores this file."""
    cases = [dict(text=t, signs=sorted([s, t[a:b]] for s, a, b in find_signs(t))) for t in texts]
    path = config.INTERIM_DIR / "warning_signs_parity.json"
    path.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")


def main():
    """How often each sign appears in each source. Labels are the sources' own, not confirmed by a person yet."""
    raw = pd.read_csv(config.INTERIM_DIR / "collected.csv", dtype=str)
    pool = pd.read_csv(config.INTERIM_DIR / "pool.csv", dtype=str)
    raw = raw[raw["id"].isin(pool["id"])]
    write_parity_file(raw["text"])
    # Messages with an odd last digit were read while writing the rules, so only the others are measured.
    raw = raw[~raw["id"].str[-1].isin(list("13579"))]
    names = {"uci": "UCI ", "smishtank": "Smishtank scam", "zenodo": "Zenodo synthetic ", "rizwan": "Rizwan synthetic "}
    kind = raw["source_label"].map({"ham": "normal", "spam": "spam", "0": "normal", "1": "scam", "scam": "scam"})
    raw["group"] = [names[s] + ("" if s == "smishtank" else k) for s, k in zip(raw["source"], kind)]
    signs = [name for name, _, _ in load_rules()]
    found = pd.DataFrame([{s: any(f[0] == s for f in find) for s in signs} for find in raw["text"].map(find_signs)],
                         index=raw.index)
    found.insert(0, "any_sign", found.any(axis=1))
    table = found.groupby(raw["group"]).mean().round(4)
    table.insert(0, "messages", raw["group"].value_counts())
    table.to_csv(config.TABLES_DIR / "warning_signs.csv")
    print(table.T.to_string())


if __name__ == "__main__":
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        for name, start, end in find_signs(message):
            print(f"{name}: {message[start:end]}")
    else:
        main()
