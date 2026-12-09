"""Card #104: app-pienogiusto.html è una pagina vera (a chi serve, passi, fonte, domande)."""
import html as htmllib
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "app-pienogiusto.html").read_text(encoding="utf-8")
NOME = "PienoGiusto di Pikobit"


def _main():
    return re.search(r"<main\b.*?</main>", PAGE, re.S).group(0)


def _testo(frammento):
    frammento = re.sub(r"<(script|style)\b.*?</\1>", " ", frammento, flags=re.S)
    return htmllib.unescape(re.sub(r"<[^>]+>", " ", frammento))


def test_almeno_600_parole_visibili_nel_corpo():
    parole = _testo(_main()).split()
    assert len(parole) >= 600, len(parole)


def test_nome_completo_nel_titolo_e_nel_primo_paragrafo():
    titolo = re.search(r"<title>(.*?)</title>", PAGE, re.S).group(1)
    assert NOME in titolo, titolo
    primo = re.search(r"<p\b[^>]*>(.*?)</p>", _main(), re.S).group(1)
    assert NOME in htmllib.unescape(primo), primo


def test_fonte_mimit_su_gov_it_e_non_e_del_governo():
    link = [urlparse(u) for u in re.findall(r'href="(https://[^"]+)"', _main())]
    assert any(u.hostname.endswith(".gov.it") and "mimit" in u.hostname for u in link), link
    # Scritta senza entità HTML: la card la cerca con grep.
    assert "non è un'app del governo" in _main()


def _faq_jsonld():
    for blocco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S):
        dati = json.loads(blocco)
        for nodo in dati.get("@graph", [dati]):
            if nodo.get("@type") == "FAQPage":
                return nodo
    raise AssertionError("manca il blocco FAQPage")


def test_cinque_domande_visibili_uguali_a_quelle_del_faqpage():
    sez = re.search(r'<section[^>]*id="domande-frequenti".*?</section>', PAGE, re.S).group(0)
    visibili = [" ".join(_testo(h).split()) for h in re.findall(r"<h3>(.*?)</h3>", sez, re.S)]
    risposte = [" ".join(_testo(p).split()) for p in re.findall(r"<p>(.*?)</p>", sez, re.S)]
    faq = _faq_jsonld()["mainEntity"]
    assert len(visibili) == 6  # 5 originali + «app italiana» (card #135)
    assert [q["name"] for q in faq] == visibili
    assert [q["acceptedAnswer"]["text"] for q in faq] == risposte


def test_c_e_il_confronto_con_osservaprezzi():
    assert "Osservaprezzi" in _testo(_main())


def test_link_solo_all_app_store():
    assert "apps.apple.com/it/app/pienogiusto/id6837226724" in PAGE
    assert "play.google.com" not in PAGE
    assert "github" not in PAGE.lower()
