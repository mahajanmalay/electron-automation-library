# Changelog

All notable changes to **electron-automation** are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [0.1.0] — 2026-02-23

### Added
- `ElectronDriver` — Selenium-based driver for Electron.js apps
  - Auto-launches Electron with `--remote-debugging-port`
  - Auto-detects ChromeDriver from PATH, `CHROMEDRIVER_PATH` env var, or `webdriver-manager`
  - Auto-detects Electron binary from `node_modules/.bin/electron` or PATH
  - `open_app()` / `quit()` lifecycle + context manager support
  - `click()`, `input_text()`, `get_text()`, `get_attribute()`
  - `wait_for_element()`, `wait_for_text()`
  - `take_screenshot()`, `execute_javascript()`, `get_page_source()`
  - Window management: `maximize_window()`, `set_window_size()`, `switch_to_window()`
- `ElectronLibrary` — Robot Framework keyword library wrapping `ElectronDriver`
  - Keywords: `Open Electron App`, `Close Electron App`, `Click Element`, `Input Text`,
    `Get Text`, `Wait For Element`, `Take Screenshot`, `Execute Javascript`, and more
  - Smart locator prefix parsing (`id:`, `css:`, `xpath:`, `name:`, etc.)
- `locators` module — convenience helpers (`css()`, `xpath()`, `id_()`, …)
- `utils` module — `find_chromedriver()`, `find_electron_binary()`, `wait_for_debugger_port()`
- `exceptions` module — `ElectronNotFoundError`, `ChromeDriverNotFoundError`, `DebugPortTimeoutError`, `AppNotStartedError`
- Sample Electron app in `examples/sample_electron_app/`
- Selenium example script in `examples/selenium_example.py`
- Robot Framework example in `examples/robot_example.robot`
- GitHub Actions CI (Python 3.8–3.12, Linux/Windows/macOS)
- GitHub Actions publish workflow (PyPI trusted publishing)

[0.1.0]: https://github.com/malaymahajan/electron-automation-library/releases/tag/v0.1.0
