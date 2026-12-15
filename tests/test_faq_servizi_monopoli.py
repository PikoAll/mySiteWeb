"""FAQPage JSON-LD of the three Monopoli service pages (card #134).

Each page must have a FAQPage with at least 4 questions, repeated identically
in the visible text; one question uses the words of the AI question for that
page, and its answer names Giuseppe or Pikobit and links the contact page.
"""
import html
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# page -> regex the AI-style question must match
AI_QUESTION = {
    "realizzazione-siti-web-monopoli.html": r"quanto costa un sito web professionale per un negozio a Monopoli",
    "sviluppatore-app-monopoli.html": r"app o un gestionale su misura per una piccola attivit. a Monopoli",
    "gestionali-monopoli.html": r"siti web su misura a Monopoli",
}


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


@pytest.mark.parametrize("page", AI_QUESTION)
def test_faqpage_has_at_least_four_questions(page):
    _, qs = _faq(page)
    assert len(qs) >= 4


@pytest.mark.parametrize("page", AI_QUESTION)
def test_every_jsonld_question_and_answer_is_visible(page):
    src, qs = _faq(page)
    text = _main_text(src)
    for q in qs:
        assert _norm(q["name"]) in text, q["name"]
        assert _norm(q["acceptedAnswer"]["text"]) in text, q["name"]


@pytest.mark.parametrize("page", AI_QUESTION)
def test_ai_question_is_on_the_right_page(page):
    _, qs = _faq(page)
    hits = [q for q in qs if re.search(AI_QUESTION[page], q["name"], re.I)]
    assert len(hits) == 1
    assert re.search(r"piccola attivit|negozio", hits[0]["name"], re.I)
    ans = hits[0]["acceptedAnswer"]["text"]
    assert re.search(r"Giuseppe|Pikobit", ans)
    assert "Monopoli" in ans
    # the other two pages must not carry this page's question
    others = [p for p in AI_QUESTION if p != page]
    for o in others:
        _, oqs = _faq(o)
        assert not any(re.search(AI_QUESTION[page], q["name"], re.I) for q in oqs)


@pytest.mark.parametrize("page", AI_QUESTION)
def test_ai_answer_links_contact_page_in_visible_html(page):
    src, qs = _faq(page)
    q = next(q for q in qs if re.search(AI_QUESTION[page], q["name"], re.I))
    m = re.search(
        r"<h3>\s*" + re.escape(html.escape(q["name"], quote=False)) + r"\s*</h3>\s*<p>(.*?)</p>",
        src,
        re.S,
    )
    assert m, "domanda visibile non trovata"
    assert 'href="contact.html"' in m.group(1)


COST_QUESTION = {
    "realizzazione-siti-web-monopoli.html": r"Quanto costa un sito web professionale per un negozio a Monopoli",
    "programmatore-monopoli.html": r"Quanto costa un sito web o un gestionale su misura",
}


def _cost(page):
    src, qs = _faq(page)
    q = next(q for q in qs if re.search(COST_QUESTION[page], q["name"], re.I))
    return src, q


@pytest.mark.parametrize("page", COST_QUESTION)
def test_only_the_cost_answer_has_euro_figures(page):
    _, qs = _faq(page)
    for q in qs:
        has_euro = re.search(r"€|euro", q["acceptedAnswer"]["text"], re.I)
        if re.search(COST_QUESTION[page], q["name"], re.I):
            assert has_euro
        elif page in AI_QUESTION:
            assert not has_euro


@pytest.mark.parametrize("page", COST_QUESTION)
def test_cost_answer_starts_with_real_price_in_json_and_visible(page):
    src, q = _cost(page)
    ans = q["acceptedAnswer"]["text"]
    assert "390 €" in ans
    assert ans.index("390 €") < 120
    assert "il preventivo è gratuito" in ans
    assert "10-15 €" in ans  # the only other figure: domain, as on sito-e-scheda-google-390
    m = re.search(
        r"<h3>\s*" + re.escape(html.escape(q["name"], quote=False)) + r"\s*</h3>\s*<p>(.*?)</p>",
        src,
        re.S,
    )
    assert m
    visible = _norm(re.sub(r"<[^>]+>", "", m.group(1)))
    assert "390 €" in visible
    assert visible == _norm(ans)
    assert 'href="sito-e-scheda-google-390.html"' in m.group(1)
    assert 'href="contact.html"' in m.group(1)


def test_cost_answers_identical_on_both_pages():
    answers = [_cost(p)[1]["acceptedAnswer"]["text"] for p in COST_QUESTION]
    assert answers[0] == answers[1]
