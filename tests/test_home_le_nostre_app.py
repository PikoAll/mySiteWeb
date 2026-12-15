"""Home: sezione «Le nostre app», solo un assaggio. La vetrina completa sta in lavori.html."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = (ROOT / "index.html").read_text(encoding="utf-8")


def _sezione():
    m = re.search(r'<section[^>]*id="le-nostre-app".*?</section>', HOME, re.S)
    assert m, "sezione #le-nostre-app mancante nella home"
    return m.group(0)


def test_titolo_e_tre_app():
    s = _sezione()
    assert "<h2" in s and "Le nostre app" in s
    for nome in ("CruciDev", "PienoGiusto", "MentalLoad"):
        assert nome in s, nome


def test_rimanda_alla_vetrina_in_lavori():
    s = _sezione()
    assert 'href="lavori.html#le-mie-app"' in s


def test_e_un_assaggio_senza_screenshot_ne_badge():
    s = _sezione()
    assert "<img" not in s, "le schermate stanno in lavori.html"
    assert len(re.sub(r"<[^>]+>", " ", s).split()) <= 90, "testo troppo lungo per un assaggio"


def test_nomina_entrambi_gli_store_di_crucidev():
    s = _sezione()
    assert "App Store" in s and "Google Play" in s


def test_mentalload_e_su_google_play_senza_presto():
    s = _sezione()
    assert "arrivano presto" not in s
    assert "https://play.google.com/store/apps/details?id=it.pikobit.mentalload" in s


def test_senza_eyebrow_e_card_annidate():
    s = _sezione()
    assert "eyebrow" not in s and "kicker" not in s
    assert 'class="card' not in s
