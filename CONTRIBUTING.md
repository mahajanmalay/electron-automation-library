# Contributing to electron-automation

Thank you for considering contributing! All help is welcome — bug reports, docs,
new keywords, and new features.

## Development setup

```bash
# 1. Fork & clone
git clone https://github.com/<your-username>/electron-automation-library.git
cd electron-automation-library

# 2. Create a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install in editable mode with dev dependencies
pip install -e ".[dev]"
```

## Running tests

```bash
pytest tests/ -v
```

Tests use mocks — no real Electron or ChromeDriver is needed.

## Code style

This project uses **black** (formatting) and **ruff** (linting):

```bash
black electron_automation/
ruff check electron_automation/
```

## Submitting a pull request

1. Create a branch: `git checkout -b feature/my-awesome-feature`
2. Write tests for your change in `tests/`
3. Make sure `pytest tests/ -v` and `ruff check` pass
4. Open a PR against `main` with a clear description

## Reporting bugs

Please open an issue and include:
- OS and Python version
- Electron version
- ChromeDriver version
- Minimal reproduction script or `.robot` file

## Adding new Robot Framework keywords

1. Add the method to `electron_automation/keywords.py`
2. Follow the existing docstring format (Robot Framework `ROBOT` format)
3. Add a corresponding test in `tests/test_driver.py`
4. Update `CHANGELOG.md`

## License

By contributing you agree that your contributions will be licensed under the MIT License.
