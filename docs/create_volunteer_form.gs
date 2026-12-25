/**
 * Builds the volunteer form in your own Google account.
 *
 * 1. Open https://script.google.com, choose "New project" and delete the text you see there.
 * 2. Paste this whole file and write your university email in CONTACT below.
 * 3. Press Run. Google asks for permission to manage your forms, because the script creates one.
 * 4. The links to share and to edit the form appear under "Execution log".
 * 5. Open the edit link. In the sharing settings, set responders to "Anyone with the link".
 * 6. Open the share link in a private browser window, without signing in, and send one test answer.
 *    If it asks you to sign in, step 5 is not done yet. Delete the test answer afterwards.
 *
 * Do not change the question titles. src/collect.py looks for them.
 */
const CONTACT = 'WRITE YOUR UNIVERSITY EMAIL HERE';

const TITLE = 'Help stop scam messages: share examples (Final Year Project)';

const ENGLISH = `I am a BS Computer Science student at GCUF Sub-campus Samundri. I am building an Android app that warns people about scam messages in English, Urdu and Roman Urdu. I need real scam messages and normal everyday messages.

• Taking part is your choice. You can stop at any time before you press Submit.
• Before you send, please replace names, phone numbers, CNICs, account numbers and OTP codes with these words: [NAME], [PHONE], [CNIC], [ACCOUNT], [CODE].
• Only share messages you are comfortable sharing. Do not share private family or medical matters.
• I will remove any personal details that remain. Cleaned messages may be used in my thesis and shared with other researchers.
• The form does not ask who you are, so I cannot find and delete your messages after you submit.
• Do not open any link or call any number in a scam message.`;

const URDU = `میں جی سی یو ایف سب کیمپس سمندری میں بی ایس کمپیوٹر سائنس کا طالب علم ہوں۔ میں ایک اینڈرائیڈ ایپ بنا رہا ہوں جو لوگوں کو انگریزی، اردو اور رومن اردو میں فراڈ پیغامات سے خبردار کرے گی۔ مجھے اصلی فراڈ پیغامات اور عام روزمرہ پیغامات درکار ہیں۔

• حصہ لینا آپ کی مرضی ہے۔ فارم جمع کرانے سے پہلے آپ کسی بھی وقت رک سکتے ہیں۔
• بھیجنے سے پہلے نام، فون نمبر، شناختی کارڈ نمبر، اکاؤنٹ نمبر اور او ٹی پی کوڈ کی جگہ یہ الفاظ لکھ دیں: [NAME]، [PHONE]، [CNIC]، [ACCOUNT]، [CODE]۔
• صرف وہی پیغامات دیں جنہیں دینے میں آپ کو کوئی اعتراض نہ ہو۔ نجی خاندانی یا طبی باتیں نہ بھیجیں۔
• اگر کوئی ذاتی معلومات رہ گئیں تو میں انہیں ہٹا دوں گا۔ صاف کیے گئے پیغامات میرے تھیسس میں استعمال ہو سکتے ہیں اور دوسرے محققین کو دیے جا سکتے ہیں۔
• فارم آپ کی شناخت نہیں پوچھتا، اس لیے جمع کرانے کے بعد آپ کے پیغامات تلاش کر کے مٹانا ممکن نہیں ہوگا۔
• فراڈ پیغام میں دیا گیا کوئی لنک نہ کھولیں اور نہ ہی کسی نمبر پر کال کریں۔`;

const ROMAN_URDU = `Main GCUF Samundri mein BS Computer Science ka student hoon aur aik app bana raha hoon jo logon ko fraud messages se khabardar kare gi. Mujhe asli fraud messages aur aam rozmarra ke messages chahiye. Bhejne se pehle naam ki jagah [NAME], phone number ki jagah [PHONE], CNIC ki jagah [CNIC], account number ki jagah [ACCOUNT] aur OTP ki jagah [CODE] likh dein. Hissa lena aap ki marzi hai.`;

function createVolunteerForm() {
  if (!CONTACT.includes('@')) throw new Error('Write your university email in CONTACT first.');

  const form = FormApp.create(TITLE);
  form.setCollectEmail(false);
  form.setDescription([ENGLISH, URDU, ROMAN_URDU, `Questions: ${CONTACT}. Supervisor: Sana Azam.`].join('\n\n'));
  form.setConfirmationMessage('Thank you! شکریہ! You can send more messages by opening the form again.');

  // Question 1. "No" skips everything else.
  const consent = form.addMultipleChoiceItem();
  consent.setTitle('Consent').setRequired(true);
  form.addPageBreakItem().setTitle('Your messages / آپ کے پیغامات');
  consent.setChoices([
    consent.createChoice('Yes, I am 18 or older and I agree', FormApp.PageNavigationType.CONTINUE),
    consent.createChoice('No', FormApp.PageNavigationType.SUBMIT),
  ]);

  const between = 'Put a line with only --- between two messages. دو پیغامات کے درمیان صرف --- لکھیں۔';
  form.addParagraphTextItem().setTitle('Scam messages')
    .setHelpText(`Real scam messages you received. فراڈ پیغامات جو آپ کو موصول ہوئے۔ Example / مثال: Call [PHONE] now. ${between}`);
  form.addParagraphTextItem().setTitle('Normal messages')
    .setHelpText(`Everyday messages: family, study, work, delivery, bank or school notices. عام روزمرہ پیغامات۔ ${between}`);
  form.addMultipleChoiceItem().setTitle('Where did they come from?').setRequired(true)
    .setChoiceValues(['SMS', 'WhatsApp', 'Email']);

  form.setPublished(true);
  if (form.collectsEmail()) {
    console.log('STOP: this form collects email addresses. Turn that off under Settings > Responses before you share it.');
  }
  console.log('Share this link: ' + form.getPublishedUrl());
  console.log('Edit the form:   ' + form.getEditUrl());
  console.log('Now do steps 5 and 6 at the top of this script, or other people may not be able to open the form.');
}
