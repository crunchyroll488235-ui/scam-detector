"""All numbers, links and messages here are made up for testing."""
import time

import pytest

from src.mask_pii import leftovers, mask


@pytest.mark.parametrize("text,expected", [
    # phones
    ("Call 0300 0000000 now", "Call <PHONE> now"),
    ("Call 0300-0000000", "Call <PHONE>"),
    ("+92 300 0000000 par call karein", "<PHONE> par call karein"),
    ("00923000000000", "<PHONE>"),
    ("Helpline 021 111 000 000", "Helpline <PHONE>"),
    ("Office 042-00000000", "Office <PHONE>"),
    ("Text (201) 555-0100", "Text <PHONE>"),
    ("اس نمبر پر کال کریں ۰۳۰۰۰۰۰۰۰۰۰", "اس نمبر پر کال کریں <PHONE>"),
    ("Call 0300\u200b0000\u200b000", "Call <PHONE>"),                # hidden characters inside the number
    ("Call ０３０００００００００", "Call <PHONE>"),               # full-width digits
    # identity and bank details
    ("CNIC 11111-1111111-1 bhejein", "CNIC <CNIC> bhejein"),
    ("CNIC 1111111111111", "CNIC <CNIC>"),
    ("IBAN PK00ABCD0000000000000000", "IBAN <ACCOUNT>"),
    ("Card 0000 0000 0000 0000", "Card <ACCOUNT>"),
    ("Card xxxx1234 blocked", "Card <ACCOUNT> blocked"),
    ("mail a.b@example.com", "mail <EMAIL>"),
    # links
    ("Click https://example.com/a?b=1 now", "Click <URL> now"),
    ("Join whatsapp://chat/?code=abc now", "Join <URL> now"),
    ("Login from 192.0.2.1 blocked", "Login from <NUMBER> blocked"),
    ("Click bit.ly/abc", "Click <URL_SHORT>"),
    ("Click https://bit.ly/abc", "Click <URL_SHORT>"),
    ("Go example.community/abc", "Go <URL>"),
    ("Pay and/or call", "Pay and/or call"),
    ("go to example.pk today", "go to <URL> today"),
    ("I am home.in the evening we talk", "I am home.in the evening we talk"),
    # amounts
    ("Rs. 25,000 jeetein", "<AMOUNT> jeetein"),
    ("Rs25000/- mil gaye", "<AMOUNT> mil gaye"),
    ("5 lakh rupay ka inaam", "<AMOUNT> ka inaam"),
    ("آپ نے ۲۵۰۰۰ روپے جیتے", "آپ نے <AMOUNT> جیتے"),
    ("Win £1000 cash", "Win <AMOUNT> cash"),
    ("25,000 ka inaam", "<AMOUNT> ka inaam"),
    # codes
    ("Your OTP is 123456", "Your OTP is <CODE>"),
    ("123456 is your code", "<CODE> is your code"),
    ("کوڈ 1234 بھیجیں", "کوڈ <CODE> بھیجیں"),
    # ordinary numbers stay
    ("Class at 9 am in room 12", "Class at 9 am in room 12"),
    ("Kal 3 baje milte hain", "Kal 3 baje milte hain"),
    ("3 hrs 20 min", "3 hrs 20 min"),
    ("", ""),
])
def test_mask(text, expected):
    assert mask(text) == expected


def test_amount_next_to_phone_keeps_both():
    assert mask("Rs 25000 ke liye 0300 0000000") == "<AMOUNT> ke liye <PHONE>"


@pytest.mark.parametrize("text", [
    "Rs 500 to 0300 0000000 or bit.ly/x code 1234 a@example.com 1111111111111",
    "آپ کا کوڈ ۱۲۳۴ ہے",
])
def test_masking_twice_changes_nothing_and_leaves_nothing(text):
    once = mask(text)
    assert mask(once) == once
    assert leftovers(once) == []


@pytest.mark.parametrize("piece", ["a", "1", "a.", "a-", "1 ", "1,", "ا", "code ", "*", "a@", "http://", "+1 ("])
def test_very_long_message_does_not_freeze(piece):
    start = time.perf_counter()
    mask(piece * (20_000 // len(piece)))
    assert time.perf_counter() - start < 2
