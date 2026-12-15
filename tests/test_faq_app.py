"""Le pagine delle 3 app hanno un FAQPage coerente col testo visibile,
con la domanda che la gente fa all'AI, link ai soli negozi già presenti
e nessuna affermazione nuova (card #135)."""

import html
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

NEGOZI = {
    "https://apps.apple.com/it/app/crucidev/id6836021115",
    "https://play.google.com/store/apps/details?id=it.pikobit.crucidev",
    "https://apps.apple.com/it/app/mentalload/id6837226677",
    "https://play.google.com/store/apps/details?id=it.pikobit.mentalload",
    "https://apps.apple.com/it/app/pienogiusto/id6837226724",
}

# pagina -> parole che la domanda nuova deve contenere (minuscolo)
PAGINE = {
    "app-crucidev.html": ["cruciverba"],
    "app-mentalload.html": ["carico mentale"],
    "app-pienogiusto.html": ["prezzo", "dati pubblici"],
}

SEZIONE_FAQ = re.compile(
    r'<section[^>]*id="domande-frequenti".*?</section>', re.S
)
URL_NUDO = re.compile(r"^https?://\S+$")


def _norm(testo):
    return re.sub(r"\s+", " ", html.unescape(testo)).strip()


def _sorgente(pagina):
    return (ROOT / pagina).read_text(encoding="utf-8")


def _faq_jsonld(pagina):
    domande = []
    for blocco in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>',
        _sorgente(pagina),
        re.S,
    ):
        dati = json.loads(blocco)
        nodi = dati.get("@graph", [dati]) if isinstance(dati, dict) else dati
        for nodo in nodi:
            if nodo.get("@type") == "FAQPage":
                for q in nodo["mainEntity"]:
                    domande.append(
                        (_norm(q["name"]), _norm(q["acceptedAnswer"]["text"]))
                    )
    return domande


def _testo(frammento):
    frammento = re.sub(r"<(script|style)\b.*?</\1>", " ", frammento, flags=re.S)
    return _norm(re.sub(r"<[^>]+>", " ", frammento))


def _faq_visibile(pagina):
    sezione = SEZIONE_FAQ.search(_sorgente(pagina)).group(0)
    coppie = re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", sezione, re.S)
    return [(_testo(q), _testo(a)) for q, a in coppie]


def _testo_fuori_faq(pagina):
    return _testo(SEZIONE_FAQ.sub(" ", _sorgente(pagina)))


def _frasi(risposta):
    return [f for f in re.split(r"(?<=[.!?])\s+", risposta) if f]


@pytest.mark.parametrize("pagina", PAGINE)
def test_faqpage_presente_e_uguale_al_visibile(pagina):
    json_faq = _faq_jsonld(pagina)
    assert json_faq, f"{pagina}: nessun FAQPage nel JSON-LD"
    visibili = _faq_visibile(pagina)
    for coppia in json_faq:
        assert coppia in visibili, f"{pagina}: non uguale nel visibile: {coppia[0]}"


def test_crucidev_ha_le_4_domande_visibili_piu_la_nuova():
    assert len(_faq_jsonld("app-crucidev.html")) == 5
    assert len(_faq_visibile("app-crucidev.html")) == 5


@pytest.mark.parametrize("pagina,parole", PAGINE.items())
def test_domanda_nuova_con_le_parole_dell_ai(pagina, parole):
    trovate = [
        (q, a)
        for q, a in _faq_jsonld(pagina)
        if "italiana" in q.lower()
        and "app" in q.lower()
        and all(p in q.lower() for p in parole)
    ]
    assert trovate, f"{pagina}: nessuna domanda con 'italiana', 'app' e {parole}"


@pytest.mark.parametrize("pagina", PAGINE)
def test_link_negozi_solo_quelli_presenti(pagina):
    sorgente = _sorgente(pagina)
    for blocco in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', sorgente, re.S
    ):
        for url in re.findall(
            r"https://(?:apps\.apple\.com|play\.google\.com)[^\s\"<>]*", blocco
        ):
            assert url in NEGOZI, f"{pagina}: negozio non previsto {url}"
    for _, risposta in _faq_jsonld(pagina):
        for url in re.findall(r"https?://\S+", risposta):
            assert url in NEGOZI, f"{pagina}: link non ammesso nella FAQ {url}"
            assert url in sorgente.replace("&amp;", "&")


@pytest.mark.parametrize("pagina,parole", PAGINE.items())
def test_risposta_nuova_senza_affermazioni_nuove(pagina, parole):
    fuori = _testo_fuori_faq(pagina)
    nuove = [
        (q, a)
        for q, a in _faq_jsonld(pagina)
        if "italiana" in q.lower() and all(p in q.lower() for p in parole)
    ]
    assert nuove
    for _, risposta in nuove:
        assert "Pikobit" in risposta or "CruciDev" in risposta
        assert re.search(r"https?://", risposta), "mancano i link ai negozi"
        for frase in _frasi(risposta):
            if all(URL_NUDO.match(p) for p in frase.split()):
                continue
            assert frase in fuori, f"{pagina}: frase non presente nella pagina: {frase}"
