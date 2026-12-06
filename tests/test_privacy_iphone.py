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
    return _sezione(html, "(?:Su )?iPhone")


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
    "mentalload": ("2026-12-06", "6 dicembre 2026"),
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
    'In breve': [
        "L'account è **facoltativo**: serve solo per la copia sul cloud. Senza account l'app funziona tutta sul telefono.",
        'Se crei un account, escono dal telefono solo due cose: la tua **email** e una **copia cifrata** dei tuoi dati.',
        'La copia è cifrata con la frase di recupero: **Pikobit non può leggerla**.',
        'Non ci sono strumenti di analisi, di segnalazione dei crash o di pubblicità. Non vendiamo e non condividiamo dati.',
    ],
    'Google Firebase': [
        '**Firebase Authentication**: conserva la tua email e la password (in forma protetta, la gestisce Google).',
        "**Cloud Firestore**: conserva la copia cifrata. I server sono nell'Unione Europea (regione `eur3`).",
        'I dati viaggiano cifrati (HTTPS).',
    ],
    'Cosa si salva': [
        "**Email** dell'account.",
        '**Copia cifrata**: un file cifrato con la frase di recupero, spezzato in pezzi, più la frase stessa chiusa con una chiave presa dalla tua password. Dentro ci sono aree, scadenze, spese e documenti, ma senza la frase nessuno li può leggere, nemmeno noi.',
        'Niente altro: nessuna posizione, nessun contatto, nessun identificatore pubblicitario.',
    ],
    'Cosa salva l&#x27;app sul telefono': [
        'Il database con aree, scadenze, spese e avvisi è un file locale **cifrato**. La chiave è custodita nel portachiavi del sistema.',
        "Le foto e i PDF dei documenti finiscono in un archivio **cifrato** dell'app. Non vengono salvati nella galleria del telefono.",
        "La frase di recupero è custodita nel portachiavi del sistema; su Android anche in un file nella cartella privata dell'app, per poterla ritrovare dopo una reinstallazione.",
        "Se attivi il blocco app, l'app salva un PIN in forma protetta (non il PIN in chiaro). L'impronta o il volto restano gestiti dal sistema: l'app non li vede.",
    ],
    'Permessi': [
        "**Internet**: parlare con Firebase, solo per l'account e la copia sul cloud.",
        '**Notifiche**: mostrare gli avvisi e il riepilogo. Li programma il telefono, nessun server li invia.',
        "**Riavvio del telefono**: rimettere in programma gli avvisi dopo l'accensione.",
        "**Biometria**: sbloccare l'app con impronta o volto. Solo se attivi il blocco app.",
        "**Fotocamera e file**: l'app non chiede questi permessi. Quando aggiungi un documento si apre la fotocamera o il selettore di file del sistema, e scegli tu cosa dare all'app.",
    ],
    'Backup e condivisione': [
        'Il backup manuale è un file `.mentalload` che crei tu, cifrato con la password che scegli. Dove lo salvi lo decidi tu.',
        "**Copia sul cloud**: con l'account, la copia cifrata va su Firebase (vedi sopra) e Pikobit non può leggerla. La frase di recupero serve se l'app te la chiede per riaprirla, per esempio dopo aver cambiato la password.",
        '**Android**: il backup di Google può conservare anche la copia cifrata; la frase viaggia solo se il backup è cifrato con il blocco schermo (Android 9 e successivi).',
        '**iPhone**: la copia va anche nel tuo iCloud, cifrata.',
        'Quando condividi un documento, usi il foglio di condivisione del sistema e scegli tu a chi mandarlo.',
    ],
    'Come chiedere la cancellazione': [
        "**Nell'app**: Altro → Copia di sicurezza → «Elimina account e copia sul cloud». Cancella la copia su Firestore (`users/{uid}`) e l'account su Firebase Authentication.",
        "**Per email**: scrivi a piko.bit.00@gmail.com dall'indirizzo dell'account; cancelliamo account e copia.",
        "**Dal telefono**: su Android, Impostazioni → App → MentalLoad → Spazio di archiviazione → Cancella dati, oppure disinstalla; su iPhone, elimina l'app.",
        'Le copie nel backup di Google o in iCloud si cancellano dalle impostazioni di quei servizi. I file di backup che hai creato restano dove li hai salvati: cancellali tu.',
    ],
    'iPhone': [
        "Database e documenti stanno sull'iPhone, cifrati.",
        "La copia cifrata va nel tuo iCloud e, se crei un account, anche su Firebase. La frase di recupero è solo di riserva: serve se l'app te la chiede.",
        'Nessun tracciamento: nessuna pubblicità, nessuno strumento di analisi o di segnalazione dei crash.',
        "Su iPhone non c'è nessun controllo periodico in background: gli avvisi si aggiornano quando apri l'app.",
    ],
}


def test_mentalload_stesso_testo_della_privacy_dell_app():
    html = _leggi("mentalload")
    for titolo, voci in MENTALLOAD.items():
        assert _voci(html, titolo) == voci, titolo


def test_mentalload_nomina_firebase_e_non_ha_le_promesse_superate():
    html = _leggi("mentalload")
    assert re.search("firebase", html, re.I)
    assert not re.search("nessun server nostro|Non serve un account|iCloud privato", html, re.I)


def test_mentalload_dice_come_cancellare_account_e_copia():
    voci = " ".join(_voci(_leggi("mentalload"), "Come chiedere la cancellazione"))
    assert "Elimina account e copia sul cloud" in voci
    assert "piko.bit.00@gmail.com" in voci


def test_mentalload_non_promette_piu_che_tutto_resta_sul_telefono():
    html = _leggi("mentalload")
    for superata in ("parte spenta", "nessun dato inviato", "nessun invio", "resta sul telefono",
                     "resta sul tuo telefono", "restano sul telefono"):
        assert superata not in html.lower(), superata
    assert "tutto resta cifrato" not in html
