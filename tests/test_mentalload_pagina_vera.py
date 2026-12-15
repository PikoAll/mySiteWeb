"""Card #103: app-mentalload.html è una pagina vera (a chi serve, passi, domande)."""
import html as htmllib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "app-mentalload.html").read_text(encoding="utf-8")
NOME = "MentalLoad di Pikobit"


def _main():
    return re.search(r"<main\b.*?</main>", PAGE, re.S).group(0)


def _testo(frammento):
    frammento = re.sub(r"<(script|style)\b.*?</\1>", " ", frammento, flags=re.S)
    return htmllib.unescape(re.sub(r"<[^>]+>", " ", frammento))


def test_almeno_600_parole_visibili_nel_corpo():
    parole = _testo(_main()).split()
    assert len(parole) >= 600, len(parole)


def test_nome_completo_nel_titolo_e_nella_prima_frase():
    titolo = re.search(r"<title>(.*?)</title>", PAGE, re.S).group(1)
    assert NOME in titolo, titolo
    primo = re.search(r"<p\b[^>]*>(.*?)</p>", _main(), re.S).group(1)
    assert NOME in htmllib.unescape(primo), primo


def _faq_jsonld():
    for blocco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S):
        dati = json.loads(blocco)
        nodi = dati.get("@graph", [dati])
        for n in nodi:
            if n.get("@type") == "FAQPage":
                return n
    raise AssertionError("manca il blocco FAQPage")


def test_cinque_domande_visibili_uguali_a_quelle_del_faqpage():
    sez = re.search(r'<section[^>]*id="domande-frequenti".*?</section>', PAGE, re.S).group(0)
    visibili = [" ".join(_testo(h).split()) for h in re.findall(r"<h3>(.*?)</h3>", sez, re.S)]
    risposte = [" ".join(_testo(p).split()) for p in re.findall(r"<p>(.*?)</p>", sez, re.S)]
    faq = _faq_jsonld()["mainEntity"]
    assert len(visibili) == 6  # 5 originali + «app italiana» (card #135)
    assert [q["name"] for q in faq] == visibili
    assert [q["acceptedAnswer"]["text"] for q in faq] == risposte


def test_link_a_google_play():
    assert "play.google.com/store/apps/details?id=it.pikobit.mentalload" in PAGE
    assert "apps.apple.com/it/app/mentalload/id6837226677" in PAGE


def test_niente_voti_download_frase_di_recupero_o_nessun_account():
    basso = _testo(_main()).lower()
    for vietato in ("frase di recupero", "download", "stelle", "recension", "nessun account"):
        assert vietato not in basso, vietato
