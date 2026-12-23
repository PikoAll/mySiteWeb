"""lezioni.pikobit.it è un sito a parte: le sue pagine non stanno su pikobit.it (card #183)."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGINA = "ripetizioni-matematica-monopoli"
LINK = f"https://lezioni.pikobit.it/{PAGINA}"


def test_la_pagina_non_esiste_nella_radice():
    assert not (ROOT / f"{PAGINA}.html").exists()


@pytest.mark.parametrize("nome", ["sitemap.xml", "llms.txt"])
def test_la_pagina_non_e_elencata(nome):
    testo = (ROOT / nome).read_text(encoding="utf-8")
    assert f"pikobit.it/{PAGINA}.html" not in testo
    assert f"]({PAGINA}.html)" not in testo


@pytest.mark.parametrize("nome", ["lessons.html", "dove-lavoro.html"])
def test_il_link_porta_al_sito_delle_lezioni(nome):
    testo = (ROOT / nome).read_text(encoding="utf-8")
    assert f'href="{LINK}"' in testo
