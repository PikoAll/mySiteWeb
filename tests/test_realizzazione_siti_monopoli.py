"""Card #92: pagina dedicata «Realizzazione siti web a Monopoli»."""
import html as htmllib
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = "realizzazione-siti-web-monopoli.html"
URL = f"https://pikobit.it/{PAGE}"
ARTICLES = [
    "blog/2026-09-26-sito-web-o-pagina-facebook-attivita-monopoli.html",
    "blog/2026-09-26-sito-artigiani-negozi-monopoli-cinque-pagine.html",
]

spec = importlib.util.spec_from_file_location("sim", ROOT / "scripts/check_page_similarity.py")
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def main_of(name):
    return re.search(r"<main[^>]*>(.*?)</main>", read(name), re.S).group(1)


@pytest.mark.parametrize("pattern", [
    r"<title>(.*?)</title>",
    r'name="description"\s+content="([^"]*)"',
    r"<h1[^>]*>(.*?)</h1>",
])
def test_title_description_h1(pattern):
    found = re.findall(pattern, read(PAGE), re.S)
    assert len(found) == 1
    text = " ".join(htmllib.unescape(found[0]).split()).lower()
    assert "realizzazione siti web" in text and "monopoli" in text


def test_canonical_sulla_propria_url():
    assert f'rel="canonical" href="{URL}"' in read(PAGE)


def test_in_sitemap():
    assert f"<loc>{URL}</loc>" in read("sitemap.xml")


@pytest.mark.parametrize("source", ["web-designer-monopoli.html", "websites.html"])
def test_collegata_da(source):
    assert f'href="{PAGE}"' in main_of(source)


@pytest.mark.parametrize("article", ARTICLES)
def test_link_agli_articoli(article):
    assert (ROOT / article).is_file()
    assert f'href="{article}"' in main_of(PAGE)


def test_testo_originale():
    altre = [p.name for p in ROOT.glob("*-monopoli.html") if p.name != PAGE]
    assert len(altre) >= 5
    nuova = sim.shingles(sim.main_text(read(PAGE)))
    assert len(sim.main_text(read(PAGE)).split()) >= 350
    for name in altre:
        score = sim.jaccard(nuova, sim.shingles(sim.main_text(read(name))))
        assert score < 0.10, f"{name}: somiglianza {score:.1%}"


def test_documentata_in_seo_md():
    assert f"`{PAGE}`" in read("docs/SEO.md")
