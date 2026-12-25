"""Stage 2: clean source marks, mask personal details, drop duplicates, group near-copies.

Reads   data/interim/collected.csv
Writes  data/interim/pool.csv                messages ready for labelling
        reports/tables/dedupe_summary.csv    what was removed
        reports/tables/pool_by_source.csv    distinct messages and distinct patterns in each source

Run:  python -m src.dedupe
"""
import html
import re

import numpy as np
import pandas as pd
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer

from src import config
from src.collect import rough_key
from src.mask_pii import mask

SIMILARITY = 0.8       # messages at least this similar share one group_id
OLD_QUOTES = str.maketrans({"\x91": "'", "\x92": "'", "\x93": '"', "\x94": '"', "\x96": "-", "\ufffd": None})


# Words volunteers write instead of private details, as the form asks. People also write close variants.
BRACKET_WORDS = {"NAME": "<NAME>", "PHONE": "<PHONE>", "NUMBER": "<PHONE>", "MOBILE": "<PHONE>", "CNIC": "<CNIC>",
                 "ACCOUNT": "<ACCOUNT>", "CARD": "<ACCOUNT>", "CODE": "<CODE>", "OTP": "<CODE>", "PIN": "<CODE>"}
BRACKETS = re.compile(r"\[ *(" + "|".join(BRACKET_WORDS) + r")(?: (?:NUMBER|NO|CODE))? *\]", re.IGNORECASE)


def clean_source_marks(text):
    """Undo marks left by a dataset's authors, so the model cannot learn which dataset a message is from.

    UCI replaced numbers with "&lt;#&gt;" in normal messages only. Left alone, that would reveal the label.
    """
    text = html.unescape(text).translate(OLD_QUOTES)
    text = re.sub(r"<(?:#|DECIMAL|TIME)>", "<NUMBER>", text)
    text = BRACKETS.sub(lambda match: BRACKET_WORDS[match.group(1).upper()], text)
    return re.sub(r"\s+", " ", text).strip()


def group_similar(texts):
    """Give the same number to messages that are near-copies, using character TF-IDF similarity."""
    matrix = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4), sublinear_tf=True).fit_transform(texts)
    similar = (matrix @ matrix.T) >= SIMILARITY
    return connected_components(similar, directed=False)[1]


def main():
    data = pd.read_csv(config.INTERIM_DIR / "collected.csv", dtype=str)
    steps = [("collected", len(data))]

    data["text"] = data["text"].map(clean_source_marks).map(mask)
    data = data[data["text"].str.contains(r"[A-Za-z\u0600-\u06FF]{2}", regex=True)]
    steps.append(("after removing messages without words", len(data)))

    key = data["text"].map(rough_key)
    data = data[~key.duplicated()].reset_index(drop=True)
    steps.append(("after removing duplicates", len(data)))

    groups = group_similar(data["text"].map(rough_key))
    data["group_id"] = ["g" + str(g).zfill(5) for g in groups]
    steps.append(("groups of near-copies", len(np.unique(groups))))

    data.to_csv(config.INTERIM_DIR / "pool.csv", index=False)
    summary = pd.DataFrame(steps, columns=["step", "messages"])
    summary.to_csv(config.TABLES_DIR / "dedupe_summary.csv", index=False)
    print(summary.to_string(index=False))

    by_source = data.groupby(["source_type", "source"])["group_id"].agg(messages="size", patterns="nunique")
    by_source.to_csv(config.TABLES_DIR / "pool_by_source.csv")
    print("\n" + by_source.to_string())


if __name__ == "__main__":
    main()
