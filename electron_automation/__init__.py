"""
electron-automation — Automate Electron.js desktop apps with Selenium or Robot Framework.

Public API
----------

``ElectronDriver``
    Selenium-based driver.  Launch an Electron app, connect to it via
    ChromeDriver, and drive its UI using standard Selenium methods *plus*
    convenient wrappers like ``click()``, ``input_text()``, ``wait_for_element()``.

``ElectronLibrary``
    Robot Framework keyword library.  Import it in your ``.robot`` file and
    use plain-English keywords like ``Open Electron App``, ``Input Text``,
    ``Wait For Element``.

Quick start (Selenium)
----------------------
::

    from electron_automation import ElectronDriver

    with ElectronDriver(app_path=".") as driver:
        driver.find_element_by_id("login-btn").click()

Quick start (Robot Framework)
------------------------------
::

    *** Settings ***
    Library    electron_automation.ElectronLibrary    app_path=.

    *** Test Cases ***
    Login
        Open Electron App
        Input Text    id:username    admin
        Click Element    id:login-btn
        Close Electron App
"""

from .driver import ElectronDriver
from .exceptions import (
    AppNotStartedError,
    ChromeDriverNotFoundError,
    DebugPortTimeoutError,
    ElectronDriverError,
    ElectronNotFoundError,
)
from .keywords import ElectronLibrary
from .locators import By, class_name, css, id_, link_text, name, partial_link_text, tag, xpath

__version__ = "0.1.0"
__author__ = "Malay Mahajan"
__email__ = "malaymahajan.mm@gmail.com"
__license__ = "MIT"

__all__ = [
    # Core classes
    "ElectronDriver",
    "ElectronLibrary",
    # Locator helpers
    "By",
    "css",
    "xpath",
    "id_",
    "name",
    "tag",
    "link_text",
    "partial_link_text",
    "class_name",
    # Exceptions
    "ElectronDriverError",
    "ElectronNotFoundError",
    "ChromeDriverNotFoundError",
    "DebugPortTimeoutError",
    "AppNotStartedError",
    # Metadata
    "__version__",
]
