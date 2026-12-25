"""Runs the whole dataset pipeline on a few made-up messages in a temporary folder."""
import pandas as pd
import pytest

from src import build_dataset, collect, config, dedupe, label

TOY = [
    ("Congratulations you won Rs 5000 call 0300 0000000", "spam"),
    ("Congratulations you won Rs 9000 call 0300 1111111", "spam"),          # duplicate except for numbers
    ("Congratulations! You have won Rs 9000, please call 0300 1111111", "spam"),   # near-copy
    ("Dinner at &lt;#&gt; with Zubaida tonight", "ham"),
    ("آپ کا انعام نکلا ہے، کوڈ ۱۲۳۴ بھیجیں", "scam"),
    ("kal class nau baje hai bhai", "legitimate"),
    ("7", "ham"),
]


@pytest.fixture
def folders(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "INTERIM_DIR", tmp_path)
    monkeypatch.setattr(config, "TABLES_DIR", tmp_path)
    monkeypatch.setattr(label, "FOLDER", tmp_path / "labelling")
    monkeypatch.setattr(label, "REGISTER", tmp_path / "label_sheets.csv")
    rows = pd.DataFrame(TOY, columns=["text", "source_label"])
    rows["source"], rows["source_type"], rows["channel"] = "toy", "public", "sms"
    rows.insert(0, "id", [f"toy-{i}" for i in range(len(rows))])
    rows.to_csv(tmp_path / "collected.csv", index=False)
    dedupe.main()
    return tmp_path


def finish_sheet(folder, changes=None):
    """Pretend to be a labeller who accepts every suggestion except the given changes."""
    path = folder / "labelling" / "to_do" / "batch_001.xlsx"
    sheet = label.read_sheet(path).set_index("id")
    sheet["ok"] = "y"
    for row_id, values in (changes or {}).items():
        for column, value in values.items():
            sheet.loc[row_id, column] = value
    done = folder / "labelling" / "done"
    done.mkdir(exist_ok=True)
    sheet.reset_index().to_excel(done / path.name, index=False)


def test_duplicates_removed_and_near_copies_grouped(folders):
    pool = pd.read_csv(folders / "pool.csv").set_index("id")
    assert "toy-1" not in pool.index and "toy-6" not in pool.index
    assert pool.loc["toy-0", "group_id"] == pool.loc["toy-2", "group_id"]
    assert pool.loc["toy-0", "group_id"] != pool.loc["toy-3", "group_id"]


def test_uci_number_mark_does_not_survive(folders):
    pool = pd.read_csv(folders / "pool.csv").set_index("id")
    assert pool.loc["toy-3", "text"] == "Dinner at <NUMBER> with Zubaida tonight"


def test_nothing_is_labelled_until_a_person_confirms(folders):
    label.make()
    done = folders / "labelling" / "done"
    done.mkdir()
    (folders / "labelling" / "to_do" / "batch_001.xlsx").rename(done / "batch_001.xlsx")
    assert len(label.read_done()) == 0


def test_full_run_gives_a_valid_dataset(folders):
    label.make()
    finish_sheet(folders, {"toy-3": {"names_to_hide": "Zubaida"}, "toy-2": {"category": "other_scam"}})
    label.read()
    data = build_dataset.build(pd.read_csv(folders / "pool.csv", dtype=str),
                               pd.read_csv(folders / "labels.csv", dtype=str, keep_default_na=False))
    assert build_dataset.problems(data) == []
    data = data.set_index("id")
    assert data.loc["toy-3", "text"] == "Dinner at <NUMBER> with <NAME> tonight"
    assert data.loc["toy-4", ["label", "language", "category"]].tolist() == ["scam", "urdu", "fake_prize"]
    assert data.loc["toy-5", ["label", "language", "category"]].tolist() == ["legitimate", "roman_urdu", "none"]
    assert data.loc["toy-2", ["category", "label_method"]].tolist() == ["other_scam", "person_changed"]
    assert "| urdu | 1 | 0 | 699 | 700 |" in build_dataset.data_card(data.reset_index())


def test_wrong_label_is_reported(folders):
    label.make()
    finish_sheet(folders, {"toy-0": {"label": "skam"}})
    with pytest.raises(ValueError, match="toy-0"):
        label.read_done()


def test_problems_finds_unmasked_phone(folders):
    label.make()
    finish_sheet(folders)
    label.read()
    data = build_dataset.build(pd.read_csv(folders / "pool.csv", dtype=str),
                               pd.read_csv(folders / "labels.csv", dtype=str, keep_default_na=False))
    data.loc[0, "text"] = "call 0300 0000000"
    assert build_dataset.problems(data) == ["personal details left in text"]


def test_kappa_matches_hand_calculation(folders):
    ids = [f"k{i}" for i in range(10)]
    first = ["scam"] * 5 + ["legitimate"] * 5
    other = ["scam"] * 4 + ["legitimate"] * 6
    pd.DataFrame(dict(id=ids, label=first, category="other_scam", language="english")).to_csv(
        folders / "labels.csv", index=False)
    (folders / "labelling").mkdir()
    pd.DataFrame(dict(id=ids, message="x", label=other, category="other_scam", language="english")).to_excel(
        folders / "labelling" / "second_labeller_done.xlsx", index=False)
    label.kappa()
    row = pd.read_csv(folders / "kappa.csv").iloc[0]
    # 9 of 10 agree. By chance: 0.5 * 0.4 + 0.5 * 0.6 = 0.5. Kappa = (0.9 - 0.5) / (1 - 0.5) = 0.8
    assert (row["agreement"], row["kappa"]) == (0.9, 0.8)


def test_volunteer_files_are_read(tmp_path, monkeypatch):
    monkeypatch.setattr(collect, "VOLUNTEER_DIR", tmp_path)
    pd.DataFrame([["pehla", "scam", "sms"], ["", "", ""]], columns=["text", "label", "channel"]).to_csv(
        tmp_path / "template.csv", index=False)
    pd.DataFrame([
        ["1/1/2027", "Yes, I agree", "one\n---\ntwo", "three", "WhatsApp"],
        ["1/1/2027", "No", "must not be used", "", "SMS"],
    ], columns=["Timestamp", "Consent", "Scam messages (put --- between)", "Normal messages (put --- between)",
                "Where did they come from?"]).to_csv(tmp_path / "form.csv", index=False)
    table = collect.read_volunteers()
    assert sorted(table["text"]) == ["one", "pehla", "three", "two"]
    assert table.set_index("text")["source_label"].to_dict() == {
        "pehla": "scam", "one": "scam", "two": "scam", "three": "legitimate"}
    assert table.set_index("text").loc["one", "channel"] == "whatsapp"


def toy_pool(names, source="volunteers", source_type="volunteer", group=None):
    return pd.DataFrame([dict(id=n, text=f"message {n}", source_label="scam", source=source, source_type=source_type,
                              channel="sms", group_id=group or f"g-{n}") for n in names])


def sheet_ids(folder):
    paths = sorted((folder / "labelling" / "to_do").glob("*.xlsx"))
    return {p.stem: label.read_sheet(p)["id"].tolist() for p in paths}


def test_new_messages_never_change_sheets_already_sent(folders):
    toy_pool("abc").to_csv(folders / "pool.csv", index=False)
    label.make()
    before = sheet_ids(folders)
    toy_pool("xyabc").to_csv(folders / "pool.csv", index=False)      # two new messages arrive, listed first
    label.make()
    after = sheet_ids(folders)
    assert after["batch_001"] == before["batch_001"]
    assert sorted(after["batch_002"]) == ["x", "y"]


def test_only_a_few_copies_of_each_synthetic_pattern(folders):
    pool = pd.concat([toy_pool("abcdefgh", "zenodo", "synthetic", "same"), toy_pool("stuvwxyz", group="real")])
    pool.to_csv(folders / "pool.csv", index=False)
    label.make()
    ids = sheet_ids(folders)["batch_001"]
    assert len(set(ids) & set("abcdefgh")) == label.SYNTHETIC_COPIES
    assert len(set(ids) & set("stuvwxyz")) == 8
    label.make()                                                    # a second run must not add anything
    assert list(sheet_ids(folders)) == ["batch_001"]


def test_volunteer_id_stays_the_same_when_more_files_arrive():
    one = pd.DataFrame(dict(text=["b"], source="volunteers", source_type="volunteer"))
    two = pd.DataFrame(dict(text=["a", "b"], source="volunteers", source_type="volunteer"))
    assert collect.make_ids(one).iloc[0] == collect.make_ids(two).iloc[1]


@pytest.mark.parametrize("text,expected", [
    ("Call [PHONE] now", "Call <PHONE> now"),
    ("call [phone number] or [ Mobile ]", "call <PHONE> or <PHONE>"),
    ("Dear [NAME], [OTP] bhejein", "Dear <NAME>, <CODE> bhejein"),
    ("اپنا [CNIC] بھیجیں، [ACCOUNT] بند ہے", "اپنا <CNIC> بھیجیں، <ACCOUNT> بند ہے"),
    ("Send your CNIC and code (OTP)", "Send your CNIC and code (OTP)"),        # ordinary words stay
    ("[Urgent] reply", "[Urgent] reply"),
])
def test_bracket_words_from_volunteers_become_placeholders(text, expected):
    assert dedupe.mask(dedupe.clean_source_marks(text)) == expected


def test_bracket_word_and_real_number_give_the_same_clean_text():
    """A volunteer's [PHONE] must look to the model exactly like a number the app sees."""
    from src.preprocess import preprocess
    assert preprocess(dedupe.clean_source_marks("Call [PHONE] now")) == preprocess("Call 0300 0000000 now")
