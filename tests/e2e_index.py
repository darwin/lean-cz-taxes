#!/usr/bin/env python3
"""Prehled poslednich pokusu podle cisla zkousky a profilu. Bez volani agentu."""

import argparse
from datetime import date
import json
import re

from fixtures import ROOT

E2E = ROOT / "tests/e2e"
VISITS = ("prvni", "druha")
CRITERIA = ("doptani", "vypocet", "vysvetleni", "ulozeni", "predani", "historie")
RATINGS = {"ano": "splněno", "nezjisteno": "neověřeno", "vyhrada": "výhrada", "ne": "nesplněno"}
HISTORICAL = {"souhrn": "souhrn", "rizena": "řízená"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rating(record):
    if record["druh"] in HISTORICAL:
        if record["hodnoceni"] is not None:
            raise ValueError("Souhrny a řízené zkoušky nehodnotíme jako nezávislé rozhovory.")
        return HISTORICAL[record["druh"]]
    scores = record["hodnoceni"]
    if record["druh"] != "rozhovor" or set(scores) != set(CRITERIA) or not set(scores.values()) <= RATINGS.keys():
        raise ValueError("Chybí druh zkoušky nebo hodnocení všech šesti kritérií.")
    return next(RATINGS[key] for key in reversed(RATINGS) if key in scores.values())


def settings(visit):
    agent, version, model, effort = (visit[k] or "neznámé" for k in ("agent", "verze", "model", "effort"))
    return f"{agent} {version} · `{model}` · `{effort}`"


def description(record):
    visits = record["navstevy"]
    if len(visits) not in (1, 2):
        raise ValueError("Očekáváme jednu nebo dvě návštěvy.")
    if len(visits) == 1 and (record["hodnoceni"] or {}).get("predani") == "ano":
        raise ValueError("Předání vyžaduje dvě návštěvy.")
    actual = [settings(visit) for visit in visits]
    if len(actual) == 1:
        return "jen první návštěva · " + actual[0]
    return actual[0] if actual[0] == actual[1] else " → ".join(actual)


def directories(path):
    return sorted(p for p in path.iterdir() if p.is_dir() and not p.name.startswith("."))


def render(root=E2E):
    profiles = read_json(root / "profily.json")
    cards = {}
    for card in sorted((root / "zadani").glob("*.md")):
        title = card.read_text(encoding="utf-8").splitlines()[0]
        if not re.fullmatch(r"[0-9]{2}", card.stem) or not title.startswith(f"# {card.stem} · "):
            raise ValueError(f"{card}: nesouhlasí číslo a nadpis")
        cards[card.stem] = title[2:]

    rows, legend = {}, {}
    for case in directories(root / "vysledky"):
        if case.name not in cards:
            raise ValueError(f"{case}: chybí zadání")
        for folder in directories(case):
            if folder.name not in profiles:
                raise ValueError(f"{folder}: neznámý profil")
            record = read_json(folder / "beh.json")
            day = date.fromisoformat(record["datum"])
            revision = record["revize"]
            if revision is not None and not re.fullmatch("[a-f0-9]{7,40}", revision):
                raise ValueError(f"{folder}: neplatná revize")
            agent = description(record)
            revision = f"`{revision[:7]}`" if revision else "neznámá"
            label = (folder.name, day, revision, agent)
            number = legend.setdefault(label, len(legend) + 1)
            path = folder.relative_to(root).as_posix()
            rows[case.name, folder.name] = f"[{rating(record)} · {number}]({path}/rozhovor.md)"

    lines = [
        "# E2E zkoušky s agenty", "",
        "Při první návštěvě si agent vyžádá podklady a uloží plán. Při druhé ho převezme nový agent bez historie",
        "rozhovoru. Dokáže navázat a zachovat původní výsledek? Všechny údaje jsou smyšlené.", "",
        "[Jak zkoušet a hodnotit](postup.md) · [Profily](profily.json) · "
        "[Plány pro vlastní výpočty](../../examples/navstevy/README.md)", "",
        "## Zkoušky", "",
        "Název otevře zadání bez výsledků. Ve sloupcích profilů najdete poslední pokus včetně případného neúspěchu.",
        "Číslo za výsledkem označuje řádek v tabulce [nastavení běhu](#nastavení-běhu). Pomlčka znamená, že záznam chybí.",
        "Starší souhrny a řízená zkouška v jediné relaci nemají hodnocení.", "",
        "| Zkouška | " + " | ".join(f"`{name}`" for name in profiles) + " |",
        "| --- |" + " --- |" * len(profiles),
    ]
    for number, title in cards.items():
        cells = [rows.get((number, name), "—") for name in profiles]
        lines.append(f"| [{title}](zadani/{number}.md) | " + " | ".join(cells) + " |")
    lines += ["", "## Nastavení běhu", "",
              "Srovnávejte pokusy se stejnou revizí, zadáním a postupem. Pokud se návštěvy lišily, šipka ukazuje",
              "změnu od první ke druhé. Uvedené nastavení pochází z relací zkoušených agentů.", "",
              "| Č. | Profil | Datum | Revize | Agent a verze · model · úsilí |",
              "| --- | --- | --- | --- | --- |"]
    for (profile, day, revision, agent), number in legend.items():
        lines.append(f"| {number} | `{profile}` | {day} | {revision} | {agent} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Obnoví tests/e2e/README.md.")
    args = parser.parse_args()
    if args.write:
        (E2E / "README.md").write_text(render(), encoding="utf-8")
    else:
        print(render(), end="")
