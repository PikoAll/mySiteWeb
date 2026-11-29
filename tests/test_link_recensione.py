"""Il segnaposto del link recensione Google non deve finire online, e i link a
pikobit.it delle pagine in sitemap devono portare a un file pubblicato."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_site import build  # noqa: E402

SITE = "https://pikobit.it/"


def test_contact_senza_segnaposto_recensione():
    html = (ROOT / "contact.html").read_text(encoding="utf-8")
    assert "LINK-RECENSIONE-GOOGLE" not in html
    assert "Lascia una recensione" not in html


def test_nessun_link_a_pikobit_da_404_nelle_pagine_in_sitemap(tmp_path):
    site = tmp_path / "_site"
    build(ROOT, site)
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    pagine = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap)
    assert pagine

    def pubblicato(url):
        path = site / unquote(urlsplit(url).path).lstrip("/")
        return (path / "index.html").is_file() if path.is_dir() else path.is_file()

    rotti = [(p, "(pagina)") for p in pagine if not pubblicato(p)]
    for pagina in pagine:
        if not pubblicato(pagina):
            continue
        file = site / unquote(urlsplit(pagina).path).lstrip("/")
        file = file / "index.html" if file.is_dir() else file
        # Anche i link dentro i commenti: i crawler grezzi li seguono.
        for href in re.findall(r"""\b(?:href|src)=["']([^"']+)["']""", file.read_text(encoding="utf-8")):
            url = urljoin(pagina, href.strip())
            if url.startswith(SITE) and not pubblicato(url):
                rotti.append((pagina, href))
    assert rotti == []
