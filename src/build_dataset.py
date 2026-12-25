"""Stage 4: join messages with the labels people confirmed, check everything, write the dataset.

Reads   data/interim/pool.csv and data/interim/labels.csv
Writes  data/processed/dataset.csv, docs/data_card.md, reports/tables/dataset_counts.csv

Run:  python -m src.build_dataset
"""
import re

import pandas as pd

from src import config
from src.label import CATEGORIES, LANGUAGES
from src.mask_pii import leftovers

COLUMNS = ["id", "text", "label", "language", "is_mixed", "category", "channel", "source", "source_type",
           "label_method", "group_id"]
SOURCE_TYPES = ["public", "online", "volunteer", "synthetic"]
CHANNELS = ["sms", "whatsapp", "email", "unknown"]
GOAL = 700      # real messages wanted for each label in each language


def hide_names(text, names):
    """Replace the names a labeller listed, separated by commas, with <NAME>."""
    for name in filter(None, (n.strip() for n in re.split("[,،]", names))):
        text = re.sub(rf"(?<![A-Za-z\u0600-\u06FF]){re.escape(name)}(?![A-Za-z\u0600-\u06FF])", "<NAME>",
                      text, flags=re.IGNORECASE)
    return text


def problems(data):
    """Return every rule the dataset breaks. An empty list means it is valid."""
    scam = data["label"] == "scam"
    checks = {
        "columns are not as agreed": list(data.columns) != COLUMNS,
        "empty values": data.isna().any().any() or (data["text"].str.strip() == "").any(),
        "repeated id": data["id"].duplicated().any(),
        "repeated text": data["text"].duplicated().any(),
        "unknown label": (~data["label"].isin(["scam", "legitimate"])).any(),
        "unknown language": (~data["language"].isin(LANGUAGES)).any(),
        "unknown channel": (~data["channel"].isin(CHANNELS)).any(),
        "unknown source type": (~data["source_type"].isin(SOURCE_TYPES)).any(),
        "scam without a category": (~data.loc[scam, "category"].isin(CATEGORIES[:-1])).any(),
        "legitimate with a category": (data.loc[~scam, "category"] != "none").any(),
        "personal details left in text": data["text"].map(leftovers).map(len).any(),
    }
    return [name for name, broken in checks.items() if broken]


def counts(data):
    """Real messages by language and label, compared with the goal."""
    real = data[data["source_type"] != "synthetic"]
    table = pd.crosstab(real["language"], real["label"]).reindex(
        index=LANGUAGES, columns=["scam", "legitimate"], fill_value=0)
    table["scam_still_needed"] = (GOAL - table["scam"]).clip(lower=0)
    table["legitimate_still_needed"] = (GOAL - table["legitimate"]).clip(lower=0)
    return table


def as_markdown(table):
    table = table.reset_index()
    lines = ["| " + " | ".join(map(str, table.columns)) + " |", "|" + "---|" * len(table.columns)]
    return "\n".join(lines + ["| " + " | ".join(map(str, row)) + " |" for row in table.itertuples(index=False)])


def data_card(data):
    parts = ["# Data card", "", "Written by `python -m src.build_dataset`. Do not edit by hand.", "",
             f"**Messages:** {len(data)}. **Groups of near-copies:** {data['group_id'].nunique()}. "
             f"**Mixed-language:** {int(data['is_mixed'].sum())}. "
             f"**Synthetic:** {int((data['source_type'] == 'synthetic').sum())}."]
    for title, table in [
        ("Real messages by language and label", counts(data)),
        ("Category by language", pd.crosstab(data["category"], data["language"])),
        ("Source by label", pd.crosstab(data["source"], data["label"])),
        ("Channel by label", pd.crosstab(data["channel"], data["label"])),
        ("How labels were decided", pd.crosstab(data["label_method"], data["label"])),
    ]:
        parts += ["", f"## {title}", "", as_markdown(table)]
    return "\n".join(parts) + "\n"


def build(pool, labels):
    data = pool.merge(labels, on="id")
    data = data[data["label"] != "exclude"].copy()
    data["text"] = [hide_names(t, n) for t, n in zip(data["text"], data["names_to_hide"])]
    data = data.drop_duplicates("text")
    data["is_mixed"] = data["is_mixed"].astype(str) == "True"
    return data[COLUMNS].sort_values("id").reset_index(drop=True)


def main():
    pool = pd.read_csv(config.INTERIM_DIR / "pool.csv", dtype=str)
    labels = pd.read_csv(config.INTERIM_DIR / "labels.csv", dtype=str, keep_default_na=False)
    data = build(pool, labels)
    broken = problems(data)
    if broken:
        raise SystemExit("Dataset not written. Problems: " + "; ".join(broken))
    split_groups = data.groupby("group_id")["label"].nunique()
    if (split_groups > 1).any():
        print("Check these groups, their near-copies have different labels:",
              ", ".join(split_groups[split_groups > 1].index[:20]))
    data.to_csv(config.PROCESSED_DIR / "dataset.csv", index=False)
    counts(data).to_csv(config.TABLES_DIR / "dataset_counts.csv")
    (config.ROOT / "docs" / "data_card.md").write_text(data_card(data), encoding="utf-8")
    print(counts(data).to_string())


if __name__ == "__main__":
    main()
