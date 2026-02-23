"""
Custom exceptions for the electron-automation library.
"""


class ElectronDriverError(Exception):
    """Base exception for all electron-automation errors."""


class ElectronNotFoundError(ElectronDriverError):
    """Raised when the Electron binary cannot be found."""

    def __init__(self, path: str = ""):
        msg = (
            f"Electron binary not found at: '{path}'. "
            "Pass the full path via the `electron_binary` argument, "
            "or ensure your Electron app is installed with `node_modules/.bin/electron`."
        )
        super().__init__(msg)


class ChromeDriverNotFoundError(ElectronDriverError):
    """Raised when ChromeDriver cannot be found or is not compatible."""

    def __init__(self, detail: str = ""):
        msg = (
            "ChromeDriver not found or not compatible with your Electron version. "
            "Download the correct version from https://chromedriver.chromium.org/downloads "
            "or install `webdriver-manager` and pass `use_webdriver_manager=True`."
        )
        if detail:
            msg += f"\nDetail: {detail}"
        super().__init__(msg)


class DebugPortTimeoutError(ElectronDriverError):
    """Raised when Electron's remote debugging port does not become available in time."""

    def __init__(self, port: int, timeout: float):
        super().__init__(
            f"Timed out waiting {timeout}s for Electron to open remote debugging "
            f"port {port}. Make sure your Electron app starts without errors and "
            "accepts the `--remote-debugging-port` flag."
        )


class AppNotStartedError(ElectronDriverError):
    """Raised when an operation is attempted before Open Electron App is called."""

    def __init__(self):
        super().__init__(
            "Electron app is not running. Call `open_app()` (Python) or "
            "`Open Electron App` (Robot Framework) first."
        )
