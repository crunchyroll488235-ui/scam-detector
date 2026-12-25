# Volunteer collection form

Approved by the supervisor (reported by the student, December 2026). The student later changed `XXX` to words such as `[PHONE]` and should tell the supervisor.

**Easiest way:** run `docs/create_volunteer_form.gs`. It builds the whole form in your Google account, and the steps are at the top of the file.
**By hand:** copy the text below into a new Google Form. Keep the question titles exactly as written, because `src/collect.py` looks for them. In the form settings, turn **off** "Collect email addresses" and "Limit to 1 response".

Before you share it, check the Urdu wording. It uses masculine verbs for you (رہا ہوں), so change them if needed. Then open the link in a private browser window and send one test answer, to be sure that anyone can use it.

## Message to send with the link

> السلام علیکم! میں اپنے فائنل ایئر پروجیکٹ کے لیے ایک ایپ بنا رہا ہوں جو فراڈ پیغامات سے خبردار کرے گی۔ مجھے اصلی فراڈ پیغامات اور عام پیغامات دونوں چاہییں، خاص طور پر اردو اور رومن اردو میں۔ براہ کرم فارم میں لکھے طریقے سے نام اور نمبر بدل کر یہاں پیسٹ کریں: [link]

> Assalam o alaikum! Main apne final year project ke liye aik app bana raha hoon jo fraud messages se khabardar kare gi. Mujhe asli fraud messages aur aam messages dono chahiye, khaas tor par Urdu aur Roman Urdu mein. Form mein likhe tareeqe se naam aur number badal kar yahan paste kar dein: [link]

Share it with class groups, family and friends. Ask people to look in their SMS spam folder too.

## Form title

Help stop scam messages: share examples (Final Year Project)

## Description (paste all three)

**English**
I am a BS Computer Science student at GCUF Sub-campus Samundri. I am building an Android app that warns people about scam messages in English, Urdu and Roman Urdu. I need real scam messages and normal everyday messages.

- Taking part is your choice. You can stop at any time before you press Submit.
- Before you send, please replace names, phone numbers, CNICs, account numbers and OTP codes with these words: [NAME], [PHONE], [CNIC], [ACCOUNT], [CODE].
- Only share messages you are comfortable sharing. Do not share private family or medical matters.
- I will remove any personal details that remain. Cleaned messages may be used in my thesis and shared with other researchers.
- The form does not ask who you are, so I cannot find and delete your messages after you submit.
- Do not open any link or call any number in a scam message.

Questions: [STUDENT TO ADD: your university email]. Supervisor: Sana Azam.

**اردو**
میں جی سی یو ایف سب کیمپس سمندری میں بی ایس کمپیوٹر سائنس کا طالب علم ہوں۔ میں ایک اینڈرائیڈ ایپ بنا رہا ہوں جو لوگوں کو انگریزی، اردو اور رومن اردو میں فراڈ پیغامات سے خبردار کرے گی۔ مجھے اصلی فراڈ پیغامات اور عام روزمرہ پیغامات درکار ہیں۔

- حصہ لینا آپ کی مرضی ہے۔ فارم جمع کرانے سے پہلے آپ کسی بھی وقت رک سکتے ہیں۔
- بھیجنے سے پہلے نام، فون نمبر، شناختی کارڈ نمبر، اکاؤنٹ نمبر اور او ٹی پی کوڈ کی جگہ یہ الفاظ لکھ دیں: [NAME]، [PHONE]، [CNIC]، [ACCOUNT]، [CODE]۔
- صرف وہی پیغامات دیں جنہیں دینے میں آپ کو کوئی اعتراض نہ ہو۔ نجی خاندانی یا طبی باتیں نہ بھیجیں۔
- اگر کوئی ذاتی معلومات رہ گئیں تو میں انہیں ہٹا دوں گا۔ صاف کیے گئے پیغامات میرے تھیسس میں استعمال ہو سکتے ہیں اور دوسرے محققین کو دیے جا سکتے ہیں۔
- فارم آپ کی شناخت نہیں پوچھتا، اس لیے جمع کرانے کے بعد آپ کے پیغامات تلاش کر کے مٹانا ممکن نہیں ہوگا۔
- فراڈ پیغام میں دیا گیا کوئی لنک نہ کھولیں اور نہ ہی کسی نمبر پر کال کریں۔

**Roman Urdu**
Main GCUF Samundri mein BS Computer Science ka student hoon aur aik app bana raha hoon jo logon ko fraud messages se khabardar kare gi. Mujhe asli fraud messages aur aam rozmarra ke messages chahiye. Bhejne se pehle naam ki jagah [NAME], phone number ki jagah [PHONE], CNIC ki jagah [CNIC], account number ki jagah [ACCOUNT] aur OTP ki jagah [CODE] likh dein. Hissa lena aap ki marzi hai.

## Questions

| # | Question title (copy exactly) | Type | Required | Choices or help text |
|---|---|---|---|---|
| 1 | Consent | Multiple choice | Yes | `Yes, I am 18 or older and I agree` / `No` |
| 2 | Scam messages | Paragraph | No | Paste one or more. Put a line with only `---` between messages. اردو، رومن اردو یا انگریزی |
| 3 | Normal messages | Paragraph | No | Everyday messages: family, study, work, delivery, bank or school notices. Put `---` between messages |
| 4 | Where did they come from? | Multiple choice | Yes | `SMS` / `WhatsApp` / `Email` |

For question 1, send people who choose "No" to **Submit form**.

## What to collect

The project needs real messages, not ones people write themselves.

| Needed | Scam | Normal |
|---|---|---|
| Urdu script | 700 | 700 |
| Roman Urdu | 700 | 700 |

Ask for **both** kinds in **both** languages. If nearly all Urdu messages are scams, the model will learn "Urdu means scam".

## Getting the messages into the project

1. In Google Forms, open **Responses** and choose **Download responses (.csv)**.
2. Put the file in `data/raw/volunteers/`. Git never uploads this folder.
3. For messages you collect yourself, copy `data/collection_template.csv` into the same folder and add one message per row. Use the same bracket words for private details. `label` is `scam` or `legitimate`. `channel` is `sms`, `whatsapp` or `email`.
4. Run `python -m src.collect`, `python -m src.dedupe` and `python -m src.label make`.
