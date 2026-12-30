"""Vynechana pole, ktera rikaji neco o uzivateli. Vystup je oznami, nebo maji zapsany duvod, proc ne."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

from scenario_catalog import lineage, references, variants
from scenario_names import load_catalog


WHOLE_YEAR = "rok.cely"
TAX = frozenset({"dan", "dan-celkem", "doplatek", "odvody", "tok"})
HEALTH = frozenset({"zdravotni", "odvody", "tok"})
PENSION = frozenset({"duchodove", "odvody", "tok"})
COMPANY = frozenset({"dppo", "vysledek"})


def stated(*names):
    """Aspon jedno sousedni pole je vyplnene a nerika ne, nulu ani zadna."""
    return lambda rows, year: any(rows[-1].get(name) and rows[-1][name] != "zadna" for name in names)


def part_year(rows, year):
    """Dvanact mesicu cinnosti uz rekly pocty pro duchodove pojistne."""
    premiums = rows[-2]
    return max(premiums.get(f"duchodove{name}Mesicu", 0) for name in (
        "Hlavni", "HlavniRozhodne", "HlavniVykon", "Vedlejsi", "Rozhodne", "VedlejsiVykon")) < 12


@dataclass(frozen=True)
class Assumption:
    """U `rok.cely` je text jen predmet vety, kterou slozi az notices()."""
    code: str
    text: str
    purposes: frozenset
    applies: Callable = lambda rows, year: True


ANNOUNCED = {
    "dite.mesice": Assumption(WHOLE_YEAR, "zvýhodnění na děti", TAX,
                              # Rozpis podle rodicu uz mesice obsahuje.
                              lambda rows, year: not isinstance(rows[-1].get("uplatnuje"), dict)),
    "osobni.mesiceManzela": Assumption(WHOLE_YEAR, "slevu na manžela", TAX, stated("manzel", "manzelSDitetemDo3")),
    "osobni.mesiceStudia": Assumption(WHOLE_YEAR, "slevu na studenta", TAX, stated("student")),
    "osobni.mesiceInvalidity": Assumption(WHOLE_YEAR, "slevu na invaliditu", TAX, stated("invalidita")),
    "osobni.mesiceZtpp": Assumption(WHOLE_YEAR, "slevu na držitele průkazu ZTP/P", TAX, stated("ztpp")),
    "odpocty.urokyMesicu": Assumption(WHOLE_YEAR, "úroky z úvěru na bydlení", TAX, stated("uroky")),
    "odpocty.urokyStareMesicu": Assumption(WHOLE_YEAR, "úroky z úvěru na bydlení", TAX, stated("urokyStare")),
    "hypoteka.urokyMesicu": Assumption(WHOLE_YEAR, "úroky z úvěru na bydlení", TAX,
                                       lambda rows, year: rows[-1].get("uroky") and "mesice" not in rows[-1]),
    "hypoteka.obstaranoDne": Assumption(
        "hypoteka.obstarano", "Úroky z úvěru bez pole obstaranoDne omezil nižší strop, který platí pro bydlení obstarané "
        "od roku 2021. U staršího bydlení doplňte datum.", TAX,
        # Uplatneny strop doplnuje k zadani uveru linked_review.
        lambda rows, year: rows[-1].get("staryRezim") is False and rows[-1]["poLimitu"] < rows[-1]["uroky"]),
    # Vlastni oznaceni radi vetu k ostatnim podminkam rezimu, ktere zprava ukazuje az u varianty.
    "pausalniRezim.mesicu": Assumption(
        "pausalni.mesicu", "Paušální režim počítáme za celý rok. Pokud to neplatí, doplňte mesicu.", TAX | HEALTH | PENSION),
    "zdravotniZalohy.cinnost": Assumption(WHOLE_YEAR, "zdravotní zálohy OSVČ", HEALTH, part_year),
    "duchodoveZalohy.mesice": Assumption(WHOLE_YEAR, "důchodové zálohy OSVČ", PENSION, part_year),
    "umisteniDitete.pocetDomacnosti": Assumption(
        "skolkovne.domacnosti", "Školkovné počítáme pro dítě, které žije v jediné domácnosti. "
        "Pokud žije ve více domácnostech, doplňte pocetDomacnosti nebo dohodnuteMaximum.", TAX,
        lambda rows, year: year >= 2027 and "dohodnuteMaximum" not in rows[-1]),
    "zapocet.zaklad": Assumption(
        "zapocet.zaklad", "Zahraniční daň bez pole zaklad započítáváme v obecném základu daně. "
        "U příjmu ze samostatného základu zadejte samostatny.", TAX,
        lambda rows, year: bool(rows[0].get("samostatnyZaklad"))),
    "rocniZuctovani.doklady": Assumption(
        "zuctovani.doklady", "Počítáme s tím, že zaměstnavatel dostal doklady k ročnímu zúčtování do 15. února. "
        "Pokud ne, zadejte doklady = ne.", TAX,
        lambda rows, year: rows[-1].get("zadost") and rows[-1].get("priznani") != "misto"),
    "mesicniMzda.prohlaseni": Assumption(
        "mzda.prohlaseni", "U mzdy bez pole prohlaseni počítáme s podepsaným prohlášením poplatníka. "
        "Bez podpisu zaměstnavatel měsíční slevy neuplatní a zpravidla musíte podat přiznání.", TAX),
    "mesicniMzda.doplatekZdravotniho": Assumption(
        "mzda.minimum", "U mzdy bez doplatekZdravotniho se nepočítá případný doplatek do minima.",
        frozenset({"odvody", "tok"})),
    "firma.urazovePojisteni": Assumption(
        "mzda.urazove", "Náklad firmy nezahrnuje úrazové pojištění zaměstnanců. Doplňte urazovePojisteni.",
        COMPANY, stated("mzda")),
}

# Tyhle vychozi hodnoty hlasi primo vypocet, ktery je pouzil.
REPORTED = {
    "uzemiNemovitosti.mistniKoeficient": "model/CzTax/Property.lean",
    "formy.cinnost": "tools/legal_form.py",
    "formy.zdravotniPojisteniJinak": "tools/legal_form.py",
}

SILENT = {
    "hlavicka.korekce": "Rezim korekci uvadi hlavicka vystupu.",
    "rokRady.lhutaPriznani": "Lhutu v mesicich vystup vypisuje.",
    "spoluprace.jmenovatelPodilu": "Zapis celeho procenta.",
    "spolupraceRodiny.jmenovatelPodilu": "Zapis celeho procenta.",
    "osvc.vydaje": "Volba uzivatele. Skutecne vydaje musi zadat i s castkou.",
    "najem.vydaje": "Volba uzivatele. Skutecne vydaje musi zadat i s castkou.",
    "zustatekUctu.ucet": "Oznaceni jedineho uctu.",
    "mezisoucetUctu.ucet": "Oznaceni jedineho uctu.",
    "pohybUctu.ucet": "Oznaceni jedineho uctu.",
    "udalostBrokera.ucet": "Oznaceni jedineho uctu.",
    "osobni.invalidita": "Neuplatnena sleva.",
    "dar.osvobozeni": "Neuplatnene osvobozeni.",
    "rizikovaSmena.pocet": "Jeden radek je jedna smena.",
    "vztah.od": "Radek plati za cely mesic a jeho castku zadava uzivatel.",
    "doba.od": "Radek plati za cely mesic.",
    "mesicMzdy.od": "Radek plati za cely mesic a jeho castku zadava uzivatel.",
    "rocniZuctovani.priznani": "Volba uzivatele, jestli chce i priznani.",
    "zdrojFondu.zpusob": "Prisnejsi moznost. Porizeni pro pripad smrti osvobozuje kazdeho obmysleneho.",
    "dppo.podani": "Dan se nemeni a vypsana lhuta je ta nejblizsi.",
    "prodej.rezim": "Zdaneni potvrzuje povinna sazba.",
    "prodej.odberatel": "Ceskou dan potvrzuji povinna pole sazba a sDani.",
    "prodej.jednotek": "Kurz za jednu jednotku meny.",
    "nakup.jednotek": "Kurz za jednu jednotku meny.",
    "nakup.dodavatel": "Tuzemskeho dodavatele potvrzuje povinna dan z dokladu.",
    "nakup.pomer": "Rozsah naroku rika povinny ucel.",
    "vyuzitiMajetku.pomer": "Rozsah naroku rika povinny ucel.",
    "kurzOss.mena": "Kurz pro prodeje v korunach.",
}

# Mesicni zaznam ma vlastni slevy bez seznamu mesicu.
MONTHLY = {"mesicniMzda", "vztah"}


@lru_cache(maxsize=1)
def leading():
    """Skupiny, ze kterych vede cesta k oznamovanemu poli. Doklady DPH a vypisy brokera se diky tomu neprochazeji."""
    catalog = load_catalog()
    found = {key.partition(".")[0] for key in ANNOUNCED}
    while more := {name for name in catalog["skupiny"].keys() - found for group, definition in lineage(catalog, name)
                   if group in found or any(found.intersection(references(spec["typ"])) for spec in definition["pole"].values())}:
        found |= more
    return found


def omitted(kind, value, path="", rows=()):
    """Oznamovana pole, ktera v zadani chybeji, s cestou a se vsemi nadrazenymi zaznamy. Vlastni zaznam je posledni."""
    catalog = load_catalog()
    for option in variants(kind):
        if isinstance(option, dict):
            if "mapa" in option and isinstance(value, dict):
                for key, item in value.items():
                    yield from omitted(option["mapa"], item, f"{path}.{key}", rows)
            elif "seznam" in option and isinstance(value, list):
                for item in value:
                    yield from omitted(option["seznam"], item, path + "[]", rows)
        elif option in leading() and not isinstance(value, list):
            # Zkraceny zapis, treba priznak misto ditete, zadne pole objektu nema.
            row = value if isinstance(value, dict) else {}
            for group, definition in lineage(catalog, option):
                for name, spec in definition["pole"].items():
                    place = f"{path}.{name}" if path else name
                    if name not in row:
                        if f"{group}.{name}" in ANNOUNCED:
                            yield f"{group}.{name}", place, (*rows, row)
                    elif not (name == "osobni" and group in MONTHLY):
                        yield from omitted(spec["typ"], row[name], place, (*rows, row))


def of_members(subjects, values, members):
    """Zadani clenu v propojenem planu, deti, ktere uplatnuji v domacnosti, a uroky z jejich hypotek."""
    for key, subject in subjects.items():
        kind, record = subject["druh"], values.get(key, {})
        if key in members:
            yield from omitted(kind, record, key)
        elif kind == "domacnost":
            claimed = {child: row for child, row in record.get("deti", {}).items() if row.get("uplatnuje") in members}
            yield from omitted(kind, {"deti": claimed}, key)
        elif kind == "hypoteka":
            claimants = record["dluznici"] if record["uplatnuje"] == "rovnymDilem" else [record["uplatnuje"]]
            if set(claimants) & set(members):
                yield from omitted(kind, record, key)


def listed(names):
    *rest, last = names
    return " a ".join(filter(None, [", ".join(rest), last]))


def notices(places, year, purpose):
    """Jedna veta za vsechno, co pocitame za cely rok, a jedna za kazdou dalsi vynechanou hodnotu."""
    found = {}
    for field, place, rows in places:
        item = ANNOUNCED[field]
        if purpose in item.purposes and item.applies(rows, year):
            found.setdefault(item.code, []).append((item.text, place))
    for code, entries in found.items():
        message, place = entries[0]
        if code == WHOLE_YEAR:
            what = listed(dict.fromkeys(text for text, _ in entries))
            names = listed(dict.fromkeys(place.rpartition(".")[2] for _, place in entries))
            message = f"{what[0].upper()}{what[1:]} počítáme za celý rok. Pokud to neplatí, doplňte {names}."
        # U seznamu staci jeho nazev, chybejici pole rika veta.
        yield code, place.partition("[]")[0], message
