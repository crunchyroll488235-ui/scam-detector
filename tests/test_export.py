"""The app's copies of the rules must match the Python code."""
import json

import pytest

from src import export


@pytest.mark.parametrize("path,content", export.files().items(), ids=lambda x: getattr(x, "name", ""))
def test_app_copy_is_up_to_date(path, content):
    assert path.read_text(encoding="utf-8") == content, "run: python -m src.export"


def test_no_pattern_uses_classes_that_differ_on_android():
    text = json.dumps(export.text_rules())
    for risky in (r"\\d", r"\\w", r"\\s", r"\\b"):
        assert risky not in text
