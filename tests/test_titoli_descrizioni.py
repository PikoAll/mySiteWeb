"""Every published page has its own <title> (at most 60 characters) and its own
meta description (120-160 characters); home, works and contacts name a service
in the title (card #90). "Published" = what scripts/build_site.py puts online."""
import importlib.util
import re
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_site", ROOT / "scripts" / "build_site.py")
build_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_site)

PAGES = sorted(
    str(p.relative_to(ROOT)) for p in ROOT.rglob("*.html")
    if not build_site.excluded(p.relative_to(ROOT))
)
SERVICE_WORDS = re.compile(r"\b(app|siti web|sviluppo|web designer)\b", re.I)


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles, self.descriptions = [], []
        self._in_head = True
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "body":
            self._in_head = False
        elif tag == "title" and self._in_head:
            self._in_title = True
            self.titles.append("")
        elif tag == "meta" and (attrs.get("name") or "").lower() == "description":
            self.descriptions.append(" ".join((attrs.get("content") or "").split()))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.titles[-1] += data


def read(rel):
    head = Head()
    head.feed((ROOT / rel).read_text(encoding="utf-8"))
    return [" ".join(t.split()) for t in head.titles], head.descriptions


def duplicates(values):
    seen = defaultdict(list)
    for rel, value in values:
        seen[value.casefold()].append(rel)
    return [pages for pages in seen.values() if len(pages) > 1]


def test_every_published_page_is_checked():
    assert {"index.html", "lavori.html", "contact.html", "crucidev/privacy/index.html",
            "blog/index.html"} <= set(PAGES)
    assert len(PAGES) >= 75


@pytest.mark.parametrize("rel", PAGES)
def test_title_present_and_short(rel):
    titles, _ = read(rel)
    assert len(titles) == 1 and titles[0], f"{rel}: expected one non-empty <title>"
    assert len(titles[0]) <= 60, f"{len(titles[0])} characters: {titles[0]}"


@pytest.mark.parametrize("rel", PAGES)
def test_description_present_and_right_length(rel):
    _, descriptions = read(rel)
    assert len(descriptions) == 1, f"{rel}: expected one meta description"
    assert 120 <= len(descriptions[0]) <= 160, f"{len(descriptions[0])} characters: {descriptions[0]}"


def test_titles_are_unique():
    assert duplicates((rel, t) for rel in PAGES for t in read(rel)[0]) == []


def test_descriptions_are_unique():
    assert duplicates((rel, d) for rel in PAGES for d in read(rel)[1]) == []


@pytest.mark.parametrize("rel", ["index.html", "lavori.html", "contact.html"])
def test_main_page_title_names_a_service(rel):
    title = read(rel)[0][0]
    assert SERVICE_WORDS.search(title), title
