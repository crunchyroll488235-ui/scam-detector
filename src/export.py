"""Copy the text rules to the app, so that Kotlin uses exactly the same patterns as Python.

Writes  android/app/src/main/assets/text_rules.json       masking and cleaning patterns
        android/app/src/main/assets/language_pieces.json  language scores
        android/app/src/test/resources/text_cases.json    made-up messages with Python's answers
        data/interim/text_parity.json                     all collected texts, git-ignored

Run:  python -m src.export      (after src.dedupe and src.language)
"""
import json

import pandas as pd

from src import config
from src import mask_pii, preprocess
from src.collect import SOURCES, fetch, read
from src.language import PIECES_FILE, detect

ASSETS = config.ROOT / "android" / "app" / "src" / "main" / "assets"
TEST_FILES = config.ROOT / "android" / "app" / "src" / "test" / "resources"

# Made-up messages. They must cover everything that could differ between Python and Android.
EXAMPLES = [
    "", "   ", "🎁🎁", "...", "Hi",
    "Congratulations!!!! You WON $500, visit https://example.com now",
    "Your OTP is 123456. Don't share it.", "123456 is your code", "xxxx1234 card blocked",
    "Call (201) 555-0100 or +92 300 0000000 or 021 111 000 000", "Mail a.b@example.com, CNIC 11111-1111111-1",
    "IBAN PK00ABCD0000000000000000, card 0000 0000 0000 0000", "Login from 192.0.2.1", "Join whatsapp://chat/?code=abc",
    "Mubarak ho! Aap ka Rs. 5000/- ka inaaaam nikla hai, 0300-0000000 par call karein",
    "Bhai 5 lakh rupay bhej do, bit.ly/abc", "Kal class nau baje hai, jaldi aana", "Dear <NAME>, XXX call karein",
    "Nahin yaar, main ghar par hoon aur kal aaunga", "Meeting is at 10, please bring your report",
    "آپ كا اكاؤنٹ مُعطَّل ہے، کوڈ ۱۲۳۴ بھیجیں", "کل اسکول میں والدین کی میٹنگ صبح ۱۰ بجے ہے۔",
    "آپ نے ۲۵۰۰۰ روپے جیتے، ۰۳۰۰۰۰۰۰۰۰۰ پر کال کریں", "ا\u0653پ ا\u0653ئیں گے؟", "بينك كا كارڈ",
    "Dear customer آپ کا ATM بند ہے 🎁", "آپ کا اکاؤنٹ بند ہو گیا ہے please verify your details now",
    "Aap ka parcel aa gaya hai jaldi karein please confirm your delivery address with the office",
    "𝐖𝐈𝐍 ＷＩＮ w\u200bin 0300\u200b0000000", "❤️ 👨‍👩‍👧 ok 👍🏽", "Café naïve Ünïcode", "Привет, как дела", "½ price ﷺ ﷲ",
    "one\ttwo\r\nthree\u00a0four\u2003five\u2028six", "https://Example.COM/A?b=1<br> \"www.test.pk\"", "noooooo waaaay!!!!!!",
]


def text_rules():
    return {
        "note": "Written by python -m src.export. Do not edit by hand.",
        "invisible": mask_pii.INVISIBLE.pattern,
        "mask": [[name, pattern.pattern] for name, pattern in mask_pii.RULES],
        "code_after_word": mask_pii.CODE_AFTER_WORD.pattern,
        "link_site": mask_pii.LINK_SITE.pattern,
        "shorteners": list(mask_pii.SHORTENERS),
        "hand_made": preprocess.HAND_MADE.pattern,
        "urdu_marks": preprocess.URDU_MARKS.pattern,
        "urdu_letters": {chr(old): new for old, new in preprocess.URDU_LETTERS.items()},
        "apostrophes": preprocess.APOSTROPHES.pattern,
        "repeated": preprocess.REPEATED.pattern,
        "token": preprocess.TOKEN.pattern,
    }


def answers(text):
    language, mixed = detect(text)
    return dict(text=text, masked=mask_pii.mask(text), cleaned=preprocess.preprocess(text), language=language, mixed=mixed)


def files():
    """Every exported file and its content. A test uses this to check that the app's copies are up to date."""
    return {
        ASSETS / "text_rules.json": json.dumps(text_rules(), ensure_ascii=False, indent=1) + "\n",
        ASSETS / "language_pieces.json": PIECES_FILE.read_text(encoding="utf-8"),
        TEST_FILES / "text_cases.json": json.dumps([answers(t) for t in EXAMPLES], ensure_ascii=False, indent=1) + "\n",
    }


def main():
    for path, content in files().items():
        path.write_text(content, encoding="utf-8")
        print("wrote", path.relative_to(config.ROOT))
    messages = pd.read_csv(config.INTERIM_DIR / "collected.csv", dtype=str)["text"]
    reviews = next(s for s in SOURCES if s["key"] == "uci_roman_urdu")       # real Roman Urdu, for comparison only
    texts = pd.concat([messages, read(reviews, fetch(reviews))["text"]]).drop_duplicates()
    parity = config.INTERIM_DIR / "text_parity.json"
    parity.write_text(json.dumps([answers(t) for t in texts], ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(texts)} texts for the comparison test")


if __name__ == "__main__":
    main()
