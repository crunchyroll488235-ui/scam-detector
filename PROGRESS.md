# Progress

Last updated: 25 December 2026

## Current phase: 1 (dataset), paused because real Urdu and Roman Urdu data is missing

### Done
- Phase 0, approved by the student
- Search for public datasets: `data/sources.csv`, counts in `reports/tables/source_audit.csv`
- `src/collect.py`, `src/mask_pii.py`, `src/dedupe.py`, `src/label.py`, `src/build_dataset.py`, with tests
- `docs/labelling_guide.md`, `docs/volunteer_form.md`, `data/collection_template.csv`, `docs/data_requests.md`
- 13 English labelling sheets (3,243 messages) sent to the student

### Next
- Student: volunteer form, author emails, labelling, second labeller
- Then: `label read`, `build_dataset`, kappa, exploratory charts and `notebooks/01_eda`

### Blocked or waiting
- Real messages: 700 scam and 700 legitimate in each of Urdu and Roman Urdu. There are none yet
- Answers to Q5 and Q6 in `docs/decisions.md`
- Finished sheets go in `data/interim/labelling/done/`. That folder is not in Git, so the student must keep copies
- Android SDK is not installed on the build machine (needed in Phase 5)
