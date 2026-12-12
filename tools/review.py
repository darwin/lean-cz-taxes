"""Rozsah odpovedi podle vysledku modelu. Nerozhoduje o naroku ani nedoplnuje chybejici castky."""

PURPOSES = {"dan": ("danPoBonusu", "daň po bonusu"), "odvody": ("odvody", "odvody"),
            "tok": ("tokPoOdvodech", "čistý tok"), "doplatek": ("doplatekDane", "doplatek daně")}


def add_options(parser):
    parser.add_argument("--ucel", choices=("auto", *PURPOSES), default="auto",
                        help="co má být úplné, výchozí je tok při jeho zadání, jinak odvody")
    parser.add_argument("--strict", action="store_true",
                        help="při neúplném rozsahu nebo nesrovnatelných osobách skončit chybou")


def evaluate(records, purpose):
    """Jeden zaznam na osobu nebo rok. Poradi vysledku odpovida vystupu Leanu."""
    if purpose == "auto":
        purpose = "tok" if any(r[3]["castky"]["tokPoOdvodech"] is not None for r in records) else "odvody"
    key = PURPOSES[purpose][0]
    items, notices = [], []
    for index, (year, section, source, result, joint, estimate) in enumerate(records):
        amounts = result["castky"]
        value = result["platby"][key] if purpose == "doplatek" else amounts[key]
        item = {"rok": year, "nazev": result["nazev"], "oddil": section, "hodnota": value,
                "uplne": True, "srovnatelne": True}
        items.append(item)

        def note(code, field, message, kind="chybi"):
            notices.append({"id": code, "druh": kind, "rok": year, "nazev": item["nazev"],
                            "index": index, "pole": field, "zprava": message})
            if kind == "chybi":
                item["uplne"] = False
            if kind != "predpoklad":
                item["srovnatelne"] = False

        if purpose in ("odvody", "tok"):
            # Pausalni dan obsahuje obe pojistna i bez objektu pojistne. Nula je vysledek.
            if joint or "osvc" in source or "pausalniRezim" in source:
                if amounts["zdravotni"] is None:
                    note("osvc.zdravotni", "pojistne.zdravotniMinimumMesicu",
                         "Chybí zdravotní pojistné OSVČ. Doplňte počet měsíců minima, i když je nulový.")
                if amounts["duchodove"] is None:
                    note("osvc.duchodove", "pojistne",
                         "Chybí důchodové pojistné OSVČ. Ověřte druh činnosti a doplňte "
                         "duchodoveHlavniMesicu nebo duchodoveVedlejsiMesicu.")
            if source.get("zamestnani") and amounts["socialniZamestnance"] is None:
                note("mzda.pojistne", "zamestnani",
                     "Roční mzda nezahrnuje výpočet pojistného zaměstnance. Pro něj zadejte mzdyPoMesicich místo roční mzdy.")
            if any(k.startswith("DPP ") and k.endswith(": ucast") and v == "ano" for k, v in result["radky"].items()):
                note("dpp.pojistne", "dpp",
                     "Model uvádí účast z DPP, ale výši pojistného z dohody nepočítá. Ověřte ji samostatně.")
            if any("doplatekZdravotniho" not in m for m in source.get("mzdyPoMesicich", [])):
                note("mzda.minimum", "mzdyPoMesicich",
                     "U mzdy bez doplatekZdravotniho se nepočítá případný doplatek do minima.", "predpoklad")
            if purpose == "tok" and value is None:
                note("tok.chybi", "tok", "Pro čistý tok zadejte tok.prijato i tok.zaplaceno podle skutečného pohybu peněz.")
        if purpose == "doplatek" and value is None:
            if result["radky"].get("pausalni: dan rovna pausalni § 7a/1") == "ano":
                note("dan.pausalni", "pausalniRezim",
                     "Doplatek DPFO není vyčíslen. Ověřte výsledek režimu a vypořádání paušálních záloh.")
            else:
                note("dan.zalohy", "platbyDane",
                     "Doplatek DPFO nelze určit. Doplňte sražené a další skutečně zaplacené zálohy.")
        if joint:
            note("osoby.spoluprace", "spoluprace",
                 "Výsledek patří jedné ze spolupracujících osob. Pro pořadí domácností porovnejte součty za obě osoby.",
                 "nesrovnatelne")
        if estimate:
            note("rok.odhad", "odhad", f"Použity předpoklady a pravidla roku {estimate['pravidlaRoku']}.", "predpoklad")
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


def series(results, purpose="auto"):
    return evaluate([(r["rok"], i, r["vstup"], r["vysledek"], False, r["vysledek"].get("odhad"))
                     for i, r in enumerate(results)], purpose)


def warnings(review, blocking_only=False):
    for n in review["upozorneni"]:
        if blocking_only and n["druh"] == "predpoklad":
            continue
        yield f"{n['rok']} / {n['nazev']} [{n['id']}, {n['pole']}] {n['zprava']}"


def with_warnings(text, review):
    lines = list(warnings(review))
    if not lines:
        return text
    label = PURPOSES[review["ucel"]][1]
    title = f"Omezené srovnání ({label})" if not review["srovnatelne"] else "Předpoklady výpočtu"
    return "\n".join([title, *("- " + line for line in lines), "", text])


def require(review):
    if not review["srovnatelne"]:
        raise ValueError("\n".join(warnings(review, blocking_only=True)))
