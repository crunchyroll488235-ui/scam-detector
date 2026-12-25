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
| D08 | 1 | "Fake offers" go in `other_scam` | Student approved (Q1) |
| D09 | 1 | Add a `channel` column: sms, whatsapp, email, unknown | Student approved (Q2) |
| D10 | 1 | Goal of 700 real scam and 700 real legitimate messages per language | Student approved (Q3) |
| D11 | 1 | Use Room for the app's SQLite history | Student approved (Q4) |
| D12 | 1 | Extra files in `src/`: `dedupe`, `label`, `build_dataset` | Each stage stays short and has its own command |
| D13 | 1 | Treat a source as synthetic unless there is evidence that its messages are real | One "real" dataset turned out to hold chatbot text |
| D14 | 1 | Shortened links become `<URL_SHORT>` | Keeps the warning sign without storing the link or adding a column |
| D15 | 1 | Turn UCI's `<#>` marks into `<NUMBER>` | They appear only in normal messages, so the model could cheat |
| D16 | 1 | Messages with character similarity of 0.8 or more share a `group_id` | Keeps near-copies out of both training and test |
| D17 | 1 | Label only 1,700 random normal messages from UCI | English would otherwise crowd out the other languages |
| D18 | 1 | Exclude sexually explicit messages | The proposal promises to remove irrelevant content, and they do not suit this app |
| D19 | 1 | Names are marked by the labeller, not found by code | No simple pattern finds names reliably |

## Waiting for the student's answer

| # | Question | Suggested answer |
|---|---|---|
| Q5 | The GitHub repository is public. May the finished, masked dataset be published there? | No for Smishtank text, which has no stated licence. Decide on the rest when the dataset is ready |
| Q6 | How should the shortage of Urdu and Roman Urdu messages be handled? | Volunteers and author requests first. Synthetic messages in training only, as a supplement |
