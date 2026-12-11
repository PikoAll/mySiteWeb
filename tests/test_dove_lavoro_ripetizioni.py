"""dove-lavoro.html: il corpo (main) collega le pagine delle ripetizioni."""
import re
from html.parser import HTMLParser
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "dove-lavoro.html"

EXPECTED = {
    "https://lezioni.pikobit.it/ripetizioni-monopoli": "ripetizioni a Monopoli",
    "https://lezioni.pikobit.it/ripetizioni-matematica-monopoli": "ripetizioni di matematica",
    "https://lezioni.pikobit.it/palestra/": "palestra di esercizi gratuita",
}


class MainLinks(HTMLParser):
    """Raccoglie (href, testo) dei link nel main, fuori da nav e footer."""

    def __init__(self):
        super().__init__()
        self.in_main = 0
        self.skip = 0
        self.href = None
        self.text = ""
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main += 1
        elif self.in_main and tag in ("nav", "footer"):
            self.skip += 1
        elif tag == "a" and self.in_main and not self.skip:
            self.href = dict(attrs).get("href")
            self.text = ""

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main -= 1
        elif self.in_main and tag in ("nav", "footer"):
            self.skip -= 1
        elif tag == "a" and self.href is not None:
            self.links.append((self.href, re.sub(r"\s+", " ", self.text).strip()))
            self.href = None

    def handle_data(self, data):
        if self.href is not None:
            self.text += data


def test_main_links_to_lezioni_pages_with_exact_text():
    parser = MainLinks()
    parser.feed(PAGE.read_text(encoding="utf-8"))
    assert EXPECTED.items() <= dict(parser.links).items()
