"""Spolecne cesty a docasne soubory testu."""

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
# Pri primem spusteni testu je na ceste Pythonu jen tests/. Nastroje nacitame stejne jako cz-tax.
sys.path.insert(0, str(ROOT / "tools"))


def temporary_directory(test):
    directory = tempfile.TemporaryDirectory()
    test.addCleanup(directory.cleanup)
    return Path(directory.name)
