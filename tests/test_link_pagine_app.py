"""Card #106: le 3 pagine app sono collegate dalle pagine forti."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGINE_FORTI = ["index.html", "modern-apps.html", "sviluppatore-app-monopoli.html"]
PAGINE_APP = ["app-mentalload.html", "app-pienogiusto.html", "app-crucidev.html"]


@pytest.mark.parametrize("pagina", PAGINE_FORTI)
@pytest.mark.parametrize("app", PAGINE_APP)
def test_pagina_forte_collega_pagina_app(pagina, app):
    html = (ROOT / pagina).read_text(encoding="utf-8")
    main = re.search(r"<main\b.*?</main>", html, re.S).group(0)
    assert re.search(rf'<a\s[^>]*href="{re.escape(app)}"', main), f"{pagina}: manca il link a {app}"
