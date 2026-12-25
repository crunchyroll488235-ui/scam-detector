"""Phase 0 checks: is the project set up correctly on this computer?

The short sentences below are made-up test inputs. They are not project data
and no result from this file may be reported as a model result.
"""
import subprocess
from importlib.metadata import version

import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.svm import LinearSVC

from src import config

TOY_TEXTS = [
    "you won a prize send your pin now",
    "aap ka inaam nikla hai pin bhejein",
    "آپ کا انعام نکلا ہے پن بھیجیں",
    "class starts at nine tomorrow",
    "kal class nau baje hai",
    "کل کلاس نو بجے ہے",
]
TOY_LABELS = [1, 1, 1, 0, 0, 0]


def word():
    return TfidfVectorizer(ngram_range=(1, 2))


def char():
    return TfidfVectorizer(analyzer="char", ngram_range=(2, 5))


FEATURES = {
    "word": word,
    "char": char,
    "combined": lambda: FeatureUnion([("word", word()), ("char", char())]),
}
MODELS = {
    "svm": lambda: LinearSVC(random_state=config.SEED),
    "naive_bayes": MultinomialNB,
    "logistic_regression": lambda: LogisticRegression(random_state=config.SEED),
    "random_forest": lambda: RandomForestClassifier(20, random_state=config.SEED),
}


def pinned_packages():
    lines = (config.ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    return [tuple(x.split("==")) for x in lines if "==" in x and not x.startswith("#")]


@pytest.mark.parametrize("name,expected", pinned_packages())
def test_installed_version_matches_pin(name, expected):
    assert version(name) == expected


@pytest.mark.parametrize("folder", [
    config.RAW_DIR, config.INTERIM_DIR, config.PROCESSED_DIR,
    config.MODELS_DIR, config.FIGURES_DIR, config.TABLES_DIR,
])
def test_folder_exists(folder):
    assert folder.is_dir()


@pytest.mark.parametrize("path,ignored", [
    ("data/raw/messages.csv", True),
    ("data/interim/messages.csv", True),
    ("data/processed/dataset.csv", False),
])
def test_git_ignores_unmasked_messages(path, ignored):
    result = subprocess.run(["git", "check-ignore", "-q", path], cwd=config.ROOT)
    assert (result.returncode == 0) is ignored


@pytest.mark.parametrize("features", FEATURES)
@pytest.mark.parametrize("model", MODELS)
def test_all_12_combinations_run_and_repeat_exactly(features, model):
    def run():
        pipe = make_pipeline(FEATURES[features](), MODELS[model]())
        return pipe.fit(TOY_TEXTS, TOY_LABELS).predict(TOY_TEXTS)

    first, second = run(), run()
    assert len(first) == len(TOY_TEXTS)
    assert np.array_equal(first, second)
