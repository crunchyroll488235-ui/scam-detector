# Requirements traceability

Every promise in the approved proposal, where it will be met, and its status.
Section numbers are the proposal's own. "Obj" is an objective in section 4 and "Out" is an outcome in section 7.

Status values: **Not started**, **In progress**, **Met** (with a link to the evidence), **Explained** (not fully met, with an honest reason).

## Dataset

| ID | Promise | Proposal | Where it will be met | Status |
|---|---|---|---|---|
| R01 | Labelled dataset of scam and legitimate messages in English, Urdu and Roman Urdu | Obj 1, 5.2, Out 1 | Phase 1: `data/processed/dataset.csv` | In progress |
| R02 | About 10,000 messages | Obj 1, 5.2 | Phase 1: data card | In progress, real Urdu and Roman Urdu data missing |
| R03 | Different spelling variations included | Obj 1, 5.2 | Phase 1: data card, spelling-variant count | Not started |
| R04 | Mixed-language messages included | Obj 1, 5.2 | Phase 1: `is_mixed` column | Not started |
| R05 | Duplicate messages removed | Obj 1, 5.2, 5.3 | Phase 1: `src/dedupe.py` and its tests | In progress |
| R06 | Personal or sensitive information excluded | Obj 1, 5.2 | Phase 1: `src/mask_pii.py` and its tests | In progress, names are marked during labelling |
| R07 | Each message labelled by language and classification category | Obj 1, 5.2 | Phase 1: `src/label.py`, labelling guide | In progress |
| R08 | Scam types covered: fake offers, prizes, phishing links, banking fraud, fake jobs, requests for personal or financial information | 5.2 | Phase 1: labelling guide and counts by category | In progress |
| R09 | Legitimate types covered: personal, educational, professional, informational | 5.2 | Phase 1: labelling guide and collection quotas | Not started |
| R10 | Collected from public research datasets, reliable online sources and voluntarily shared samples | 5.2 | Phase 1: `data/sources.csv`, `source_type` column | In progress |
| R11 | Covers SMS, WhatsApp and email messages | 1, 2, 3 | Phase 1: data card. Phase 5: paste any text | Not started |

## Preprocessing and features

| ID | Promise | Proposal | Where it will be met | Status |
|---|---|---|---|---|
| R12 | Unnecessary characters, symbols and extra spaces removed | 5.3 | Phase 2: `src/preprocess.py`, `tests/test_preprocess.py` | Met |
| R13 | Roman Urdu spelling variations handled | 5.3 | Phase 2: variant dictionary, plus character TF-IDF | In progress. The dictionary waits for real training data |
| R14 | Text normalization and tokenization | 5.3 | Phase 2: `src/preprocess.py`, `tests/test_preprocess.py` | Met |
| R15 | Urdu script, Roman Urdu and English processed | 5.3 | Phase 2: unit tests per language | Met |
| R16 | Mixed-language messages handled | 5.3 | Phase 2: `src/language.py`, `reports/tables/language_detection.csv` | In progress. To be measured on real mixed messages |
| R17 | Irrelevant content removed | 5.3 | Phase 1: exclusion rules in the labelling guide | In progress |
| R18 | Word-level TF-IDF | 5.4, 5.1 | Phase 3: `src/train.py` | Not started |
| R19 | Character-level TF-IDF | 5.4, 5.1 | Phase 3: `src/train.py` | Not started |
| R20 | Combined word and character TF-IDF | Obj 2, 5.4 | Phase 3: `FeatureUnion` | Not started |

## Models and evaluation

| ID | Promise | Proposal | Where it will be met | Status |
|---|---|---|---|---|
| R21 | SVM, Naive Bayes, Logistic Regression and Random Forest trained and compared | Obj 2, 5.5, Out 2 | Phase 3: 12-run comparison table | Not started |
| R22 | Messages classified as Scam or Legitimate | Obj 2, 5.5, Out 3 | Phase 3: `models/` | Not started |
| R23 | Separate classifier for scam categories (phishing, banking fraud, fake jobs, fake prizes) | Obj 2, 5.5 | Phase 3: second-stage model | Not started |
| R24 | Accuracy, precision, recall and F1-score reported | Obj 2, 5.6, Out 7 | Phase 3: `reports/metrics.json` | Not started |
| R25 | Confusion matrix reported | 5.6, Out 7 | Phase 3: `reports/figures/` | Not started |
| R26 | Performance analysed separately for English, Urdu and Roman Urdu | 5.6, Out 7 | Phase 3: per-language table with sample sizes | Not started |
| R27 | Best-performing model selected and integrated into the app | Obj 3, 5.6, 5.7, Out 4 | Phase 3: written choice. Phase 4: export and parity tests | Not started |

## Android app

| ID | Promise | Proposal | Where it will be met | Status |
|---|---|---|---|---|
| R28 | Check a message by typing or pasting it | Obj 3, 5.7 | Phase 5: Home screen, `MainFlowTest` | In progress. Works, phone test needed |
| R29 | Show Scam or Legitimate | 5.7, Out 5 | Phase 5: Result screen | In progress. Waits for the model |
| R30 | Support English, Urdu and Roman Urdu messages | 5.7 | Phase 5: `LanguageDetector.kt`, Result screen, `LanguageTest` | In progress. Language is shown. Scam detection waits for the model |
| R31 | Show the scam category | 5.7 | Phase 5: Result screen | Not started |
| R32 | Show suspicious indicators | Obj 3, 5.7 | Phase 5: `warning_signs.json`, `WarningSigns.kt`, `reports/tables/warning_signs.csv` | In progress. Works, needs testing on real Urdu and Roman Urdu messages |
| R33 | Scam warnings and warning notifications | Obj 3, 5.7, Out 5 | Phase 5: Result screen, notification | Not started |
| R34 | History of analysed messages | Obj 3, 5.7, Out 6 | Phase 5: History screen, `HistoryTest` | In progress. Works, phone test needed |
| R35 | Basic settings | Obj 3, 5.7 | Phase 5: Settings screen | In progress |
| R36 | Privacy controls | Obj 3, 5.7 | Phase 5: save-history switch, delete, no `INTERNET` permission (`PrivacyTest`) | In progress. Works, phone test needed |
| R37 | Explore incoming SMS monitoring, subject to Android permissions and SMS-handler requirements | 5.7 | Phase 5: opt-in receiver and a written finding | Not started |
| R38 | Simple, user-friendly interface | Obj 3 | Phase 5: UI tests and manual test sheet | Not started |
| R39 | Help users identify scams and improve awareness | 7 | Phase 5: advice text and onboarding | In progress |

## Tools and process

| ID | Promise | Proposal | Where it will be met | Status |
|---|---|---|---|---|
| R40 | Kotlin and Android SDK with XML layouts | 6 | Phase 5: `android/` | In progress |
| R41 | Python, Pandas, NumPy and Scikit-learn | 6 | Phase 0: `requirements.txt`, `tests/test_environment.py`. Used in Phases 1 to 4 | In progress |
| R42 | NLTK for text preprocessing and tokenization | 6 | Phase 2: `notebooks/02_preprocessing.ipynb` | In progress |
| R43 | Matplotlib and Seaborn for charts | 6 | Phases 1 and 3: `reports/figures/` | Not started |
| R44 | On-device model through ONNX Runtime, or directly in Kotlin | 6 | Phase 4 | Not started |
| R45 | SQLite for message history | 6 | Phase 5: Room, `HistoryTest` | Met |
| R46 | Jupyter Notebook, Visual Studio Code and Android Studio as development tools | 6 | Phase 0: `docs/setup.md`. Phases 1 to 5 | In progress |
| R47 | The ten workflow steps in Figure 1, in order | 5.8 | Phases 1 to 5 (table below) | Not started |

## Workflow diagram (Figure 1)

| Step in the diagram | Phase |
|---|---|
| Dataset Collection | 1 |
| Data Labelling | 1 |
| Text Preprocessing | 2 |
| Word and Character TF-IDF | 3 |
| ML Model Training | 3 |
| Model Evaluation | 3 |
| Best Model Selection | 3 |
| Android App Integration | 4 and 5 |
| Message Analysis | 5 |
| Scam Detection and Warning | 5 |

The diagram leaves out four steps that the thesis version must show: removing duplicates, the train/validation/test split, the scam category classifier and language detection.

## Extra items from the project brief

These are not in the proposal. The student asked for them in the project brief, so they are in scope.

| ID | Item | Phase |
|---|---|---|
| B01 | Second labeller on about 500 messages, with Cohen's kappa | 1 |
| B02 | Majority-class and keyword-rule baselines | 3 |
| B03 | Metrics for mixed messages, error analysis of at least 30 errors, bootstrap confidence intervals | 3 |
| B04 | Python and Kotlin parity tests on at least 200 messages | 4 |
| B05 | Confidence score and "Unsure, be careful" result | 5 |
| B06 | Onboarding, app language setting, dark mode, right-to-left layout, TalkBack | 5 |
| B07 | History search, filter, delete one and delete all | 5 |
| B08 | Analysis time measured on a real phone, target under 200 ms | 5 |
| B09 | The 12 proposal references found and verified | 6 |
