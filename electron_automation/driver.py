"""
ElectronDriver — Selenium-based driver for Electron.js desktop apps.

How it works
------------
Electron apps embed Chromium, which supports Chrome DevTools Protocol (CDP).
When launched with ``--remote-debugging-port=<port>``, Electron exposes a
WebSocket endpoint that ChromeDriver can connect to via ``debuggerAddress``.

The full flow is:
  1. Launch the Electron process with ``--remote-debugging-port=<port>``
  2. Wait until the debugging port is accepting connections
  3. Build a ``ChromeOptions`` object pointing ``debuggerAddress`` at that port
  4. Start a ``selenium.webdriver.Chrome`` session against it
  5. Your Selenium code drives the Electron UI exactly like a web browser

Reference
---------
https://www.electronjs.org/docs/latest/tutorial/automated-testing
"""

from __future__ import annotations

import logging
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .exceptions import AppNotStartedError, ChromeDriverNotFoundError, ElectronDriverError
from .utils import find_chromedriver, find_electron_binary, get_free_port, wait_for_debugger_port

log = logging.getLogger(__name__)

__all__ = ["ElectronDriver"]

DEFAULT_DEBUG_PORT = 9222
DEFAULT_START_TIMEOUT = 30.0
DEFAULT_IMPLICIT_WAIT = 10


class ElectronDriver:
    """High-level Selenium wrapper for automating Electron.js applications.

    Parameters
    ----------
    electron_binary:
        Path to the Electron executable (or ``None`` to auto-detect).
    app_path:
        Path to the Electron app entry point (e.g. ``"."`` or ``"app/main.js"``).
        Passed as the first positional argument to the Electron binary.
    app_args:
        Additional CLI arguments to pass to the Electron process.
    chromedriver_path:
        Path to the ChromeDriver executable (or ``None`` to auto-detect).
    remote_debugging_port:
        Port for Electron's Chrome DevTools Protocol server.
        Defaults to ``9222``; pass ``0`` to auto-select a free port.
    start_timeout:
        Seconds to wait for Electron's debugging port to become available.
    implicit_wait:
        Selenium implicit wait in seconds (default: ``10``).
    env:
        Environment variables to pass to the Electron process.  If ``None``,
        inherits the current process environment.
    use_webdriver_manager:
        If ``True``, fall back to ``webdriver-manager`` to install ChromeDriver
        automatically.  Requires the optional ``[webdriver-manager]`` extra.
    chrome_options:
        Additional ``ChromeOptions`` to merge into the session.

    Examples
    --------
    **Minimal usage**::

        from electron_automation import ElectronDriver

        driver = ElectronDriver(
            electron_binary="node_modules/.bin/electron",
            app_path=".",
        )
        driver.open_app()
        driver.find_element_by_css("h1").click()
        driver.quit()

    **Context manager**::

        with ElectronDriver(app_path=".") as d:
            d.find_element_by_id("login-btn").click()
    """

    def __init__(
        self,
        electron_binary: Optional[str] = None,
        app_path: str = ".",
        app_args: Optional[List[str]] = None,
        chromedriver_path: Optional[str] = None,
        remote_debugging_port: int = DEFAULT_DEBUG_PORT,
        start_timeout: float = DEFAULT_START_TIMEOUT,
        implicit_wait: int = DEFAULT_IMPLICIT_WAIT,
        env: Optional[Dict[str, str]] = None,
        use_webdriver_manager: bool = False,
        chrome_options: Optional[ChromeOptions] = None,
    ) -> None:
        self._electron_binary_hint = electron_binary
        self.app_path = app_path
        self.app_args: List[str] = app_args or []
        self._chromedriver_path_hint = chromedriver_path
        self.remote_debugging_port = (
            get_free_port() if remote_debugging_port == 0 else remote_debugging_port
        )
        self.start_timeout = start_timeout
        self.implicit_wait = implicit_wait
        self.env = env
        self._extra_chrome_options = chrome_options
        self._use_webdriver_manager = use_webdriver_manager

        self._process: Optional[subprocess.Popen] = None  # type: ignore[type-arg]
        self._driver: Optional[webdriver.Chrome] = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def open_app(self) -> "ElectronDriver":
        """Launch the Electron app and connect ChromeDriver to it.

        Returns:
            ``self`` — so you can chain calls.

        Raises:
            ElectronNotFoundError: Electron binary cannot be found.
            ChromeDriverNotFoundError: ChromeDriver cannot be found.
            DebugPortTimeoutError: Electron did not open its debug port in time.
        """
        electron_bin = find_electron_binary(self._electron_binary_hint)
        chromedriver = find_chromedriver(self._chromedriver_path_hint)

        cmd = [
            electron_bin,
            f"--remote-debugging-port={self.remote_debugging_port}",
            self.app_path,
            *self.app_args,
        ]
        log.info("Launching Electron: %s", " ".join(cmd))

        self._process = subprocess.Popen(
            cmd,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        wait_for_debugger_port(
            port=self.remote_debugging_port,
            timeout=self.start_timeout,
        )

        options = self._build_chrome_options()

        try:
            service = Service(executable_path=chromedriver)
            self._driver = webdriver.Chrome(service=service, options=options)
            self._driver.implicitly_wait(self.implicit_wait)
        except WebDriverException as exc:
            self._kill_process()
            raise ChromeDriverNotFoundError(str(exc)) from exc

        log.info(
            "Connected to Electron app on debug port %s.", self.remote_debugging_port
        )
        return self

    def quit(self) -> None:
        """Quit ChromeDriver and terminate the Electron process."""
        if self._driver is not None:
            try:
                self._driver.quit()
            except Exception:  # noqa: BLE001
                pass
            self._driver = None
        self._kill_process()
        log.info("Electron app and ChromeDriver session closed.")

    def _kill_process(self) -> None:
        if self._process is not None:
            try:
                self._process.terminate()
                self._process.wait(timeout=5)
            except Exception:  # noqa: BLE001
                self._process.kill()
            self._process = None

    def _build_chrome_options(self) -> ChromeOptions:
        options = ChromeOptions()
        options.debugger_address = f"localhost:{self.remote_debugging_port}"
        if self._extra_chrome_options:
            for arg in self._extra_chrome_options.arguments:
                options.add_argument(arg)
        return options

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    def __enter__(self) -> "ElectronDriver":
        return self.open_app()

    def __exit__(self, *_: Any) -> None:
        self.quit()

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def driver(self) -> webdriver.Chrome:
        """The underlying ``selenium.webdriver.Chrome`` instance."""
        if self._driver is None:
            raise AppNotStartedError()
        return self._driver

    @property
    def title(self) -> str:
        """Current window title of the Electron app."""
        return self.driver.title

    # ------------------------------------------------------------------
    # Element interaction
    # ------------------------------------------------------------------

    def find_element(self, by: str, value: str) -> WebElement:
        """Find a single element. Same signature as Selenium's ``find_element``."""
        return self.driver.find_element(by, value)

    def find_elements(self, by: str, value: str) -> List[WebElement]:
        """Find multiple elements. Same signature as Selenium's ``find_elements``."""
        return self.driver.find_elements(by, value)

    def find_element_by_css(self, selector: str) -> WebElement:
        """Shortcut for ``find_element(By.CSS_SELECTOR, selector)``."""
        return self.driver.find_element(By.CSS_SELECTOR, selector)

    def find_element_by_xpath(self, xpath: str) -> WebElement:
        """Shortcut for ``find_element(By.XPATH, xpath)``."""
        return self.driver.find_element(By.XPATH, xpath)

    def find_element_by_id(self, element_id: str) -> WebElement:
        """Shortcut for ``find_element(By.ID, element_id)``."""
        return self.driver.find_element(By.ID, element_id)

    def click(self, by: str, value: str) -> None:
        """Find an element and click it.

        Args:
            by: Selenium ``By`` strategy (e.g. ``By.CSS_SELECTOR``).
            value: Locator value.
        """
        self.find_element(by, value).click()

    def input_text(self, by: str, value: str, text: str, clear: bool = True) -> None:
        """Type ``text`` into a field.

        Args:
            by: Selenium ``By`` strategy.
            value: Locator value.
            text: Text to enter.
            clear: If ``True`` (default), clear the field first.
        """
        element = self.find_element(by, value)
        if clear:
            element.clear()
        element.send_keys(text)

    def get_text(self, by: str, value: str) -> str:
        """Return the visible text of an element.

        Args:
            by: Selenium ``By`` strategy.
            value: Locator value.
        """
        return self.find_element(by, value).text

    def get_attribute(self, by: str, value: str, attribute: str) -> Optional[str]:
        """Return an element attribute value.

        Args:
            by: Selenium ``By`` strategy.
            value: Locator value.
            attribute: HTML attribute name, e.g. ``"href"`` or ``"class"``.
        """
        return self.find_element(by, value).get_attribute(attribute)

    # ------------------------------------------------------------------
    # Waiting
    # ------------------------------------------------------------------

    def wait_for_element(
        self,
        by: str,
        value: str,
        timeout: float = 10.0,
        condition: str = "visible",
    ) -> WebElement:
        """Wait for an element to satisfy a condition.

        Args:
            by: Selenium ``By`` strategy.
            value: Locator value.
            timeout: Maximum wait in seconds.
            condition: One of ``"visible"``, ``"present"``, ``"clickable"``.

        Returns:
            The matched ``WebElement``.

        Raises:
            selenium.common.exceptions.TimeoutException: If the element does
                not satisfy the condition within ``timeout`` seconds.
        """
        wait = WebDriverWait(self.driver, timeout)
        locator = (by, value)
        conditions = {
            "visible": EC.visibility_of_element_located(locator),
            "present": EC.presence_of_element_located(locator),
            "clickable": EC.element_to_be_clickable(locator),
        }
        if condition not in conditions:
            raise ValueError(
                f"Unknown condition '{condition}'. Choose from: {list(conditions)}"
            )
        return wait.until(conditions[condition])

    def wait_for_text(self, by: str, value: str, text: str, timeout: float = 10.0) -> bool:
        """Wait until the element contains ``text``.

        Returns:
            ``True`` when the text is found.
        """
        wait = WebDriverWait(self.driver, timeout)
        return wait.until(EC.text_to_be_present_in_element((by, value), text))

    # ------------------------------------------------------------------
    # Screenshots & JavaScript
    # ------------------------------------------------------------------

    def take_screenshot(
        self,
        filename: Optional[str] = None,
        directory: str = ".",
    ) -> str:
        """Save a PNG screenshot and return its absolute path.

        Args:
            filename: Output filename (without extension).  Defaults to
                ``screenshot_YYYYMMDD_HHMMSS``.
            directory: Directory to save the screenshot in.

        Returns:
            Absolute path to the saved screenshot file.
        """
        if filename is None:
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        out_dir = Path(directory)
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{filename}.png"
        self.driver.save_screenshot(str(path))
        log.info("Screenshot saved to %s", path.resolve())
        return str(path.resolve())

    def execute_javascript(self, script: str, *args: Any) -> Any:
        """Execute JavaScript in the Electron renderer process.

        Args:
            script: JavaScript code string.
            *args: Arguments referenced as ``arguments[0]``, ``arguments[1]``, etc.
                   in the script.

        Returns:
            The return value of the JavaScript expression.

        Example::

            title = driver.execute_javascript("return document.title;")
        """
        return self.driver.execute_script(script, *args)

    def get_page_source(self) -> str:
        """Return the current page's HTML source."""
        return self.driver.page_source

    # ------------------------------------------------------------------
    # Window management
    # ------------------------------------------------------------------

    def maximize_window(self) -> None:
        """Maximize the Electron window."""
        self.driver.maximize_window()

    def set_window_size(self, width: int, height: int) -> None:
        """Resize the Electron window.

        Args:
            width: Width in pixels.
            height: Height in pixels.
        """
        self.driver.set_window_size(width, height)

    def switch_to_window(self, handle: str) -> None:
        """Switch the active WebDriver context to a different window handle."""
        self.driver.switch_to.window(handle)

    def get_window_handles(self) -> List[str]:
        """Return a list of all open window handles."""
        return self.driver.window_handles  # type: ignore[return-value]

    def __repr__(self) -> str:
        status = "running" if self._driver else "stopped"
        return (
            f"<ElectronDriver app_path={self.app_path!r} "
            f"port={self.remote_debugging_port} status={status}>"
        )
