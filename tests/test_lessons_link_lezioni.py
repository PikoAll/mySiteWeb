"""Card #118: lessons.html porta 3 link a lezioni.pikobit.it dentro <main>, senza blockquote anonimi."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "lessons.html").read_text(encoding="utf-8")

LINKS = [
    "https://lezioni.pikobit.it/lezioni-programmazione-monopoli",
    "https://lezioni.pikobit.it/materie/universita",
    "https://lezioni.pikobit.it/ripetizioni-monopoli",
]


def _main():
    m = re.search(r"<main\b.*?</main>", HTML, re.S)
    assert m, "<main> mancante"
    return m.group(0)


def test_lessons_main_has_three_lezioni_links():
    main = _main()
    for url in LINKS:
        assert re.search(r'<a\b[^>]*href="%s"' % re.escape(url), main), f"link mancante in <main>: {url}"


def test_lessons_has_no_blockquote():
    assert "<blockquote" not in HTML


def test_lessons_canonical_unchanged():
    assert '<link rel="canonical" href="https://pikobit.it/lessons.html" />' in HTML
