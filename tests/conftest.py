"""tests/e2e/node_modules non è versionata: in una copia pulita del repo va
installata prima di `npx playwright test`, e pytest è il primo dei controlli."""
import json
import subprocess
from pathlib import Path

E2E = Path(__file__).resolve().parent / "e2e"


def pytest_sessionstart(session):
    deps = json.loads((E2E / "package.json").read_text())["devDependencies"]
    if not all((E2E / "node_modules" / name / "package.json").is_file() for name in deps):
        subprocess.run(["npm", "ci"], cwd=E2E, check=True)
