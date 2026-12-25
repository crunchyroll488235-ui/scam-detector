# Decision log

One line each: what was decided and why.

| # | Phase | Decision | Reason |
|---|---|---|---|
| D01 | 0 | Python 3.13 | Every pinned package supports it, and it is the version already on the build machine |
| D02 | 0 | Pin direct packages in `requirements.txt`, and all packages in `requirements.lock.txt` | The short file is readable. The full file allows an exact rebuild |
| D03 | 0 | Run each stage as `python -m src.<stage>` | The same command works on Windows, macOS and Linux, with no extra tool |
| D04 | 0 | One seed (42) in `src/config.py` | Every random step repeats exactly |
| D05 | 0 | Git-ignore `data/interim/` as well as `data/raw/` | Interim files may still hold unmasked personal details |
| D06 | 0 | Git-ignore the proposal PDF | It holds the student's email and registration number |
| D07 | 0 | Add ONNX packages only in Phase 4, if needed | A linear model can run directly in Kotlin, which the proposal allows |

## Waiting for the student's answer

| # | Question | Suggested answer |
|---|---|---|
| Q1 | The proposal lists "fake offers" as a scam type, but the brief has no category for it. Where does it go? | `other_scam`, with its own category if there are enough examples |
| Q2 | The proposal covers SMS, WhatsApp and email. Should the dataset record where each message came from? | Yes: add a `channel` column (`sms`, `whatsapp`, `email`, `unknown`) |
| Q3 | The proposal gives no split of the 10,000 by language. What is the minimum per language? | 700 real scam and 700 real legitimate messages in each language |
| Q4 | May the app use Room, Android's standard library on top of SQLite? | Yes: less code, and queries are checked when the app is built |
| Q5 | The GitHub repository is public. May the finished, masked dataset be published there? | Decide in Phase 1, after checking each source's licence and the volunteers' consent. Until then, do not push `dataset.csv` |
