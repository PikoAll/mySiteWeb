"""Card #138: in home «matematica e fisica a Monopoli» porta alla pagina Superiori delle lezioni."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


def test_home_link_matematica_e_fisica_verso_superiori():
    m = re.search(
        r'<a\b[^>]*href="https://lezioni\.pikobit\.it/materie/superiori"[^>]*>\s*matematica e fisica a Monopoli\s*</a>',
        HTML,
    )
    assert m, "link «matematica e fisica a Monopoli» verso /materie/superiori mancante nella home"


def test_home_link_ripetizioni_di_informatica_resta():
    m = re.search(
        r'<a\b[^>]*href="https://lezioni\.pikobit\.it/"[^>]*>\s*ripetizioni di informatica\s*</a>',
        HTML,
    )
    assert m, "link «ripetizioni di informatica» mancante nella home"
