# Playwright (Python)

Source: https://playwright.dev/python/docs/writing-tests

- `pytest-playwright` gives a `page: Page` fixture; each test gets an isolated
  browser context.
- `page.goto(url)` waits for load; locators `get_by_role`, `get_by_text`,
  `get_by_label`; actions `fill`, `click` auto-wait for actionability.
- Web-first assertions `expect(locator).to_have_text(...)`,
  `.to_be_visible()` retry until true or timeout.

```python
import re

from playwright.sync_api import Page, expect

def test_has_title(page: Page):
    page.goto("https://playwright.dev/")
    # Expect a title "to contain" a substring.
    expect(page).to_have_title(re.compile("Playwright"))

def test_get_started_link(page: Page):
    page.goto("https://playwright.dev/")
    # Click the get started link.
    page.get_by_role("link", name="Get started").click()
    # Expects page to have a heading with the name of Installation.
    expect(page.get_by_role("heading", name="Installation")).to_be_visible()
```

Project: Pyodide's first load is slow → `expect(...).to_be_visible(timeout=60_000)`
for the "ready" state. Run against `python -m http.server -d site` locally and
the Deploy Preview URL in CI. Chromium is preinstalled in our cloud sessions —
don't reinstall browsers; pass `--tracing off` unless debugging.
