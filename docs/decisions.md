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
| D20 | 1 | Use volunteers, author requests and synthetic messages. Synthetic ones go in training only | Student approved (Q6) |
| D21 | 1 | Approved synthetic sources: Siddiq (Zenodo) and Rizwan (Kaggle), both CC BY 4.0. Nothing else without asking | Keeps the approval specific. Neither has Urdu script |
| D22 | 1 | Keep at most 5 near-copies of each synthetic pattern | 3,400 rows hold only 37 patterns (`reports/tables/pool_by_source.csv`), which would otherwise dominate |
| D23 | 1 | Record every message's sheet in `data/label_sheets.csv` (ids only, no text) | New messages never change sheets already sent |
| D24 | 1 | In Phase 2, any group that contains a synthetic message goes to training as a whole | Validation and test stay fully real |
| D25 | 2 | Start text cleaning and language detection before Phase 1 is finished | Student approved. Neither needs scam labels |
| D26 | 2 | Cleaning masks first, then returns tokens joined by spaces. Word features will split on spaces | Kotlin can repeat it exactly, and no `\w` is needed |
| D27 | 2 | Placeholders stay in capitals with brackets, such as `<PHONE>`, and all other text is lowercase | They can never match a real word (risk 7) |
| D28 | 2 | Remove `<NAME>` and `XXX` | People add them by hand, so they never appear in the app (risk 8) |
| D29 | 2 | Keep `! ? % * #`, money signs and emoji. Drop other punctuation | The proposal promises to remove unnecessary symbols, but these are scam signals |
| D30 | 2 | Limit every repeat in the masking patterns | A 20,000-character message froze the first version for over 20 seconds |
| D31 | 2 | Tell English from Roman Urdu by 1,500 scored letter pieces | Best of the methods tried, small, and easy to copy to Kotlin |
| D32 | 2 | Train the language scores on UCI Roman Urdu (reviews and comments) and UCI English SMS | Real text with a CC BY 4.0 licence. Used for language only, never as scam data |
| D33 | 2 | Flag a message as mixed after 4 words in a row from another language | About 1% false alarms on English SMS. Chosen on the same tests it is reported on, so measure again on labelled data |
| D34 | 5 | Start the app screens before the model exists | Student approved, including Google's SDK licence |
| D35 | 5 | Minimum Android 7 (API 24), target Android 16 (API 36) | Google Play has required API 36 for new apps since 31 August 2026 |
| D36 | 5 | Until the model is added, every result says "Not checked yet" | The app must never show a made-up result |
| D37 | 5 | Turn off Android backup for the app | Otherwise message history could be copied to the cloud |
| D38 | 5 | Limit messages to 5,000 characters | Keeps checks fast. The app asks the user to paste the important part |
| D39 | 5 | "No scam found" instead of "Legitimate" or "Safe" | The brief says never to describe a message as guaranteed safe |
| D40 | 5 | Test the app with Robolectric, which runs Android code on a computer | The build machine cannot run an emulator. A real phone test is still needed |
| D41 | 5 | Warning-sign rules live in one JSON file, read by both the app and Python | They cannot drift apart, and the same rules serve as the keyword baseline in Phase 3 |
| D42 | 5 | Rules were tuned on messages with an odd last digit in their id and measured on the rest | Keeps the reported rates honest. The Phase 3 baseline must still be described as written after reading part of the data |
| D43 | 5 | Signs appear under "Things to notice" and never change the result | The brief says they must not override the model |
| D44 | 5 | Signs are found again each time a message is opened, not stored | Old messages benefit from better rules, and less is kept on the phone |
| D45 | 4 | Python exports its masking and cleaning patterns to the app (`src/export.py`) | Nothing is typed twice, and a test fails if the app's copy is out of date |
| D46 | 2 | Language scores are whole numbers | Python and Kotlin add decimals slightly differently, which gave 1 different answer in 30,193 texts |
| D47 | 5 | History database version 2 stores the mixed-language flag, with an automatic upgrade | Messages saved by the first test app are kept |
| D48 | 1 | Volunteers write `[PHONE]`, `[NAME]` and similar words instead of `XXX` | Student approved. Just as private, and it keeps the clue that a scam contained a number or code |

## Waiting for the student's answer

| # | Question | Suggested answer |
|---|---|---|
| Q5 | The GitHub repository is public. May the finished, masked dataset be published there? | No for Smishtank text, which has no stated licence. Decide on the rest when the dataset is ready |
