"""FAQPage JSON-LD of programmatore-bari.html and sviluppo-software-monopoli.html (card #136).

Each page must have a FAQPage with at least 4 questions, repeated identically
in the visible text. The Bari page carries the AI-style question about a
freelance developer in the province of Bari; its answer (and the new one on
the software page) may only name places already written in dove-lavoro.html
and must not add euro figures or years of experience.
"""
import html
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

PAGES = ["programmatore-bari.html", "sviluppo-software-monopoli.html"]

BARI_Q = r"sviluppatore software freelance.*provincia di Bari"
SOFTWARE_Q = r"software su misura.*piccola attivit"

# places that could slip into an answer; any of them must be in dove-lavoro.html
PLACES = [
    "Monopoli", "Bari", "Polignano a Mare", "Fasano", "Conversano",
    "Castellana Grotte", "Putignano", "Turi", "Casamassima", "Ostuni",
    "Brindisi", "Taranto", "Lecce", "Noci", "Alberobello", "Valle d'Itria",
    "Salento", "Puglia", "Foggia", "Barletta", "Andria", "Trani", "Molfetta",
    "Altamura", "Gravina", "Mola di Bari", "Rutigliano", "Gioia del Colle",
    "Locorotondo", "Martina Franca", "Cisternino",
]


def _faq(page):
    src = (ROOT / page).read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    for b in blocks:
        for node in json.loads(b).get("@graph", []):
            if node.get("@type") == "FAQPage":
                return src, node["mainEntity"]
    return src, []


def _norm(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _main_text(src):
    main = re.search(r"<main>(.*?)</main>", src, re.S).group(1)
    return _norm(re.sub(r"<[^>]+>", "", main))


def _new_answers():
    out = []
    for page, rx in (("programmatore-bari.html", BARI_Q), ("sviluppo-software-monopoli.html", SOFTWARE_Q)):
        _, qs = _faq(page)
        out += [q for q in qs if re.search(rx, q["name"], re.I)]
    return out


@pytest.mark.parametrize("page", PAGES)
def test_faqpage_has_at_least_four_questions(page):
    _, qs = _faq(page)
    assert len(qs) >= 4


@pytest.mark.parametrize("page", PAGES)
def test_every_jsonld_question_and_answer_is_visible(page):
    src, qs = _faq(page)
    text = _main_text(src)
    for q in qs:
        assert _norm(q["name"]) in text, q["name"]
        assert _norm(q["acceptedAnswer"]["text"]) in text, q["name"]


def test_bari_page_has_freelance_province_question():
    _, qs = _faq("programmatore-bari.html")
    hits = [q for q in qs if re.search(BARI_Q, q["name"], re.I)]
    assert len(hits) == 1
    assert "sviluppatore software freelance" in hits[0]["name"]
    assert "provincia di Bari" in hits[0]["name"]
    assert re.search(r"Giuseppe|Pikobit", hits[0]["acceptedAnswer"]["text"])


def test_software_page_has_small_business_question():
    _, qs = _faq("sviluppo-software-monopoli.html")
    assert len([q for q in qs if re.search(SOFTWARE_Q, q["name"], re.I)]) == 1


def test_places_in_new_answers_are_written_in_dove_lavoro():
    dove = _main_text((ROOT / "dove-lavoro.html").read_text(encoding="utf-8"))
    answers = _new_answers()
    assert len(answers) == 2
    for q in answers:
        ans = q["acceptedAnswer"]["text"]
        for place in PLACES:
            if re.search(r"\b" + re.escape(place) + r"\b", ans):
                assert place in dove, f"{place} non è in dove-lavoro.html"


def test_new_answers_have_no_euro_or_years_of_experience():
    for q in _new_answers():
        ans = q["acceptedAnswer"]["text"]
        assert not re.search(r"€|euro", ans, re.I)
        assert not re.search(r"\d+\s*anni|anni di", ans, re.I)
        assert not re.search(r"\d", ans)


@pytest.mark.parametrize("page", PAGES)
def test_new_answer_links_contact_page(page):
    src, qs = _faq(page)
    rx = BARI_Q if page == "programmatore-bari.html" else SOFTWARE_Q
    q = next(q for q in qs if re.search(rx, q["name"], re.I))
    m = re.search(
        r"<h3>\s*" + re.escape(html.escape(q["name"], quote=False)) + r"\s*</h3>\s*<p>(.*?)</p>",
        src,
        re.S,
    )
    assert m, "domanda visibile non trovata"
    assert 'href="contact.html"' in m.group(1)
