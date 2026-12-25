"""The form script, its description page and the import code must use the same words."""
import pandas as pd

from src import collect, config

SCRIPT = (config.ROOT / "docs" / "create_volunteer_form.gs").read_text(encoding="utf-8")
PAGE = (config.ROOT / "docs" / "volunteer_form.md").read_text(encoding="utf-8")


def test_same_question_titles_in_script_and_page():
    for title in ("Consent", "Scam messages", "Normal messages", "Where did they come from?"):
        assert f"setTitle('{title}')" in SCRIPT
        assert f"| {title} |" in PAGE


def test_consent_text_is_the_same_in_script_and_page():
    lines = [line[2:].removesuffix("`;") for line in SCRIPT.splitlines() if line.startswith("• ")]
    assert len(lines) == 12          # 6 in English, 6 in Urdu
    for line in lines:
        assert f"- {line}" in PAGE


def test_import_reads_what_the_form_exports(tmp_path, monkeypatch):
    monkeypatch.setattr(collect, "VOLUNTEER_DIR", tmp_path)
    pd.DataFrame([["2027/01/01 9:00:00 am GMT+5", "Yes, I am 18 or older and I agree", "پہلا\n---\nدوسرا", "", "SMS"],
                  ["2027/01/01 9:05:00 am GMT+5", "No", "", "", ""]],
                 columns=["Timestamp", "Consent", "Scam messages", "Normal messages", "Where did they come from?"]
                 ).to_csv(tmp_path / "form.csv", index=False)
    assert collect.read_volunteers().values.tolist() == [["پہلا", "scam", "sms"], ["دوسرا", "scam", "sms"]]
