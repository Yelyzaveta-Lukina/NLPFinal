"""Text cleaning shared by the build and the browser analyzer.

Owned by data-engineer. Pure standard library (no pandas, no spaCy), so the
same file runs in CPython at build time and in Pyodide in the browser.

Steps (project rules, ``knowledge/data-engineer/cleaning-and-privacy.md``):
strip HTML tags and entities -> Unicode NFKC -> remove URLs, emails and
phone numbers -> split glued words ("skillsAbility", "compliance.Oversee") ->
one bullet or paragraph per line, each ending in sentence punctuation ->
collapse whitespace.
"""

from __future__ import annotations

import html
import re
import unicodedata

_BLOCK_TAGS = re.compile(r"(?i)<\s*(br|/p|p|/li|li|/div|div|/h\d|h\d|/ul|ul|/ol|ol|tr|/tr)\b[^>]*>")
_TAGS = re.compile(r"<[^>]+>")
_URL = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>()]+")
_EMAIL = re.compile(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b")
_PHONE = re.compile(r"(?<![\w$])(?:\+?1[\s.-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\d)")
_BULLETS = re.compile(r"[•●▪◦‣⁃∙]|^\s*[-*]\s+", re.M)
_SPACES = re.compile(r"[ \t\f\v ]+")
_SPACE_BEFORE_PUNCT = re.compile(r" +([,.;:!?])(?=\s|$)")
_END_PUNCT = (".", "!", "?", ":", ";")

# Real Kaggle descriptions often lose the line break between bullets, gluing
# words together: "preferredExcellent", "compliance.Oversee". Measured on the
# 3,000-posting sample: 17,024 camel-case joins in 2,062 postings and 15,507
# "word.Word" joins in 1,678 postings. Each join becomes a line break, so the
# sentence splitter (and the collocation recipe) sees the boundary.
# 1) sentence punctuation glued to the next capitalized word
_GLUED_PUNCT = re.compile(r"(?<=[a-z][a-z][.!?;:])(?=[A-Z][a-z])")
# 2) a lowercase word glued to a capitalized word. Brand names such as
#    PowerPoint, SharePoint, ServiceNow, JavaScript start uppercase, so they
#    never match; iPhone/eBay have a 1-letter prefix and don't either.
_GLUED_LOWER = re.compile(r"\b([a-z]{3,})(?=[A-Z][a-z]{2,})")
# 3) a capitalized word glued to a typical bullet/heading opener
#    ("QualificationsBachelor", "DescriptionThis"); company names like
#    CareerStaff or HealthCare are left alone because "Staff"/"Care" aren't openers.
_OPENERS = ("Ability", "Able", "Bachelor", "Bachelors", "Benefits", "Demonstrated", "Dental",
            "Education", "Effective", "Excellent", "Experience", "Familiarity", "Flexible",
            "Health", "High", "Job", "Knowledge", "Life", "Minimum", "Must", "Our", "Paid",
            "Preferred", "Proficiency", "Proficient", "Proven", "Qualifications", "Required",
            "Requirements", "Responsibilities", "Retirement", "Skills", "Strong", "The", "This",
            "Vision", "We", "Working", "You", "Your")
_GLUED_UPPER = re.compile(r"\b([A-Z][a-z]{2,})(?=(?:" + "|".join(_OPENERS) + r")\b)")


def split_glued(text: str) -> str:
    """Put a line break where bullets were glued together (see the comment above)."""
    text = _GLUED_PUNCT.sub("\n", text)
    text = _GLUED_LOWER.sub(r"\1\n", text)
    return _GLUED_UPPER.sub(r"\1\n", text)


def strip_html(text: str) -> str:
    """Turn block tags into line breaks, drop other tags, decode entities."""
    text = _BLOCK_TAGS.sub("\n", text)
    text = _TAGS.sub("", text)
    return html.unescape(text)


def scrub_personal_data(text: str) -> str:
    """Remove URLs, email addresses and phone numbers.

    Repeats until nothing changes: removing one item can expose another
    (e.g. "call 310-555-1234www.site.com" -> "call www.site.com").
    """
    for _ in range(5):
        before = text
        text = _PHONE.sub("", _EMAIL.sub("", _URL.sub("", text)))
        if text == before:
            break
    return text


def _tidy_line(line: str) -> str:
    line = _SPACE_BEFORE_PUNCT.sub(r"\1", _SPACES.sub(" ", line)).strip(" -*")
    line = line.strip()
    if line and not line.endswith(_END_PUNCT):
        line += "."
    return line


def clean(text: object) -> str:
    """Clean one posting description (or pasted text) for NLTK and spaCy.

    Keeps sentence punctuation and the symbols inside skill names
    (``C++``, ``C#``, ``CI/CD``, ``.NET``). Returns ``""`` for non-strings.
    """
    if not isinstance(text, str):
        return ""
    text = strip_html(text)
    text = unicodedata.normalize("NFKC", text)
    text = scrub_personal_data(text)
    text = split_glued(text)
    text = _BULLETS.sub("\n", text)
    lines = (_tidy_line(x) for x in text.replace("\r", "\n").split("\n"))
    return "\n".join(x for x in lines if x)


_STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA",
    "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA",
    "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS",
    "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV", "new hampshire": "NH",
    "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN",
    "texas": "TX", "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA",
    "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC",
}


def normalize_location(value: object) -> str:
    """Normalize a location column value: "New York, New York" -> "New York, NY".

    "Remote" (in any form) becomes "Remote"; empty values become "Unknown".
    """
    if not isinstance(value, str) or not value.strip():
        return "Unknown"
    text = _SPACES.sub(" ", unicodedata.normalize("NFKC", value)).strip()
    if "remote" in text.lower():
        return "Remote"
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) >= 2:
        state = _STATES.get(parts[1].lower(), parts[1])
        return f"{parts[0]}, {state}"
    return text
