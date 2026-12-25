# Progress

Last updated: 25 December 2026

## Current phase: 1 (dataset), paused because real Urdu and Roman Urdu data is missing

### Done
- Phase 0, approved by the student
- Volunteer form script `docs/create_volunteer_form.gs`: commands checked against Google's reference and run against a stand-in, not run in Google yet
- Search for public datasets: `data/sources.csv`, counts in `reports/tables/source_audit.csv`
- `src/collect.py`, `src/mask_pii.py`, `src/dedupe.py`, `src/label.py`, `src/build_dataset.py`, with tests
- `docs/labelling_guide.md`, `docs/volunteer_form.md`, `data/collection_template.csv`, `docs/data_requests.md`
- Student approved synthetic messages for training only
- 14 labelling sheets sent to the student: 001 to 013 are real English (3,243 messages), 014 is synthetic (117 messages)

- Phase 2, started early with the student's approval: `src/preprocess.py`, `src/language.py`, tests, `notebooks/02_preprocessing.ipynb`

- Phase 5, started early with the student's approval: Home, Result, History, Settings and onboarding in `android/`, in English and Urdu, with 34 tests. There is no model yet, so results say "Not checked yet"
- Warning signs in three languages (`WarningSigns.kt`, `src/warning_signs.py`), identical in Kotlin and Python on 6,685 messages
- Masking, cleaning and language detection in the app, identical to Python on 30,193 texts (one check also used 3,004 public Urdu-script texts that are not part of the project)

### Next
- Student: volunteer form, author emails, labelling, second labeller
- Then: `label read`, `build_dataset`, kappa, exploratory charts and `notebooks/01_eda`
- Phase 2, once real data arrives: spelling-variant dictionary (training data only), data split, language detection measured on people's labels

### Blocked or waiting
- Replies from the authors: the student sent the COMSATS, Ayaz and LUMS emails (reported 25 December 2026). Do not use those datasets before they agree
- Volunteer form: approved by the supervisor. Next, the student runs `docs/create_volunteer_form.gs` and shares the link
- The submission deadline, phone model and Android version are not known yet
- Real messages: 700 scam and 700 legitimate in each of Urdu and Roman Urdu. There are none yet
- Answer to Q5 in `docs/decisions.md`
- Finished sheets go in `data/interim/labelling/done/`. That folder is not in Git, so the student must keep copies
- Phone test of the app screens: `docs/app_test_sheet.md`. Kotlin and Python were compared on a computer only. Phones use another regex engine, so repeat the comparison on a phone in Phase 4
