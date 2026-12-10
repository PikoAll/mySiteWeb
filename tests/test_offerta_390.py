"""Test della pagina offerta «Sito + scheda Google: 390 €» (card #150)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "sito-e-scheda-google-390.html"
BLOCK_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def _html():
    assert PAGE.exists(), "la pagina sito-e-scheda-google-390.html non esiste"
    return PAGE.read_text(encoding="utf-8")


def _main_text():
    html = _html()
    main = re.search(r"<main.*?</main>", html, re.S).group(0)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", main))


def test_pagina_nella_sitemap():
    assert "https://pikobit.it/sito-e-scheda-google-390.html" in (ROOT / "sitemap.xml").read_text()


def test_h1_contiene_prezzo():
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", _html(), re.S).group(1)
    assert "390 €" in h1


def test_testo_niente_canone_e_parole_vietate():
    testo = _main_text().lower()
    assert "niente canone" in testo
    for vietata in ("sconto", "solo oggi", "al mese"):
        assert vietata not in testo


def test_jsonld_offer_390_eur():
    html = _html()
    offers = []
    for blocco in BLOCK_RE.findall(html):
        dati = json.loads(blocco)
        for nodo in dati.get("@graph", [dati]):
            if nodo.get("@type") == "Service":
                assert nodo["provider"] == {"@id": "https://pikobit.it/#business"}
                offers.append(nodo["offers"])
    assert offers
    assert offers[0]["@type"] == "Offer"
    assert offers[0]["price"] == "390"
    assert offers[0]["priceCurrency"] == "EUR"


def test_link_da_realizzazione_siti():
    html = (ROOT / "realizzazione-siti-web-monopoli.html").read_text(encoding="utf-8")
    assert 'href="sito-e-scheda-google-390.html"' in html


def test_regola_stampa_nasconde_navigazione():
    html = _html()
    m = re.search(r"@media\s+print\s*\{(.*?)</style>", html, re.S)
    assert m, "manca @media print"
    css = m.group(1)
    assert "nav" in css and "display: none" in css
    assert "A4" in css
