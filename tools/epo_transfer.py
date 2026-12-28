"""Porovnani a vyplneni podle teze mapy. Puvodni XML nikdy nezapisujeme."""

from collections import Counter
import re
import xml.etree.ElementTree as ET

from epo_fields import MANUAL
from epo_xml import VERSIONS, encode, new, older, serialize, value

STATES = {"shoda": "Shoda", "rozdil": "Rozdíl", "odchylka": "Odchylka", "neovereno": "Nelze ověřit"}


def element(form, field, create=False):
    items = form.findall(field.tag)
    if create:
        while len(items) <= field.index:
            items.append(ET.SubElement(form, field.tag))
    return items[field.index] if len(items) > field.index else None


def other_fields(form, fields):
    """Neprevezmeme jmena, identifikatory, popisy ani obsah priloh. Hlasime jen druh nepokryteho udaje."""
    mapped = {f.key for f in fields}
    counts = Counter()
    unknown = set()
    for item in form:
        tag = item.tag
        i = counts[tag]
        counts[tag] += 1
        if tag in ("VetaP", "VetaB", "VetaN", "Prilohy", "VetaR"):
            continue
        for key, raw in item.attrib.items():
            if (tag, i, key) in mapped or not raw.strip() or re.fullmatch(r"[+-]?0+(\.0+)?", raw.strip()):
                continue
            if tag == "VetaA" and key in ("vyzdite_prijmeni", "vyzdite_jmeno", "vyzdite_r_cislo", "vyzdite_d_nar"):
                continue
            if tag == "Vetac" and key == "c_nace_dal" and (tag, i, "prijmy7") in mapped:
                continue
            if tag in ("VetaD", "VetaO", "VetaS", "VetaT", "VetaV"):
                if not key.startswith(("kc_", "da_", "m_", "vyd", "pr_", "celk_", "uhrn_", "kod_popl", "prop_zahr")):
                    continue
                if key == "m_podnik" or (key in ("vyd7proc", "vyd9proc") and raw == "N"):
                    continue
            unknown.add(tag)
    return sorted(unknown)


def row_data(f):
    return {"oddil": f.section, "radek": f.row, "nazev": f.label, "xml": f.xml, "scenar": f.expected,
            "jednotka": f.unit, "akce": f.action, "puvod": f.source}


def describe(plan):
    return {"formular": plan.form, "rok": plan.year, "varianta": plan.name,
            "poznamky": plan.notes, "rucne": plan.manual, "omezeni": list(plan.gaps)}


def guide(plan):
    return dict(describe(plan), radky=[row_data(f) for f in plan.fields if f.active])


def compare(plan, form):
    rows = []
    summary = describe(plan)
    if written := older(form):
        summary["poznamky"] = [*plan.notes, f"Přiznání uvádí verzi struktury {written}. "
                                            f"Řádky jsou ověřené pro {VERSIONS[form.tag]}."]
    for f in plan.fields:
        actual = value(element(form, f), f.attr)
        if not f.active and (actual is None or actual == f.expected == 0):
            continue
        diff = None
        reason = ""
        if f.expected is None:
            state, reason = "neovereno", "Ve scénáři chybí podklad."
        elif actual is None:
            state, reason = "neovereno", "V XML chybí údaj. Ověřte přepočet v EPO."
        elif actual == f.expected:
            state = "shoda"
        else:
            state = "rozdil"
            if not isinstance(actual, str):
                diff = actual - f.expected
                if (f.action == MANUAL and f.attr in ("kc_op15_8", "kc_odcelk", "kc_zdsniz")
                        and actual == int(actual) and abs(diff) < 1):
                    state = "odchylka"
                    reason = "Odpočet v modelu má část koruny. EPO očekává celé Kč. Ověřte způsob zaokrouhlení."
        rows.append(dict(row_data(f), epo=actual, rozdil=diff, stav=state, duvod=reason))
    # Jedinou zmenu zaloh spojime se saldem, jen pokud vysvetluje cely rozdil.
    differences = [row for row in rows if row["stav"] == "rozdil"]
    advances = next((r for r in differences if r["xml"] == "VetaD.kc_zalzavc"), None)
    balance = next((r for r in differences if r["xml"] == "VetaD.kc_zbyvpred"), None)
    if advances:
        advances["duvod"] = "Ověřte sražené zálohy i případný vrácený přeplatek podle potvrzení zaměstnavatele."
        if balance and len(differences) == 2 and balance["rozdil"] == -advances["rozdil"]:
            balance["duvod"] = f"Rozdíl odpovídá změně sražených záloh na ř. {advances['radek']}."
    for tag in other_fields(form, plan.fields):
        summary["omezeni"].append(f"V XML jsou další nepokryté údaje ve větě {tag}. Zkontrolujte je ručně.")
    counts = Counter(row["stav"] for row in rows)
    complete = not summary["omezeni"] and not counts["neovereno"]
    return dict(summary, ok=bool(complete and not differences and not counts["odchylka"]),
                uplne=complete, pocty={key: counts[key] for key in STATES}, radky=rows)


def export(plan, base, office, nace):
    """Upravime pouze podrizene hodnoty se znamym vyznamem. Vstupni soubor zustane nedotceny."""
    if plan.hypothesis:
        raise ValueError("Pracovní hypotézu nelze exportovat do XML. Doložte posouzený úhrn nebo použijte epo navod.")
    if plan.estimates:
        raise ValueError("Před exportem potvrďte odhady. Pro pracovní přehled použijte epo navod.")
    if any(f.action == MANUAL and f.expected is not None for f in plan.fields):
        raise ValueError("Některé řádky vyžadují volbu zaokrouhlení na celé Kč. Použijte epo navod.")
    form = base if base is not None else new(plan.form, plan.year)
    header = form.find("VetaD")
    notes = []
    if office is not None:
        if not re.fullmatch("[1-9][0-9]{0,3}", office):
            raise ValueError("Pro --fu zadejte kladný číselný kód úřadu do čtyř číslic.")
        if header.get("c_ufo_cil") not in (None, "", office):
            raise ValueError("Číslo úřadu ve výchozím XML se liší od --fu.")
        header.set("c_ufo_cil", office)
    if not header.get("c_ufo_cil"):
        notes.append("Chybí kód finančního úřadu. Pro úplnou strukturu XML zadejte --fu nebo vyplňte úřad v EPO.")
    if base is None:
        notes.append("Pracovní návrh počítá s řádným přiznáním bez poradce a povinného auditu. Ověřte hlavičku.")
    else:
        if written := older(form):
            raise ValueError(f"Výchozí XML uvádí verzi struktury {written}, export zapisuje {VERSIONS[form.tag]}. "
                             "Načtěte ho do EPO a znovu uložte.")
        unknown = other_fields(form, plan.fields)
        if unknown:
            raise ValueError("Výchozí XML má další nemapované údaje (" + ", ".join(unknown) +
                             "). Pro zachování jejich vazeb použijte epo navod nebo export do nové šablony.")
        if form.find("VetaN") is not None:
            notes.append("Žádost o vrácení přeplatku zůstala beze změny. Zkontrolujte její částku i účet.")
    # Uz zapsane osoby ani cinnosti nesmime tise preusporadat podle jineho scenare.
    children = [f for f in plan.fields if f.tag == "VetaA"]
    if form.findall("VetaA") and len(form.findall("VetaA")) != len(children):
        raise ValueError("Počet dětí v XML se liší. Ověřte přiřazení měsíců ručně v epo navod.")
    activities = [f for f in plan.fields if f.attr in ("pr_prij7", "prijmy7")]
    if nace and (len(nace) != len(activities) or any(not re.fullmatch(r"[0-9]{1,6}", code) for code in nace)):
        raise ValueError("Uveďte jedno --nace s číselným kódem pro každou činnost v pořadí podle epo navod.")
    if len(activities) > 1 and not nace and base is None:
        raise ValueError("Více činností vyžaduje kód --nace u každé z nich. Pořadí najdete v epo navod.")
    for i, f in enumerate(activities):
        item = element(form, f, create=True)
        attr = "c_nace" if i == 0 else "c_nace_dal"
        if nace:
            if item.get(attr) not in (None, "", nace[i]):
                raise ValueError("Kód činnosti v XML se liší od --nace. Ověřte pořadí činností.")
            item.set(attr, nace[i])
        if len(activities) > 1 and not item.get(attr):
            raise ValueError("Pro každou činnost doplňte --nace v pořadí podle epo navod.")
    filled = 0
    for f in plan.fields:
        item = element(form, f)
        before = value(item, f.attr)
        if f.expected is None:
            if before is not None:
                raise ValueError(f"Pro ř. {f.row} ve výchozím XML chybí ve scénáři podklad. Použijte epo over.")
            continue
        if not f.active and before is None:
            continue
        if before is not None and before != f.expected and f.attr in ("pr_sazba", "sazba_dal", "vyd7proc", "vyd9proc"):
            raise ValueError("Výchozí XML má jiné druhy činnosti nebo způsob výdajů. Použijte novou šablonu.")
        if not isinstance(f.expected, str) and abs(f.expected) >= 10 ** (11 if f.attr == "da_dan16" else 14):
            raise ValueError(f"Částka na ř. {f.row} se do formátu EPO nevejde.")
        if before != f.expected:
            element(form, f, create=True).set(f.attr, encode(f.expected))
            filled += 1
    return serialize(form), dict(describe(plan), ok=True, zapsano=filled, poznamky=plan.notes + notes)
