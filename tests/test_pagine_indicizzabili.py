"""Ogni pagina pubblica è in sitemap.xml ed è linkata da un'altra pagina."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_site import excluded  # noqa: E402
from check_internal_links import SITE_URL, pages  # noqa: E402
from indexnow_ping import NOINDEX_RE  # noqa: E402


class _Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.hrefs.append(href.strip())


def _url(rel):
    """URL pubblico di un file: le index.html valgono come la loro cartella."""
    return SITE_URL + re.sub(r"(^|/)index\.html$", r"\1", rel)


def pagine_pubbliche():
    """{url: file} delle pagine pubblicate, esclusa la 404."""
    out = {}
    for p in pages(ROOT):
        rel = p.relative_to(ROOT)
        if not excluded(rel) and rel.as_posix() != "404.html":
            out[_url(rel.as_posix())] = p
    return out


def link_in_uscita(url, file):
    parser = _Anchors()
    parser.feed(file.read_text(encoding="utf-8"))
    out = set()
    for href in parser.hrefs:
        parti = urlsplit(urljoin(url, href))
        if f"{parti.scheme}://{parti.netloc}/" == SITE_URL:
            out.add(_url(unquote(parti.path).lstrip("/")))
    return out


def test_ogni_pagina_pubblica_e_in_sitemap():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    in_sitemap = set(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap))
    fuori = sorted(set(pagine_pubbliche()) - in_sitemap)
    assert not fuori, f"Pagine pubbliche assenti da sitemap.xml: {fuori}"


def test_nessuna_pagina_pubblica_e_noindex():
    """In sitemap ma noindex = segnali opposti: Google non la indicizza."""
    escluse = sorted(url for url, f in pagine_pubbliche().items()
                     if NOINDEX_RE.search(f.read_text(encoding="utf-8")))
    assert not escluse, f"Pagine pubbliche marcate noindex: {escluse}"


def test_ogni_pagina_pubblica_ha_un_link_in_ingresso():
    pubbliche = pagine_pubbliche()
    linkate = set()
    for url, file in pubbliche.items():
        linkate |= link_in_uscita(url, file) - {url}
    orfane = sorted(set(pubbliche) - linkate)
    assert not orfane, f"Pagine senza link in ingresso da un'altra pagina: {orfane}"
