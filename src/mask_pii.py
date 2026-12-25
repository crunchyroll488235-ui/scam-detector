"""Replace personal details with placeholders such as <PHONE>.

The Android app must repeat these steps exactly, so the patterns use plain
character ranges like [0-9] and avoid \\d, \\w and \\s, which differ between Python and Android.
src/export.py copies them to the app.
Repeats have limits such as {1,63}, because open-ended ones can freeze on very long messages.

Names cannot be found reliably by a pattern. A person marks them while labelling.

Run on one message:  python -m src.mask_pii "Call 0300 0000000 now"
"""
import re
import sys
import unicodedata

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
# Invisible characters. Scammers put them inside words and numbers to hide them from filters.
INVISIBLE = re.compile("[\u00ad\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufe00-\ufe0f\ufeff]")

SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "ow.ly", "rb.gy",
              "rebrand.ly", "shorturl.at", "t.ly", "tiny.cc", "buff.ly", "s.id")

# These endings always mean a link. Any other ending ("in", "me") counts only when followed by "/".
LINK_ENDINGS = "com|net|org|pk|info|top|xyz|online|site|shop|link|club|vip|uk|biz|app|live"

START = r"(?<![0-9A-Za-z])"      # not in the middle of a word or number
END = r"(?![0-9])"
SPACE = r"[ \t\r\n]"
IN_LINK = r"[^ \t\r\n<>\"]"
UNITS = (r"(?:lakhs?|lacs?|crores?|million|hazaa?r|rupees?|rupa(?:y|ye|ya|iya)|rupe?y|rs|pkr|pounds?|dollars?|usd|gbp"
         r"|روپے|روپیہ|روپئے|لاکھ|ہزار|کروڑ)(?![A-Za-z])")
NUM = r"[0-9][0-9,]{0,15}(?:\.[0-9]{1,6})?"

# The order matters: a link is masked before the numbers inside it.
RULES = [
    ("<EMAIL>", r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63}){1,8}"),
    ("<URL>", r"(?:(?<![A-Za-z])[A-Za-z]+://|www\.)" + IN_LINK + "+"),
    ("<URL>", rf"{START}(?:[A-Za-z0-9-]{{1,63}}\.){{1,8}}(?:{LINK_ENDINGS})(?![A-Za-z0-9])(?:/{IN_LINK}*)?"),
    ("<URL>", rf"{START}(?:[A-Za-z0-9-]{{1,63}}\.){{1,8}}[A-Za-z]{{2,12}}/{IN_LINK}*"),
    ("<ACCOUNT>", rf"{START}PK[0-9]{{2}}[ -]?[A-Z]{{4}}(?:[ -]?[0-9]){{16}}{END}"),        # IBAN
    ("<ACCOUNT>", rf"{START}[0-9]{{4}}(?:[ -]?[0-9]{{4}}){{3}}{END}"),                       # card
    ("<ACCOUNT>", rf"[xX*]{{2,20}}[ -]?[0-9]{{2,}}{END}"),                                     # xxxx1234
    ("<CNIC>", rf"{START}[1-9][0-9]{{4}}[ -]?[0-9]{{7}}[ -]?[0-9]{END}"),   # never starts with 0
    ("<NUMBER>", rf"{START}[0-9]{{1,3}}(?:\.[0-9]{{1,3}}){{3}}{END}"),                       # internet address
    ("<AMOUNT>", rf"(?<![A-Za-z])(?:rs|pkr|usd|gbp|₨|£|\$|€)[.:]?{SPACE}*{NUM}(?:{SPACE}*{UNITS})*(?:/-)?"),
    ("<AMOUNT>", rf"{START}{NUM}(?:{SPACE}*{UNITS})+"),
    ("<PHONE>", rf"(?<![0-9])(?:\+?92|0092|0)[ -]?3(?:[ -]?[0-9]){{9}}{END}"),               # Pakistani mobile
    ("<PHONE>", rf"(?:\+|{START}00)[0-9](?:[ ()-]{{0,2}}[0-9]){{7,13}}{END}"),               # international
    ("<PHONE>", rf"{START}(?:0[0-9]{{2}}[ -]?)?111(?:[ -]?[0-9]{{3}}){{2}}{END}"),           # bank helpline
    ("<PHONE>", rf"{START}0[0-9](?:[ -]?[0-9]){{7,9}}{END}"),                                # landline
    ("<PHONE>", rf"(?<![0-9])\(?[2-9][0-9]{{2}}\)?[ .-]{{0,2}}[0-9]{{3}}[ .-]?[0-9]{{4}}{END}"),  # US
    ("<AMOUNT>", rf"{START}[0-9]{{1,3}}(?:,[0-9]{{2,3}})+{END}"),                            # 25,000
    ("<CODE>", rf"{START}[0-9]{{4,8}}(?={SPACE}+(?:is|hai|ہے){SPACE}[^0-9]{{0,30}}(?:otp|code|pin|کوڈ))"),
    ("<NUMBER>", r"[0-9]{5,}"),                                                              # anything long
]
RULES = [(name, re.compile(pattern, re.IGNORECASE)) for name, pattern in RULES]
CODE_AFTER_WORD = re.compile(
    rf"((?:(?<![A-Za-z])(?:otp|pin|code|password)(?![A-Za-z])|کوڈ|پن)[^0-9<]{{0,25}})[0-9]{{4,8}}{END}", re.IGNORECASE)
LINK_SITE = re.compile(r"^(?:https?://)?(?:www\.)?([^/?#]+)", re.IGNORECASE)


def mask_link(match):
    """Keep one useful fact about the link: was it a shortened one?"""
    site = LINK_SITE.match(match.group(0)).group(1).lower()
    return "<URL_SHORT>" if site in SHORTENERS else "<URL>"


def standard_characters(text):
    """Turn look-alike forms (𝐖𝐈𝐍, ＷＩＮ, ٣) into plain characters and drop invisible ones."""
    return INVISIBLE.sub("", unicodedata.normalize("NFKC", text)).translate(ARABIC_DIGITS)


def mask(text):
    text = standard_characters(text)
    for placeholder, pattern in RULES:
        if placeholder == "<CODE>":
            text = CODE_AFTER_WORD.sub(r"\1<CODE>", text)
        text = pattern.sub(mask_link if placeholder == "<URL>" else placeholder, text)
    return text


def leftovers(text):
    """Personal details that still remain. An empty list means the text looks clean."""
    return [name for name, pattern in RULES if pattern.search(standard_characters(text))]


if __name__ == "__main__":
    print(mask(" ".join(sys.argv[1:])))
