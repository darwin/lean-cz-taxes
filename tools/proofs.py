"""Vybere z katalogu Leanu vety pro doklad, bez usuzovani z nazvu jednotlivych vet."""

import re

from model_cli import MODEL, ROOT

TITLE = "Věty k použitým pravidlům"
SCOPE = {
    "CzLaw": ("cistyModel", "jen čistý model"),
    "CzViews": ("vyklad", "vlastnost výkladu před korekcemi"),
    "CzFixes": ("korekce", "vlastnost formulářové korekce"),
    # Prehled pro pojistovnu doklad nema, vety o nem proto rocni doklad nevypisuje.
    "CzForms": ("formular", "shoda řádků formuláře se zákonem"),
    "CzTax": ("vyber", "výběr z vypočtených nabídek"),
}
KIND = {"obecna": "obecná věta", "priklad": "konkrétní příklad"}


def attach(doc, catalogue):
    """Pravidla jsou spolecna pro vsechny sloupce, vcetne firem v propojenem planu."""
    rows = doc.get("doklady", doc["varianty"])
    questions = {v["otazka"] for row in rows for v in row.get("pouziteVyklady", [])}
    corrected = any(row["korekce"] for row in rows)
    layers = []
    if corrected:
        layers.append("CzFixes.Formulare.Zdp.Dpfo.")
    if "derivatives.grouping" in questions:
        layers.append("CzViews.Zdp.Dpfo.Derivatives.")
    if "derivatives.contracts" in questions:
        layers.append("CzViews.Zdp.Dpfo.Contracts.")
    if "foreignCredit.rounding" in questions:
        layers.append("CzViews.Zdp.Dpfo.ForeignCredit.")
    if doc.get("rozhodnuti"):
        layers.append("CzTax.Linked.Decision.")

    active = tuple(layers)
    index = {name: [] for name in sorted(doc["pravidla"])}
    entries = {}
    for name, info in sorted(catalogue.items()):
        info = dict(info)
        # Veta o cislech vyhlasenych let se na odhad nevztahuje. Priznak slouzi jen k tomuto vyberu.
        if info.pop("jenVyhlaseneRoky") and doc.get("odhad"):
            continue
        lib = info["knihovna"]
        rules = [key for key in info["deklarace"] if key in index]
        if lib == "CzLaw" and not rules:
            continue
        if lib != "CzLaw" and not name.startswith(active):
            continue
        for key in rules:
            index[key].append(name)
        # Priklad muze pouzivat jine parametry nez posuzovany rok.
        years = [r for r in info["deklarace"] if re.search(r"\.p[0-9]{4}$", r)]
        entries[name] = dict(info, deklarace=rules, rozsah=SCOPE[lib][0], parametryRoku=years)

    scope = dict(vstup="Čtení a převod vstupu v CzTax nemají vlastní důkaz.",
                 pravidla="Věty CzLaw platí jen pro čistý výpočet a za předpokladů svého výroku.",
                 vysledek="Žádná z uvedených vět sama nepotvrzuje výsledek konkrétní varianty.")
    if corrected:
        scope["korekce"] = ("Po korekcích nelze převzít důkaz čistého výsledku. "
                            "CzFixes dokládá jen uvedené vlastnosti úprav a jednotlivé příklady.")
    if questions:
        scope["vyklad"] = "Věty CzViews popisují důsledky zvoleného výkladu. Jeho právní správnost z nich neplyne."
    if doc.get("odhad"):
        scope["odhad"] = ("U odhadu věty popisují výpočet podle převzatých pravidel a zadaných mezd. "
                          "O zákoně platném v odhadovaném roce nic neříkají.")
    if doc.get("rozhodnuti"):
        scope["vyber"] = "Věta CzTax o výběru předpokládá už vypočtené nabídky."
    doc.update(vety=entries, vetyKPravidlum=index, rozsahDukazu=scope)
    return doc


def lines(*docs):
    """Spolecny vypis pro text a obe podoby zpravy. Kazdou vetu ukazeme jednou."""
    for line in dict.fromkeys(line for doc in docs for line in doc["rozsahDukazu"].values()):
        yield line
    entries, references, rules = {}, {}, set()
    for doc in docs:
        rules.update(doc["vetyKPravidlum"])
        for name, info in doc["vety"].items():
            entries[name] = info
            references.setdefault(name, set()).update(info["deklarace"])
    directory = MODEL.relative_to(ROOT)
    for name, info in sorted(entries.items()):
        place = f"{directory / info['soubor']}:{info['radek']}:{info['sloupec']}"
        scope = SCOPE[info["knihovna"]][1]
        refs = sorted(references[name])
        years = sorted(set(info["parametryRoku"]) - references[name])
        related = ", ".join(refs) if refs else "vlastnost vrstvy bez přímé vazby na použitá pravidla"
        if years:
            related += " · parametry " + ", ".join(years)
        yield f"{name} · {place} · {KIND[info['druh']]} · {scope} · {related}"
    unmatched = rules.difference(*references.values())
    if unmatched:
        yield "Bez přímé vazby na veřejnou větu z použitých vrstev · " + ", ".join(sorted(unmatched))


def appendix(*docs, term=None):
    if not docs:
        return ""
    items = [TITLE, *lines(*docs)]
    return "\n\n" + "\n".join(term.line(line) if term else line for line in items)
