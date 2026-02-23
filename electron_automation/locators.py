"""
Locator helpers for electron-automation.

These are purely convenience wrappers around Selenium's ``By`` class so that
test authors can write cleaner, more readable locators.

Example
-------
from electron_automation.locators import css, xpath, id_, name, By

driver.find_element(*css("button.submit"))
driver.find_element(*id_("username"))
driver.find_element(*xpath("//h1[text()='Dashboard']"))
"""

from selenium.webdriver.common.by import By

__all__ = [
    "By",
    "css",
    "xpath",
    "id_",
    "name",
    "tag",
    "link_text",
    "partial_link_text",
    "class_name",
]


def css(selector: str) -> tuple:
    """Return a ``(By.CSS_SELECTOR, selector)`` tuple.

    Args:
        selector: A CSS selector string, e.g. ``"button.submit"``

    Returns:
        Tuple suitable for ``driver.find_element(*css("..."))``
    """
    return (By.CSS_SELECTOR, selector)


def xpath(expression: str) -> tuple:
    """Return a ``(By.XPATH, expression)`` tuple.

    Args:
        expression: An XPath expression, e.g. ``"//button[@id='ok']"``
    """
    return (By.XPATH, expression)


def id_(element_id: str) -> tuple:
    """Return a ``(By.ID, element_id)`` tuple.

    Args:
        element_id: The HTML ``id`` attribute value.
    """
    return (By.ID, element_id)


def name(element_name: str) -> tuple:
    """Return a ``(By.NAME, element_name)`` tuple.

    Args:
        element_name: The HTML ``name`` attribute value.
    """
    return (By.NAME, element_name)


def tag(tag_name: str) -> tuple:
    """Return a ``(By.TAG_NAME, tag_name)`` tuple.

    Args:
        tag_name: An HTML tag name, e.g. ``"input"``.
    """
    return (By.TAG_NAME, tag_name)


def link_text(text: str) -> tuple:
    """Return a ``(By.LINK_TEXT, text)`` tuple for exact anchor text matching."""
    return (By.LINK_TEXT, text)


def partial_link_text(text: str) -> tuple:
    """Return a ``(By.PARTIAL_LINK_TEXT, text)`` tuple for partial anchor text matching."""
    return (By.PARTIAL_LINK_TEXT, text)


def class_name(cls: str) -> tuple:
    """Return a ``(By.CLASS_NAME, cls)`` tuple.

    Args:
        cls: A single CSS class name (no dot prefix).
    """
    return (By.CLASS_NAME, cls)
