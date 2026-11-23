"""Le azioni GitHub dei workflow devono essere almeno all'ultima versione principale."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = [ROOT / ".github/workflows/ci.yml", ROOT / ".github/workflows/static.yml"]

MINIME = {
    "actions/checkout": 7,
    "actions/setup-python": 7,
    "actions/setup-node": 7,
    "actions/configure-pages": 6,
    "actions/upload-pages-artifact": 5,
}


# xfail finché i workflow non possono essere aggiornati (card #71, .github/workflows/ è intoccabile dal motore).
@pytest.mark.xfail(reason="workflow ancora alle versioni vecchie (card #71)", strict=False)
def test_azioni_alla_versione_principale_minima():
    trovate = 0
    for wf in WORKFLOWS:
        for nome, ver in re.findall(r"uses:\s*(actions/[\w.-]+)@v(\d+)", wf.read_text()):
            if nome in MINIME:
                trovate += 1
                assert int(ver) >= MINIME[nome], f"{wf.name}: {nome}@v{ver} < v{MINIME[nome]}"
    assert trovate == 8
