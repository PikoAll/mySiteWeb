"""Il primo paragrafo di «Chi Sono» deve nominare Giuseppe Alaimo e Monopoli."""
import html
import json
import re
from pathlib import Path

ABOUT = Path(__file__).resolve().parent.parent / "about.html"


def _sorgente():
    return ABOUT.read_text(encoding="utf-8")


def _primo_paragrafo():
    sorgente = _sorgente()
    dopo_h1 = sorgente.split("<h1>Chi Sono</h1>", 1)[1]
    grezzo = re.search(r"<p>(.*?)</p>", dopo_h1, re.S).group(1)
    testo = html.unescape(re.sub(r"<[^>]+>", "", grezzo))
    return " ".join(testo.split())


def _nome_person():
    for blocco in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', _sorgente(), re.S
    ):
        dati = json.loads(blocco)
        nodi = dati["@graph"] if isinstance(dati, dict) and "@graph" in dati else [dati]
        for nodo in nodi:
            if isinstance(nodo, dict) and nodo.get("@type") == "Person":
                return nodo["name"]
    raise AssertionError("Person non trovato nel JSON-LD")


def test_primo_paragrafo_contiene_nome_citta_laurea():
    p = _primo_paragrafo()
    assert "Giuseppe Alaimo" in p
    assert "Monopoli" in p
    assert "laureato in informatica" in p


def test_primo_paragrafo_senza_cifre():
    assert re.findall(r"\d", _primo_paragrafo()) == []


def test_nome_nel_testo_uguale_al_json_ld():
    assert _nome_person() in _primo_paragrafo()
