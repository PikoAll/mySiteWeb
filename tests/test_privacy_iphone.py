"""Le pagine privacy di MentalLoad e PienoGiusto hanno la sezione «Su iPhone»."""

import re
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGINE = {
    "mentalload": "Nessun tracciamento",
    "pienogiusto": "solo quando chiedi un percorso",
}


def _leggi(app):
    return (ROOT / app / "privacy" / "index.html").read_text(encoding="utf-8")


def _sezione_iphone(html):
    return _sezione(html, "Su iPhone")


def _sezione(html, titolo):
    m = re.search(rf"<h2>{titolo}</h2>\s*<div class=\"article-body\">(.*?)</div>", html, re.S)
    assert m, f"manca <h2>{titolo}</h2> seguito dal testo"
    return m.group(1)


def _voci(html, titolo):
    """Le voci dell'elenco di una sezione, scritte come in privacy.md di MentalLoad."""
    voci = []
    for voce in re.findall(r"<li>(.*?)</li>", _sezione(html, titolo), re.S):
        voce = re.sub(r"</?strong>", "**", voce)
        voce = re.sub(r"</?code>", "`", voce)
        voci.append(unescape(re.sub(r"<[^>]+>", "", voce)))
    return voci


def test_frase_chiave_nella_sezione_iphone():
    for app, frase in PAGINE.items():
        assert frase in _sezione_iphone(_leggi(app)), app


DATE = {
    "mentalload": ("2026-11-30", "30 novembre 2026"),
    "pienogiusto": ("2026-11-20", "20 novembre 2026"),
}


def test_json_ld_android_ios_e_data():
    for app in PAGINE:
        html = _leggi(app)
        iso, esteso = DATE[app]
        assert '"operatingSystem": "Android, iOS"' in html, app
        assert f'"dateModified": "{iso}"' in html, app
        assert f"<strong>Ultimo aggiornamento:</strong> {esteso}" in html, app


# Testo di docs/rilascio/store/privacy.md di MentalLoad dopo PikoAll/MentalLoad#173.
MENTALLOAD = {
    "In breve": [
        "Non serve un account e non c'è nessun login.",
        "L'app **non raccoglie e non condivide dati personali**: non abbiamo nessun server nostro e non ci sono strumenti di analisi, di segnalazione dei crash o di pubblicità. La versione Android per lo store non ha il permesso di accesso a Internet.",
        "Non c'è pubblicità.",
        "I tuoi dati stanno sul tuo telefono, cifrati. Una **copia cifrata**, accesa da sola, va nel tuo cloud (backup di Google o iCloud privato): lo sviluppatore non la vede mai. I dettagli sono in «Backup e condivisione».",
    ],
    "Cosa salva l&#x27;app sul telefono": [
        "Il database con aree, scadenze, spese e avvisi è un file locale **cifrato**. La chiave è custodita nel portachiavi del sistema Android.",
        "Le foto e i PDF dei documenti finiscono in un archivio **cifrato** dell'app. Non vengono salvati nella galleria del telefono.",
        "La frase di recupero, che apre la copia automatica, è custodita nel portachiavi del sistema; su Android anche in un file nella cartella privata dell'app, per poterla ritrovare dopo una reinstallazione.",
        "Se attivi il blocco app, l'app salva un PIN in forma protetta (non il PIN in chiaro). L'impronta o il volto restano gestiti da Android: l'app non li vede.",
    ],
    "Backup e condivisione": [
        "Il backup è un file `.mentalload` che crei tu, cifrato con la password che scegli: senza password non si apre. Dove lo salvi lo decidi tu.",
        "**Copia automatica**: è accesa da sola. L'app prepara una copia cifrata dei tuoi dati, che va nel tuo cloud con il tuo account. Non c'è nessun server nostro e lo sviluppatore non la vede mai.",
        "**Android**: la copia va nel backup di Google. La frase che la apre viaggia con la copia solo se il backup è cifrato con il blocco schermo del telefono (Android 9 e successivi): così Google non può leggerla. Nel passaggio diretto da un telefono a un altro viaggiano sia la copia sia la frase. Il backup lo fa Android, di solito circa una volta al giorno, con il suo limite di 25 MB; l'app non ha il permesso di accesso a Internet. Se il backup di Google è spento, la copia non va nel cloud.",
        "**iPhone**: la copia va nel tuo iCloud privato, cifrata. Serve iCloud attivo sul telefono.",
        "**La frase di recupero è solo di riserva**: non devi ricordarla per usare l'app. Serve se l'app te la chiede per riaprire la copia, per esempio su un Android senza blocco schermo.",
        "Quando condividi un documento, usi il foglio di condivisione di Android e scegli tu a chi mandarlo.",
    ],
    "Su iPhone": [
        "Database e documenti stanno sull'iPhone, cifrati. Non c'è nessun server nostro.",
        "La copia automatica è accesa da sola e va nel tuo iCloud privato, cifrata: lo spazio è quello del tuo account Apple e lo sviluppatore non la vede mai. La gestisci dalle impostazioni di iCloud sul telefono. Senza iCloud attivo la copia non va nel cloud.",
        "La frase di recupero è solo di riserva: serve se l'app te la chiede per riaprire la copia.",
        "Su iPhone non c'è nessun controllo periodico in background: gli avvisi si aggiornano quando apri l'app.",
        "Nessun account: l'app non ne chiede e non c'è nessun login.",
        "Nessun tracciamento: nessuna pubblicità, nessuno strumento di analisi o di segnalazione dei crash.",
    ],
    "Come cancellare i dati": [
        "**Dal telefono**: su Android, Impostazioni → App → MentalLoad → Spazio di archiviazione → Cancella dati, oppure disinstalla l'app; su iPhone, elimina l'app.",
        "**Dal cloud**: la copia automatica nel backup di Google o in iCloud non sparisce con la disinstallazione, e reinstallando l'app può tornare. La cancelli dalle impostazioni del backup del tuo account Google o di iCloud.",
        "Eventuali file di backup che hai creato restano dove li hai salvati: cancellali tu.",
    ],
}


def test_mentalload_stesso_testo_della_privacy_dell_app():
    html = _leggi("mentalload")
    for titolo, voci in MENTALLOAD.items():
        assert _voci(html, titolo) == voci, titolo


def test_mentalload_non_promette_piu_che_tutto_resta_sul_telefono():
    html = _leggi("mentalload")
    for superata in ("parte spenta", "nessun dato inviato", "nessun invio", "resta sul telefono",
                     "resta sul tuo telefono", "restano sul telefono"):
        assert superata not in html.lower(), superata
    assert "tutto resta cifrato" not in html
