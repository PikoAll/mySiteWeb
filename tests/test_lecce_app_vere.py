"""Card #95: programmatore-lecce.html mostra le due app vere (PienoGiusto, MentalLoad)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "programmatore-lecce.html").read_text(encoding="utf-8")


def sezione_app():
    m = re.search(
        r"<h2>Agende, gestionali e app per Lecce</h2>(.*?)</section>", HTML, re.S
    )
    assert m, "sezione «Agende, gestionali e app per Lecce» non trovata"
    return m.group(1)


def test_link_pienogiusto_nella_sezione():
    assert 'href="app-pienogiusto.html"' in sezione_app()


def test_link_mentalload_nella_sezione():
    assert 'href="app-mentalload.html"' in sezione_app()
