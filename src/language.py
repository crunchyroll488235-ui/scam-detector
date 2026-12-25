"""Detect the language of a message: english, urdu or roman_urdu, and whether it is mixed.

Urdu script is found by its letters. English and Roman Urdu share an alphabet, so each word is cut into
pieces of 2 and 3 letters. Pieces such as "aa" and "hai" point to Roman Urdu, "th" and "ing" to English.
Every piece has a score learned from real text: above zero means Roman Urdu, below zero means English.
Scores are whole numbers, because decimals add up slightly differently in Python and Kotlin.

Train and test:  python -m src.language
Writes           models/language_pieces.json, reports/tables/language_detection.csv
"""
import json
import math
import re
from collections import Counter
from functools import lru_cache

import pandas as pd
from sklearn.model_selection import train_test_split

from src import config
from src.collect import SOURCES, fetch, read
from src.preprocess import tokens

PIECES_FILE = config.MODELS_DIR / "language_pieces.json"
PIECES = 1500        # how many pieces to keep
MIXED_RUN = 4        # this many words in a row from a second language make a message mixed

LATIN_WORD = re.compile("[a-z\u00c0-\u024f]+")
URDU_WORD = re.compile("[\u0620-\u06ff\u0750-\u077f]+")


def pieces(word):
    word = f" {word} "
    return [word[i:i + n] for n in (2, 3) for i in range(len(word) - n + 1)]


@lru_cache
def load_scores():
    return json.loads(PIECES_FILE.read_text(encoding="utf-8"))


def score(words, scores):
    """Total score of all pieces. Above zero means Roman Urdu."""
    return sum(scores.get(p, 0) for w in words for p in pieces(w))


def longest_run(flags):
    best = run = 0
    for flag in flags:
        run = run + 1 if flag else 0
        best = max(best, run)
    return best


def detect(text, scores=None):
    """Return (language, is_mixed). Language is "unknown" when there are no words."""
    scores = scores or load_scores()
    words = [w for w in tokens(text) if LATIN_WORD.fullmatch(w) or URDU_WORD.fullmatch(w)]
    if not words:
        return "unknown", False
    urdu = [bool(URDU_WORD.fullmatch(w)) for w in words]
    if sum(urdu) * 2 >= len(words):
        return "urdu", longest_run([not u for u in urdu]) >= MIXED_RUN

    latin = [w for w, u in zip(words, urdu) if not u]
    is_roman = score(latin, scores) > 0
    # Look at each word with its neighbours, because one short word says little by itself.
    around = [score(latin[max(0, i - 1):i + 2], scores) > 0 for i in range(len(latin))]
    other = longest_run([a != is_roman for a in around]) >= MIXED_RUN or longest_run(urdu) >= MIXED_RUN
    return ("roman_urdu" if is_roman else "english"), other


def learn(roman, english):
    """Score = how much more common a piece is in Roman Urdu messages than in English ones (log scale)."""
    def count(messages):
        return Counter(p for words in messages for p in {p for w in words for p in pieces(w)})

    in_roman, in_english = count(roman), count(english)
    scores = {}
    for piece in in_roman | in_english:
        if in_roman[piece] + in_english[piece] >= 5:
            scores[piece] = math.log((in_roman[piece] + 1) / (len(roman) + 2)) - math.log(
                (in_english[piece] + 1) / (len(english) + 2))
    strongest = sorted(scores, key=lambda p: (-abs(scores[p]) * math.sqrt(in_roman[p] + in_english[p]), p))
    return {p: round(scores[p] * 1000) for p in sorted(strongest[:PIECES])}


def latin_words(text):
    return [w for w in tokens(text) if LATIN_WORD.fullmatch(w)]


def main():
    source = next(s for s in SOURCES if s["key"] == "uci_roman_urdu")
    roman = read(source, fetch(source))["text"].drop_duplicates()
    roman = roman[roman.map(lambda t: len(latin_words(t)) >= 2)]
    pool = pd.read_csv(config.INTERIM_DIR / "pool.csv", dtype=str)
    english = pool.loc[pool["source"] == "uci", "text"]

    roman_train, roman_test = train_test_split(roman, test_size=0.3, random_state=config.SEED)
    english_train, english_test = train_test_split(english, test_size=0.3, random_state=config.SEED)
    scores = learn(roman_train.map(latin_words).tolist(), english_train.map(latin_words).tolist())
    config.MODELS_DIR.mkdir(exist_ok=True)
    PIECES_FILE.write_text(json.dumps(scores, ensure_ascii=False, indent=0), encoding="utf-8")

    # Mixed messages made by joining two real ones, because no labelled mixed messages exist yet.
    count = min(len(roman_test), len(english_test))
    long_roman = roman_test[roman_test.map(lambda t: len(latin_words(t)) >= 5)].iloc[:count]
    long_english = english_test[english_test.map(lambda t: len(latin_words(t)) >= 5)].iloc[:count]
    joined = [f"{r} {e}" for r, e in zip(long_roman, long_english)]

    tests = [("UCI Roman Urdu reviews and tweets, not used in training", "roman_urdu", roman_test),
             ("UCI English SMS, not used in training", "english", english_test),
             ("Smishtank English scam SMS", "english", pool.loc[pool["source"] == "smishtank", "text"]),
             ("Rizwan synthetic Roman Urdu", "roman_urdu", pool.loc[pool["source"] == "rizwan", "text"]),
             ("One Roman Urdu and one English message joined", "mixed", joined)]
    rows = []
    for name, expected, texts in tests:
        found = [detect(t, scores) for t in texts]
        rows.append(dict(test=name, messages=len(found), expected=expected,
                         language_correct="" if expected == "mixed" else
                         round(sum(f[0] == expected for f in found) / len(found), 4),
                         flagged_mixed=round(sum(f[1] for f in found) / len(found), 4)))
    table = pd.DataFrame(rows)
    table.to_csv(config.TABLES_DIR / "language_detection.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
