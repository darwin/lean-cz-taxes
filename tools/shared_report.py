"""Vyber ke konzultaci. Z dokladu prebirame jen pojmenovane castky. Zpravu ani jeji skryta data nekopirujeme."""

from dataclasses import dataclass
from decimal import Decimal
import re

import linked
import review
from doctor import project_version
from model_cli import require_model, run_model
from presentation import LABELS, display, paid_cash, signed
from report_components import asset, brand, escape, model_identity
from terminal import safe

PRIVACY = "Obsahuje částky a názvy vybraných variant. Před předáním zkontrolujte, komu je chcete ukázat."
SCOPE = "Výpočet vychází ze zadaných údajů. Správnost podkladů a nároky je třeba ověřit zvlášť."
KINDS = {"osoba": "Osoba", "domacnost": "Domácnost", "firma": "Firma", "sverenskyFond": "Svěřenský fond"}
# U uzsi otazky neukazujeme cele hospodareni. Vedle vysledku lze uvest jen tyto polozky.
LEVIES = ("danPoBonusu", "danDppMimoPriznani", "danMzdyMimoPriznani", "zdravotni", "duchodove",
          "obzp", "socialniZamestnance", "zdravotniZamestnance")
COMPONENTS = {
    "tok": (*LEVIES, "odvody", "vyplaty"),
    "odvody": LEVIES,
    "dan-celkem": ("danPoBonusu", "danDppMimoPriznani", "danMzdyMimoPriznani"),
    "doplatek": ("danPoBonusu",),
    "vysledek": ("dan",),
}
NAMES = {**LABELS, "vyplaty": "přijato po srážkách", "dan": "daň firmy"}
# Zpravy kontroly mohou obsahovat jmena, ID, cesty k polim i text ze zadani.
REASONS = {
    "vstup.odhad": "Některé zadané údaje jsou odhady.",
    "rok.odhad": "Výpočet používá odhad parametrů roku.",
    "pravidla.odhad": "Výpočet používá odhad parametrů roku.",
    "pausalni.nesplneno": "Podmínky paušální daně nejsou splněné, výsledek je zdaněný běžně.",
    "pausalni.pasmo": "Je třeba splnit podmínky vstupu do zvoleného pásma paušálního režimu.",
    "pausalni.mesicu": "Ověřte, zda paušální režim trval celý rok.",
    "pausalni.uhrada": "Zaplacené paušální zálohy se mohou lišit od ročních odvodů.",
    "dan.mimo": "Část daně je mimo roční přiznání.",
    "dan.zalohy": "Doplňte skutečně zaplacené zálohy na daň.",
    "dan.pausalni": "Ověřte vypořádání paušálních záloh.",
    "dan.zuctovani": "Daň vypořádá zaměstnavatel v ročním zúčtování.",
    "osvc.zdravotni": "Chybí údaje pro zdravotní pojistné OSVČ.",
    "osvc.duchodove": "Chybí údaje pro důchodové pojistné OSVČ.",
    "osvc.maximum": review.CEILING,
    "mzda.pojistne": "Pro pojistné zaměstnance chybějí měsíční údaje.",
    "mzda.prohlaseni": "Ověřte, zda zaměstnanec podepsal prohlášení poplatníka.",
    "mzda.minimum": "Ověřte případný doplatek zdravotního pojistného do minima.",
    "mzda.urazove": "Do nákladu firmy doplňte úrazové pojištění zaměstnanců.",
    "rok.cely": "Ověřte, zda nároky a činnost trvaly celý rok.",
    "hypoteka.obstarano": "Ověřte, kdy jste bydlení na úvěr obstarali.",
    "zuctovani.doklady": "Ověřte, zda zaměstnavatel dostal doklady k ročnímu zúčtování včas.",
    "skolkovne.domacnosti": "Ověřte, zda dítě žije v jediné domácnosti.",
    "zapocet.zaklad": "Ověřte, do kterého základu daně patří příjem ze zahraničí.",
    "dpp.minimum": "Ověřte minimum pojistného z dohody.",
    "tok.chybi": "Doplňte přijaté a zaplacené částky.",
    "broker.hotovost": "Ověřte hotovost proti zůstatkům na účtu.",
    "domacnost.clenove": "Složení domácnosti se mezi variantami změnilo.",
    "majetek.vyrazeni": "Ověřte, zda lze uplatnit celou zůstatkovou cenu vyřazeného majetku.",
    "zahranici.chybi": "Ověřte příjem ze zahraničí a režim platby.",
}


@dataclass(frozen=True)
class Selection:
    name: str
    total: str
    details: tuple
    notes: tuple


def amount(value):
    if type(value) not in (int, Decimal):
        raise ValueError("Chybí číselná hodnota pro přehled ke sdílení.")
    return display(value).replace("-", "−") + " Kč"


def explanation(note, record, personal):
    code = note["id"]
    label = review.notice_label(note)
    if code == "pausalni.uhrada" and record:
        if cash := paid_cash(record, personal=personal):
            return cash
    if label == "Neověřená korekce":
        return "Neověřená korekce · Úprava podle formuláře není pro tento rok ověřená."
    if label == "Výklad":
        # ID pochazi z knihovny CzViews, popisy a prirazeni vstupu do vyberu nepatri.
        return f"Výklad · Výsledek závisí na zvolené hypotéze {code}."
    return label + " · " + REASONS.get(code, "Podrobnosti ověřte v soukromé zprávě.")


def select(result, item, alerts, purpose):
    row = result["varianty"][item["oddil"]]
    if "subjekt" in item:
        values = linked.subject(result, row, item["subjekt"])
        doc = values.get("doklad")
        record = result["doklady"][doc] if doc is not None else None
    else:
        record, values = row, row["castky"]
    personal = bool(record) and item["hodnota"] == record["castky"]["tokPoOdvodech"]
    notes = dict.fromkeys(explanation(n, record, personal) for n in alerts)
    if record and record["omezeniKorekci"]:
        notes["Ověřte omezení korekcí v soukromém dokladu."] = None
    if not item["uplne"]:
        return Selection(safe(item["nazev"]), "Neúplné", (), tuple(notes))
    key = linked.PURPOSES[purpose][0]
    details = tuple((NAMES[k].capitalize(), amount(values[k])) for k in COMPONENTS.get(purpose, ())
                    if k != key and values.get(k) is not None)
    value = item["hodnota"]
    total = "Přeplatek " + amount(-value) if purpose == "doplatek" and value < 0 else amount(value)
    return Selection(safe(item["nazev"]), total, details, tuple(notes))


def generate(document, args):
    if document.series or document.matrix:
        raise document.site.error("Pro --ke-sdileni vyberte jednotlivé roční varianty.")
    if document.linked and len(args.subjekt) != 1:
        raise document.site.error("Pro --ke-sdileni v propojeném plánu vyberte právě jeden --subjekt.")
    if not document.linked and (args.subjekt or args.ucel in review.LINKED_PURPOSES):
        raise document.site.error("Výběr subjektu a tento účel vyžadují propojený plán.")
    digest = require_model()
    try:
        if document.linked:
            result = linked.calculate(document.data, args.ucel, args.subjekt, False, document.notes())
            control = result["kontrola"]
            kind = KINDS[result["subjekty"][args.subjekt[0]]["druh"]]
        else:
            result = run_model(document.data, parse_float=Decimal)
            if any("spoluprace" in v for v in result["vstup"]["varianty"]):
                raise ValueError("Pro samostatnou variantu se spolupracující osobou nelze vybrat jediný výsledek ke sdílení.")
            control = review.annual(result, document.purpose(args.ucel))
            review.annotate(control, document.notes())
            kind = "Osoba"
    except ValueError as error:
        raise document.model_error(error) from None
    if args.strict:
        review.require(control)
    by_name = {v["nazev"]: (i, v) for i, v in enumerate(control["polozky"])}
    if len(control["polozky"]) != len(args.varianta) or set(by_name) != set(args.varianta):
        raise document.site.error("Výsledky neodpovídají výběru pro sdílení.")
    # Poradi urcuji volby na prikazove radce, nikoli poradi v souboru nebo dedicnost.
    chosen = [by_name[name] for name in args.varianta]
    purpose = chosen[0][1].get("ucel", control["ucel"])
    title = f"{kind} · {linked.PURPOSES[purpose][1]} · {result['rok']}"
    cards = [select(result, item, (n for n in control["upozorneni"] if n["index"] == i), purpose)
             for i, item in chosen]
    difference = ""
    if len(cards) == 2:
        same_wage = not document.linked and review.same_wage(result, control, [i for i, _ in chosen])
        if control["srovnatelne"] or same_wage:
            delta = chosen[0][1]["hodnota"] - chosen[1][1]["hodnota"]
            estimated = any(review.notice_label(n) == "Odhad" for n in control["upozorneni"])
            label = "Změna salda" if purpose == "doplatek" else "Rozdíl"
            difference = f"{label} první varianty oproti druhé · {signed(delta)} Kč" + (" (odhad)" if estimated else "")
            if same_wage:
                difference += ". Platí, pokud je stejné i pojistné zaměstnance."
        else:
            difference = "Varianty nelze pro zvolený účel porovnat."
    mode = "Bez korekcí" if result["korekce"] == "zadne" else "Korekce podle formulářů"
    if args.html:
        return html(title, cards, difference, mode)
    return markdown(title, cards, difference, f"Alenka {project_version()} · {mode} · alenka-model SHA-256 {digest}")


def markdown(title, cards, difference, model):
    lines = ["# " + title, "", PRIVACY, ""]
    for card in cards:
        # Zamezime i odkazum a vlozenym obrazkum v nazvu varianty.
        name = re.sub(r"[^\w ]", lambda m: f"&#{ord(m[0])};", card.name)
        lines.extend(["## " + name, "", "**" + card.total + "**", ""])
        lines.extend(f"- {label} · {value}" for label, value in card.details)
        lines.extend("- " + note for note in card.notes)
        lines.append("")
    if difference:
        lines.extend(["**" + difference + "**", ""])
    return "\n".join([*lines, SCOPE, "", model])


def html(title, cards, difference, mode):
    parts = ['<!doctype html><html lang="cs"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">""",
             f'<title>{escape(title)} · Alenka</title><style>{asset("report_identity.css")}{asset("shared_report.css")}</style></head><body>',
             f'<main><header>{brand()}<span>Ke konzultaci</span></header>', f'<h1>{escape(title)}</h1><p>{PRIVACY}</p><div class="cards">']
    for card in cards:
        parts.append(f'<section><h2>{escape(card.name)}</h2><strong>{escape(card.total)}</strong>')
        if card.details:
            rows = "".join(f"<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>" for label, value in card.details)
            parts.append(f"<dl>{rows}</dl>")
        if card.notes:
            parts.append("<ul>" + "".join(f"<li>{escape(text)}</li>" for text in card.notes) + "</ul>")
        parts.append("</section>")
    parts.append("</div>")
    if difference:
        parts.append(f'<p class="difference">{escape(difference)}</p>')
    parts.append(f'<footer>{SCOPE} {escape(mode)}.{model_identity(include_program=True)}</footer></main></body></html>')
    return "\n".join(parts)
