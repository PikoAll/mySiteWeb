"""La home generata porta il meta di verifica di Bing Webmaster (una volta sola)."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_site", ROOT / "scripts" / "build_site.py")
build_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_site)

META = '<meta name="msvalidate.01" content="E23270785E7247738AD16EC4A59E4F9F" />'


@pytest.fixture(scope="module")
def home(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "_site"
    build_site.build(ROOT, out)
    return (out / "index.html").read_text(encoding="utf-8")


def test_home_has_bing_verification_once(home):
    assert home.count("msvalidate.01") == 1
    assert home.count("E23270785E7247738AD16EC4A59E4F9F") == 1
    assert META in home
