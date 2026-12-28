"""Popis podminek a voleb pro samostatne i propojene zpravy a porovnani vykladu."""

from presentation import correction_value
from scenario_names import field_path, field_value


def money(value):
    return "neurčeno" if value is None else correction_value(value) + " Kč"


def description(view, detail=True, subjects=None):
    """Totez prirazeni ve zprave pro jednu volbu i pro cele porovnani."""
    heading = f"{view['nazev']} · {view['id']} · revize {view['revize']}"
    experiment = view["opora"] == "modelovyPokus"
    if detail:
        yield heading + " · pracovní hypotéza"
        field = view.get("pole", "volbaVykladu.seskupeni")
        name = field_value(field, view["id"], czech=True)
        if name != view["id"]:
            yield f"{field} = {name}"
        if experiment:
            yield "Modelový pokus bez dostatečné přímé opory."
        yield view["predpoklad"]
    else:
        support = "modelový pokus bez dostatečné přímé opory" if experiment else "pracovní hypotéza"
        yield f"{heading} · {support}. {view['predpoklad']}"
    if "tokKontraktu" in view:
        yield f"Pohyby kontraktů v tomto roce před daní · {money(view['tokKontraktu'])}"
    for earlier in view.get("drivejsiPosouzeni", []):
        status = " · ověřte potřebu změny dřívějšího přiznání" if earlier["overitPriznani"] else ""
        prior = earlier["puvodniZdaneni"] or "nedoloženo"
        yield f"{earlier['kontrakt']} · původní posouzení {earlier['rok']} · {prior}{status}"
    yield from view["omezeni"]
    if detail:
        for source in view["zdroje"]:
            yield f"{source['rozsah']} {source['cesta']} ({source['overeno']})"
    elif "tokKontraktu" in view:
        return
    for lot in view.get("akcie", []):
        treatment = "s prémií u akcií" if lot["premieUAkcii"] else "s oddělenou prémií"
        yield (f"{lot['akcie']} · {lot['pocetAkcii']} akcií od {lot['nabyti']} · "
               f"pořizovací cena {money(lot['porizovaciCena'])} · {treatment}")
        if sale := lot["prodej"]:
            held = "splněn" if lot["casovyTest"] else "nesplněn"
            yield (f"Prodej {lot['prodejId']} · převod {sale['prevod']} · tržba {money(sale['trzba'])} · "
                   f"další výdaje {money(sale['vydaje'])} · časový test {held}")
    for other in view.get("shodneVyklady", []):
        yield (f"Stejné částky pro výpočet · {other['nazev']} · {other['id']} · revize {other['revize']}. "
               f"{other['predpoklad']}")
    for source in view.get("staty", []):
        revenue = money(source["prijemPresne"])
        if source["vydajePresne"]:
            revenue += " − " + money(source["vydajePresne"])
        fixed_income = " (pevně)" if source["pevnyPrijem"] is not None else ""
        fixed_tax = " (pevně)" if source["pevnaDan"] is not None else ""
        yield (f"{source['stat']} · {source['zaklad']} · příjem {revenue} → {money(source['prijem'])}{fixed_income}, "
               f"daň {money(source['danPresne'])} → {money(source['dan'])}{fixed_tax}")
    for item in view.get("zapocty", []):
        yield (f"{item['stat']} · {item['zaklad']} · koeficient {correction_value(item['koeficientPct'])} %, "
               f"český strop {money(item['ceskyStrop'])}, daň podle smlouvy {money(item['uznatelnaDan'])}, "
               f"zápočet před souhrnným omezením {money(item['zapocetPredOmezenim'])}")
    for group in view.get("vstupy", []):
        yield (f"{group['id']} · {group['vymezeni']} · příjmy {money(group['prijmy'])}, "
               f"výdaje {money(group['vydaje'])}")
    for allocation in view.get("skupiny", []):
        if "druh" in allocation:
            yield f"{allocation['druh']} · osvobozeno {money(allocation['osvobozeno'])}"
        yield (f"{' + '.join(allocation['vstupy'])} → příspěvek k § 10 {money(allocation['zaklad'])}, "
               f"neuplatněné výdaje {money(allocation['neuplatneneVydaje'])}")
    for field, site in view.get("puvod", {}).items():
        if not detail and not (field.partition(".")[2] if subjects else field).startswith("volbaVykladu."):
            continue
        place = f"{site['soubor']}:{site['radek']}:{site['sloupec']}" if "soubor" in site else ""
        certainty = "odhad" if site.get("stav") == "odhad" else ""
        path = field_path(field, subjects, czech=True)
        yield " · ".join(filter(None, (path, place, site.get("zdroj"), site.get("potvrzeno"), certainty)))


def decision_lines(goal):
    yield (f"{goal['subjekt']} · základ {goal['zaklad']} · zbude {money(goal['tokZakladu'])} · "
           f"cíl alespoň o {money(goal['minimalniPrirustek'])} víc")
    yield "Nejnižší hrubá výplata staršího zisku všem společníkům firem " + ", ".join(goal["firmy"])
    if not goal["uplne"]:
        yield "Není známo, kolik zbude. Nejlepší možnost nelze vybrat."
    elif not goal["vitezove"]:
        yield "Cíl nesplní žádná možnost."
    else:
        yield "Nejlepší možnosti · " + ", ".join(goal["vitezove"])
    for row in goal["kandidati"]:
        line = f"{row['nazev']} · přírůstek {money(row['prirustek'])} · vyplaceno {money(row['vyplaceno'])}"
        yield line + " · " + (row["duvod"] or "splňuje cíl s nejnižší výplatou")
