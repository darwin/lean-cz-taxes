"""Publikace overene davky do adresare vyhrazeneho generovanym souborum."""

from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory

MANIFEST = Path(__file__).resolve().parents[1] / "sources" / "manifest.json"


@contextmanager
def output_directory(target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "new"
        previous = Path(temp) / "previous"
        stage.mkdir()
        yield stage
        if target.exists():
            target.rename(previous)
        try:
            stage.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise


def manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def write_manifest(batch):
    MANIFEST.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def version_key(entry):
    _, _, _, collection, year, number, version, _ = entry["eli"].split("/")
    return f"{collection}/{year}/{number}", version


def period_versions(dates, period):
    """Zneni ucinna v obdobi: posledni zneni k jeho pocatku a vsechna dalsi do jeho konce."""
    dates = sorted(dates)
    return ([d for d in dates if d <= period["from"]][-1:]
            + [d for d in dates if period["from"] < d <= period["through"]])


def version_dates(batch):
    """Pocatky ucinnosti vsech ulozenych zneni podle predpisu (`sb-1992-586`)."""
    dates = {}
    for entry in batch["versions"]:
        dates.setdefault(version_key(entry)[0].replace("/", "-"), []).append(entry["effective"])
    return dates


def act_versions(batch):
    """Pro kazdy predpis (`sb-1992-586`) a rok modelu zneni, ktera v nem platila."""
    dates, found = version_dates(batch), {}
    for year, period in batch["periods"].items():
        for act in (a.replace("/", "-") for a in period["acts"]):
            found.setdefault(act, {})[int(year)] = period_versions(dates.get(act, []), period)
    return found
