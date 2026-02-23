"""
Unit tests for electron-automation library.

Run with:
    pytest tests/ -v
"""

from __future__ import annotations

import socket
from unittest.mock import MagicMock, call, patch

import pytest

from electron_automation.exceptions import (
    AppNotStartedError,
    ChromeDriverNotFoundError,
    DebugPortTimeoutError,
    ElectronNotFoundError,
)
from electron_automation.utils import (
    find_chromedriver,
    find_electron_binary,
    get_free_port,
    wait_for_debugger_port,
)


# -----------------------------------------------------------------------
# Tests: exceptions
# -----------------------------------------------------------------------

class TestExceptions:
    def test_electron_not_found_error_has_useful_message(self):
        exc = ElectronNotFoundError("/bad/path")
        assert "/bad/path" in str(exc)

    def test_debug_port_timeout_error_contains_port_and_timeout(self):
        exc = DebugPortTimeoutError(9222, 30.0)
        assert "9222" in str(exc)
        assert "30" in str(exc)

    def test_app_not_started_error(self):
        exc = AppNotStartedError()
        assert "open_app" in str(exc).lower() or "Open Electron App" in str(exc)


# -----------------------------------------------------------------------
# Tests: utils.find_chromedriver
# -----------------------------------------------------------------------

class TestFindChromedriver:
    def test_raises_if_explicit_path_missing(self, tmp_path):
        with pytest.raises(ChromeDriverNotFoundError):
            find_chromedriver(str(tmp_path / "nonexistent"))

    def test_uses_explicit_path_when_file_exists(self, tmp_path):
        driver = tmp_path / "chromedriver"
        driver.write_text("stub")
        result = find_chromedriver(str(driver))
        assert result == str(driver)

    def test_reads_env_variable(self, tmp_path, monkeypatch):
        driver = tmp_path / "chromedriver"
        driver.write_text("stub")
        monkeypatch.setenv("CHROMEDRIVER_PATH", str(driver))
        result = find_chromedriver(None)
        assert result == str(driver)

    def test_uses_shutil_which(self, monkeypatch):
        monkeypatch.delenv("CHROMEDRIVER_PATH", raising=False)
        monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/chromedriver" if "chromedriver" in name else None)
        result = find_chromedriver(None)
        assert result == "/usr/bin/chromedriver"

    def test_raises_if_nothing_found(self, monkeypatch):
        monkeypatch.delenv("CHROMEDRIVER_PATH", raising=False)
        monkeypatch.setattr("shutil.which", lambda _: None)
        with patch.dict("sys.modules", {"webdriver_manager": None, "webdriver_manager.chrome": None}):
            with pytest.raises(ChromeDriverNotFoundError):
                find_chromedriver(None)


# -----------------------------------------------------------------------
# Tests: utils.find_electron_binary
# -----------------------------------------------------------------------

class TestFindElectronBinary:
    def test_raises_for_bad_explicit_path(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda _: None)
        with pytest.raises(ElectronNotFoundError):
            find_electron_binary("/does/not/exist")

    def test_reads_env_variable(self, tmp_path, monkeypatch):
        bin_file = tmp_path / "electron"
        bin_file.write_text("stub")
        monkeypatch.setenv("ELECTRON_BINARY", str(bin_file))
        monkeypatch.setattr("shutil.which", lambda x: str(bin_file) if x == str(bin_file) else None)
        result = find_electron_binary(None)
        assert result == str(bin_file)


# -----------------------------------------------------------------------
# Tests: utils.wait_for_debugger_port
# -----------------------------------------------------------------------

class TestWaitForDebuggerPort:
    def test_returns_immediately_when_port_open(self, monkeypatch):
        monkeypatch.setattr(
            "electron_automation.utils.is_port_open", lambda host, port: True
        )
        # Should not raise
        wait_for_debugger_port(9222, timeout=5.0)

    def test_raises_timeout_error_when_port_never_opens(self, monkeypatch):
        monkeypatch.setattr(
            "electron_automation.utils.is_port_open", lambda host, port: False
        )
        with pytest.raises(DebugPortTimeoutError):
            wait_for_debugger_port(9222, timeout=0.1, poll_interval=0.05)

    def test_get_free_port_returns_preferred_when_closed(self, monkeypatch):
        monkeypatch.setattr(
            "electron_automation.utils.is_port_open", lambda host, port: False
        )
        assert get_free_port(9222) == 9222


# -----------------------------------------------------------------------
# Tests: ElectronDriver
# -----------------------------------------------------------------------

class TestElectronDriver:
    """Tests that mock subprocess + selenium so no real Electron/ChromeDriver is needed."""

    def _make_driver(self, **kwargs):
        from electron_automation.driver import ElectronDriver
        defaults = dict(
            electron_binary="/fake/electron",
            app_path=".",
            chromedriver_path="/fake/chromedriver",
            remote_debugging_port=9222,
            start_timeout=5.0,
        )
        defaults.update(kwargs)
        return ElectronDriver(**defaults)

    @patch("electron_automation.driver.wait_for_debugger_port")
    @patch("electron_automation.driver.find_electron_binary", return_value="/fake/electron")
    @patch("electron_automation.driver.find_chromedriver", return_value="/fake/chromedriver")
    @patch("electron_automation.driver.subprocess.Popen")
    @patch("electron_automation.driver.webdriver.Chrome")
    def test_open_app_connects_to_debug_port(
        self, mock_chrome, mock_popen, mock_chromedriver, mock_electron, mock_wait
    ):
        from electron_automation.driver import ElectronDriver

        mock_selenium = MagicMock()
        mock_chrome.return_value = mock_selenium

        driver = self._make_driver()
        driver.open_app()

        mock_popen.assert_called_once()
        cmd_args = mock_popen.call_args[0][0]
        assert "--remote-debugging-port=9222" in cmd_args

        mock_wait.assert_called_once()
        mock_chrome.assert_called_once()

        options_arg = mock_chrome.call_args[1]["options"]
        assert options_arg.debugger_address == "localhost:9222"

    @patch("electron_automation.driver.wait_for_debugger_port")
    @patch("electron_automation.driver.find_electron_binary", return_value="/fake/electron")
    @patch("electron_automation.driver.find_chromedriver", return_value="/fake/chromedriver")
    @patch("electron_automation.driver.subprocess.Popen")
    @patch("electron_automation.driver.webdriver.Chrome")
    def test_quit_closes_driver_and_process(
        self, mock_chrome, mock_popen, mock_chromedriver, mock_electron, mock_wait
    ):
        from electron_automation.driver import ElectronDriver

        mock_process = MagicMock()
        mock_popen.return_value = mock_process
        mock_selenium = MagicMock()
        mock_chrome.return_value = mock_selenium

        driver = self._make_driver()
        driver.open_app()
        driver.quit()

        mock_selenium.quit.assert_called_once()
        mock_process.terminate.assert_called_once()

    def test_driver_property_raises_if_not_open(self):
        driver = self._make_driver()
        with pytest.raises(AppNotStartedError):
            _ = driver.driver


# -----------------------------------------------------------------------
# Tests: ElectronLibrary (Robot Framework)
# -----------------------------------------------------------------------

class TestElectronLibrary:
    def _make_library(self, **kwargs):
        from electron_automation.keywords import ElectronLibrary
        return ElectronLibrary(
            electron_binary="/fake/electron",
            app_path=".",
            chromedriver_path="/fake/chromedriver",
            **kwargs,
        )

    def test_raises_if_not_open(self):
        lib = self._make_library()
        with pytest.raises(AppNotStartedError):
            lib.click_element("id:btn")

    def test_parse_locator_id(self):
        from electron_automation.keywords import ElectronLibrary
        from selenium.webdriver.common.by import By
        by, val = ElectronLibrary._parse_locator("id:username")
        assert by == By.ID
        assert val == "username"

    def test_parse_locator_css(self):
        from electron_automation.keywords import ElectronLibrary
        from selenium.webdriver.common.by import By
        by, val = ElectronLibrary._parse_locator("css:button.primary")
        assert by == By.CSS_SELECTOR
        assert val == "button.primary"

    def test_parse_locator_xpath(self):
        from electron_automation.keywords import ElectronLibrary
        from selenium.webdriver.common.by import By
        by, val = ElectronLibrary._parse_locator("xpath://h1")
        assert by == By.XPATH
        assert val == "//h1"

    def test_parse_locator_defaults_to_css(self):
        from electron_automation.keywords import ElectronLibrary
        from selenium.webdriver.common.by import By
        by, val = ElectronLibrary._parse_locator("button.submit")
        assert by == By.CSS_SELECTOR
        assert val == "button.submit"

    def test_element_should_contain_text_passes(self):
        lib = self._make_library()
        lib._electron = MagicMock()
        lib._electron.get_text.return_value = "Hello World"
        lib.element_should_contain_text("id:title", "Hello")

    def test_element_should_contain_text_fails(self):
        lib = self._make_library()
        lib._electron = MagicMock()
        lib._electron.get_text.return_value = "Goodbye"
        with pytest.raises(AssertionError):
            lib.element_should_contain_text("id:title", "Hello")
