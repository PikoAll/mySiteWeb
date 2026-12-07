"""In una copia pulita del repo (tests/e2e/node_modules non è versionata) pytest,
primo passo del comando di controllo, installa le dipendenze degli e2e."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
DEPS = json.loads((TESTS / "e2e" / "package.json").read_text())["devDependencies"]


@pytest.mark.parametrize("installed, expected", [
    ([], ["ci in e2e"]),
    (list(DEPS)[:1], ["ci in e2e"]),
    (list(DEPS), []),
], ids=["copia pulita", "installazione a metà", "già installate"])
def test_pytest_installa_le_dipendenze_e2e_mancanti(tmp_path, installed, expected):
    tests = tmp_path / "tests"
    (tests / "e2e").mkdir(parents=True)
    shutil.copy(TESTS / "e2e" / "package.json", tests / "e2e")
    if (TESTS / "conftest.py").exists():
        shutil.copy(TESTS / "conftest.py", tests)
    for name in installed:
        (tests / "e2e" / "node_modules" / name).mkdir(parents=True)
        (tests / "e2e" / "node_modules" / name / "package.json").write_text("{}")
    (tests / "test_vuoto.py").write_text("def test_vuoto():\n    pass\n")

    log = tmp_path / "npm.log"
    npm = tmp_path / "bin" / "npm"
    npm.parent.mkdir()
    npm.write_text(f'#!/bin/sh\necho "$* in $(basename "$PWD")" >> "{log}"\n')
    npm.chmod(0o755)
    env = {**os.environ, "PATH": f"{npm.parent}{os.pathsep}{os.environ['PATH']}"}

    subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"],
                   cwd=tmp_path, env=env, check=True)

    assert (log.read_text().splitlines() if log.exists() else []) == expected
