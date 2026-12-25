"""Stage 3: labelling sheets for people. The computer suggests, a person decides.

python -m src.label make      write Excel sheets to data/interim/labelling/to_do/ (old sheets never change)
python -m src.label read      read finished sheets from data/interim/labelling/done/
python -m src.label second    write a blind sheet of 500 messages for the second labeller
python -m src.label kappa     compare both people, write reports/tables/kappa.csv
"""
import re
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from sklearn.metrics import cohen_kappa_score

from src import config

LABELS = ["scam", "legitimate", "exclude"]
CATEGORIES = ["phishing", "banking_fraud", "fake_job", "fake_prize", "info_request", "other_scam", "none"]
LANGUAGES = ["english", "urdu", "roman_urdu"]

FOLDER = config.INTERIM_DIR / "labelling"
REGISTER = config.ROOT / "data" / "label_sheets.csv"     # which message is in which sheet
SHEET_SIZE = 250
NORMAL_ENGLISH = 1700     # UCI has far more normal messages than needed, so take a random part
SYNTHETIC_COPIES = 5      # most near-copies of one synthetic template to keep
SECOND_SAMPLE = 500

# First match wins, in the same order as docs/labelling_guide.md.
CATEGORY_HINTS = [
    ("fake_job", r"\bjobs?\b|hiring|salary|vacanc|part[- ]?time|work from home|interview|naukri|nokri|mulazmat|نوکری|ملازمت"),
    ("fake_prize", r"\bwon\b|\bwin\b|winner|prize|congrat|lottery|lucky|award|gift ?card|giveaway|inaa?m|mubarak|jeeto|jeet"
                   r"|benazir|bisp|ehsaas|kafalat|انعام|مبارک|لاٹری|بینظیر"),
    ("banking_fraud", r"\bbank|\batm\b|\bcard\b|account|easypaisa|jazz ?cash|sadapay|nayapay|paypal|wallet|بینک|اکاؤنٹ|اے ٹی ایم"),
    ("phishing", r"<URL"),
    ("info_request", r"\botp\b|\bpin\b|\bcnic\b|password|\bcode\b|شناختی|کوڈ"),
]
ROMAN_URDU_WORDS = set("aap ap apka aapka apki hai hain ha ho ka ki ke kay ko se main mein mai nahi nahin nai kya kia "
                       "karein karen kar krna karna raha rahi gaya hua wala bhai yar yaar acha theek kal aaj abhi par pe "
                       "aur ya bhi tha thi mera meri mere mujhe tum hum jaldi rupay apke apna apni kr krne krain "
                       "krwane dia diya gya gaye han hn liye lie pr wapis bhej dain ghalti".split())

COLUMNS = ["id", "message", "suggested_label", "suggested_category", "suggested_language", "ok",
           "label", "category", "language", "is_mixed", "names_to_hide", "notes"]
WIDTHS = [17, 80, 17, 20, 21, 6, 13, 16, 13, 11, 24, 24]
CHOICES = {"ok": ["y"], "label": LABELS, "category": CATEGORIES, "language": LANGUAGES, "is_mixed": ["yes", "no"]}


def suggest(row):
    """A starting guess for the labeller. It is never used as a final label by itself."""
    text = row["text"]
    words = re.findall(r"[a-z]+", text.lower())
    if len(re.findall(r"[\u0600-\u06FF]", text)) > len("".join(words)):
        language = "urdu"
    elif sum(w in ROMAN_URDU_WORDS for w in words) >= max(2, 0.2 * len(words)):
        language = "roman_urdu"
    else:
        language = "english"

    source_label = str(row["source_label"])
    if source_label in ("ham", "legitimate", "0"):
        return "legitimate", "none", language
    category = next((name for name, hint in CATEGORY_HINTS if re.search(hint, text, re.IGNORECASE)), "other_scam")
    if source_label == "spam" and category == "other_scam":
        return "?", "?", language          # ordinary advert or scam: only a person can tell
    return "scam", category, language


def write_sheet(rows, path, columns):
    """Save an Excel sheet with drop-down lists, readable in Urdu."""
    book = Workbook()
    sheet = book.active
    sheet.append(columns)
    for row in rows[columns].itertuples(index=False):
        # A leading "=" or "+" would run as an Excel formula, so force plain text.
        sheet.append(["" if pd.isna(v) else str(v) for v in row])
        for cell in sheet[sheet.max_row]:
            cell.data_type = "s"
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for number, name in enumerate(columns, start=1):
        letter = sheet.cell(1, number).column_letter
        sheet.column_dimensions[letter].width = WIDTHS[COLUMNS.index(name)]
        sheet.cell(1, number).font = Font(bold=True)
        if name in CHOICES:
            sheet.cell(1, number).fill = PatternFill("solid", fgColor="FFF2CC")
            rule = DataValidation(type="list", formula1='"' + ",".join(CHOICES[name]) + '"', allow_blank=True)
            sheet.add_data_validation(rule)
            rule.add(f"{letter}2:{letter}{len(rows) + 1}")
    sheet.freeze_panes = "C2"
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def read_sheet(path):
    return pd.read_excel(path, dtype=str, keep_default_na=False)


def choose_new(pool, register):
    """Messages that are not in any sheet yet, in random order with near-copies next to each other."""
    new = pool[~pool["id"].isin(register["id"])]

    uci_normal = (pool["source"] == "uci") & (pool["source_label"] == "ham")
    already = pool.loc[uci_normal, "id"].isin(register["id"]).sum()
    spare = new[new["id"].isin(pool.loc[uci_normal, "id"])]
    keep = spare.sample(min(len(spare), max(0, NORMAL_ENGLISH - already)), random_state=config.SEED)
    new = new.drop(spare.index.difference(keep.index))

    synthetic = new["source_type"] == "synthetic"
    copy_number = new.sample(frac=1, random_state=config.SEED).groupby("group_id").cumcount()
    copies_issued = new["group_id"].map(pool[pool["id"].isin(register["id"])]["group_id"].value_counts()).fillna(0)
    new = new[~synthetic | (copy_number.reindex(new.index) + copies_issued < SYNTHETIC_COPIES)]

    order = new["group_id"].drop_duplicates().sample(frac=1, random_state=config.SEED)
    return new.set_index("group_id").loc[order].reset_index()


def make():
    pool = pd.read_csv(config.INTERIM_DIR / "pool.csv", dtype=str)
    register = (pd.read_csv(REGISTER, dtype=str) if REGISTER.exists() else pd.DataFrame(columns=["id", "sheet"]))
    new = choose_new(pool, register)
    first = register["sheet"].nunique() + 1
    new["sheet"] = [f"batch_{first + i // SHEET_SIZE:03d}" for i in range(len(new))]
    register = pd.concat([register, new[["id", "sheet"]]], ignore_index=True)
    register.to_csv(REGISTER, index=False)

    rows = register.merge(pool, on="id", how="left").rename(columns={"text": "message"})
    if rows["message"].isna().any():
        print(f"{rows['message'].isna().sum()} messages in the register are missing from the pool")
        rows = rows.dropna(subset=["message"])
    rows[["suggested_label", "suggested_category", "suggested_language"]] = [
        suggest(row) for row in rows.rename(columns={"message": "text"}).to_dict("records")]
    for name in COLUMNS[5:]:
        rows[name] = ""
    for name, sheet in rows.groupby("sheet"):
        if not (FOLDER / "done" / f"{name}.xlsx").exists():
            write_sheet(sheet, FOLDER / "to_do" / f"{name}.xlsx", COLUMNS)

    kind = rows["source_type"].where(rows["source_type"] == "synthetic", "real")
    table = pd.crosstab([kind.rename("messages"), rows["suggested_language"]], rows["suggested_label"])
    table.to_csv(config.TABLES_DIR / "labelling_pool.csv")
    print(table.to_string())
    print(f"\n{len(new)} new messages, {rows['sheet'].nunique()} sheets in total")


def read_done():
    """Combine finished sheets. A row counts only if a person typed y or chose a label."""
    rows = []
    for path in sorted((FOLDER / "done").glob("batch_*.xlsx")):
        for _, r in read_sheet(path).iterrows():
            agreed = r["ok"].strip().lower() == "y"
            if not agreed and not r["label"].strip():
                continue
            final = {name: r[name].strip() or (r["suggested_" + name] if agreed or name == "language" else "")
                     for name in ("label", "category", "language")}
            if final["label"] == "legitimate":
                final["category"] = "none"
            changed = any(r[name].strip() for name in ("label", "category"))
            rows.append(dict(id=r["id"], **final, is_mixed=r["is_mixed"].strip().lower() == "yes",
                             names_to_hide=r["names_to_hide"], sheet=path.name,
                             label_method="person_changed" if changed else "person_confirmed"))
    done = pd.DataFrame(rows, columns=["id", "label", "category", "language", "is_mixed", "names_to_hide",
                                       "sheet", "label_method"])
    bad = done[~done["label"].isin(LABELS) | ~done["language"].isin(LANGUAGES)
               | ((done["label"] == "scam") & ~done["category"].isin(CATEGORIES[:-1]))]
    if len(bad):
        raise ValueError("Fix these rows first:\n" + bad[["sheet", "id", "label", "category", "language"]].to_string())
    return done.drop_duplicates("id", keep="last")


def read():
    done = read_done()
    done.to_csv(config.INTERIM_DIR / "labels.csv", index=False)
    print(pd.crosstab(done["language"], done["label"]).to_string() if len(done) else "No finished rows yet")


def second():
    """Same share of every language and label as the first person's work, with no suggestions shown."""
    labels = pd.read_csv(config.INTERIM_DIR / "labels.csv", dtype=str)
    labels = labels[labels["label"] != "exclude"]
    pool = pd.read_csv(config.INTERIM_DIR / "pool.csv", dtype=str)[["id", "text"]]
    share = min(1, SECOND_SAMPLE / len(labels))
    sample = labels.groupby(["language", "label"])[["id"]].sample(frac=share, random_state=config.SEED)
    sheet = sample.merge(pool, on="id").sample(frac=1, random_state=config.SEED).rename(columns={"text": "message"})
    columns = ["id", "message", "label", "category", "language", "notes"]
    write_sheet(sheet.reindex(columns=columns).fillna(""), FOLDER / "second_labeller.xlsx", columns)
    print(f"{len(sheet)} messages in {FOLDER / 'second_labeller.xlsx'}")


def kappa():
    first = pd.read_csv(config.INTERIM_DIR / "labels.csv", dtype=str, keep_default_na=False)
    other = read_sheet(FOLDER / "second_labeller_done.xlsx")
    other = other[other["label"].isin(["scam", "legitimate"])]
    both = first.merge(other, on="id", suffixes=("_1", "_2"))
    both.loc[both["label_2"] == "legitimate", "category_2"] = "none"
    rows = []
    for name, part in [("all", both)] + list(both.groupby("language_1")):
        for column in ("label", "category"):
            a, b = part[column + "_1"], part[column + "_2"]
            rows.append(dict(messages=name, compared=column, n=len(part), agreement=round((a == b).mean(), 4),
                             kappa=round(cohen_kappa_score(a, b), 4)))
    table = pd.DataFrame(rows)
    table.to_csv(config.TABLES_DIR / "kappa.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    commands = {"make": make, "read": read, "second": second, "kappa": kappa}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]]()
