# Browser smoke tests with Playwright

Notes from the official Playwright for Python documentation, read 2026-11-30.

## Install

```bash
pip install pytest-playwright
playwright install
```

The first line installs the pytest plugin and Playwright. The second downloads the browsers.

System requirements from the docs: Python 3.8 or higher; Windows 11+, Windows Server 2019+, or WSL; macOS 14 or later; Debian 12 / 13 or Ubuntu 22.04 / 24.04 / 26.04.

Keep these packages in `requirements-dev.txt`, not in `requirements.txt`. Netlify must not download browsers during the site build.

## First test (from the docs)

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

- `page` is a fixture from `pytest-playwright`. Each test gets a fresh page.
- Run with `pytest`. Tests run headless by default. The plugin has a `--headed` flag to show the browser window. (The flag is from the Playwright pytest plugin docs, not from the pages listed below.)

## Assertions that wait

From the assertions page: "The following assertions will retry until the assertion passes or the assertion timeout is reached." "By default, the timeout for assertions is 5 seconds."

| Assertion | Description |
| --- | --- |
| `expect(locator).to_be_visible()` | Element is visible |
| `expect(locator).to_have_text()` | Element matches text |
| `expect(locator).to_contain_text()` | Element contains text |
| `expect(locator).to_have_count()` | List has exact number of children |
| `expect(locator).to_be_enabled()` | Element is enabled |
| `expect(locator).to_have_attribute()` | Element has a DOM attribute |
| `expect(page).to_have_title()` | Page has a title |
| `expect(page).to_have_url()` | Page has a URL |

Longer timeout for one assertion:

```python
expect(page.get_by_text("Name")).to_be_visible(timeout=10_000)
```

Because these retry, no `time.sleep()` is needed. That matters for content that appears after a `fetch`, and for Pyodide, which needs a much longer timeout.

## Catching console errors and page errors

`page.on("console")`: "Emitted when JavaScript within the page calls one of console API methods, e.g. `console.log` or `console.dir`." The handler receives a `ConsoleMessage`.

```python
# Listen for all console events and handle errors
page.on("console", lambda msg: print(f"error: {msg.text}") if msg.type == "error" else None)
```

`ConsoleMessage` properties: `type` (one of `"log"`, `"debug"`, `"info"`, `"error"`, `"warning"`, and others), `text` (a `str`), and `location` (a dict with `url`, `line`, `column`).

`page.on("pageerror")`: "Emitted when an uncaught exception happens within the page."

```python
# Log all uncaught errors to the terminal
page.on("pageerror", lambda exc: print(f"uncaught exception: {exc}"))
```

`page.on("requestfailed")`: "Emitted when a request fails, for example by timing out."

`page.on("response")`: emitted when the response status and headers are received. A 404 is a normal response, not a failed request, so check `response.status` to catch missing files.

Register the listeners before `page.goto()`. Otherwise early errors are missed.

## Navigation and waiting

- `page.goto(url, wait_until=...)` where `wait_until` is `"load"`, `"domcontentloaded"`, `"networkidle"`, or `"commit"`.
- `page.wait_for_load_state(state)` with `"load"`, `"domcontentloaded"`, or `"networkidle"`.
- `page.wait_for_function(expression, timeout=...)` waits until a JavaScript expression is truthy.

## A smoke test for a static page (project example)

```python
# tests/test_smoke_browser.py
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:8000"

@pytest.mark.browser
def test_home_page_loads_clean(page: Page):
    errors = []
    bad_responses = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: bad_responses.append(f"{r.status} {r.url}") if r.status >= 400 else None)

    page.goto(BASE_URL, wait_until="networkidle")

    expect(page).to_have_title("PixelPulse")
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    expect(page.locator("svg.chart").first).to_be_visible()

    assert bad_responses == []
    assert errors == []
```

- Serve the publish folder first: `python -m http.server 8000 --directory site`. The folder name is a placeholder.
- The title text, the selector `svg.chart`, and the URL are placeholders. Match them to the real page.
- Run the same test against the live Netlify URL after a deploy, by reading `BASE_URL` from an environment variable.

## Testing the Pyodide box (project example)

```python
@pytest.mark.browser
def test_analyze_own_review(page: Page):
    page.goto(BASE_URL)
    page.get_by_label("Your review").fill("I loved this game. Great story and music.")
    page.get_by_role("button", name="Analyze review").click()
    expect(page.locator("#analyze-result")).to_contain_text("Positive", timeout=60_000)
```

- The first Pyodide load downloads a Python runtime, so allow up to 60 seconds.
- The label, button name, and result id come from the frontend-engineer's markup.
- This test needs internet access (the Pyodide CDN). Mark it so it can be skipped offline.
- Do not hit the live site in a loop. Web requests and bandwidth count against the Netlify free plan.

## Sources

- https://playwright.dev/python/docs/intro
- https://playwright.dev/python/docs/api/class-page
- https://playwright.dev/python/docs/api/class-consolemessage
- https://playwright.dev/python/docs/test-assertions
