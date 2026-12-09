"""Card #102: una ricerca per pagina tra la home e le pagine web di Monopoli."""
import html as htmllib
import re
from itertools import combinations
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MAIN_PAGE = "programmatore-monopoli.html"
DEDICATED = "realizzazione-siti-web-monopoli.html"
PAGES = ["index.html", MAIN_PAGE, "web-designer-monopoli.html", DEDICATED]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tag_text(name, tag):
    m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", read(name), re.S)
    return " ".join(htmllib.unescape(m.group(1)).split())


def search_of(title):
    """La ricerca principale: il titolo fino a «:» o «|», e «realizzazione e
    creazione siti web» vale come «realizzazione siti web»."""
    head = re.split(r"[:|]", title)[0].strip().lower()
    return head.replace("realizzazione e creazione", "realizzazione")


def test_nessuna_coppia_ha_la_stessa_ricerca():
    searches = {p: search_of(tag_text(p, "title")) for p in PAGES}
    for a, b in combinations(PAGES, 2):
        assert searches[a] != searches[b], f"{a} e {b}: stessa ricerca «{searches[a]}»"


def test_realizzazione_siti_web_solo_nella_pagina_dedicata():
    found = [
        p for p in PAGES
        if "realizzazione siti web" in tag_text(p, "title").lower().replace(" e creazione", "")
    ]
    assert found == [DEDICATED]


@pytest.mark.parametrize("tag", ["title", "h1"])
def test_titolo_e_h1_cominciano_con_programmatore_a_monopoli(tag):
    assert tag_text(MAIN_PAGE, tag).startswith("Programmatore a Monopoli")


def test_titolo_contiene_l_h1():
    # Dalla card #148 il title aggiunge «(BA)» e un sottotitolo all'h1.
    assert tag_text(MAIN_PAGE, "title").startswith(tag_text(MAIN_PAGE, "h1") + " (BA)")
    assert tag_text(MAIN_PAGE, "title").endswith(" | Pikobit")


@pytest.mark.parametrize("page", [MAIN_PAGE, "web-designer-monopoli.html"])
def test_link_alla_pagina_realizzazione(page):
    main = re.search(r"<main>(.*?)</main>", read(page), re.S).group(1)
    assert f'href="{DEDICATED}"' in main
