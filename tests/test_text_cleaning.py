"""pipeline/text_cleaning.py (data-engineer)."""

from text_cleaning import clean, normalize_location, split_glued


def test_strips_html_and_keeps_symbol_skills():
    out = clean("<p>We use <b>C++</b>, C#, CI/CD &amp; .NET.</p><ul><li>Python required</li></ul>")
    assert "<" not in out and "&amp;" not in out
    for s in ("C++", "C#", "CI/CD", ".NET"):
        assert s in out
    assert "Python required." in out.split("\n")


def test_removes_personal_data():
    out = clean("Email jane.doe@example.com or call (555) 010-1234 / 555-010-9999, see https://x.example.com/a")
    assert "@" not in out and "555" not in out and "http" not in out


def test_keeps_numbers_that_are_not_phones():
    out = clean("Salary $120,000 in 2023-2024 with 401(k). 3+ years.")
    assert "$120,000" in out and "2023-2024" in out and "401(k)" in out


def test_non_string_is_empty():
    assert clean(None) == "" and clean(float("nan")) == ""


def test_normalize_location():
    assert normalize_location("New York, New York") == "New York, NY"
    assert normalize_location("United States (Remote)") == "Remote"
    assert normalize_location(None) == "Unknown"
    assert normalize_location("Austin, TX") == "Austin, TX"


def test_splits_glued_bullets_from_real_postings():
    # shapes seen in the real Kaggle sample
    out = clean("Excellent communication skillsAbility to work alone. Ensure compliance.Oversee revenue. "
                "QualificationsBachelor degree required. 3+ yearsExperience with SQL preferredStrong Excel")
    for join in ("skills.\nAbility", "compliance.\nOversee", "Qualifications.\nBachelor",
                 "years.\nExperience", "preferred.\nStrong"):
        assert join in out, (join, out)


def test_keeps_brand_and_company_names_whole():
    text = "Use PowerPoint, SharePoint, ServiceNow, JavaScript, PowerShell, QuickBooks, PeopleSoft on an iPhone or eBay at CareerStaff, HealthCare, McDonald's, LinkedIn, BlackRock, ExxonMobil, GitHub."
    assert split_glued(text) == text
