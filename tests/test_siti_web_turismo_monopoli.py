"""Card #119: pagina «Siti web per B&B, case vacanze e ristoranti a Monopoli»."""
import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = "siti-web-turismo-monopoli.html"
URL = f"https://pikobit.it/{PAGE}"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def title_of(name):
    m = re.search(r"<title>(.*?)</title>", read(name), re.S)
    return " ".join(htmllib.unescape(m.group(1)).split())


def test_esiste_in_sitemap_con_title_giusto_e_unico():
    assert (ROOT / PAGE).is_file()
    assert f"<loc>{URL}</loc>" in read("sitemap.xml")
    title = title_of(PAGE)
    assert "B&B" in title and "Monopoli" in title
    others = [p.name for p in ROOT.glob("*.html") if p.name != PAGE and title_of(p.name) == title]
    assert others == []


def test_websites_ha_il_link():
    assert f'href="{PAGE}"' in read("websites.html")


def test_senza_prezzi():
    text = htmllib.unescape(read(PAGE)).lower()
    assert "€" not in text
    assert not re.search(r"\beuro\b", text)
