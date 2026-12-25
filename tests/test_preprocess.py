"""All messages here are made up for testing."""
import time

import pytest

from src.language import detect
from src.mask_pii import mask
from src.preprocess import preprocess, tokens


@pytest.mark.parametrize("text,expected", [
    # English
    ("Congratulations!!!! You WON $500", "congratulations ! ! you won <AMOUNT>"),
    ("Don't share it, please.", "dont share it please"),
    ("Pleeeease   call\n\tnow", "pleease call now"),
    ("Save 20% today", "save 20 % today"),
    # Roman Urdu
    ("Mubarak ho! Aap ne Rs. 5000 jeete", "mubarak ho ! aap ne <AMOUNT> jeete"),
    ("Yaaaar jaldi bit.ly/abc kholo", "yaar jaldi <URL_SHORT> kholo"),
    # Urdu: Arabic letter forms, marks, digits and punctuation
    ("آپ كا اكاؤنٹ", "آپ کا اکاؤنٹ"),
    ("بينك", "بینک"),
    ("مُعطَّل", "معطل"),
    ("کمرہ ۱۲ میں آئیں۔", "کمرہ 12 میں آئیں"),
    ("کیا آپ آئیں گے؟", "کیا آپ آئیں گے ?"),
    ("آ", "آ"),                                                  # alef and madda typed as two characters
    # mixed
    ("Dear customer آپ کا ATM بند ہے", "dear customer آپ کا atm بند ہے"),
    # emoji, including ones made of several characters
    ("Win 🎁🎁🎁🎁 now", "win 🎁 🎁 now"),
    ("❤️ you", "❤ you"),
    # look-alike and hidden characters
    ("𝐖𝐈𝐍 ＷＩＮ w\u200bin", "win win win"),
    # marks made by hand while collecting data
    ("Dear <NAME>, XXX call xxxx", "dear call"),
    # nothing left
    ("", ""),
    ("   ", ""),
    ("... --- ...", ""),
])
def test_preprocess(text, expected):
    assert preprocess(text) == expected


def test_all_placeholders_survive_as_single_tokens():
    text = "<EMAIL> <URL> <URL_SHORT> <ACCOUNT> <CNIC> <AMOUNT> <PHONE> <CODE> <NUMBER>"
    assert preprocess(text) == text


def test_placeholder_is_never_the_same_as_a_real_word():
    assert set(tokens("my phone")) & set(tokens("call 0300 0000000")) == set()


def test_spelling_variants_are_replaced():
    assert preprocess("Nahin yaar, nai", {"nahin": "nahi", "nai": "nahi"}) == "nahi yaar nahi"


@pytest.mark.parametrize("raw", [
    "Rs 500 ke liye 0300 0000000 par call karein ya https://example.com kholein",
    "آپ کا کوڈ ۱۲۳۴ ہے، ۰۳۰۰۰۰۰۰۰۰۰ پر کال کریں",
])
def test_phone_and_dataset_give_the_same_result(raw):
    """The dataset holds masked text, the phone sees raw text. Both must clean to the same tokens."""
    assert preprocess(raw) == preprocess(mask(raw))


@pytest.mark.parametrize("piece", ["a", "word ", "لفظ ", "🎁", "!", "a.b ", "0300 "])
def test_very_long_message(piece):
    start = time.perf_counter()
    preprocess(piece * (50_000 // len(piece)))
    detect(piece * (50_000 // len(piece)))
    assert time.perf_counter() - start < 3


@pytest.mark.parametrize("text,language,mixed", [
    ("Your parcel is waiting for you at the office", "english", False),
    ("Aap ka account band ho gaya hai jaldi call karein", "roman_urdu", False),
    ("کل اسکول میں والدین کی میٹنگ ہے", "urdu", False),
    ("آپ کا ATM کارڈ بند ہے", "urdu", False),                                       # one borrowed word
    ("آپ کا اکاؤنٹ بند ہو گیا ہے please verify your details now", "urdu", True),
    ("Aap ka parcel aa gaya hai jaldi karein please confirm your delivery address with the office", "roman_urdu", True),
    ("🎁🎁", "unknown", False),
    ("", "unknown", False),
    ("0300 0000000", "unknown", False),
])
def test_language(text, language, mixed):
    assert detect(text) == (language, mixed)
