<div align="center">

# 🤖 electron-automation

**Automate Electron.js desktop apps with Selenium or Robot Framework in Python**

[![PyPI version](https://img.shields.io/pypi/v/electron-automation.svg)](https://pypi.org/project/electron-automation/)
[![Python versions](https://img.shields.io/pypi/pyversions/electron-automation.svg)](https://pypi.org/project/electron-automation/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/malaymahajan/electron-automation-library/actions/workflows/ci.yml/badge.svg)](https://github.com/malaymahajan/electron-automation-library/actions)

</div>

---

`electron-automation` is an open-source Python library that makes it easy to write
automated tests for [Electron.js](https://www.electronjs.org/) desktop applications
using either **pure Selenium** or **Robot Framework**.

> 📖 **Background** — Read the blog post that inspired this library:  
> [Automating an Electron.js Desktop App with Selenium & Robot Framework](https://medium.com/@malaymahajan.mm/automating-an-electron-js-desktop-application-using-selenium-robot-framework-4d54420227d5)

## How it works

Electron apps embed Chromium. When launched with `--remote-debugging-port`, they expose a
Chrome DevTools Protocol (CDP) WebSocket endpoint. ChromeDriver connects to this endpoint
via `debuggerAddress`, giving you a full Selenium WebDriver session over the app's UI.

```
Your Python Test
      │
      ▼
ElectronDriver / ElectronLibrary
      │  launches with --remote-debugging-port
      ▼
Electron Process  ←──── ChromeDriver ←──── Selenium WebDriver session
```

---

## 📦 Installation

```bash
pip install electron-automation
```

With automatic ChromeDriver management (recommended for CI):

```bash
pip install "electron-automation[webdriver-manager]"
```

**Requirements:**
- Python ≥ 3.8
- [ChromeDriver](https://chromedriver.chromium.org/downloads) matching your Electron's bundled Chromium version  
  _(or install `[webdriver-manager]` extra to handle this automatically)_
- Node.js + your Electron app

---

## 🚀 Quick Start

### Selenium (Python)

```python
from electron_automation import ElectronDriver
from electron_automation.locators import css, id_

with ElectronDriver(
    electron_binary="node_modules/.bin/electron",
    app_path=".",
    remote_debugging_port=9222,
) as driver:
    print(driver.title)                          # Window title
    driver.find_element(*id_("name-input")).send_keys("Alice")
    driver.find_element(*id_("greet-btn")).click()
    result = driver.wait_for_element(*css("#greeting-result"))
    print(result.text)                           # Hello, Alice!
    driver.take_screenshot("test_pass")
```

### Robot Framework

```robot
*** Settings ***
Library    electron_automation.ElectronLibrary
...        electron_binary=node_modules/.bin/electron
...        app_path=.

Suite Setup       Open Electron App
Suite Teardown    Close Electron App

*** Test Cases ***
Login Test
    Input Text       id:username    admin
    Input Text       id:password    secret
    Click Element    id:login-btn
    Wait For Element                id:dashboard    timeout=10
    Element Should Contain Text     css:h1    Welcome

Take Screenshot On Failure
    Take Screenshot    filename=failure_screenshot    directory=screenshots
```

Run it:
```bash
robot --outputdir results tests/my_suite.robot
```

---

## 📖 API Reference

### `ElectronDriver`

```python
ElectronDriver(
    electron_binary=None,       # Path to electron binary (auto-detected if None)
    app_path=".",               # Electron app entry point
    app_args=None,              # Extra CLI args for the Electron process
    chromedriver_path=None,     # Path to ChromeDriver (auto-detected if None)
    remote_debugging_port=9222, # CDP debug port (0 = auto pick free port)
    start_timeout=30.0,         # Seconds to wait for Electron to start
    implicit_wait=10,           # Selenium implicit wait (seconds)
    env=None,                   # Environment vars for Electron process
    use_webdriver_manager=False,# Use webdriver-manager to install ChromeDriver
    chrome_options=None,        # Extra ChromeOptions to merge
)
```

| Method | Description |
|--------|-------------|
| `open_app()` | Launch Electron & connect ChromeDriver |
| `quit()` | Quit ChromeDriver & terminate Electron |
| `find_element(by, value)` | Standard Selenium find_element |
| `find_elements(by, value)` | Standard Selenium find_elements |
| `find_element_by_css(selector)` | CSS selector shortcut |
| `find_element_by_xpath(xpath)` | XPath shortcut |
| `find_element_by_id(id)` | ID shortcut |
| `click(by, value)` | Find + click |
| `input_text(by, value, text, clear=True)` | Find + type text |
| `get_text(by, value)` | Get element visible text |
| `get_attribute(by, value, attr)` | Get element attribute |
| `wait_for_element(by, value, timeout, condition)` | Wait for visible/present/clickable |
| `wait_for_text(by, value, text, timeout)` | Wait for element to contain text |
| `take_screenshot(filename, directory)` | Save PNG screenshot |
| `execute_javascript(script, *args)` | Execute JS in renderer |
| `get_page_source()` | Get current HTML |
| `maximize_window()` | Maximize window |
| `set_window_size(w, h)` | Resize window |
| `switch_to_window(handle)` | Switch window context |
| `get_window_handles()` | List all window handles |

Also available as a **context manager**:
```python
with ElectronDriver(...) as d:
    d.click(By.ID, "btn")
```

---

### `ElectronLibrary` (Robot Framework)

| Keyword | Arguments | Description |
|---------|-----------|-------------|
| `Open Electron App` | — | Launch app + connect |
| `Close Electron App` | — | Quit cleanly |
| `Click Element` | `locator` | Click element |
| `Input Text` | `locator, text, clear=True` | Type into field |
| `Clear Element Text` | `locator` | Clear input |
| `Get Text` | `locator` | Return visible text |
| `Get Element Attribute` | `locator, attribute` | Return attribute value |
| `Element Should Be Visible` | `locator` | Fail if not visible |
| `Element Should Contain Text` | `locator, text` | Fail if text not found |
| `Element Text Should Be` | `locator, text` | Fail if text doesn't match exactly |
| `Wait For Element` | `locator, timeout=10, condition=visible` | Wait for element |
| `Wait For Element To Contain Text` | `locator, text, timeout=10` | Wait for text |
| `Take Screenshot` | `filename=None, directory=.` | Save PNG |
| `Execute Javascript` | `script, *args` | Run JS in renderer |
| `Get Page Source` | — | Return HTML source |
| `Get Window Title` | — | Return window title |
| `Maximize Window` | — | Maximize window |
| `Set Window Size` | `width, height` | Resize window |
| `Switch To Window` | `handle` | Switch window |
| `Get Window Handles` | — | Return handle list |

**Locator prefix syntax** (all strategies supported):

| Prefix | Example | Selenium By |
|--------|---------|-------------|
| `id:` | `id:login-btn` | `By.ID` |
| `css:` | `css:button.primary` | `By.CSS_SELECTOR` |
| `xpath:` | `xpath://h1[text()='Hi']` | `By.XPATH` |
| `name:` | `name:username` | `By.NAME` |
| `class:` | `class:my-class` | `By.CLASS_NAME` |
| `tag:` | `tag:input` | `By.TAG_NAME` |
| `link:` | `link:Click here` | `By.LINK_TEXT` |
| *(none)* | `button.submit` | `By.CSS_SELECTOR` |

---

### `locators` module

```python
from electron_automation.locators import css, xpath, id_, name, tag, class_name

driver.find_element(*css("button.submit"))
driver.find_element(*id_("username"))
driver.find_element(*xpath("//h1[text()='Dashboard']"))
```

---

## 🔧 ChromeDriver version matching

Electron bundles a specific Chromium version. You **must** use a ChromeDriver that matches it.

| Electron version | Chromium version | chromedriver |
|-----------------|-----------------|-------------|
| 28.x | 120.x | 120 |
| 27.x | 118.x | 118 |
| 26.x | 116.x | 116 |

Find your Electron's Chromium version:
```bash
node -e "console.log(process.versions.chrome)"
```

Download ChromeDriver: https://chromedriver.chromium.org/downloads

Or install `webdriver-manager` and let the library do it:
```bash
pip install "electron-automation[webdriver-manager]"
```

---

## 🧪 Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run unit tests (no real Electron needed — uses mocks)
pytest tests/ -v
```

---

## 📁 Project Structure

```
electron_automation/
├── __init__.py       ← Public API
├── driver.py         ← ElectronDriver (Selenium wrapper)
├── keywords.py       ← ElectronLibrary (Robot Framework)
├── locators.py       ← Locator helpers
├── utils.py          ← ChromeDriver/Electron detection, port utils
└── exceptions.py     ← Custom exceptions

examples/
├── selenium_example.py         ← Selenium usage example
├── robot_example.robot         ← Robot Framework example
└── sample_electron_app/        ← Minimal demo Electron app
    ├── package.json
    ├── main.js
    └── index.html

tests/
└── test_driver.py              ← Unit tests (mock-based)
```

---

## 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and guidelines.

---

## 📜 License

MIT © [Malay Mahajan](https://github.com/malaymahajan)

---

## Related

- [Selenium WebDriver](https://selenium-python.readthedocs.io/)
- [Robot Framework](https://robotframework.org/)
- [Electron Testing Guide](https://www.electronjs.org/docs/latest/tutorial/automated-testing)
- [ChromeDriver](https://chromedriver.chromium.org/)
