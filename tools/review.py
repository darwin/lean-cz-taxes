"""Rozsah odpovedi podle vysledku modelu. Nerozhoduje o naroku ani nedoplnuje chybejici castky."""

from collections import defaultdict
from dataclasses import dataclass

from cli_names import add_option
from scenario_ledgers import LABELS
from scenario_names import dictionary, field_path, leading_name


PURPOSES = {"dan-celkem": ("danCelkem", "daň včetně částek mimo přiznání"),
            "zdravotni": ("zdravotni", "zdravotní pojistné OSVČ"),
            "duchodove": ("duchodove", "důchodové pojistné OSVČ"),
            "dan": ("danPoBonusu", "daň po bonusu"), "odvody": ("odvody", "odvody"),
            "tok": ("tokPoOdvodech", "kolik zbude"), "doplatek": ("doplatekDane", "doplatek daně")}


LINKED_PURPOSES = ("vyplaty", "dppo", "vysledek")
# Pruzkum radi moznosti podle veliciny sveho cile.
GOALS = {"nejnizsiVyplata": "tok", "nejvyssiCistyPrijem": "tok", "nejnizsiDan": "dan"}


def beside_amount(name):
    """Nazev ucelu primo u castky a v zahlavi sloupce. Z otazky kolik zbude tam zustane jen zbude."""
    return name.removeprefix("kolik ")


def add_options(parser, linked=False):
    description = ("co má být úplné. Volby jsou %(choices)s. Volba tok porovná, kolik zbude. Výchozí auto u samostatné "
                   "DPFO použije tok při jeho zadání, jinak odvody. U výkladů může zvolit také roční daň (dan).")
    if linked:
        description += " V propojeném plánu zvolí pro každý subjekt jeden účel přes všechny varianty."
    add_option(parser, "ucel", choices=("auto", *PURPOSES, *(LINKED_PURPOSES if linked else ())), default="auto", metavar="ÚČEL",
               help=description)
    add_option(parser, "strict", action="store_true",
               help="při neúplném rozsahu nebo nesrovnatelných osobách skončit chybou")


def over_ceiling(source, result):
    """Mzda ma pred podnikanim prednost. Bez uhrnu jejich zakladu by pojistne z podnikani vyslo vyssi."""
    from presentation import row_cell
    wage = source.get("zamestnani")
    if not wage or "zakladyZeZamestnani" in source.get("pojistne", {}):
        return False
    # Pri nizkem zisku se plati z minimalniho zakladu. Bez ucasti na pojisteni zaklad neni a nic se nekrati.
    base = row_cell(result, "duchodove: vymerovaci zaklad § 5b")
    return bool(base) and any(limit["id"] == "maximalniZaklad" and base + wage > limit["mez"] for limit in result["hranice"])


CEILING = ("Mzda a základ z podnikání spolu přesahují roční maximum důchodového pojištění. "
           "Doplňte úhrn vyměřovacích základů z potvrzení zaměstnavatelů.")


# Pojistne z rocni mzdy nezname. Je-li v obou variantach stejne, v rozdilu se odecte.
SAME_WAGE = "Rozdíl variant se stejnou roční mzdou platí, pokud je stejné i pojistné zaměstnance."


def notice(item, index, code, kind, field, message):
    return {"id": code, "druh": kind, "rok": item["rok"], "nazev": item["nazev"], "index": index, "pole": field, "zprava": message}


def evaluate(records, purpose):
    """Jeden zaznam na osobu nebo rok. Poradi vysledku odpovida vystupu Leanu."""
    from presentation import flat_notices
    if purpose == "auto":
        purpose = "tok" if any(r[3]["castky"]["tokPoOdvodech"] is not None for r in records) else "odvody"
    key = PURPOSES[purpose][0]
    items, notices = [], []
    for index, (year, section, source, result, joint, estimate) in enumerate(records):
        amounts = result["castky"]
        outside = (amounts["danDppMimoPriznani"] or 0) + (amounts["danMzdyMimoPriznani"] or 0)
        if purpose == "dan-celkem":
            value = amounts["danPoBonusu"] + outside
        else:
            value = result["platby"][key] if purpose == "doplatek" else amounts[key]
        item = {"rok": year, "nazev": result["nazev"], "oddil": section, "hodnota": value,
                "uplne": True, "srovnatelne": True}
        items.append(item)

        def note(code, field, message, kind="chybi"):
            notices.append(notice(item, index, code, kind, field, message))
            if kind == "chybi":
                item["uplne"] = False
            if kind != "predpoklad":
                item["srovnatelne"] = False

        if result.get("broker", {}).get("hotovost", {}).get("stav") == "neovereno":
            note("broker.hotovost", "broker.zustatky", "Hotovost na účtu nebyla ověřena proti zůstatkům.", "predpoklad")
        for view in result.get("pouziteVyklady", []):
            note(view["id"], view.get("pole", "volbaVykladu.seskupeni"),
                 f"Hypotéza {view['nazev']}. {view['predpoklad']} " + " ".join(view["omezeni"]), "predpoklad")
        if purpose == "dan" and outside:
            note("dan.mimo", "danPoBonusu",
                 f"Mimo roční přiznání zbývá daň {outside} Kč. Pro celkovou daň použijte --ucel dan-celkem.",
                 "predpoklad")
        # Pausalni dan obsahuje obe pojistna i bez objektu pojistne. Nula je vysledek.
        business = joint or "osvc" in source or "pausalniRezim" in source
        both = purpose in ("odvody", "tok") and business
        if (both or purpose == "zdravotni") and amounts["zdravotni"] is None:
            note("osvc.zdravotni", "pojistne.zdravotniMinimumMesicu",
                 "Chybí zdravotní pojistné OSVČ. Doplňte počet měsíců minima, i když je nulový.")
        if (both or purpose == "duchodove") and amounts["duchodove"] is None:
            note("osvc.duchodove", "pojistne",
                 "Chybí důchodové pojistné OSVČ. Ověřte druh činnosti a doplňte "
                 "duchodoveHlavniMesicu nebo duchodoveVedlejsiMesicu.")
        if (both or purpose == "duchodove") and over_ceiling(source, result):
            note("osvc.maximum", "pojistne.zakladyZeZamestnani", CEILING)
        # Pojistne na prohlaseni nezavisi.
        if purpose not in ("zdravotni", "duchodove") and any("prohlaseni" not in m for m in source.get("mzdyPoMesicich", [])):
            note("mzda.prohlaseni", "mzdyPoMesicich",
                 "U mzdy bez pole prohlaseni počítáme s podepsaným prohlášením poplatníka. Bez podpisu zaměstnavatel "
                 "měsíční slevy neuplatní a zpravidla musíte podat přiznání.", "predpoklad")
        if purpose in ("odvody", "tok"):
            if source.get("zamestnani"):
                note("mzda.pojistne", "zamestnani",
                     "Roční mzda nezahrnuje výpočet pojistného zaměstnance. Pro něj zadejte mzdyPoMesicich místo roční mzdy.")
            if source.get("dpp") and any(k.startswith("DPP ") and k.endswith(": ucast") and v == "ano" for k, v in result["radky"].items()):
                note("dpp.minimum", "dpp",
                     "U pojistného z DPP ověřte minimum. Pro výpočet podle dnů použijte prace.")
            if any("doplatekZdravotniho" not in m for m in source.get("mzdyPoMesicich", [])):
                note("mzda.minimum", "mzdyPoMesicich",
                     "U mzdy bez doplatekZdravotniho se nepočítá případný doplatek do minima.", "predpoklad")
            if purpose == "tok" and value is None:
                note("tok.chybi", "tok", "Aby šlo určit, kolik zbude, zadejte tok.prijato i tok.zaplaceno podle skutečného pohybu peněz.")
        if purpose == "doplatek" and value is None:
            if result["radky"].get("pausalni: dan rovna pausalni § 7a/1") == "ano":
                note("dan.pausalni", "pausalniRezim",
                     "Doplatek DPFO není vyčíslen. Ověřte výsledek režimu a vypořádání paušálních záloh.")
            elif "rocniZuctovani" in result:
                note("dan.zuctovani", "rocniZuctovani",
                     "Daň bez přiznání vypořádá zaměstnavatel. Vyplacenou částku uvádí roční zúčtování.", "nesrovnatelne")
            else:
                note("dan.zalohy", "platbyDane",
                     "Doplatek DPFO nelze určit. Doplňte sražené a další skutečně zaplacené zálohy.")
        if joint:
            note("osoby.spoluprace", "spoluprace",
                 "Výsledek patří jedné ze spolupracujících osob. Pro pořadí domácností porovnejte součty za obě osoby.",
                 "nesrovnatelne")
        if estimate:
            note("rok.odhad", "odhad", f"Použity předpoklady a pravidla roku {estimate['pravidlaRoku']}.", "predpoklad")
        for code, message in flat_notices(result, purpose, item["uplne"]):
            note(code, "pausalniRezim.pasmo", message, "predpoklad")
        for change in result["korekce"]:
            if not change["overeno"]:
                note("korekce.neoverena", "korekce",
                     f"Korekce {change['id']} není pro toto období ověřená.", "predpoklad")

    return {"ucel": purpose, "uplne": all(v["uplne"] for v in items),
            "srovnatelne": all(v["srovnatelne"] for v in items), "polozky": items, "upozorneni": notices}


def annual(data, purpose="auto"):
    records = []
    results = iter(data["varianty"])
    for i, variant in enumerate(data["vstup"]["varianty"]):
        joint = "spoluprace" in variant
        persons = [variant, variant["spoluprace"].get("manzel", {})] if joint else [variant]
        for person in persons:
            records.append((data["rok"], i, person, next(results), joint, data.get("odhad")))
    return evaluate(records, purpose)


def same_wage(data, control, people):
    """Zda varianty zdrzuje jen pojistne z rocni mzdy a zadani nic nerika o tom, ze by se mezi nimi lisilo."""
    from presentation import row_cell
    if {n["id"] for n in control["upozorneni"] if n["druh"] != "predpoklad" and n["index"] in people} != {"mzda.pojistne"}:
        return False
    stated = defaultdict(set)
    for i in people:
        source, result = data["vstup"]["varianty"][control["polozky"][i]["oddil"]], data["varianty"][i]
        insurance = source.get("pojistne", {})
        stated["wage"].add(source.get("zamestnani"))
        # Kdo jako OSVC plati zalohy aspon z minima, tomu se ze mzdy nic nedoplaci (§ 3 odst. 8 pism. c) zakona c. 592/1992 Sb.).
        stated["minimum"].add(row_cell(result, "zdravotni: mesicu s minimem § 3a") or 0)
        # Duchodce muze mit slevu i na pojistnem ze mzdy. Bez podnikani se to ze scenare nedozvime.
        if result["castky"]["duchodove"] is not None:
            stated["pension"].add(insurance.get("starobniDuchodMesicu", 0))
        if "zakladyZeZamestnani" in insurance:
            stated["base"].add(insurance["zakladyZeZamestnani"])
    return all(len(values) == 1 for values in stated.values())


@dataclass(frozen=True)
class AnnualSection:
    """Vstupni oddil, indexy jeho vysledku a vazba na primy zaklad. U `partial` zname jen rozdil, castky jsou neuplne."""
    index: int
    people: list[int]
    base: "AnnualSection | None"
    comparable: bool
    partial: bool

    @property
    def primary(self):
        return self.people[0]

    @property
    def pair(self):
        return self.base.people + self.people if self.base else []


def annual_sections(data, control):
    """Lean odvozuje variantu z drivejsiho oddilu. Prvni vysledek patri hlavni osobe,
    druhy spolupracujici osobe, jejiz jmeno muze mit i jiny oddil."""
    items = control["polozky"]
    groups = [[] for _ in data["vstup"]["varianty"]]
    for i, item in enumerate(items):
        groups[item["oddil"]].append(i)
    sections, earlier = [], {}
    for index, people in enumerate(groups):
        main = data["varianty"][people[0]]
        base = earlier[main["zaklad"]] if "zaklad" in main else None
        pair = base.people + people if base else []
        comparable = base is not None and (all(items[i]["srovnatelne"] for i in pair) or same_wage(data, control, pair))
        partial = comparable and not all(items[i]["uplne"] for i in pair)
        section = AnnualSection(index, people, base, comparable, partial)
        sections.append(section)
        earlier[main["nazev"]] = section
    return sections


def compared(data, purpose="auto"):
    """Kontrola variant i jejich rozdilu proti zakladu. U neuplnych castek pripise, za jake podminky rozdil plati."""
    control = annual(data, purpose)
    control["upozorneni"].extend(notice(control["polozky"][s.primary], s.primary, "mzda.rozdil", "predpoklad", "zamestnani", SAME_WAGE)
                                 for s in annual_sections(data, control) if s.partial)
    return control


def pairwise(control, sections):
    """Kontrola pro porovnani, ktere ukazuje jen rozdily. Neuplna castka v nem nevadi, pokud ji nepotrebuje zadna dvojice."""
    needed = {i for s in sections if not s.comparable for i in s.pair}
    settled = {i for s in sections if s.partial for i in s.pair} - needed
    items = [dict(item, srovnatelne=item["srovnatelne"] or i in settled) for i, item in enumerate(control["polozky"])]
    notices = [n for n in control["upozorneni"] if n["druh"] == "predpoklad" or n["index"] not in settled]
    return dict(control, srovnatelne=all(v["srovnatelne"] for v in items), polozky=items, upozorneni=notices)


def series(results, purpose="auto"):
    return evaluate([(r["rok"], i, r["vstup"], r["vysledek"], False, r["vysledek"].get("odhad"))
                     for i, r in enumerate(results)], purpose)


def annotate(control, notes, skipped=()):
    """Odhad vstupu je pouzitelny i pri prisne kontrole, ale nesmi splynout s jistou castkou."""
    if skipped:
        control["vynechane"] = list(skipped)
    if not notes:
        return
    for i, item in enumerate(control["polozky"]):
        # Jeden odhad muze platit pro vic poli seznamu.
        fields = dict.fromkeys(site.get("spolecnaCesta", key) for key, site in sorted(notes[item["oddil"]].items())
                               if site.get("stav") == "odhad")
        control["upozorneni"].extend(notice(item, i, "vstup.odhad", "predpoklad", field, "Vstupní údaj je odhad.") for field in fields)


def skipped_reason(entry, describe):
    """Bez otazniku muze --pripravene vynechat variantu kvuli nepotvrzenemu zaokrouhleni."""
    if entry["chybi"]:
        return "chybí " + ", ".join(map(describe, entry["chybi"]))
    fields = (describe(v) for v in entry["otevreneVyklady"] if "moznosti" in v)
    return "nepotvrzené celé Kč pro zápočet u " + ", ".join(fields)


def notice_field(control, path):
    """V kontrole propojeneho planu chybi registr. Prvni cast cesty je vzdy ID."""
    if control.get("polozky") and "subjekt" in control["polozky"][0]:
        owner, dot, field = path.partition(".")
        return owner + dot + leading_name(field, dictionary("osoba", True)[0])
    return field_path(path, czech=True)


def notice_label(note):
    """Stejne oznaceni u castky i v podrobnem vysvetleni napric vystupy."""
    code = note["id"]
    if note["druh"] == "chybi":
        return "Neúplné"
    if note["druh"] == "nesrovnatelne":
        return "Mimo pořadí"
    if code in ("vstup.odhad", "rok.odhad", "pravidla.odhad"):
        return "Odhad"
    if code in ("korekce.neoverena", "korekce"):
        return "Neověřená korekce"
    if code.startswith(("foreignCredit.rounding.", "derivatives.grouping.", "derivatives.contracts.")):
        return "Výklad"
    if code == "pausalni.uhrada":
        return "Při řádné úhradě"
    if code == "pausalni.nesplneno":
        return "Zdaněno běžně"
    return "Předpoklad"


def statuses(control):
    """Index rozlisi i spolupracujici osoby a stejne pojmenovane varianty v ruznych letech."""
    labels = [{} for _ in control["polozky"]]
    for note in control["upozorneni"]:
        if note["id"] not in ("pausalni.uhrada", "mzda.rozdil"):
            labels[note["index"]].setdefault(notice_label(note), note["zprava"])
    return labels


CHECK_SCOPE = "Kontrola ověřuje zápis a rozsah údajů pro zvolený účel. Správnost podkladů a nároky posuďte zvlášť."


def everyone(names, items):
    """Popis pro upozorneni, ktere maji vsechny z aspon dvou variant."""
    variants = {i["nazev"] for i in items}
    return "všechny varianty" if len(variants) > 1 and variants == set(names) else None


def warnings(review, blocking_only=False, who=None):
    """Upozorneni po variantach, spolecne vsem variantam roku jen jednou. `who` popise kazdou skupinu variant najednou."""
    if not blocking_only:
        for entry in review.get("vynechane", []):
            reason = skipped_reason(entry, lambda issue: notice_field(review, issue["pole"]))
            yield f"{entry['rok']} / {entry['nazev']} – vynecháno, {reason}."
    rows, groups, labels = [], {}, {}
    for n in review["upozorneni"]:
        if blocking_only and n["druh"] == "predpoklad":
            continue
        text = f"{notice_label(n)} · [{n['id']}, {notice_field(review, n['pole'])}] {n['zprava']}"
        rows.append((None if who else n["rok"], text, n["nazev"]))
        groups.setdefault(rows[-1][:2], []).append(n["nazev"])
    for (year, text), names in groups.items():
        if who:
            labels[year, text] = who(names)
        elif shared := everyone(names, (i for i in review["polozky"] if i["rok"] == year)):
            labels[year, text] = f"{year} / {shared}"
    # Co se neopakuje u vsech, zustane v poradi variant.
    yield from dict.fromkeys(f"{labels.get((year, text)) or f'{year} / {name}'} {text}" for year, text, name in rows)


def with_warnings(text, review):
    lines = list(warnings(review))
    if not lines:
        return text
    label = LABELS.get(review["ucel"]) or PURPOSES[review["ucel"]][1]
    limited = not review["srovnatelne"] or review.get("vynechane")
    title = f"Omezené srovnání ({label})" if limited else "Předpoklady výpočtu"
    return "\n".join([title, *("- " + line for line in lines), "", text])


class Incomplete(ValueError):
    def __init__(self, control):
        self.control = control
        super().__init__("\n".join(warnings(control, blocking_only=True)))


def require(control):
    if not control["srovnatelne"]:
        raise Incomplete(control)


def present(text, control):
    """I v textu uvedeme vybranou castku, ktera nemusi mit v zakladni tabulce vlastni radek."""
    if control["ucel"] in ("dan-celkem", "doplatek", "duchodove", "zdravotni"):
        label = PURPOSES[control["ucel"]][1]
        for item in control["polozky"]:
            if item["hodnota"] is not None:
                value = format(item["hodnota"], ",d").replace(",", " ")
                text += f"\n{item['rok']} / {item['nazev']} – {label} {value} Kč"
    return with_warnings(text, control)
