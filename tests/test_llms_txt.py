"""llms.txt: fatti per i motori agentici (card #109)."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LLMS = ROOT / "llms.txt"
STORE = re.compile(r"https://(?:apps\.apple\.com|play\.google\.com)/[^\s)\"'<>]+")


def _urls():
    found = re.findall(r"https://pikobit\.it[^\s)\"'<>]*", LLMS.read_text(encoding="utf-8"))
    return [u.rstrip(":.,;") for u in found]


def test_build_publishes_llms_txt(tmp_path):
    out = tmp_path / "site"
    subprocess.run([sys.executable, str(ROOT / "scripts/build_site.py"), "--out", str(out)],
                   check=True, capture_output=True)
    assert (out / "llms.txt").is_file()


def test_llms_txt_has_basic_facts():
    text = LLMS.read_text(encoding="utf-8")
    for needle in ("Pikobit", "Monopoli", "MentalLoad", "PienoGiusto", "CruciDev"):
        assert needle in text


def test_every_site_address_is_an_existing_page():
    urls = _urls()
    pages = [u for u in urls if u.rstrip("/") != "https://pikobit.it"]
    assert len(pages) >= 10
    for u in pages:
        path = u.removeprefix("https://pikobit.it/")
        assert (ROOT / path).is_file(), u


def test_store_links_match_the_site():
    site = set()
    for f in ROOT.glob("*.html"):
        site.update(STORE.findall(f.read_text(encoding="utf-8")))
    stores = set(STORE.findall(LLMS.read_text(encoding="utf-8")))
    assert len(stores) >= 4
    assert stores <= site


def test_readme_opens_with_facts():
    head = "\n".join((ROOT / "README.md").read_text(encoding="utf-8").splitlines()[:5])
    for needle in ("Pikobit", "Monopoli", "https://pikobit.it"):
        assert needle in head


def test_sitemap_has_no_llms_txt():
    assert "llms.txt" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8")
