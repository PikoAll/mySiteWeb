"""Le descrizioni di home, Conversano, Putignano e Monopoli hanno un motivo per cliccare."""
import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGINE = [
    "index.html",
    "programmatore-conversano.html",
    "programmatore-putignano.html",
    "programmatore-monopoli.html",
]
TITLE_INVARIATI = {
    "index.html": "Pikobit di Giuseppe Alaimo: siti web e app su misura",  # card #173
    "programmatore-conversano.html": "Web Designer a Conversano e Programmatore | Pikobit",  # card #167
    "programmatore-putignano.html": "Programmatore e Web Designer a Putignano | Pikobit",
    "programmatore-monopoli.html": "Programmatore a Monopoli (BA) · Siti web e app | Pikobit",  # card #148
}
VECCHIE = {
    "index.html": "Programmatore e web designer a Monopoli: siti web, app e gestionali su misura per attività e professionisti in Puglia. Preventivo gratuito.",
    "programmatore-conversano.html": "Web designer e programmatore a Conversano: siti web e software su misura per artigiani, negozi e aziende agricole. Preventivo gratuito.",
    "programmatore-putignano.html": "Programmatore e web designer a Putignano: siti web, cataloghi online e gestionali su misura per negozi, commercio e aziende. Preventivo gratuito.",
    "programmatore-monopoli.html": "Programmatore a Monopoli: siti web, app e software su misura per attività e professionisti. Vengo da te o lavoriamo da remoto. Preventivo gratuito.",
}
# L'ultimo invito è la chiusura della description di Monopoli (card #148).
INVITI = ("Scrivimi", "Chiedi", "Richiedi", "Chiama", "Preventivo gratuito, anche da remoto")


def _meta(pagina, attr, nome):
    testo = (ROOT / pagina).read_text(encoding="utf-8")
    for tag in re.findall(r"<meta\b[^>]*>", testo, re.S):
        if re.search(rf'{attr}\s*=\s*"{re.escape(nome)}"', tag):
            m = re.search(r'content\s*=\s*"([^"]*)"', tag)
            return html.unescape(" ".join(m.group(1).split()))
    return None


def _desc(pagina):
    return _meta(pagina, "name", "description")


def test_lunghezza_tra_120_e_155():
    for p in PAGINE:
        assert 120 <= len(_desc(p)) <= 155, (p, len(_desc(p)))


def test_diverse_tra_loro_e_da_quelle_di_oggi():
    descr = [_desc(p) for p in PAGINE]
    assert len(set(descr)) == 4
    for p in PAGINE:
        assert _desc(p) != VECCHIE[p], p


def test_parole_chiave_per_pagina():
    c = _desc("programmatore-conversano.html")
    assert "web designer" in c.lower() and "Conversano" in c
    assert "Putignano" in _desc("programmatore-putignano.html")
    m = _desc("programmatore-monopoli.html")
    assert "Monopoli" in m and "programmatore" in m.lower()


def test_invito_e_preventivo_gratuito():
    for p in PAGINE:
        d = _desc(p)
        assert any(i in d for i in INVITI), p
        assert "preventivo gratuito" in d.lower(), p


def test_og_e_twitter_uguali():
    for p in PAGINE:
        assert _meta(p, "property", "og:description") == _desc(p), p
        assert _meta(p, "name", "twitter:description") == _desc(p), p


def test_title_invariato():
    for p in PAGINE:
        testo = (ROOT / p).read_text(encoding="utf-8")
        t = re.search(r"<title>(.*?)</title>", testo, re.S).group(1).strip()
        assert t == TITLE_INVARIATI[p], p


def test_home_title_con_marca_e_senza_monopoli():
    testo = (ROOT / "index.html").read_text(encoding="utf-8")
    t = re.search(r"<title>(.*?)</title>", testo, re.S).group(1).strip()
    assert t.startswith("Pikobit") and "a Monopoli" not in t
    assert len(t) <= 60, len(t)
    assert _meta("index.html", "property", "og:title") == t
    assert _meta("index.html", "name", "twitter:title") == t


def test_web_designer_monopoli_prezzo_e_nome():
    p = "web-designer-monopoli.html"
    d = _desc(p)
    assert "390 €" in d and "Giuseppe" in d
    assert len(d) <= 155, len(d)
    assert _meta(p, "property", "og:description") == d
    assert _meta(p, "name", "twitter:description") == d


def test_conversano_offerta_h1_e_link():
    p = "programmatore-conversano.html"
    d = _desc(p)
    assert "390 €" in d and any(i in d for i in INVITI)
    assert len(d) <= 155, len(d)
    testo = (ROOT / p).read_text(encoding="utf-8")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", testo, re.S).group(1)
    # L'h1 richiesto è «Web designer e programmatore a Conversano».
    assert h1.lower().startswith("web designer") and h1.endswith("a Conversano")
    assert 'href="sito-e-scheda-google-390.html"' in testo or 'href="/sito-e-scheda-google-390.html"' in testo


def test_seo_head_verifica():
    r = subprocess.run(["python3", "scripts/seo_head.py", "--verifica"], cwd=ROOT)
    assert r.returncode == 0
