import pytest
from extractor import (
    extract_emails,
    extract_phones,
    extract_dates,
    clean_all_text,
    clean_phone_numbers,
    clean_dates
)

# ==========================================
# EMAIL EXTRACTION TESTS
# ==========================================

def test_extract_emails_basic():
    text = "Please reach out to info@example.com or support.team@service.org for help."
    emails = extract_emails(text)
    assert emails == ["info@example.com", "support.team@service.org"]

def test_extract_emails_complex():
    text = "My email is user+name-123_test@sub-domain.co.uk. Send test emails here!"
    emails = extract_emails(text)
    assert emails == ["user+name-123_test@sub-domain.co.uk"]

def test_extract_emails_no_match():
    text = "This text contains no emails, only names like john.doe and domains like google.com."
    emails = extract_emails(text)
    assert emails == []

def test_extract_emails_invalid_formats():
    text = "Invalid ones: john@, @example.com, john@example, john@example..com"
    emails = extract_emails(text)
    # john@example should not match since extension must be 2+ chars
    # john@example..com should not match standard email pattern
    assert emails == []


# ==========================================
# PHONE EXTRACTION & CLEANING TESTS
# ==========================================

def test_extract_phones_formats():
    text = "Call us at 123-456-7890, (987) 654-3210, 555.444.3333, or +1-222-333-4444."
    phones = extract_phones(text)
    
    assert len(phones) == 4
    assert phones[0]["original"] == "123-456-7890"
    assert phones[0]["standardized"] == "(123) 456-7890"
    
    assert phones[1]["original"] == "(987) 654-3210"
    assert phones[1]["standardized"] == "(987) 654-3210"
    
    assert phones[2]["original"] == "555.444.3333"
    assert phones[2]["standardized"] == "(555) 444-3333"
    
    assert phones[3]["original"] == "+1-222-333-4444"
    assert phones[3]["standardized"] == "+1 (222) 333-4444"

def test_clean_phone_numbers():
    text = "Contact +91-987-654-3210 or 123 456 7890."
    cleaned = clean_phone_numbers(text)
    assert cleaned == "Contact +91 (987) 654-3210 or (123) 456-7890."


# ==========================================
# DATE EXTRACTION & CLEANING TESTS
# ==========================================

def test_extract_dates_iso():
    text = "The events are scheduled for 2026-06-25, 2026/12/31, and 2027.01.01."
    dates = extract_dates(text)
    assert len(dates) == 3
    assert dates[0]["standardized"] == "2026-06-25"
    assert dates[1]["standardized"] == "2026-12-31"
    assert dates[2]["standardized"] == "2027-01-01"

def test_extract_dates_us_and_eu():
    # Test typical US MM/DD/YYYY and EU/Indian DD/MM/YYYY dates
    text = "Submit by 06/25/2026. Alternatively, do it on 25-06-2026."
    dates = extract_dates(text)
    assert len(dates) == 2
    assert dates[0]["standardized"] == "2026-06-25"
    assert dates[0]["format"] == "Numeric (MM/DD/YYYY)"
    
    # 25-06-2026 should be recognized as DD-MM-YYYY due to first value > 12
    assert dates[1]["standardized"] == "2026-06-25"
    assert dates[1]["format"] == "Numeric (DD-MM-YYYY)"

def test_extract_dates_text():
    text = "Classes start on 25th June 2026 and exams are in June 25th, 2026."
    dates = extract_dates(text)
    assert len(dates) == 2
    assert dates[0]["standardized"] == "2026-06-25"
    assert dates[0]["format"] == "Text (DD Month YYYY)"
    
    assert dates[1]["standardized"] == "2026-06-25"
    assert dates[1]["format"] == "Text (Month DD, YYYY)"

def test_clean_dates():
    text = "Events are held on 25th June 2026 and 12/31/2027."
    cleaned = clean_dates(text)
    assert cleaned == "Events are held on 2026-06-25 and 2027-12-31."


# ==========================================
# GLOBAL INTEGRATION TESTS
# ==========================================

def test_clean_all_text():
    raw_text = (
        "Send mail to ALICE@EXAMPLE.COM. "
        "Phone: +1 800 555 0199. "
        "Deadline: January 15, 2026."
    )
    expected = (
        "Send mail to alice@example.com. "
        "Phone: +1 (800) 555-0199. "
        "Deadline: 2026-01-15."
    )
    assert clean_all_text(raw_text) == expected
