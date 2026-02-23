"""
selenium_example.py — Demonstrates pure Selenium usage of ElectronDriver.

Prerequisites:
    1. Node.js >= 16 installed
    2. cd examples/sample_electron_app && npm install
    3. ChromeDriver matching your Electron's Chromium version available on PATH
       OR `pip install electron-automation[webdriver-manager]`

Run:
    python examples/selenium_example.py
"""

import sys
from pathlib import Path

# Make sure the library is importable from the project root when running locally
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from selenium.webdriver.common.by import By

from electron_automation import ElectronDriver
from electron_automation.locators import css, id_, xpath

APP_PATH = str(Path(__file__).parent / "sample_electron_app")
ELECTRON_BINARY = "node_modules/.bin/electron"  # relative to cwd


def main():
    print("Starting Electron app via ElectronDriver …")

    # Using the context manager ensures quit() is always called
    with ElectronDriver(
        electron_binary=ELECTRON_BINARY,
        app_path=APP_PATH,
        remote_debugging_port=9222,
        start_timeout=30,
        implicit_wait=10,
    ) as driver:

        print(f"  Window title: {driver.title}")

        # --- Find elements using helper locators ---
        heading = driver.find_element(*css("h1"))
        print(f"  <h1> text: {heading.text}")

        # --- Input text ---
        name_input = driver.find_element(*id_("name-input"))
        name_input.clear()
        name_input.send_keys("Robot Automation")
        print("  Typed into #name-input")

        # --- Click a button ---
        driver.find_element(*id_("greet-btn")).click()
        print("  Clicked #greet-btn")

        # --- Wait for the result to appear ---
        result = driver.wait_for_element(By.ID, "greeting-result", timeout=5)
        print(f"  Greeting result: {result.text}")

        # --- Execute JavaScript ---
        title_from_js = driver.execute_javascript("return document.title;")
        print(f"  document.title via JS: {title_from_js}")

        # --- Take a screenshot ---
        screenshot_path = driver.take_screenshot(
            filename="electron_demo", directory="screenshots"
        )
        print(f"  Screenshot saved to: {screenshot_path}")

    print("Done. Electron app closed.")


if __name__ == "__main__":
    main()
