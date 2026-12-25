# Project guide for Claude sessions

Final year project of Tayyab Razzaq (236144), GCUF Sub-campus Samundri. Supervisor: Sana Azam.
Goal: an Android app that detects scam messages in English, Urdu and Roman Urdu with an on-device classical ML model.

Start every session by reading `PROGRESS.md`, `docs/decisions.md` and `docs/requirements_traceability.md`.
The proposal is the scope contract. Ask before adding or dropping anything.

## Rules

1. Never invent data, metrics, survey answers, test results, screenshots or citations. Every thesis number comes from a file produced by code here.
2. Report weak results honestly. Treat accuracy above about 98% as a possible leak and investigate.
3. Say what was not verified, and give exact steps to check it.
4. Mask phone numbers, CNICs, accounts, cards, emails, OTPs and names before a message enters the final dataset. Never commit raw messages. The GitHub repository is public: do not push `data/processed/dataset.csv` until the student approves (Q5 in `docs/decisions.md`).
5. Record URL, licence and access date for every source in `data/sources.csv`. Do not scrape sites that prohibit it.
6. Fixed seed (`src/config.py`), pinned versions, one command per stage.
7. Keep code simple enough for the student to defend. The student knows basic Python and is new to Kotlin, so explain in plain language.

## Way of working

- Phases 0 to 7, in order. Stop after each and wait for "continue".
- End-of-phase report: what was built, evidence, problems, what is needed from the student, 5 viva questions with short answers.
- Log technical choices in `docs/decisions.md`. Ask only about scope, data or honesty.
- Update `PROGRESS.md` and the traceability table before finishing. Small, clear commits.

## Fixed facts

- Stack: Python, Pandas, NumPy, Scikit-learn, NLTK, Matplotlib, Seaborn, Jupyter. Kotlin, XML layouts (not Compose), SQLite. ONNX Runtime or plain Kotlin for the model.
- Out of scope without approval: deep learning, transformers, backend server, cloud APIs, iOS, automatic reading of WhatsApp or email.
- Labels: `scam`, `legitimate`. Languages: `english`, `urdu`, `roman_urdu`, plus `is_mixed`.
- Categories: `phishing`, `banking_fraud`, `fake_job`, `fake_prize`, `info_request`, `other_scam`, and `none` for legitimate.
- Synthetic messages need the student's approval, are marked `synthetic`, and are used only in training.
- Split 70/15/15 by `group_id`. The test set is used once, at the end of Phase 3.
- The app must not request the `INTERNET` permission. SMS monitoring is off by default.

## Phase deliverables

1. Dataset, labelling guide, volunteer form, kappa, data card, exploratory charts
2. `preprocess()`, language detection, split, tests
3. 12 experiments plus baselines, category classifier, per-language results, error analysis
4. Export to the app, parity file of at least 200 messages, scores within 0.0001
5. Android app: Home, Result, History, Settings, onboarding, optional SMS monitoring
6. Thesis in Word. First ask for the university template and the department's rule on AI assistance
7. Slides, viva questions, clean-install test, final package

## Commands

- Tests: `python -m pytest`
- App, inside `android/`: `./gradlew testDebugUnitTest lintDebug assembleDebug`. Needs the Android SDK (`ANDROID_HOME` or `local.properties`). `ScreenPicturesTest` draws the screens to `android/app/build/screens/`; these are not phone screenshots
- Dataset stages, in order: `python -m src.collect`, `python -m src.dedupe`, `python -m src.label make`, then people label, then `python -m src.label read`, `python -m src.build_dataset`
- Language detection: `python -m src.language` (after `dedupe`)
- After changing masking, cleaning or language code: `python -m src.export`, then the app tests. It copies the rules to the app and prepares the Kotlin and Python comparison
- Warning signs: `python -m src.warning_signs` (after `dedupe`). Then the app's `WarningSignsTest` also compares Kotlin with Python on all messages
- Second labeller: `python -m src.label second`, then `python -m src.label kappa`
