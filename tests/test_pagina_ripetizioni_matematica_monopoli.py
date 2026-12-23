"""Card #177: pagina «Ripetizioni di matematica a Monopoli» su pikobit.it."""
import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOME = "ripetizioni-matematica-monopoli.html"
URL = f"https://pikobit.it/{NOME}"
CHIAVE = "Ripetizioni di matematica a Monopoli"
VECCHIO = "https://lezioni.pikobit.it/ripetizioni-matematica-monopoli"


def _read(nome):
    return (ROOT / nome).read_text(encoding="utf-8")


def _main(nome):
    return re.search(r"<main\b.*?</main>", _read(nome), re.S).group(0)


def _text(s):
    return " ".join(htmllib.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def test_title_h1_description_canonical():
    page = _read(NOME)
    title = _text(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    assert title == f"{CHIAVE} | Pikobit"
    assert len(title) <= 60
    assert [_text(h) for h in re.findall(r"<h1[^>]*>(.*?)</h1>", page, re.S)] == [CHIAVE]
    assert f'<link rel="canonical" href="{URL}" />' in page
    desc = re.search(r'name="description"\s+content="([^"]*)"', page).group(1)
    assert 120 <= len(htmllib.unescape(desc)) <= 155
    h2 = [_text(h).lower() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", page, re.S)]
    assert sum(CHIAVE.lower() in h for h in h2) <= 1


def test_almeno_700_parole_nel_contenuto():
    assert len(_text(_main(NOME)).split()) >= 700


def test_esempio_domande_e_prezzo():
    text = _text(_main(NOME))
    assert "f(x) > 0 per −2 < x < 1 oppure x > 3" in text
    assert "Domande frequenti" in text
    assert "25 euro all'ora" in text


def test_link_del_sorgente_completi_e_lessons_per_le_ripetizioni():
    hrefs = re.findall(r'href="([^"]*)"', _main(NOME))
    for url in ("contatti", "palestra/", "materie"):
        assert f"https://lezioni.pikobit.it/{url}" in hrefs
    assert not [h for h in hrefs if h.startswith("/")]


def test_in_sitemap_llms_e_tabella_seo():
    assert f"<loc>{URL}</loc>" in _read("sitemap.xml")
    assert URL in _read("llms.txt")
    assert f"| `{NOME}` |" in _read("docs/SEO.md")


def test_lessons_e_dove_lavoro_collegano_la_pagina():
    for nome in ("lessons.html", "dove-lavoro.html"):
        assert f'href="{NOME}"' in _main(nome)
        assert VECCHIO not in _read(nome)
