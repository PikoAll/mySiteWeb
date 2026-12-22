"""Card #174: lessons.html parla di ripetizioni a Monopoli con 25 euro all'ora."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "lessons.html").read_text(encoding="utf-8")


def _title():
    return re.search(r"<title>([^<]*)</title>", HTML).group(1)


def _meta(attr, name):
    m = re.search(r'<meta\s+%s="%s"\s+content="([^"]*)"' % (attr, re.escape(name)), HTML)
    assert m, f"meta mancante: {name}"
    return m.group(1)


def test_title_ripetizioni_monopoli():
    t = _title()
    assert "Ripetizioni" in t and "Monopoli" in t


def test_title_max_60_e_suffisso():
    t = _title()
    assert len(t) <= 60
    assert t.endswith(" | Pikobit")


def test_description_prezzo_e_webcam():
    d = _meta("name", "description")
    assert "25" in d and "webcam" in d
    assert len(d) <= 155


def test_og_e_twitter_uguali():
    assert _meta("property", "og:title") == _title()
    assert _meta("name", "twitter:title") == _title()
    d = _meta("name", "description")
    assert _meta("property", "og:description") == d
    assert _meta("name", "twitter:description") == d


def test_h1_ripetizioni():
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", HTML, re.S).group(1)
    assert "Ripetizioni" in h1


def test_vecchio_titolo_sparito():
    assert "Impara a Programmare con Pikobit" not in HTML
