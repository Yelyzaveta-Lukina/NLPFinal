"""Playwright browser tests of the static site (test-engineer).

Runs against a temp site built from the fixture postings, served by tests/serve.py.

Pyodide + NLTK in a real browser:
- ``test_analyzer_real_pyodide`` loads the official Pyodide 314.0.8 build and
  runs NLTK inside Chromium. The CDN (cdn.jsdelivr.net) may be unreachable
  (it is in our sandbox), so the test uses a self-hosted copy of the official
  release when ``PYODIDE_DIR`` points to its ``pyodide/`` folder (needs
  ``pyodide.mjs``, ``pyodide.asm.*``, ``python_stdlib.zip``, ``pyodide-lock.json``,
  the ``nltk-3.9.4`` and ``regex`` wheels). Set ``PYODIDE_CDN=1`` to test the
  real CDN instead. Without either, the test is skipped and says why.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import Page, expect  # noqa: E402


PYODIDE_DIR = os.environ.get("PYODIDE_DIR")
PYODIDE_CDN = os.environ.get("PYODIDE_CDN") == "1"


@pytest.fixture(scope="module")
def base_url_site(built_site):
    import serve

    pyo = Path(PYODIDE_DIR) if PYODIDE_DIR else None
    srv = serve.make_server(0, pyo, site=built_site)
    import threading

    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


@pytest.fixture()
def errors(page: Page):
    errs: list[str] = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    return errs


def test_dashboard_renders_all_views(page: Page, base_url_site, errors):
    page.goto(base_url_site + "/")
    expect(page.locator("body[data-ready=true]")).to_be_attached(timeout=20_000)
    for heading in ("Most in-demand skills", "Common skill phrases", "Skill phrases from noun chunks",
                    "Tone of postings", "Companies mentioned", "Locations mentioned", "Job titles",
                    "Required vs nice to have", "Most common words", "How accurate is this?"):
        expect(page.get_by_role("heading", name=heading)).to_be_visible()
    expect(page.locator("#sum-n")).to_have_text("20")
    expect(page.locator("#card-skills .badge")).to_have_text("spaCy + NLTK")
    expect(page.locator("#card-phrases .badge")).to_have_text("NLTK")
    expect(page.locator("#card-companies .badge")).to_have_text("spaCy")
    assert page.locator("#table-skills tbody tr").count() > 0
    assert page.locator("canvas#chart-skills").get_attribute("aria-label").startswith("Most in-demand skills")
    assert page.locator("#example-view mark").count() > 0  # displaCy highlights
    assert not page.locator(".banner.error:visible").count()
    assert not errors


def test_demo_banner_only_for_synthetic_data(page: Page, base_url_site, built_site):
    import json

    meta = json.loads((built_site / "data" / "meta.json").read_text(encoding="utf-8"))
    page.goto(base_url_site + "/")
    expect(page.locator("body[data-ready=true]")).to_be_attached(timeout=20_000)
    banner = page.locator("#demo-banner")
    if meta["data_kind"] == "synthetic-demo":
        expect(banner).to_be_visible()
    else:
        expect(banner).to_be_hidden()
        expect(page.locator("#footer-kind")).to_contain_text("Sampled and cleaned")


def test_table_matches_json(page: Page, base_url_site, built_site):
    import json

    top = json.loads((built_site / "data" / "top_skills.json").read_text(encoding="utf-8"))[0]
    page.goto(base_url_site + "/")
    expect(page.locator("body[data-ready=true]")).to_be_attached(timeout=20_000)
    first = page.locator("#table-skills tbody tr").first.locator("td")
    expect(first.nth(0)).to_have_text(top["name"])
    expect(first.nth(1)).to_have_text(f"{top['pct']:g}")  # JS prints 40, not 40.0


def test_resources_page_linked_from_header_and_footer(page: Page, base_url_site):
    page.goto(base_url_site + "/")
    expect(page.locator("header nav").get_by_role("link", name="Resources")).to_be_visible()
    expect(page.locator("footer").get_by_role("link", name=re.compile("Resources"))).to_be_visible()
    page.locator("header nav").get_by_role("link", name="Resources").click()
    expect(page.get_by_role("heading", name="Resources", exact=True)).to_be_visible()
    hrefs = page.locator("main a").evaluate_all("els => els.map(e => e.href)")
    for needed in ("https://www.nltk.org/", "https://spacy.io/usage", "https://spacy.io/models/en#en_core_web_sm",
                   "https://pyodide.org/en/stable/", "https://docs.netlify.com/", "https://www.chartjs.org/docs/latest/",
                   "https://pandas.pydata.org/docs/", "https://python-jsonschema.readthedocs.io/en/stable/",
                   "https://www.kaggle.com/datasets/arshkon/linkedin-job-postings",
                   "https://github.com/Yelyzaveta-Lukina/NLPFinal",
                   "https://github.com/Yelyzaveta-Lukina/NLPFinal/blob/main/README.md"):
        assert needed in hrefs, (needed, hrefs)


def test_mobile_360px_no_horizontal_scroll(page: Page, base_url_site):
    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(base_url_site + "/")
    expect(page.locator("body[data-ready=true]")).to_be_attached(timeout=20_000)
    assert page.evaluate("document.documentElement.scrollWidth") <= 360


def test_analyzer_shows_clear_error_when_pyodide_unreachable(page: Page, base_url_site):
    page.route(re.compile(r"https://cdn\.jsdelivr\.net/.*"), lambda route: route.abort())
    page.goto(base_url_site + "/")
    expect(page.get_by_text("Your text stays in your browser.")).to_be_visible()
    page.get_by_role("button", name="Try an example").click()
    status = page.locator("#analyzer-status")
    expect(status).to_have_attribute("data-state", "error", timeout=30_000)
    expect(status).to_contain_text("We couldn't load Python in your browser")
    expect(page.get_by_role("button", name="Try again")).to_be_visible()


@pytest.mark.skipif(not (PYODIDE_DIR or PYODIDE_CDN),
                    reason="Set PYODIDE_DIR (self-hosted official Pyodide 314.0.8) or PYODIDE_CDN=1 to run NLTK in Pyodide")
def test_analyzer_real_pyodide(page: Page, base_url_site, errors):
    query = "" if PYODIDE_CDN else "?pyodide=/_pyodide/"
    page.goto(base_url_site + "/" + query)
    page.get_by_role("button", name="Try an example").click()
    status = page.locator("#analyzer-status")
    expect(status).to_have_attribute("data-state", "ready", timeout=120_000)
    expect(status).to_have_attribute("data-nltk", "3.9.4")
    page.get_by_role("button", name="Analyze").click()
    expect(page.locator("#results")).to_be_visible(timeout=60_000)
    marks = page.locator("#res-text mark.skill")
    expect(marks.filter(has_text="Python").first).to_be_visible()
    expect(page.locator("#res-skills")).to_contain_text("SQL")
    expect(page.locator("#res-tone")).to_contain_text("Positive")
    expect(page.locator("#res-bigrams")).to_contain_text("data analyst")
    assert not errors
