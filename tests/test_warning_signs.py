"""The made-up cases are shared with the app's WarningSignsTest, so both must give the same answers."""
import json
import time
from collections import defaultdict

import pytest

from src import config
from src.warning_signs import RULES_FILE, find_signs

CASES = json.loads((config.ROOT / "android/app/src/test/resources/warning_sign_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["text"][:30])
def test_shared_cases(case):
    found = defaultdict(list)
    for sign, start, end in find_signs(case["text"]):
        found[sign].append(case["text"][start:end])
    assert {s: sorted(t) for s, t in found.items()} == {s: sorted(t) for s, t in case["signs"].items()}


def test_every_sign_has_phrases_in_all_three_languages():
    for sign in json.loads(RULES_FILE.read_text(encoding="utf-8"))["signs"]:
        assert sign.get("raw") or all(sign.get(language) for language in ("english", "roman_urdu", "urdu"))


@pytest.mark.parametrize("piece", ["a", "send ", "otp ", "a.", "account ", "1 ", "لفظ ", "ghalti "])
def test_long_message_is_fast(piece):
    start = time.perf_counter()
    find_signs(piece * (5000 // len(piece)))
    assert time.perf_counter() - start < 1
