"""
Utility helpers for electron-automation.

Covers:
- ChromeDriver discovery (PATH, webdriver-manager fallback)
- Electron binary heuristic search
- Remote debugging port availability polling
"""

from __future__ import annotations

import logging
import os
import platform
import shutil
import socket
import time
from pathlib import Path
from typing import Optional

from .exceptions import ChromeDriverNotFoundError, DebugPortTimeoutError, ElectronNotFoundError

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# ChromeDriver helpers
# ---------------------------------------------------------------------------

def find_chromedriver(chromedriver_path: Optional[str] = None) -> str:
    """Resolve the path to a ChromeDriver executable.

    Resolution order:
    1. ``chromedriver_path`` argument (explicit override)
    2. ``CHROMEDRIVER_PATH`` environment variable
    3. ``chromedriver`` / ``chromedriver.exe`` on ``PATH``
    4. ``webdriver-manager`` (if installed)

    Args:
        chromedriver_path: Explicit path to the ChromeDriver binary.

    Returns:
        Absolute path to ChromeDriver.

    Raises:
        ChromeDriverNotFoundError: If ChromeDriver cannot be located by any means.
    """
    # 1. Explicit argument
    if chromedriver_path:
        if not Path(chromedriver_path).is_file():
            raise ChromeDriverNotFoundError(
                f"Specified chromedriver_path does not exist: {chromedriver_path}"
            )
        log.debug("ChromeDriver: using explicit path %s", chromedriver_path)
        return chromedriver_path

    # 2. Environment variable
    env_path = os.environ.get("CHROMEDRIVER_PATH")
    if env_path and Path(env_path).is_file():
        log.debug("ChromeDriver: using CHROMEDRIVER_PATH env var: %s", env_path)
        return env_path

    # 3. PATH lookup
    exe_name = "chromedriver.exe" if platform.system() == "Windows" else "chromedriver"
    which_result = shutil.which(exe_name)
    if which_result:
        log.debug("ChromeDriver: found on PATH at %s", which_result)
        return which_result

    # 4. webdriver-manager fallback
    try:
        from webdriver_manager.chrome import ChromeDriverManager  # type: ignore
        path = ChromeDriverManager().install()
        log.debug("ChromeDriver: resolved via webdriver-manager at %s", path)
        return path
    except ImportError:
        pass
    except Exception as exc:  # webdriver-manager itself may fail
        log.warning("webdriver-manager failed to resolve ChromeDriver: %s", exc)

    raise ChromeDriverNotFoundError()


# ---------------------------------------------------------------------------
# Electron binary helpers
# ---------------------------------------------------------------------------

_ELECTRON_CANDIDATES = [
    # Relative to cwd (typical project structure)
    "node_modules/.bin/electron",
    "node_modules/.bin/electron.cmd",
    # Globally installed
    "electron",
]


def find_electron_binary(electron_binary: Optional[str] = None) -> str:
    """Resolve the path to the Electron executable.

    Resolution order:
    1. ``electron_binary`` argument (explicit override)
    2. ``ELECTRON_BINARY`` environment variable
    3. ``node_modules/.bin/electron`` relative to ``cwd``
    4. ``electron`` on ``PATH``

    Args:
        electron_binary: Explicit path to the Electron binary.

    Returns:
        Resolved path string.

    Raises:
        ElectronNotFoundError: If the binary cannot be found.
    """
    # 1. Explicit argument
    if electron_binary:
        resolved = shutil.which(electron_binary) or electron_binary
        if Path(resolved).exists():
            log.debug("Electron binary: using explicit path %s", resolved)
            return resolved
        raise ElectronNotFoundError(electron_binary)

    # 2. Environment variable
    env_bin = os.environ.get("ELECTRON_BINARY")
    if env_bin:
        resolved = shutil.which(env_bin) or env_bin
        if Path(resolved).exists():
            log.debug("Electron binary: using ELECTRON_BINARY env var: %s", resolved)
            return resolved

    # 3 & 4. Heuristic search
    cwd = Path.cwd()
    for candidate in _ELECTRON_CANDIDATES:
        # Check relative to cwd first, then fall back to shutil.which
        local = cwd / candidate
        if local.exists():
            log.debug("Electron binary: found at %s", local)
            return str(local)
        on_path = shutil.which(candidate)
        if on_path:
            log.debug("Electron binary: found on PATH at %s", on_path)
            return on_path

    raise ElectronNotFoundError("")


# ---------------------------------------------------------------------------
# Debug port helpers
# ---------------------------------------------------------------------------

def is_port_open(host: str, port: int) -> bool:
    """Return ``True`` if a TCP connection to ``host:port`` succeeds."""
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def wait_for_debugger_port(
    port: int,
    host: str = "localhost",
    timeout: float = 30.0,
    poll_interval: float = 0.5,
) -> None:
    """Block until Electron's remote debugging port is accepting connections.

    Args:
        port: The remote debugging port number.
        host: The host to connect to (default: ``"localhost"``).
        timeout: Maximum seconds to wait before raising.
        poll_interval: Seconds between connection attempts.

    Raises:
        DebugPortTimeoutError: If the port is not open within ``timeout`` seconds.
    """
    deadline = time.monotonic() + timeout
    log.debug("Waiting for Electron debug port %s:%s (timeout=%ss)…", host, port, timeout)
    while time.monotonic() < deadline:
        if is_port_open(host, port):
            log.debug("Electron debug port %s:%s is now open.", host, port)
            return
        time.sleep(poll_interval)
    raise DebugPortTimeoutError(port, timeout)


def get_free_port(preferred: int = 9222) -> int:
    """Return ``preferred`` if free, otherwise find a random free port.

    Args:
        preferred: Port number to check first (default: ``9222``).

    Returns:
        An available port number.
    """
    if not is_port_open("localhost", preferred):
        return preferred
    with socket.socket() as s:
        s.bind(("", 0))
        return s.getsockname()[1]
