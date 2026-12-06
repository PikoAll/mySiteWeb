"""Il sitemap.xml vero del repo deve avere le lastmod aggiornate (a ogni card, non solo col blog)."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_sitemap_lastmod_check_is_green():
    res = subprocess.run(
        [sys.executable, "scripts/sitemap_lastmod.py", "--check"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if res.returncode == 2:
        pytest.skip(f"serve la storia git completa: {res.stderr.strip()}")
    assert res.returncode == 0, (
        f"{res.stdout.strip()} - lancia: python3 scripts/sitemap_lastmod.py"
    )
