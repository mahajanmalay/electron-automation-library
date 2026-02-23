"""
Robot Framework keyword library for Electron.js app automation.

Import this library in your Robot Framework test suite:

    Library    electron_automation.ElectronLibrary

Or with arguments:

    Library    electron_automation.ElectronLibrary
    ...        electron_binary=node_modules/.bin/electron
    ...        app_path=.
    ...        chromedriver_path=/usr/local/bin/chromedriver
"""

from __future__ import annotations

import logging
from typing import Any, List, Optional

from selenium.webdriver.common.by import By

from .driver import ElectronDriver
from .exceptions import AppNotStartedError

log = logging.getLogger(__name__)

__all__ = ["ElectronLibrary"]


class ElectronLibrary:
    """Robot Framework keyword library for Electron.js desktop app automation.

    This library exposes a set of high-level keywords that wrap :class:`ElectronDriver`.
    Under the hood it uses Selenium WebDriver with ChromeDriver connected to Electron's
    remote debugging port.

    == Installation ==

    | pip install electron-automation

    == Importing ==

    | Library    electron_automation.ElectronLibrary

    With arguments:

    | Library    electron_automation.ElectronLibrary
    | ...        electron_binary=node_modules/.bin/electron
    | ...        app_path=.
    | ...        chromedriver_path=/path/to/chromedriver

    == Quick example ==

    | *** Settings ***
    | Library    electron_automation.ElectronLibrary    app_path=.    electron_binary=node_modules/.bin/electron
    |
    | *** Test Cases ***
    | Login Test
    |     Open Electron App
    |     Input Text    id:username    admin
    |     Input Text    id:password    secret
    |     Click Element    id:login-btn
    |     Element Should Contain Text    css:h1    Welcome
    |     Close Electron App
    """

    ROBOT_LIBRARY_SCOPE = "SUITE"
    ROBOT_LIBRARY_DOC_FORMAT = "ROBOT"

    def __init__(
        self,
        electron_binary: Optional[str] = None,
        app_path: str = ".",
        app_args: Optional[List[str]] = None,
        chromedriver_path: Optional[str] = None,
        remote_debugging_port: int = 9222,
        start_timeout: float = 30.0,
        implicit_wait: int = 10,
    ) -> None:
        """Initialise the library.  All arguments are optional.

        Args:
            electron_binary: Path to the Electron executable.  Auto-detected
                from ``node_modules/.bin/electron`` or ``PATH`` if not given.
            app_path: Path to the Electron app entry point (default: ``"."``).
            app_args: Extra CLI args for the Electron process.
            chromedriver_path: Path to ChromeDriver.  Auto-detected from
                ``PATH`` or via ``webdriver-manager`` if not given.
            remote_debugging_port: CDP debug port (default: ``9222``).
            start_timeout: Seconds to wait for Electron to start (default: ``30``).
            implicit_wait: Selenium implicit wait in seconds (default: ``10``).
        """
        self._config = dict(
            electron_binary=electron_binary,
            app_path=app_path,
            app_args=app_args,
            chromedriver_path=chromedriver_path,
            remote_debugging_port=remote_debugging_port,
            start_timeout=start_timeout,
            implicit_wait=implicit_wait,
        )
        self._electron: Optional[ElectronDriver] = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _assert_open(self) -> ElectronDriver:
        if self._electron is None:
            raise AppNotStartedError()
        return self._electron

    @staticmethod
    def _parse_locator(locator: str):
        """Convert a ``strategy:value`` locator string to a ``(By, value)`` tuple.

        Supported prefixes (case-insensitive):
        - ``id:``
        - ``css:`` or ``css selector:``
        - ``xpath:``
        - ``name:``
        - ``class:`` or ``class name:``
        - ``tag:`` or ``tag name:``
        - ``link:`` or ``link text:``
        - ``partial link:`` or ``partial link text:``

        If no prefix is given, CSS selector is assumed.
        """
        strategies = {
            "id": By.ID,
            "css": By.CSS_SELECTOR,
            "css selector": By.CSS_SELECTOR,
            "xpath": By.XPATH,
            "name": By.NAME,
            "class": By.CLASS_NAME,
            "class name": By.CLASS_NAME,
            "tag": By.TAG_NAME,
            "tag name": By.TAG_NAME,
            "link": By.LINK_TEXT,
            "link text": By.LINK_TEXT,
            "partial link": By.PARTIAL_LINK_TEXT,
            "partial link text": By.PARTIAL_LINK_TEXT,
        }
        if ":" in locator:
            prefix, _, value = locator.partition(":")
            by = strategies.get(prefix.strip().lower())
            if by:
                return by, value.strip()
        return By.CSS_SELECTOR, locator

    # ------------------------------------------------------------------
    # App lifecycle keywords
    # ------------------------------------------------------------------

    def open_electron_app(self) -> None:
        """Launch the Electron application and connect ChromeDriver to it.

        Call this keyword before any UI interaction keyword.  The library
        reads its configuration from the constructor arguments.

        Example:
        | Open Electron App
        """
        log.info("Opening Electron app…")
        self._electron = ElectronDriver(**self._config)
        self._electron.open_app()
        log.info("Electron app opened successfully.")

    def close_electron_app(self) -> None:
        """Quit ChromeDriver and terminate the Electron process.

        Example:
        | Close Electron App
        """
        if self._electron:
            self._electron.quit()
            self._electron = None
        log.info("Electron app closed.")

    # ------------------------------------------------------------------
    # Element interaction keywords
    # ------------------------------------------------------------------

    def click_element(self, locator: str) -> None:
        """Click an element identified by ``locator``.

        ``locator`` can use any supported strategy prefix:
        - ``id:login-btn``
        - ``css:button.primary``
        - ``xpath://button[@type='submit']``

        Example:
        | Click Element    id:submit-btn
        | Click Element    css:button.primary
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.find_element(by, value).click()

    def input_text(self, locator: str, text: str, clear: bool = True) -> None:
        """Type ``text`` into an input field identified by ``locator``.

        Args:
            locator: Element locator.
            text: Text to type.
            clear: Clear the field before typing (default: ``True``).

        Example:
        | Input Text    id:username    admin
        | Input Text    name:password    secret    clear=False
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.input_text(by, value, text, clear=bool(clear))

    def clear_element_text(self, locator: str) -> None:
        """Clear the text of an input element.

        Example:
        | Clear Element Text    id:search-box
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.find_element(by, value).clear()

    def get_text(self, locator: str) -> str:
        """Return the visible text of an element.

        Example:
        | ${title}=    Get Text    css:h1
        | Should Be Equal    ${title}    Welcome
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        return d.get_text(by, value)

    def get_element_attribute(self, locator: str, attribute: str) -> Optional[str]:
        """Return the value of an element's HTML attribute.

        Example:
        | ${href}=    Get Element Attribute    css:a.logo    href
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        return d.get_attribute(by, value, attribute)

    def element_should_be_visible(self, locator: str) -> None:
        """Fail if the element is not currently visible.

        Example:
        | Element Should Be Visible    id:success-banner
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.wait_for_element(by, value, condition="visible")

    def element_should_contain_text(self, locator: str, expected_text: str) -> None:
        """Fail if the element does not contain ``expected_text``.

        Example:
        | Element Should Contain Text    css:h1    Welcome
        """
        actual = self.get_text(locator)
        if expected_text not in actual:
            raise AssertionError(
                f"Element '{locator}' text '{actual}' does not contain '{expected_text}'"
            )

    def element_text_should_be(self, locator: str, expected_text: str) -> None:
        """Fail if the element's text is not exactly ``expected_text``.

        Example:
        | Element Text Should Be    id:status    Running
        """
        actual = self.get_text(locator)
        if actual != expected_text:
            raise AssertionError(
                f"Element '{locator}' text is '{actual}', expected '{expected_text}'"
            )

    # ------------------------------------------------------------------
    # Wait keywords
    # ------------------------------------------------------------------

    def wait_for_element(
        self,
        locator: str,
        timeout: float = 10.0,
        condition: str = "visible",
    ) -> None:
        """Wait for an element to satisfy ``condition``.

        Args:
            locator: Element locator.
            timeout: Maximum wait in seconds (default: ``10``).
            condition: ``visible`` (default), ``present``, or ``clickable``.

        Example:
        | Wait For Element    id:dashboard    timeout=20
        | Wait For Element    css:div.loader    condition=present
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.wait_for_element(by, value, timeout=float(timeout), condition=condition)

    def wait_for_element_to_contain_text(
        self, locator: str, text: str, timeout: float = 10.0
    ) -> None:
        """Wait until the element contains ``text``.

        Example:
        | Wait For Element To Contain Text    id:status    Done    timeout=30
        """
        d = self._assert_open()
        by, value = self._parse_locator(locator)
        d.wait_for_text(by, value, text, timeout=float(timeout))

    # ------------------------------------------------------------------
    # Screenshot & JS keywords
    # ------------------------------------------------------------------

    def take_screenshot(
        self, filename: Optional[str] = None, directory: str = "."
    ) -> str:
        """Save a PNG screenshot and return its path.

        Example:
        | Take Screenshot    filename=login_page    directory=screenshots
        """
        d = self._assert_open()
        return d.take_screenshot(filename=filename, directory=directory)

    def execute_javascript(self, script: str, *args: Any) -> Any:
        """Execute JavaScript in the Electron renderer and return the result.

        Example:
        | ${title}=    Execute Javascript    return document.title;
        | ${val}=      Execute Javascript    return arguments[0] + 1;    5
        """
        d = self._assert_open()
        return d.execute_javascript(script, *args)

    def get_page_source(self) -> str:
        """Return the current page HTML source.

        Example:
        | ${src}=    Get Page Source
        | Should Contain    ${src}    <h1>
        """
        d = self._assert_open()
        return d.get_page_source()

    def get_window_title(self) -> str:
        """Return the current Electron window title.

        Example:
        | ${title}=    Get Window Title
        | Should Be Equal    ${title}    My Electron App
        """
        return self._assert_open().title

    # ------------------------------------------------------------------
    # Window keywords
    # ------------------------------------------------------------------

    def maximize_window(self) -> None:
        """Maximize the Electron window.

        Example:
        | Maximize Window
        """
        self._assert_open().maximize_window()

    def set_window_size(self, width: int, height: int) -> None:
        """Resize the Electron window.

        Example:
        | Set Window Size    1280    720
        """
        self._assert_open().set_window_size(int(width), int(height))

    def switch_to_window(self, handle: str) -> None:
        """Switch to the window identified by ``handle``.

        Example:
        | @{handles}=    Get Window Handles
        | Switch To Window    ${handles}[1]
        """
        self._assert_open().switch_to_window(handle)

    def get_window_handles(self) -> List[str]:
        """Return a list of all open window handles.

        Example:
        | @{handles}=    Get Window Handles
        """
        return self._assert_open().get_window_handles()
