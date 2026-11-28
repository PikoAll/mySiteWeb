"""Bari e Brindisi: link dal testo della home, testo locale, presenza in sitemap (card #85)."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def paragraphs(html):
    main = re.search(r"<main\b.*?</main>", html, re.S).group(0)
    return [re.sub(r"<[^>]+>", " ", p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", main, re.S)]


@pytest.mark.parametrize("city", ["bari", "brindisi"])
def test_home_intro_text_links_to_city_page(city):
    intro = re.search(r'<section class="intro">.*?</section>', read("index.html"), re.S).group(0)
    assert re.search(rf'<a href="programmatore-{city}\.html"[^>]*>{city.capitalize()}</a>', intro)


# Soglie sopra il testo di partenza (Bari 7, Brindisi 3): il testo locale deve crescere.
@pytest.mark.parametrize("city, minimum", [("Bari", 8), ("Brindisi", 5)])
def test_city_page_has_local_paragraphs(city, minimum):
    html = read(f"programmatore-{city.lower()}.html")
    naming = [p for p in paragraphs(html) if re.search(rf"\b{city}\b", p)]
    assert len(naming) >= minimum


@pytest.mark.parametrize("city", ["bari", "brindisi"])
def test_city_page_stays_in_sitemap(city):
    assert f"<loc>https://pikobit.it/programmatore-{city}.html</loc>" in read("sitemap.xml")
