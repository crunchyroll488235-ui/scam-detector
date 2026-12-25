# AI-Powered Multilingual Scam Message Detection System

Final year project, BS Computer Science, Government College University Faisalabad, Sub-campus Samundri.
Student: Tayyab Razzaq (236144). Supervisor: Sana Azam.

An Android app that labels a message Scam or Legitimate in English, Urdu and Roman Urdu. It names the scam category and shows the warning signs. A classical machine learning model runs on the phone, so messages never leave it.

**Status:** Phase 1 (dataset). The collection and labelling tools work. The dataset is not finished and there is no model yet. The app screens work but cannot judge messages. See `PROGRESS.md`.

## Quick start

Install the tools in [docs/setup.md](docs/setup.md), then run:

```bash
python -m pip install -r requirements.txt
python -m pytest
```

## Folders

| Folder | Contents |
|---|---|
| `data/` | Dataset and list of sources. `raw/` and `interim/` stay out of Git because they may hold personal details |
| `src/` | Pipeline code, run as `python -m src.<stage>` |
| `notebooks/` | Exploration and charts |
| `tests/` | Automated tests |
| `models/` | Trained models and exported app files |
| `reports/` | Figures, tables and `metrics.json` |
| `android/` | Android Studio project |
| `docs/` | Requirements, decisions, risks, setup and thesis |
