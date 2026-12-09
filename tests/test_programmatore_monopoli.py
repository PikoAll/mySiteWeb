"""Pagina programmatore-monopoli.html: title, h1, h2 al plurale e description (card #148)."""
import html
import re
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "programmatore-monopoli.html"


def _read():
    return PAGE.read_text(encoding="utf-8")


def _meta(text, attr, name):
    m = re.search(r'<meta\s+%s="%s"\s+content="([^"]*)"' % (attr, re.escape(name)), text)
    return html.unescape(m.group(1)) if m else None


def test_title_starts_with_programmatore_a_monopoli_ba():
    title = re.search(r"<title>(.*?)</title>", _read(), re.S).group(1)
    assert title.startswith("Programmatore a Monopoli (BA)")
    assert len(title) <= 60 and title.endswith(" | Pikobit")


def test_h1_is_programmatore_a_monopoli():
    h1 = re.search(r"<h1>(.*?)</h1>", _read(), re.S).group(1).strip()
    assert h1 == "Programmatore a Monopoli"


def test_plural_h2_after_chi_sono():
    text = _read()
    plural = "<h2>Programmatori a Monopoli: perché sceglierne uno del posto</h2>"
    assert text.count(plural) == 1
    assert text.index("<h2>Chi sono</h2>") < text.index(plural)
    assert "<h2>Cosa programmo: siti, app e software</h2>" in text


def test_description_is_at_most_155_chars_and_mirrored():
    text = _read()
    desc = _meta(text, "name", "description")
    assert desc.startswith("Programmatore a Monopoli (BA): Giuseppe Alaimo")
    assert len(desc) <= 155
    assert _meta(text, "property", "og:description") == desc
    assert _meta(text, "name", "twitter:description") == desc


def test_plural_section_has_120_to_180_words_and_the_three_apps():
    text = _read()
    start = text.index("<h2>Programmatori a Monopoli")
    end = text.index("</section>", start)
    body = re.sub(r"<[^>]+>", " ", text[start:end].split("</h2>", 1)[1])
    assert 120 <= len(body.split()) <= 180
    for app in ("Crucidev", "MentalLoad", "PienoGiusto"):
        assert app in body
