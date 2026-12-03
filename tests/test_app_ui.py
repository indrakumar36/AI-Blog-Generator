"""Verify all 5 Streamlit pages and theme switching using Streamlit AppTest."""

from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
APP_PATH = ROOT / "app.py"


def main() -> int:
    at = AppTest.from_file(str(APP_PATH), default_timeout=25)
    at.run()
    assert not at.exception, f"Home Dashboard exception: {at.exception}"
    print("[OK] Page 1: Home Dashboard rendered without errors")

    # Switch to Light theme and test Generate Blog page
    at.sidebar.radio[0].set_value("Light")
    at.sidebar.radio[1].set_value("Generate Blog")
    at.run()
    assert not at.exception, f"Generate Blog exception: {at.exception}"
    print("[OK] Page 2: Generate Blog (Light theme) rendered without errors")

    # Switch back to Dark theme and test SEO Analyzer page
    at.sidebar.radio[0].set_value("Dark")
    at.sidebar.radio[1].set_value("SEO Analyzer")
    at.run()
    assert not at.exception, f"SEO Analyzer exception: {at.exception}"
    print("[OK] Page 3: SEO Analyzer rendered without errors")

    # Test Blog History page
    at.sidebar.radio[1].set_value("Blog History")
    at.run()
    assert not at.exception, f"Blog History exception: {at.exception}"
    print("[OK] Page 4: Blog History rendered without errors")

    # Test About Project page
    at.sidebar.radio[1].set_value("About Project")
    at.run()
    assert not at.exception, f"About Project exception: {at.exception}"
    print("[OK] Page 5: About Project rendered without errors")

    return 0


if __name__ == "__main__":
    sys.exit(main())
