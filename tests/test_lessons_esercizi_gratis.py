"""Card #171: lessons.html ha la sezione «Esercizi gratis» con 9 link alla palestra e alle pagine ripetizioni."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "lessons.html").read_text(encoding="utf-8")

BASE = "https://lezioni.pikobit.it"
PATHS = [
    "/palestra/sql/1", "/palestra/sql/2", "/palestra/sql/3",
    "/palestra/rete/1", "/palestra/rete/2", "/palestra/rete/3", "/palestra/rete/4",
    "/ripetizioni-informatica-online",
]
# Card #177: la pagina di matematica ora sta su pikobit.it
LOCALI = ["ripetizioni-matematica-monopoli.html"]
VIETATI = {"clicca qui", "qui", "link", "vai"}


def _section():
    m = re.search(r'<section\b[^>]*>\s*<h2>Esercizi gratis</h2>.*?</section>', HTML, re.S)
    assert m, "sezione «Esercizi gratis» mancante"
    return m.group(0)


def test_sezione_prima_del_footer_dentro_main():
    main = re.search(r"<main\b.*?</main>", HTML, re.S).group(0)
    assert "Esercizi gratis" in main


def test_nove_link_con_testo_descrittivo():
    sec = _section()
    for url in [BASE + p for p in PATHS] + LOCALI:
        m = re.search(r'<a\b[^>]*href="%s"[^>]*>(.*?)</a>' % re.escape(url), sec, re.S)
        assert m, f"link mancante: {url}"
        testo = re.sub(r"\s+", " ", m.group(1)).strip().lower()
        assert len(testo) > 10 and testo not in VIETATI


def test_due_righe_di_testo():
    sec = _section()
    before_list = sec.split("<ul")[0]
    assert len(re.findall(r"<p>", before_list)) >= 1
    assert "SQL" in before_list and "reti" in before_list
