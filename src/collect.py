"""Stage 1: gather messages from every usable source and audit the rest.

Reads   data/raw/ (downloads the public files if they are missing)
Writes  data/interim/collected.csv        messages, not masked yet, git-ignored
        data/sources.csv                  licence and origin of every source
        reports/tables/source_audit.csv   counts for every source, used or not

Run:  python -m src.collect
"""
import hashlib
import io
import re
import urllib.request
import zipfile

import pandas as pd

from src import config
from src.mask_pii import mask

ACCESS_DATE = "2026-12-25"
VOLUNTEER_DIR = config.RAW_DIR / "volunteers"

# status: "use" = real messages, "train_only" = synthetic, approved by the student for training only,
# "language_only" = used only to tell English from Roman Urdu, "no" = rejected
SOURCES = [
    dict(key="uci", name="UCI SMS Spam Collection", status="use", source_type="public", licence="CC BY 4.0",
         url="https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
         download="https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip",
         zipped=True, file="uci_228/SMSSpamCollection", text="text", label="label",
         sha256="7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d",
         notes="Real messages, 2011 or earlier, UK and Singapore. Labelled spam, not scam, so each needs relabelling."),
    dict(key="smishtank", name="Smishtank Dataset I", status="use", source_type="public",
         licence="None stated. The site asks users to cite the paper",
         url="https://smishtank.com/dataset", download="https://smishtank.com/analysisdataset.csv",
         file="smishtank/analysisdataset.csv", text="MainText", label="Message Categories",
         sha256="55dd9a19d48b51a86acd35b97cfa50f77453488434498521ce1f6ba5d52bef15",
         notes="Suspicious SMS submitted by the public, mostly American. Use for training, do not republish the text."),
    dict(key="zenodo", name="Roman Urdu Phishing SMS Dataset (Siddiq)", status="train_only", source_type="synthetic",
         licence="CC BY 4.0", url="https://zenodo.org/records/21810885",
         download="https://zenodo.org/api/records/21810885/files/phishing_dataset_1000.xlsx/content",
         file="zenodo_21810885/phishing_dataset_1000.xlsx", text="Raw_text", label="Labels",
         sha256="3b5bd433e772943271021d4c46dcee34deb91e524a72be559780b3b488dd9319",
         notes="Its description mentions template IDs, so messages were built from templates. Treated as synthetic."),
    dict(key="rizwan", name="Roman Urdu Scam SMS Synthetic Dataset", status="train_only", source_type="synthetic",
         licence="CC BY 4.0", url="https://www.kaggle.com/datasets/rizz01107/roman-urdu-scam-sms-synthetic-dataset",
         download="https://www.kaggle.com/api/v1/datasets/download/rizz01107/roman-urdu-scam-sms-synthetic-dataset", zipped=True,
         file="kaggle_roman-urdu-scam-sms-synthetic-dataset/roman_urdu_scam_sms.csv", text="text", label="label",
         sha256="512493e93b1c1739eebe56e4766b59e2b92049ed1afd10d9d45aad46a836b33e",
         notes="The author states that it is fully synthetic."),
    dict(key="uci_roman_urdu", name="UCI Roman Urdu Data Set", status="language_only", source_type="public",
         licence="CC BY 4.0", url="https://archive.ics.uci.edu/dataset/458/roman+urdu+data+set",
         download="https://archive.ics.uci.edu/static/public/458/roman+urdu+data+set.zip", zipped=True,
         file="uci_458/Roman Urdu DataSet.csv", text="text", label="label",
         sha256="d9b54d3685b6ef691cb4a2cc0783fc189dcfa0560cca9afec1099b015c798c7c",
         notes="Reviews and comments labelled by sentiment, with some English left in. Not messages, so never scam data."),
    dict(key="farha", name="Urdu Smishing Detector examples", status="no", source_type="synthetic", licence="None stated",
         url="https://github.com/muhammadfarhaiqbal/urdu-smishing-detector",
         download="https://raw.githubusercontent.com/muhammadfarhaiqbal/urdu-smishing-detector/HEAD/dataset.csv",
         file="gh_muhammadfarhaiqbal_urdu-smishing-detector/dataset.csv", text="text", label="label",
         sha256="f2d1e600530baa175ea93a8258b349f7313e10a1cc28737083f8b2f4276d45f1",
         notes="The author states that all messages were invented. No licence."),
    dict(key="pakistan_kaggle", name="Pakistan SMS Classification Dataset", status="no", source_type="synthetic",
         licence="CC0 claimed by uploader",
         url="https://www.kaggle.com/datasets/muhammadhumyun/pakistan-sms-classification-dataset",
         download="https://www.kaggle.com/api/v1/datasets/download/muhammadhumyun/pakistan-sms-classification-dataset", zipped=True,
         file="kaggle_pakistan-sms-classification-dataset/Pakistan_sms_dataset.csv", text="Messages", label="Label",
         sha256="995571e093da1035c9e1dabc4796d26c0e5eab1ed562f62d3ebc86bf27d6e682",
         notes="Claims no synthetic messages, but holds leftover chatbot text and no Urdu. Origin cannot be trusted."),
    dict(key="easypaisa", name="Roman Urdu Easypaisa Smishing Dataset", status="no", source_type="synthetic",
         licence="CC0 claimed by uploader",
         url="https://www.kaggle.com/datasets/sameeluzzaman/roman-urdu-easypaisa-smishing-dataset-pakistan",
         download="https://www.kaggle.com/api/v1/datasets/download/sameeluzzaman/roman-urdu-easypaisa-smishing-dataset-pakistan", zipped=True,
         file="kaggle_roman-urdu-easypaisa-smishing-dataset-pakistan/FINAL_THESIS_160_ROWS.xlsx", text="text",
         label="category", sha256="035b490056f36fda2c7bbb28be35c1aa3660ddafd046e18c5814b4483dc3114d",
         notes="Every scam row is marked synthetic in the file. No description of where the normal rows came from."),
]

# Found, but not loaded. Listed so that the search is on record.
NOT_LOADED = [
    ("Roman Urdu SMS Corpus (COMSATS)", "https://github.com/CIIT-HCI/Roman-Urdu-SMS-Corpus", "Signed agreement needed",
     "Real normal messages. Needs a university email and a non-disclosure agreement signed by the supervisor. Not opened."),
    ("Bilingual SMS Classification (LUMS)", "https://github.com/haroonshakeel/bilingual_sms_classification",
     "Non-commercial research, by email", "Real citizen feedback SMS in Roman Urdu and English. Request by email."),
    ("Roman Urdu fraud SMS (Ayaz et al. 2024, proposal ref. 6)", "https://doi.org/10.12785/ijcds/150174", "Not published",
     "The paper reports 484 fraud and 566 normal messages. Request by email."),
    ("Roman Urdu spam SMS (Mehmood et al. 2015, proposal ref. 3)", "https://doi.org/10.1109/nsec.2015.7396343",
     "No download found", "8,449 messages according to its abstract. Request by email."),
    ("Pakistani SMS corpus (Irvine et al. 2012)", "https://aclanthology.org/W12-2109", "Download page is gone",
     "724,999 unique real messages according to the paper. Request by email."),
    ("SMS Phishing Dataset (Mishra and Soni)", "https://data.mendeley.com/datasets/f45bkkt8pr/1", "CC BY 4.0",
     "English. The site blocks automatic downloads, so download it in a browser if more English scams are needed."),
    ("CRU cybercrime dataset (LREC 2024)", "https://aclanthology.org/2024.lrec-main.422", "Not checked",
     "Tweets about offensive content, not scam messages. Not suitable."),
    ("Urdu Spam Detection Dataset (Hugging Face)", "https://huggingface.co/datasets/hamza-amin/urdu-spam-dataset", "MIT",
     "Synthetic helpline calls, not messages. Not suitable."),
]


def fetch(source):
    """Return the local file, downloading it first if needed, and check that it is the expected version."""
    path = config.RAW_DIR / source["file"]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        data = urllib.request.urlopen(source["download"], timeout=60).read()
        if source.get("zipped"):
            data = zipfile.ZipFile(io.BytesIO(data)).read(path.name)
        path.write_bytes(data)
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    if found != source["sha256"]:
        raise ValueError(f"{path} is not the version this project was checked against")
    return path


def read(source, path):
    """Load one source as two columns: text and source_label."""
    if source["key"] == "uci_roman_urdu":
        table = pd.read_csv(path, names=["text", "label", "empty"], encoding_errors="replace")
    elif source["key"] == "uci":
        table = pd.read_csv(path, sep="\t", names=["label", "text"], quoting=3, encoding="utf-8")
    elif path.suffix == ".xlsx":
        table = pd.read_excel(path)
    else:
        table = pd.read_csv(path, encoding_errors="replace")
    table = table[[source["text"], source["label"]]].set_axis(["text", "source_label"], axis=1)
    return table.dropna(subset=["text"]).astype(str)


def read_volunteers():
    """Messages from the CSV template and from the Google Form export, placed in data/raw/volunteers/."""
    rows = []
    for path in sorted(VOLUNTEER_DIR.glob("*.csv")):
        table = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
        if "text" in table.columns:                                      # our template
            rows += [(r.text, r.label, r.channel) for r in table.itertuples()]
            continue
        columns = {name: next(c for c in table.columns if c.startswith(name))
                   for name in ("Consent", "Scam messages", "Normal messages", "Where")}
        for _, r in table.iterrows():                                    # Google Form export
            if not r[columns["Consent"]].startswith("Yes"):
                continue
            for column, label in (("Scam messages", "scam"), ("Normal messages", "legitimate")):
                rows += [(part, label, r[columns["Where"]].lower())
                         for part in re.split(r"\n\s*-{3,}\s*\n", r[columns[column]])]
    table = pd.DataFrame(rows, columns=["text", "source_label", "channel"])
    return table[table["text"].str.strip() != ""]


def script(text):
    """A quick look at the writing system, used only for the audit table."""
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return "urdu_script" if arabic > latin else "latin_script"


def rough_key(text):
    """Two messages with the same key differ only in numbers, case or punctuation."""
    return re.sub(r"[^a-z\u0600-\u06FF]+", " ", text.lower()).strip()


def make_ids(data):
    """Public files never change, so rows are numbered. Volunteer files keep arriving, so their id comes from the text."""
    number = (data.groupby("source").cumcount() + 1).astype(str).str.zfill(5)
    from_text = data["text"].map(lambda t: hashlib.sha256(mask(t).encode()).hexdigest()[:10])
    return data["source"] + "-" + number.where(data["source_type"] != "volunteer", from_text)


def main():
    audit, collected = [], []
    for source in SOURCES:
        path = fetch(source)
        table = read(source, path)
        audit.append(dict(source=source["name"], status=source["status"], source_type=source["source_type"],
                          rows=len(table), unique_ignoring_numbers=table["text"].map(rough_key).nunique(),
                          urdu_script_rows=int((table["text"].map(script) == "urdu_script").sum()),
                          chatbot_leftovers=int(table["text"].str.contains(
                              r"unique variations of|as an AI language", case=False).sum())))
        if source["status"] in ("use", "train_only"):
            collected.append(table.assign(source=source["key"], source_type=source["source_type"], channel="sms"))

    volunteers = read_volunteers()
    collected.append(volunteers.assign(source="volunteers", source_type="volunteer"))
    audit.append(dict(source="Volunteer messages", status="use", source_type="volunteer", rows=len(volunteers),
                      unique_ignoring_numbers=volunteers["text"].map(rough_key).nunique(),
                      urdu_script_rows=int((volunteers["text"].map(script) == "urdu_script").sum()),
                      chatbot_leftovers=0))

    data = pd.concat(collected, ignore_index=True)
    data["channel"] = data["channel"].where(data["channel"].isin(["sms", "whatsapp", "email"]), "unknown")
    data.insert(0, "id", make_ids(data))
    config.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    data.to_csv(config.INTERIM_DIR / "collected.csv", index=False)

    pd.DataFrame(audit).to_csv(config.TABLES_DIR / "source_audit.csv", index=False)
    rows = {a["source"]: a["rows"] for a in audit}
    listed = [dict(dataset_name=s["name"], url=s["url"], licence=s["licence"], access_date=ACCESS_DATE,
                   status=s["status"], source_type=s["source_type"], rows=rows.get(s["name"], ""), notes=s["notes"])
              for s in SOURCES]
    listed += [dict(dataset_name=n, url=u, licence=l, access_date=ACCESS_DATE, status="not loaded",
                    source_type="", rows="", notes=x) for n, u, l, x in NOT_LOADED]
    pd.DataFrame(listed).to_csv(config.SOURCES_CSV, index=False)
    print(pd.DataFrame(audit).to_string(index=False))
    print(f"\nCollected {len(data)} messages into data/interim/collected.csv")


if __name__ == "__main__":
    main()
