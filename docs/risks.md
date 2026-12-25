# Risk list

Level = how likely it is and how much it would hurt the project.

| # | Risk | Level | What we will do |
|---|---|---|---|
| 1 | **Too little real Urdu-script scam data.** **This has happened:** the Phase 1 search found no usable real Urdu-script or Roman Urdu scam messages (`reports/tables/source_audit.csv`). The one Urdu-script spam dataset found (Hugging Face, `hamza-amin/urdu-spam-dataset`) is synthetic and about helpline calls. | High | Start volunteer collection now. Count by language every week. Synthetic Roman Urdu is approved for training only, but it has just 37 patterns and no Urdu script, so volunteers remain essential. |
| 2 | **Roman Urdu datasets may not be downloadable.** Confirmed: papers [3] and [6] have no download, and the COMSATS corpus needs a signed agreement. | High | Send the emails in `docs/data_requests.md` now, because replies take time. |
| 3 | **Data leakage.** Scam messages are often copies with one number changed. If copies land in both training and test, the scores look better than they are. | High | Cluster near-duplicates, keep each `group_id` in one split, fit TF-IDF inside the pipeline, and investigate any accuracy above about 98%. |
| 4 | **The model learns a shortcut instead of scams.** Examples: "Urdu means scam", or "text from dataset X is legitimate". | High | Collect both classes in every language and from several sources. Check label counts by source. Test on a source left out of training. |
| 5 | **Spam is not scam.** The public datasets label spam, which includes ordinary adverts. | High | Relabel every imported message using our own guide. Do not copy "spam" across as "scam". |
| 6 | **Python and Kotlin give different results.** Shown on this machine: for one Urdu text with diacritics, Python's default token pattern `\w\w+` broke a word, plain Java found no words at all, and Java in Unicode mode kept the word whole. Android phones use another regex engine (ICU), so computer tests alone may not catch this. | High | Avoid `\w`. Define letters explicitly in our own tokenizer. Run parity tests on the computer and also on a phone or emulator. |
| 7 | **Placeholders clash with real words.** Shown on this machine: Scikit-learn's default tokenizer turns `<PHONE>` into `phone`, the same as the ordinary word. | Medium | Give placeholders a form that no real word has, decided in Phase 2. |
| 8 | **Masking differs between dataset and phone.** People can mask names by hand in the dataset, but the app cannot, so `<NAME>` would appear in training and never in real use. | Medium | `preprocess()` removes hand-made placeholders. The app applies the same automatic masking (links, phones, amounts) as Python. |
| 9 | **SMS permission may be blocked.** Reports on Android 15 say SMS access for apps installed outside Google Play is refused until the user chooses "Allow restricted settings". Google's documentation also describes a separate system-level permission for SMS containing one-time passwords, so some bank messages may not reach the app. | High | Keep SMS monitoring optional and off by default. Pasting must do everything. Test on the real phone and report the finding. Read Google Play policy in Phase 5 (its page could not be opened here). |
| 10 | **New install rules in 2027.** Google says app developer verification expands to all certified Android devices in 2027. Installing from a computer with ADB stays allowed without it. | Medium | Demonstrate the app from Android Studio or ADB. Check the rules again before submission. A free limited account covers up to 50 devices if the APK must be shared. |
| 11 | **Leaking personal information.** Volunteers may share messages with names, CNICs or account numbers. | High | Raw and interim data are git-ignored (tested). Mask before labelling where possible, then check a sample by hand. Collect consent. The GitHub repository is public, so anything pushed can be seen and copied by anyone. |
| 12 | **Labelling takes a long time.** At 10 seconds a message, confirming 10,000 labels is about 28 hours. | High | Suggest labels automatically, confirm near-duplicate groups together, and spread the work. |
| 13 | **Test groups too small to trust.** With about 105 scam messages in a test group, a recall of 90% is only known to within about 6 points. With 30, about 11 points. | Medium | Aim for at least 700 real scam and 700 real legitimate messages per language (15% of 700 is 105). Report sample sizes and confidence intervals. |
| 14 | **Old, foreign English data.** The UCI SMS Spam Collection has 5,574 messages, created in 2011. Its page names a UK complaints forum and Singapore students as sources, not Pakistan, so the model may learn old British prize messages. | Medium | Add recent Pakistani English messages and report results by source. |
| 15 | **Losing work.** This session runs on a temporary cloud machine that is deleted after inactivity. | High | Push every finished piece of work to GitHub. |
| 16 | **No emulator here.** This machine has no hardware virtualization, so the emulator and real-phone tests must run on the student's computer. | Medium | Run unit tests here. Give exact steps for the rest, and mark them "not verified" until the student reports back. |

Sources for risks 1, 2, 9, 10 and 14 (opened or searched 25 December 2026):
- https://huggingface.co/datasets/hamza-amin/urdu-spam-dataset (dataset card read)
- https://archive.ics.uci.edu/dataset/228/sms+spam+collection (read)
- https://androidauthority.com/android-15-restricted-settings-sideloading-3481098 (search result only)
- https://developer.android.com/reference/android/Manifest.permission (partly read)
- https://developer.android.com/developer-verification and its FAQ and limited-distribution guides (read)
