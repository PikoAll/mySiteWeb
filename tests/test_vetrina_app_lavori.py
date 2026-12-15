"""«I miei lavori»: vetrina delle 3 app con schermate e bottoni ufficiali di ogni store."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAVORI = (ROOT / "lavori.html").read_text(encoding="utf-8")

APPSTORE = {
    "CruciDev": "https://apps.apple.com/it/app/crucidev/id6836021115",
    "PienoGiusto": "https://apps.apple.com/it/app/pienogiusto/id6837226724",
    "MentalLoad": "https://apps.apple.com/it/app/mentalload/id6837226677",
}
PLAY_CRUCIDEV = "https://play.google.com/store/apps/details?id=it.pikobit.crucidev"
PLAY_MENTALLOAD = "https://play.google.com/store/apps/details?id=it.pikobit.mentalload"


def _app(nome):
    sez = re.search(r'<section[^>]*id="le-mie-app".*?</section>', LAVORI, re.S)
    assert sez, "sezione #le-mie-app mancante in lavori.html"
    parti = re.split(r'(?=<article class="vetrina-app)', sez.group(0))[1:]
    for p in parti:
        if re.search(rf"<h3[^>]*>(?:<[^>]+>)*\s*{nome}", p):
            return p
    raise AssertionError(f"{nome} non presente nella vetrina")


def _shots(blocco):
    return [i for i in re.findall(r"<img\b[^>]*>", blocco) if "badge" not in i]


def test_crucidev_ha_sette_schermate_vere():
    shots = _shots(_app("CruciDev"))
    assert len(shots) == 7
    for i in shots:
        assert re.search(r'alt="[^"]{10,}"', i) and "width=" in i and "height=" in i
        src = re.search(r'src="([^"]+)"', i).group(1)
        assert (ROOT / src).stat().st_size > 1000, src


def test_crucidev_ha_entrambi_i_bottoni_ufficiali():
    b = _app("CruciDev")
    assert f'href="{APPSTORE["CruciDev"]}"' in b
    assert f'href="{PLAY_CRUCIDEV}"' in b
    assert "images/apps/badge-app-store-it.svg" in b
    assert "images/apps/badge-google-play-it.webp" in b
    assert "presto su Google Play" not in b
    assert "per Android" not in b


def test_pienogiusto_app_store_e_presto_su_play():
    b = _app("PienoGiusto")
    assert f'href="{APPSTORE["PienoGiusto"]}"' in b
    assert "images/apps/badge-app-store-it.svg" in b
    assert b.count("presto su Google Play") == 1
    assert len(_shots(b)) == 3


def test_mentalload_ha_entrambi_i_bottoni_ufficiali():
    b = _app("MentalLoad")
    assert f'href="{APPSTORE["MentalLoad"]}"' in b
    assert f'href="{PLAY_MENTALLOAD}"' in b
    assert "images/apps/badge-app-store-it.svg" in b
    assert "images/apps/badge-google-play-it.webp" in b
    assert "presto su Google Play" not in b
    assert len(_shots(b)) == 3


def test_nessun_testo_vecchio_sulle_app():
    vecchi = [
        r"[Uu]n'app Android di cruciverba",
        r"[Aa]pp Android di cruciverba",
        r"L'app di cruciverba per Android\. Già scaricabile su Google Play",
        r"Crucidev, scaricabile su Google Play",
    ]
    for f in sorted(ROOT.glob("*.html")):
        t = f.read_text(encoding="utf-8")
        for v in vecchi:
            assert not re.search(v, t), f"{f.name}: {v}"


def test_mentalload_e_pienogiusto_non_sono_dette_android():
    t = (ROOT / "sviluppatore-app-monopoli.html").read_text(encoding="utf-8")
    for nome in ("MentalLoad", "PienoGiusto"):
        m = re.search(rf"<h3>{nome}</h3>\s*<p>\s*(.*?)</p>", t, re.S)
        assert m, nome
        assert not m.group(1).lstrip().startswith("Un'app Android"), nome


def test_le_pagine_che_citano_crucidev_hanno_il_link_app_store():
    for f in ("modern-apps.html", "sviluppatore-app-monopoli.html"):
        t = (ROOT / f).read_text(encoding="utf-8")
        assert APPSTORE["CruciDev"] in t, f
