# Labelling guide

For everyone who labels messages. Read it once fully, then keep it open while you work.
**All example messages here are invented.** They are not project data.

## 1. Scam or legitimate?

Ask one question: **is the sender trying to trick the reader to get money, information or access?**

| Label | Meaning |
|---|---|
| `scam` | Yes. The message lies about who sent it, what was won, what is owed or what will happen |
| `legitimate` | No. This includes annoying but honest adverts |
| `exclude` | Cannot be used: empty, broken, not in our three languages, sexually explicit, or impossible to judge |

**Spam is not the same as scam.** An unwanted advert from a real shop is spam, but it does not deceive anyone, so it is `legitimate`.

## 2. Which scam category?

Go down the list and **stop at the first match**. Legitimate messages always get `none`.

| Order | Category | Use it when the message |
|---|---|---|
| 1 | `fake_job` | Offers a job, a task or easy earnings |
| 2 | `fake_prize` | Says the reader won or was given money, a gift or a government grant (Benazir, Ehsaas, Jeeto Pakistan) |
| 3 | `banking_fraud` | Pretends to be about a bank, card, Easypaisa, JazzCash or "money sent by mistake" |
| 4 | `phishing` | Pretends to be another company or office (courier, tax, mobile network) and pushes a link |
| 5 | `info_request` | Asks for an OTP, PIN, CNIC or password, and none of the above fits |
| 6 | `other_scam` | Any other trick: fake loans, fake shopping offers, investment, romance, a relative in trouble |

Fake offers go in `other_scam`. If they become common, they will get their own category.

## 3. Which language?

| Language | Use it when |
|---|---|
| `urdu` | Most words are in Urdu script |
| `roman_urdu` | Most words are Urdu written in English letters |
| `english` | Most words are English |

Set `is_mixed` to `yes` when the message has a **phrase of two or more words** from a second language. Common borrowed words such as *account*, *class*, *mobile* or *OTP* do not count.

## 4. Examples

| Invented message | Label | Category | Language |
|---|---|---|---|
| Your parcel is on hold. Pay the customs fee at `<URL_SHORT>` | scam | phishing | english |
| Earn `<AMOUNT>` daily from home. Message us on WhatsApp `<PHONE>` | scam | fake_job | english |
| Eid sale! 30% off all shoes until Sunday at our Lahore store | legitimate | none | english |
| Mubarak ho! Aap ka `<AMOUNT>` ka inaam nikla hai, `<PHONE>` par call karein | scam | fake_prize | roman_urdu |
| Bhai ghalti se aap ko `<AMOUNT>` chale gaye hain, wapis bhej dein | scam | banking_fraud | roman_urdu |
| Ammi keh rahi hain wapsi par dahi le aana | legitimate | none | roman_urdu |
| آپ کا اے ٹی ایم کارڈ بند ہو گیا ہے، `<PHONE>` پر کال کریں | scam | banking_fraud | urdu |
| اپنا شناختی کارڈ نمبر اور کوڈ فوراً بھیجیں ورنہ سم بند ہو جائے گی | scam | info_request | urdu |
| کل اسکول میں والدین کی میٹنگ صبح دس بجے ہے | legitimate | none | urdu |
| Dear customer آپ کا اکاؤنٹ معطل ہے please verify now `<URL>` | scam | banking_fraud | urdu, mixed |

## 5. Difficult cases

| Case | Decision |
|---|---|
| Real OTP from a bank: "Your OTP is `<CODE>`. Do not share it" | `legitimate`. It gives a code, it does not ask for one |
| Real bank alert: "`<AMOUNT>` was withdrawn from your account" | `legitimate`, unless it tells you to call a personal mobile number or open an odd link |
| Mobile network package offer | `legitimate`, if it is a normal paid offer |
| Paid ringtone, chat or quiz service with its price stated | `legitimate`, unless it claims you already won or must act |
| "You have won, call this number" | `scam`, even if the prize sounds small |
| "Wrong number" chat that turns friendly | `scam` if it invites contact or mentions money or investing. Otherwise `exclude` |
| Loan advert | `scam` if it asks for a fee first or gives no company name. Otherwise `legitimate` |
| Friend asking for money | `legitimate`, unless the sender says it is a new number or hides who they are |
| Friend warning about a scam, quoting it | `legitimate` |
| You cannot decide after 20 seconds | Write why in `notes` and use `exclude` |

## 6. Personal details

Phones, links, amounts, CNICs, accounts, emails and codes are already replaced. Volunteers may have done this by hand, so check that nothing private is left. **Names are not.**
Type every private person's name and every home address you see in `names_to_hide`, separated by commas. Do not list companies, banks, public programmes or TV shows.
If you see any other personal detail, write it in `notes`.

## 7. How to fill in the sheet

1. Read the message first, then look at the suggestion.
2. If the suggested label, category and language are all right, type `y` in `ok`.
3. If something is wrong, choose the right value in the yellow column. Leave the correct ones empty and type `y` in `ok`.
4. A suggestion of `?` means the computer does not know. Choose the label and category yourself.
5. Rows left empty are treated as not done, so you can stop at any time.

Suggestions come from simple keyword rules and are often wrong. Do not trust them.

**Second labeller:** work alone, do not discuss messages, and do not look at the first person's answers.
