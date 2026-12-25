#!/usr/bin/env python3
"""Porovna vnejsi pripady s modelem a vypise, ktera pravidla a radky tabulky nektery pripad hlida.

Vnejsi pripad je synteticky vstup s hodnotami, ktere ukazal zdroj mimo tento repozitar: formular uradu,
uredni priklad, zkouska, vyukovy priklad, nezavisly model nebo soudni rozhodnuti. Zaznamy lezi ve slozkach
validation/formulare/, validation/priklady/ a validation/rozsudky/ a maji spolecny format popsany v doc/overeni.md.
"""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys

from model_cli import MODEL_BIN, ROOT, law_quotes, money_json
import receipt

VALIDATION = ROOT / "validation"
DOC = ROOT / "doc" / "overeni.md"
DOC_START, DOC_END = "<!-- vnejsi-pripady:zacatek -->", "<!-- vnejsi-pripady:konec -->"

# Druh zdroje a adresar, ve kterem jeho zaznamy lezi.
KINDS = {"formular": ("formulář", "formulare"), "uredni-priklad": ("úřední příklad", "priklady"),
         "zkouska": ("zkouška", "priklady"), "vyuka": ("výuka", "priklady"),
         "nezavisly-model": ("nezávislý model", "priklady"), "rozsudek": ("soudní rozhodnutí", "rozsudky")}
# Cim je vysledek v rozhodnuti podlozeny. Prevzata nesporna castka rika min nez castka, kterou soud sam dovodil.
SUPPORT = {"dovodil": "sám dovodil", "potvrdil": "potvrdil proti námitce", "nesporne": "převzal bez sporu"}
RULING_KEYS = {"cj", "den", "bod", "opora", "dalsiPostup"}
COMMANDS = ("dpfo", "propojene", "sro", "dph", "nemovitosti", "terminy", "prehled", "pausalni-zaloha")
RECORD_KEYS = {"zdroj", "prikaz", "radky", "priklady", "mimoModel"}
SOURCE_KEYS = {"druh", "nazev", "url", "struktura", "popisStruktury"}
CASE_KEYS = {"nazev", "popis", "url", "obdobi", "overeno", "obdobiModelu", "srovnatelnost", "varianta", "odhad",
             "vstup", "zadano", "hodnoty", "odchylky", "korekce", "duvodKorekci", "overujeKorekce", "rozhodnuti"}

FLAT, HEALTH, PENSION = receipt.FLAT, receipt.HEALTH, receipt.PENSION
DEADLINES = "CzLaw.DanovyRad.Deadlines."
# Deklarace, o ktere se opiraji prikazy bez dokladu. Rocni vypocet je uvadi v dokladu sam.
COMPANY = "CzLaw.Zdp.Dppo."
ACCIDENT = "CzLaw.UrazovePojisteni.Zamestnavatel."
SAVINGS = [(receipt.RULES[group][0], receipt.RULES[group][1]) for group in ("savings", "savings-payment")]
PROPERTY = "CzLaw.Dnv.Vypocet."
PROPERTY_FILING = "CzLaw.Dnv.Priznani."
# Sazby podle pismene listu. Ostatni pravidla se poznaji z jeho radku.
PROPERTY_RATES = {
    "A": "farmlandRate", "B": "grasslandRate", "C": "forestRate forestPrice", "E": "courtyardRate", "F": "buildingPlotRate",
    "G": "otherAreaRate", "Q": "miscellaneousRate", "W": "unusableRate", "X": "farmPavingRate", "Y": "otherPavingRate",
    "H": "houseRate", "I": "outbuildingRate outbuildingFree", "J": "cottageRate", "K": "cottageOutbuildingRate",
    "L": "garageRate", "V": "garageRate", "M": "farmingRate", "S": "farmingRate", "N": "industryRate", "T": "industryRate",
    "O": "businessRate", "U": "businessRate", "P": "otherBuildingRate", "R": "otherUnitRate", "Z": "otherUnitRate"}
DISTRIBUTION = "corporateRate corporateRounding corporateBase corporateTax dividendRate dividendWithholding"
COMMAND_RULES = {
    "propojene": [],
    "sro": [(COMPANY, DISTRIBUTION + " payroll"),
            ("CzLaw.SocialniPojistne.Zamestnanec.", "employerRate employeeRate month year"),
            ("CzLaw.ZdravotniPojistne.Zamestnanec.", "shares month")],
    "dph": [("CzLaw.Dph.Registrace.", "Registration.starts crossings immediateLimit turnoverLimit")],
    "nemovitosti": [(PROPERTY, "gross settle localFactor inflation officeTax"), (PROPERTY_FILING, "filing payments singleLimit collectedFrom")],
    # Radky formulare opisuje CzForms z tiskopisu, o pravidla CzLaw se neopiraji.
    "prehled": [],
    "terminy": [(DEADLINES, "Deadline.of holidays isWorkingDay lastDay monthsAfter")],
    "pausalni-zaloha": [(FLAT, "monthlyByYear flatAdvance taxAdvance"), (HEALTH, "flatAdvance flatBase ratePct advanceParts"),
                        (PENSION, "flatAdvance flatMonthlyBase advanceFor ratePct")],
}
SURCHARGE_RULES = [(FLAT, "surchargeAmount surchargeIncomeLimit withSurcharge")]

# Radky s mesicem, platcem, rokem ztraty nebo poradim nemovitosti tvori jeden druh radku.
FAMILIES = [(re.compile(r"^mzda \d+:"), "mzda N:"), (re.compile(r"^DPP \d+/\d+:"), "DPP N/N:"),
            (re.compile(r"^ztrata \d+:"), "ztrata N:"), (re.compile(r"^nemovitost \d+:"), "nemovitost N:"),
            (re.compile(r": zaloha \d+$"), ": zaloha N"), (re.compile(r"^OBZP: mesic \d+$"), "OBZP: mesic N")]


class CaseError(Exception):
    """Zaznam neodpovida formatu nebo se model lisi od zdroje bez zapsaneho duvodu."""


def form_number(token):
    """Cele castky lze predat zpet do JSON pro CLI. Zlomky v porovnavanych radcich zustavaji presne."""
    number = Decimal(token)
    return int(number) if number == number.to_integral_value() else number


def require(condition, message):
    if not condition:
        raise CaseError(message)


def names(groups):
    return {prefix + name for prefix, listed in groups for name in listed.split()}


def family(label):
    for pattern, replacement in FAMILIES:
        label = pattern.sub(replacement, label)
    return label


def read_record(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=form_number)


def record_paths():
    return sorted(path for directory in {d for _, d in KINDS.values()} for path in (VALIDATION / directory).glob("*.json"))


def check_record(record, directory=None):
    """Zdroj, prikaz a radky zaznamu. Vrati prikaz a selektory porovnavanych radku."""
    require(set(record) <= RECORD_KEYS and {"zdroj", "radky", "priklady"} <= set(record), "Neznama nebo chybejici pole zaznamu.")
    source = record["zdroj"]
    require(set(source) <= SOURCE_KEYS, "Nezname pole zdroje.")
    require(source.get("druh") in KINDS, "Zdroj nema znamy druh.")
    form = source["druh"] == "formular"
    for key in ("nazev", "url") + (("struktura",) if form else ()):
        require(isinstance(source.get(key), str) and source[key].strip(), f"Zdroj nema pole {key}.")
    require(form or "struktura" not in source, "Strukturu uvadi jen formular.")
    require(directory in (None, KINDS[source["druh"]][1]), "Zaznam lezi v adresari jineho druhu zdroje.")
    command = record.get("prikaz", "dpfo")
    require(command in COMMANDS, f"Neznamy prikaz {command}.")
    require(isinstance(record["priklady"], list) and record["priklady"], "Zaznam neobsahuje zadny overeny pripad.")
    for item in record.get("mimoModel", []):
        require(set(item) == {"nazev", "duvod"} and all(str(v).strip() for v in item.values()),
                "Cast mimo model potrebuje nazev a duvod.")
    selectors = {}
    for row, spec in record["radky"].items():
        require(set(spec) <= {"nazev", "model"} and spec.get("nazev", "").strip(), f"Radek {row} nema nazev.")
        if "model" in spec:
            selector = spec["model"]
            if isinstance(selector, dict):
                require(command == "dpfo" and set(selector) <= {"plus", "minus"} and (selector.get("plus") or selector.get("minus")),
                        f"Radek {row}: slozeny selektor ma seznam plus, minus nebo oba.")
            else:
                require(isinstance(selector, str) and selector.strip(), f"Radek {row}: prazdny selektor.")
            selectors[row] = selector
    return command, selectors


def check_ruling(kind, case):
    """Rozhodnuti soudu ma u kazdeho pripadu znacku, den, odstavec a oporu vysledku. Jine zdroje ho neuvadeji."""
    require(("rozhodnuti" in case) == (kind == "rozsudek"), "Udaje o rozhodnuti patri prave k soudnimu rozhodnuti.")
    if kind != "rozsudek":
        return
    ruling = case["rozhodnuti"]
    require(isinstance(ruling, dict) and set(ruling) == RULING_KEYS and all(isinstance(v, str) and v.strip() for v in ruling.values()),
            "Rozhodnuti potrebuje cj, den, bod, oporu a dalsi postup.")
    require(re.fullmatch(r"\d+ [A-Z][A-Za-z]* \d+/\d{4}-\d+", ruling["cj"]), "Cislo jednaci ma tvar 1 Afs 37/2023-30.")
    require(ruling["opora"] in SUPPORT, "Opora vysledku je dovodil, potvrdil nebo nesporne.")
    require(isinstance(case.get("url"), str) and case["url"].strip(), "Rozhodnuti potrebuje vlastni adresu.")
    try:
        date.fromisoformat(ruling["den"])
    except ValueError:
        raise CaseError("Den rozhodnuti musi byt datum ve tvaru RRRR-MM-DD.") from None


def check_case(record, command, selectors, case):
    """Udaje o overeni a vnitrni soulad jednoho pripadu. Vrati cisla porovnavanych radku."""
    required = {"nazev", "popis", "obdobi", "overeno", "obdobiModelu", "hodnoty", "varianta" if command == "dpfo" else "vstup"}
    require(required <= set(case) <= CASE_KEYS, "Neznama nebo chybejici pole pripadu.")
    check_ruling(record["zdroj"]["druh"], case)
    require(command == "dpfo" or not {"varianta", "odhad"} & set(case), "Variantu a odhad prijima jen rocni vypocet.")
    require(command == "dpfo" or not {"korekce", "duvodKorekci", "overujeKorekce"} & set(case),
            "Korekce prijima jen rocni vypocet.")
    mode = case.get("korekce", "formulare")
    require(mode in ("formulare", "zadne"), "Neznamy rezim korekci.")
    if mode == "zadne":
        why = case.get("duvodKorekci")
        require(isinstance(why, str) and why.strip(), "Vypnuti korekci potrebuje duvod.")
    else:
        require("duvodKorekci" not in case, "Duvod se uvadi jen pri vypnuti korekci.")
    require(command != "dpfo" or "vstup" not in case, "Rocni vypocet cte variantu, ne vstup.")
    require(case["popis"].strip(), "Chybi popis pripadu.")
    try:
        date.fromisoformat(case["overeno"])
    except (TypeError, ValueError):
        raise CaseError("Den overeni musi byt datum ve tvaru RRRR-MM-DD.") from None
    different_years = case["obdobi"] != case["obdobiModelu"]
    require(("srovnatelnost" in case) == different_years, "Srovnatelnost se uvadi prave pri ruznych obdobich.")
    require(not different_years or case["srovnatelnost"].strip(), "Chybi duvod srovnatelnosti ruznych obdobi.")
    form = record["zdroj"]["druh"] == "formular"
    require(not form or "zadano" in case, "Formular potrebuje seznam zadanych radku.")
    values, given, deviations = case["hodnoty"], case.get("zadano", {}), case.get("odchylky", {})
    model = deviations.get("model", {})
    if "odchylky" in case:
        require(set(deviations) == {"duvod", "model"} and deviations["duvod"].strip() and model,
                "Odchylka potrebuje duvod a hodnoty modelu.")
    compared = set(values) & set(selectors)
    require(compared - set(given), "Chybi porovnatelny radek, ktery zdroj dopocital.")
    require(set(values) <= set(record["radky"]), "Hodnota odkazuje na neznamy radek.")
    require(given.items() <= values.items(), "Zadane radky nejsou mezi odectenymi hodnotami.")
    require(set(model) <= compared, "Odchylka se tyka radku, ktery se neporovnava.")
    if "overujeKorekce" in case:
        targets = case["overujeKorekce"]
        require(form and not different_years and "odhad" not in case and mode == "formulare",
                "Korekce doklada jen formular z obdobi modelu bez odhadu.")
        require(isinstance(targets, dict) and targets and
                all(isinstance(row, str) and row in compared - given.keys() - model.keys() for row in targets.values()),
                "Doklad korekce potrebuje porovnany radek dopocitany formularem bez odchylky.")
    for row in compared:
        require(row not in model or model[row] != values[row], f"Radek {row}: zapsana odchylka se nelisi od zdroje.")
    return compared


def run(command, *args, data=None):
    process = subprocess.run([MODEL_BIN, command, *args], input=None if data is None else money_json(data),
                             text=True, encoding="utf-8", capture_output=True)
    if process.returncode:
        raise CaseError(f"prikaz {command}: {process.stderr.strip()}")
    return process.stdout


def cell(value):
    """Hodnota z dokladu: cele cislo, presny zlomek, text nebo None za pomlcku."""
    if isinstance(value, dict):
        return Fraction(value["citatel"], value["jmenovatel"])
    return value


def path_value(data, selector):
    """Hodnota na teckove ceste s indexy seznamu, napr. zdravotniZalohy[0].den."""
    for key, index in re.findall(r"([^.\[\]]+)|\[(\d+)\]", selector):
        data = data[int(index)] if index else data[key]
    return data


def text_values(output):
    """Radky textoveho vystupu ve tvaru nazev: hodnota."""
    values = {}
    for line in output.splitlines():
        label, separator, value = line.partition(": ")
        if separator:
            value = value.removesuffix(" Kč")
            values[label] = int(value.replace(" ", "")) if re.fullmatch(r"-?\d[\d ]*", value) else value
    return values


def row_lookup(rows):
    """Selektor rocniho vypoctu: nazev radku tabulky, nebo soucet a rozdil radku."""
    rows = {label: cell(value) for label, value in rows.items()}

    def lookup(selector):
        if isinstance(selector, dict):
            return sum(rows[label] for label in selector.get("plus", [])) - sum(rows[label] for label in selector.get("minus", []))
        return rows[selector]
    return lookup


def output_lookup(command, output, declared=None):
    """Selektor ostatnich prikazu nad jejich vystupem: cesta v JSON, nebo nazev radku textu."""
    if command == "pausalni-zaloha" or (command == "dph" and not output.lstrip().startswith("{")):
        return text_values(output).__getitem__
    data = json.loads(output, parse_float=form_number)

    if command == "propojene":
        require(len(data["varianty"]) == 1, "Vnejsi pripad vyzaduje jedinou variantu.")
        data = data["varianty"][0]
        index = {}
        for item in data["prevody"]:
            key = (item["platce"], item["id"], item["prijemce"])
            require(key not in index, "Opakovany prevod v propojenem vypoctu.")
            index[key] = item

    def lookup(selector):
        if command == "propojene":
            if selector.startswith("prevod."):
                _, payer, payment, recipient, path = selector.split(".", 4)
                row = index[payer, payment, recipient]
                if declared is not None and row["rezim"] == "plneniFondu":
                    declared.add(COMPANY + "trustProfit")
                    if path == "osvobozenyMajetek":
                        declared.add(COMPANY + "trustFree")
                return path_value(row, path)
            if declared is not None and selector.endswith((".souvisejici", ".osvobozeno")):
                declared.add(COMPANY + ("holdingCosts" if selector.endswith(".souvisejici") else "parentRelief"))
            if declared is not None and selector.endswith(".urazovePojisteni.sazbaPromile"):
                declared.update(names([(ACCIDENT, "annex rateOf")]))
            if declared is not None and ".urazovePojisteni.platby" in selector:
                declared.update(names([(ACCIDENT, "payment")]))
                if selector.endswith(".castka"):
                    declared.update(names([(ACCIDENT, "premium minimumPremium")]))
            if declared is not None and selector.endswith((".prispevkyNaSporeni", ".zaRok.sporeni")):
                declared.update(names(SAVINGS))
        # Lhuta i sazba nesou vlastni deklaraci, proto se dotcena pravidla ctou az u porovnane polozky.
        parent = path_value(data, selector.rpartition(".")[0]) if "." in selector else data
        if declared is not None and isinstance(parent, dict):
            declared.update(parent[key] for key in ("deklarace", "deklaraceSazby") if key in parent)
        return path_value(data, selector)
    return lookup


def command_arguments(command, data):
    """Argumenty prikazu bez souboru. Ostatni prikazy ctou vstup jako JSON."""
    if command != "pausalni-zaloha":
        return None
    require(set(data) <= {"rok", "pasmo", "eetOff"} and {"rok", "pasmo"} <= set(data), "Vstup pausalni zalohy ma rok, pasmo a volitelne eetOff.")
    return [str(data["rok"]), str(data["pasmo"])] + (["--eet-off", str(data["eetOff"])] if "eetOff" in data else [])


def annual_input(case):
    data = {"rok": case["obdobiModelu"], "korekce": case.get("korekce", "formulare"), "varianty": [case["varianta"]]}
    if "odhad" in case:
        data["odhad"] = case["odhad"]
    return data


def property_rules(data, result):
    """Pravidla dane z nemovitych veci, ktera se na listech opravdu uplatnila."""
    rules = {"shareMinimum"} if any(office["nejnizsiDan"] for office in result["kraje"]) else set()
    for sheet in result["listy"]:
        rows = sheet["radky"]
        rules.update(PROPERTY_RATES[sheet["pismeno"]].split())
        if "226" in rows:
            rules.update("Ground.rate Ground.unit landBase landRate landSheet".split())
            rules.update(["landRelief", "roundCents"] if "219" in rows else [])
            continue
        rules.update("Use.rate Use.scaled finalRate".split())
        rules.update(["storeyRate"] if "313" in rows else [])
        rules.update(["protectedFactor"] if sheet["pismeno"] in "JK" and "315" in rows else [])
        rules.update(["buildingRelief", "roundCents"] if "321" in rows else [])
        if "310" in rows:
            rules.update(["unitSheet", "unitFactor", "sharedLandFactor" if rows["310"] == Decimal("1.22") else "plainUnitFactor"])
            rules.update(["unitBusinessRate", "businessRate"] if "319" in rows else [])
        else:
            rules.update(["buildingSheet", "buildingArea"] + (["houseBusinessRate"] if "319" in rows else []))
    if any("zastaveno" in x for x in data.get("pozemky", [])):
        rules.add("taxableArea")
    submitted = any(office["podani"] for office in result["kraje"])
    return names([(PROPERTY, " ".join(rules)), (PROPERTY_FILING, "filingDay" if submitted else "")])


def bad_debt_rules(sales):
    """Pravidla oprav dane z nezaplacenych prodeju podle duvodu, obdobi plneni a dne opravy."""
    rules = set(("wording Ground.available effective Receivable.lost Receivable.portion Receivable.after extended limit "
                 "correctionYears additionalYears issueLimit issueDays").split())
    for sale in sales:
        steps = sale["nedobytnost"]
        old = sale["datum"] < "2025"
        for step in steps:
            late = step.get("doruceno", step["datum"]) >= "2027"
            rules.update({"exekuce": ["Ground.waiting", "longEnforcement" if old else "shortEnforcement"],
                          "odhad": ["Ground.waiting", "longEstimate" if old else "shortEstimate"] + ["smallestRevision"] * (len(steps) > 1),
                          "zastavenaJinaExekuce": ["Ground.waiting", "thirdMonth", "recent"],
                          "jinaExekuce": ["Ground.waiting", "thirdMonth", "shortEnforcement"],
                          "vyzvy": ["Ground.waiting", "smallEnough", "withinYear", "onTime"] +
                          (["shortReminder", "smallClaim", "yearlyClaims"] if late else ["longReminder", "smallClaim2026", "yearlyClaims2026"]),
                          }.get(step["duvod"], []))
    return names([("CzLaw.Dph.NedobytnePohledavky.", " ".join(sorted(rules)))])


def evaluate(command, cases):
    """Spocita pripady jednoho zaznamu. Vrati cteni hodnot, mnozinu deklaraci a provedene korekce."""
    results = [None] * len(cases)
    if command == "dpfo":
        batches = defaultdict(list)
        for i, case in enumerate(cases):
            batches[(case["obdobiModelu"], money_json(case.get("odhad")), case.get("korekce", "formulare"))].append(i)
        for indexes in batches.values():
            data = dict(annual_input(cases[indexes[0]]), varianty=[cases[i]["varianta"] for i in indexes])
            receipt_data = json.loads(run("--json", "-", data=data))
            if len(receipt_data["varianty"]) != len(indexes):
                raise CaseError("Varianta pripadu se rozpadla na vice sloupcu, napr. spolupraci. Zapis kazdou osobu zvlast.")
            for i, variant in zip(indexes, receipt_data["varianty"]):
                results[i] = (row_lookup(variant["radky"]), set(variant["deklarace"]), variant["korekce"])
        return results
    for i, case in enumerate(cases):
        data = case["vstup"]
        if command == "propojene":
            require(data["rok"] == case["obdobiModelu"], "Nesouhlasi rok propojeneho vstupu.")
        declared = names(COMMAND_RULES[command])
        if command == "sro" and "vyplacenyPodil" in data:
            declared = names([(COMPANY, "dividendBase dividendRate dividendWithholding")])
        elif command == "sro" and data.get("mesicniMzda") == 0:
            declared = names([(COMPANY, DISTRIBUTION)])
        if command == "dph" and data["rok"] <= 2024:
            declared.discard("CzLaw.Dph.Registrace.immediateLimit")
            if "plneni" in data:
                declared.add("CzLaw.Dph.Tuzemsko.application")
        if command == "dph" and "plneni" not in data:
            rules = "periods quarterlyAt deadline line balance status"
            if data.get("prodeje") or data.get("nakupy"):
                rules += " rates standardRate"
            if data.get("prodeje"):
                rules += " included price taxPoint advances settle remaining"
            foreign = [x for x in data.get("nakupy", []) if x.get("dodavatel", "tuzemsky") != "tuzemsky"]
            transferred = [x for x in data.get("prodeje", []) + data.get("nakupy", []) if "preneseni" in x]
            assumed = [x for x in data.get("nakupy", []) if x in transferred and not x.get("dan")]
            opened = [x for x in data.get("nakupy", []) if "zbyvaKRegistraci" in x]
            domestic = [x for x in data.get("nakupy", []) if x not in foreign + assumed + opened]
            if any(x.get("vybranyAutomobil") for x in data.get("nakupy", [])):
                declared |= names([("CzLaw.Dph.Majetek.", "carLimit carLimited carTax")])
            if opened:
                declared |= names([("CzLaw.Dph.Majetek.", "eligible within recentMonths opening" +
                                    (" remaining span movableYears" if any(x.get("majetek") for x in opened) else ""))])
            if data.get("nakupy"):
                rules += " entitlement"
            if domestic:
                rules += " claimLimit latestPeriod"
                if any(x.get("uplatneni") for x in domestic):
                    rules += " permitted"
            abroad = [x for x in data.get("prodeje", []) if x.get("odberatel", "tuzemsky") != "tuzemsky" or "plneni" in x]
            if foreign or abroad:
                declared |= names([("CzLaw.Dph.MistoPlneni.", "general place"), ("CzLaw.Dph.PrijateSluzby.",
                                    "Step.amount prepaid completionDay statusDay identifiedFrom events")])
                if "platceOd" not in data:
                    declared.add("CzLaw.Dph.PrijateSluzby.registrationDeadline")
            if foreign:
                services = "scope yearEnds liable"
                if "platceOd" not in data:
                    services += " identifiedPeriods"
                if any(x.get("uplatneni") for x in foreign):
                    services += " claimable"
                if data.get("opravy"):
                    services += " ownCorrection"
                declared |= names([("CzLaw.Dph.PrijateSluzby.", services)])
            if abroad:
                declared |= names([("CzLaw.Dph.MistoPlneni.", "inTurnover"),
                                   ("CzLaw.Dph.PoskytnuteSluzby.", "identifies reported declares ownYearEnds ownScope")])
                if any("dic" in x for x in abroad):
                    declared |= names([("CzLaw.Dph.PoskytnuteSluzby.", "reportPeriod reportTotal")])
            exempt = [x for x in data.get("prodeje", []) if x.get("rezim", "zdanitelne") != "zdanitelne"]
            cut = [x for x in data.get("nakupy", []) if x["ucel"] == "kraceny"]
            partial = cut + [x for x in data.get("nakupy", []) if "pomer" in x or "skutecnyPomer" in x]
            shares = "exemptPostings " if exempt else ""
            if exempt or cut:
                shares += "coefficient credits exempts yearly lifted percent "
            if partial:
                shares += "proportional sameYear "
            if any("skutecnyPomer" in x for x in partial):
                shares += "revises settlementDay "
            if cut:
                shares += "settlement "
            if any("koeficientUplatneni" in x for x in cut):
                shares += "alignment "
            declared |= names([("CzLaw.Dph.Kraceni.", shares)])
            if transferred:
                declared |= names([("CzLaw.Dph.Preneseni.", "selected selectedLimit obstacle settlement")])
            if any(x.get("uplatneni") for x in assumed):
                declared.add("CzLaw.Dph.PrijateSluzby.claimable")
            if {x["puvodni"] for x in data.get("opravy", [])} & {x["id"] for x in assumed}:
                declared.add("CzLaw.Dph.PrijateSluzby.ownCorrection")
            if data.get("ctvrtletne"):
                rules += " quarterLimit2024 admissible" if data["rok"] <= 2024 else " quarterLimit admissible"
            declared |= names([("CzLaw.Dph.Tuzemsko.", rules)])
        arguments = command_arguments(command, data)
        if arguments is None:
            output = run(command, "-", data=data)
        else:
            output = run(command, *arguments)
            declared |= names(receipt.BAND_RULES[("band-first", "band-second", "band-third")[data["pasmo"] - 1]])
            if "eetOff" in data:
                declared |= names(SURCHARGE_RULES)
        if command == "nemovitosti":
            declared |= property_rules(data, json.loads(output, parse_float=form_number))
        if command == "dph" and '"vyrovnani"' in output:
            declared |= names([("CzLaw.Dph.Majetek.", "levelled levelling")])
        if command == "dph" and '"neuhrazeno"' in output:
            due = [x for x in data.get("nakupy", []) if "splatnost" in x or "splatky" in x]
            late = any(x["datum"] >= "2027" for x in due)
            rules = "grace lapse " + ("shortGrace" if late else "longGrace") if due else ""
            changed = [e for x in json.loads(output)["nakupy"] for e in x.get("neuhrazeno", {}).get("zmeny", [])]
            if changed:
                rules += " share Withheld.after"
            supplier = [e for e in changed if "podleDodavatele" in e]
            if len(supplier) < len(changed):
                rules += " changes Part.unpaid"
            if any("nejpozdeji" in e for e in changed if e not in supplier):
                rules += " restored restoreLimit"
            if supplier:
                rules += " applied documentless"
            if any("nejpozdeji" in e for e in supplier):
                rules += " increaseLimit" + (" increaseYears" if any(x["datum"] < "2025" for x in data["nakupy"]) else "")
            if any(step.get("postoupeno") for x in data["nakupy"] for step in x.get("nedobytnost", [])):
                rules += " assigned"
            declared |= names([("CzLaw.Dph.Pohledavky.", rules)])
        if command == "dph" and '"zmeny"' in output and any("nedobytnost" in x for x in data.get("prodeje", [])):
            declared |= bad_debt_rules([x for x in data["prodeje"] if "nedobytnost" in x])
        if command == "dph" and '"zruseniRegistrace"' in output:
            declared.add("CzLaw.Dph.Tuzemsko.standing")
            closed = [x for x in data.get("nakupy", []) if "zbyvaKeZruseni" in x or x.get("majetek")]
            rules = "closing" if closed else ""
            if any(x.get("vUzivani") for x in closed):
                rules += " idleMonths recentMonths smallClaim"
            if any(x.get("majetek") for x in closed):
                rules += " indicator remaining span" + (" immovableYears" if any(x.get("nemovitost") for x in closed) else "")
                rules += " movableYears" if any(x.get("majetek") and not x.get("nemovitost") for x in closed) else ""
            if any("dluhKeZruseni" in x for x in data.get("nakupy", [])):
                rules += " unpaid owed debtYears"
            declared |= names([("CzLaw.Dph.Majetek.", rules)])
        if command == "dph" and '"uprava"' in output:
            changed = "indicator adjustment tolerance remaining span " + ("immovableYears" if '"lhutaLet":10' in output.replace(" ", "") else "movableYears")
            changed += " single" if '"jednorazova":true' in output.replace(" ", "") else " annual adjustable"
            if any("hodnotaOpravy" in x for x in data.get("nakupy", [])):
                changed += " majorRepair"
            declared |= names([("CzLaw.Dph.Majetek.", changed)])
        if command == "dph" and '"prodejDoEu"' in output:
            declared |= names([("CzLaw.Dph.JednoSpravniMisto.", consumer_rules(data, json.loads(output)))])
        if command == "dph" and '"kontrolniHlaseni"' in output:
            control = "stated statementPeriod statementDeadline amendment"
            if '"nasledna"' in output:
                control += " subsequentDeadline"
            declared |= names([("CzLaw.Dph.KontrolniHlaseni.", control)])
        results[i] = (output_lookup(command, output, declared), declared, [])
    return results


def consumer_rules(data, result):
    """Pravidla prodeje spotrebitelum do EU, ktera vysledek opravdu pouzil."""
    rules = "euroLimit Tally.add Tally.foreign destinations" if result["prodejDoEu"]["roky"] else ""
    if any("stat" in row for row in result["prodeje"]):
        rules += " selected scope"
    if "oss" in result:
        rules += " period returnDeadline payable inEuro ratePeriod"
        rules += " registeredFrom applicationDeadline" if "ossPrihlaska" in data else ""
        rules += " validRate" if data.get("kurzyOss") else ""
        rules += " correctedIn correctionLimit correctionYears" if any(p["opravy"] for p in result["oss"]["priznani"]) else ""
    return rules


def compared_values(record, command, selectors, case, lookup):
    """Hodnoty modelu na porovnavanych radcich pripadu."""
    values = {}
    for row in sorted(check_case(record, command, selectors, case)):
        try:
            values[row] = lookup(selectors[row])
        except (KeyError, IndexError, TypeError):
            raise CaseError(f"radek {row}: model nevypsal {selectors[row]!r}") from None
    return values


def compare(record, command, selectors, case, lookup):
    """Porovna radky pripadu. Vrati pocet porovnanych hodnot a pocet zapsanych odchylek."""
    model = case.get("odchylky", {}).get("model", {})
    values = compared_values(record, command, selectors, case, lookup)
    for row, actual in values.items():
        expected = model.get(row, case["hodnoty"][row])
        if isinstance(actual, (int, Fraction)) and not isinstance(actual, bool) and isinstance(expected, (int, Decimal)):
            actual, expected = Fraction(actual), Fraction(expected)
        if actual != expected:
            noted = " podle zapsane odchylky" if row in model else ""
            shown = [float(v) if isinstance(v, Fraction) and v.denominator != 1 else v for v in (actual, expected)]
            raise CaseError(f"radek {row} ({selectors[row]}): model {shown[0]}, ocekavano{noted} {shown[1]}")
    return len(values), len(model)


def rule_declarations(quotes):
    return {name for quote in quotes if quote["kind"] == "rule" for name in quote["ids"]}


def required_evidence(rules):
    """Kazde pravidlo musi mit vlastni doklad pro kazde deklarovane obdobi."""
    required = set()
    seen = set()
    for rule in rules:
        key = rule["id"]
        require(key not in seen and rule["overenoProObdobi"], f"Nejedinecna korekce nebo chybejici obdobi: {key}")
        seen.add(key)
        documents = rule.get("dokladyPodleRoku", {})
        required.update((key, documents.get(str(year), rule["doklad"]), year) for year in rule["overenoProObdobi"])
    return required


def evidence(name, case, selectors, changes, original):
    """Doklad musi zmenit i skutecne porovnany radek proti cistemu vypoctu."""
    found = set()
    for key, row in case["overujeKorekce"].items():
        year = case["obdobi"]
        require(any(c["id"] == key and c["overeno"] and year in c["overenoProObdobi"] and c["doklad"] == name
                    and cell(c["presne"]) != cell(c["podleFormulare"]) for c in changes),
                f"{key}: korekce chybi v dokladu nebo nezmenila hodnotu.")
        require(original(selectors[row]) != Fraction(case["hodnoty"][row]),
                f"{key}: radek {row} se shoduje i bez korekci.")
        found.add((key, name, year))
    return found


def collect(paths=None):
    """Projde vsechny zaznamy. Vrati souhrn po zdrojich, dotcene deklarace, porovnane radky a chyby."""
    sources, touched, rows, errors = [], set(), set(), []
    found = set()
    rules = json.loads(run("korekce"))
    required = required_evidence(rules)
    known = {r["id"] for r in rules}
    for path in record_paths() if paths is None else paths:
        name = str(path.relative_to(ROOT))
        try:
            record = read_record(path)
            command, selectors = check_record(record, path.parent.name)
            for case in record["priklady"]:
                check_case(record, command, selectors, case)
            outcomes = evaluate(command, record["priklady"])
            probes = {i: dict(case, korekce="zadne") for i, case in enumerate(record["priklady"]) if "overujeKorekce" in case}
            originals = dict(zip(probes, evaluate(command, list(probes.values()))))
        except (CaseError, ValueError, KeyError) as error:
            errors.append(f"{name}: {error}")
            continue
        entry = {"soubor": name, "druh": record["zdroj"]["druh"], "nazev": record["zdroj"]["nazev"], "url": record["zdroj"]["url"],
                 "prikaz": command, "pripady": 0, "hodnoty": 0, "dopocitane": 0, "odchylky": 0, "mimoModel": len(record.get("mimoModel", [])),
                 "opory": [case["rozhodnuti"]["opora"] for case in record["priklady"] if "rozhodnuti" in case]}
        for i, (case, (lookup, declared, changes)) in enumerate(zip(record["priklady"], outcomes)):
            try:
                compared, deviations = compare(record, command, selectors, case, lookup)
                for change in changes:
                    require(change["id"] in known, f"Neznama korekce {change['id']}.")
                if i in originals:
                    found.update(evidence(name, case, selectors, changes, originals[i][0]))
            except (CaseError, KeyError) as error:
                errors.append(f"{name}: {case['nazev']}: {error}")
                continue
            used = set(case["hodnoty"]) & set(selectors)
            entry["pripady"] += 1
            entry["hodnoty"] += compared
            entry["dopocitane"] += len(used - set(case.get("zadano", {})))
            entry["odchylky"] += deviations
            touched |= declared
            if command == "dpfo":
                for row in used:
                    selector = selectors[row]
                    labels = selector.get("plus", []) + selector.get("minus", []) if isinstance(selector, dict) else [selector]
                    rows.update(family(label) for label in labels)
        sources.append(entry)
    if paths is None:
        errors.extend(f"Chybi doklad korekce {key} v {name} za rok {year}." for key, name, year in sorted(required - found))
        errors.extend(f"Neznama korekce {key} v {name} za rok {year}." for key, name, year in sorted(found - required))
    return sources, touched, rows, errors


def summary(sources, touched, rows, rules):
    """Souhrn pro just check a tabulky pro dokumentaci ze stejnych cisel."""
    table = []
    for label in json.loads(run("radky")):
        if family(label) not in table:
            table.append(family(label))
    bare_rules = sorted(rules - touched)
    bare_rows = [label for label in table if label not in rows]
    total = {key: sum(s[key] for s in sources) for key in ("pripady", "hodnoty", "dopocitane", "odchylky", "mimoModel")}
    lines = [f"Vnejsi pripady: {len(sources)} zdroju, {total['pripady']} pripadu, {total['hodnoty']} porovnanych hodnot "
             f"({total['dopocitane']} dopocital zdroj), {total['odchylky']} odchylek s duvodem, {total['mimoModel']} casti mimo model."]
    doc = ["| Druh zdroje | Zdrojů | Případů | Porovnaných hodnot | Z toho dopočítal zdroj | Odchylek s důvodem | Částí mimo model |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for kind, (title, _) in KINDS.items():
        group = [s for s in sources if s["druh"] == kind]
        if not group:
            continue
        sums = [sum(s[key] for s in group) for key in ("pripady", "hodnoty", "dopocitane", "odchylky", "mimoModel")]
        lines.append(f"  {kind}: {len(group)} zdroju, {sums[0]} pripadu, {sums[1]} hodnot ({sums[2]} dopocital zdroj), "
                     f"{sums[3]} odchylek, {sums[4]} mimo model")
        doc.append(f"| {title} | {len(group)} | " + " | ".join(map(str, sums)) + " |")
    doc.append(f"| **celkem** | **{len(sources)}** | " + " | ".join(f"**{total[key]}**" for key in total) + " |")
    support = Counter(kind for s in sources for kind in s["opory"])
    if support:
        doc += ["", "Výsledek v soudních rozhodnutích: " + ", ".join(f"{text} {support[kind]}×" for kind, text in SUPPORT.items()) + "."]
    lines.append(f"Deklarace s oporou pravidla: {len(rules)}, pripady se dotknou {len(rules & touched)}. Bez pripadu {len(bare_rules)}:")
    lines += ["  " + name for name in bare_rules]
    lines.append(f"Radky tabulky: {len(table)} druhu, pripady porovnavaji {len(table) - len(bare_rows)}. Bez porovnani {len(bare_rows)}:")
    lines += ["  " + label for label in bare_rows]
    doc += ["", f"Z {len(rules)} deklarací s oporou pravidla se varianty vnějších případů dotknou {len(rules & touched)}.",
            f"Z {len(table)} druhů řádků tabulky porovnávají případy {len(table) - len(bare_rows)}.", "",
            "<details>", "<summary>Jednotlivé zdroje a odkazy na záznamy</summary>", "",
            "| Zdroj | Druh | Příkaz | Případů | Hodnot | Odchylek | Záznam |", "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for s in sources:
        doc.append(f"| [{s['nazev']}]({s['url']}) | {KINDS[s['druh']][0]} | `{s['prikaz']}` | {s['pripady']} | {s['hodnoty']} | "
                   f"{s['odchylky']} | [{Path(s['soubor']).name}](../{s['soubor']}) |")
    doc += ["", "</details>"]
    return lines, doc


def project_scope(sources, rules, quotes, proofs):
    """Tytez pocty pro README a pro anglickou stranku o dukazech."""
    general = sum(p["druh"] == "obecna" for p in proofs.values())
    examples = len(proofs) - general
    cases = sum(s["pripady"] for s in sources)
    czech = ["| Co ověřujeme | Počet | Co počítáme do přehledu |",
             "| --- | ---: | --- |",
             f"| [Pravidla](doc/overeni.md#citace) | {len(rules)} | Deklarace s citací pravidla včetně konstant |",
             f"| [Důkazy](doc/overeni.md#věty) | {len(proofs)} | Veřejné věty v Leanu, z toho {general} obecných a "
             f"{examples} konkrétních příkladů |",
             f"| [Citace](doc/overeni.md#citace) | {len(quotes)} | Úryvky porovnávané s e-Sbírkou včetně podmínek a výluk |",
             f"| [Vnější případy](doc/overeni.md#přehled-a-pokrytí) | {cases} | Zadání s doloženým výsledkem "
             "včetně vysvětlených odchylek |"]
    english = ["| Evidence | Count | What is counted |",
               "| --- | ---: | --- |",
               f"| Theorems | {len(proofs)} | Public theorems, {general} with parameters and {examples} about concrete cases |",
               f"| Rules | {len(rules)} | Lean declarations backed by a quotation of the rule, including constants |",
               f"| Quotations | {len(quotes)} | Verbatim excerpts, including conditions and provisions left out of the model |",
               f"| Outside cases | {cases} | Inputs with a published result, including explained differences |"]
    return czech, english


def update_block(path, begin, finish, doc, write):
    text = path.read_text(encoding="utf-8")
    start, end = text.find(begin), text.find(finish)
    if start < 0 or end < start or text.count(begin) != 1 or text.count(finish) != 1:
        raise CaseError(f"{path.name}: chybi nebo se opakuji znacky prehledu")
    start += len(begin)
    block = "\n\n" + "\n".join(doc) + "\n\n"
    if text[start:end] != block:
        if not write:
            sys.exit(f"{path.relative_to(ROOT)}: prehled neodpovida zaznamum, obnov ho volbou --write-doc")
        path.write_text(text[:start] + block + text[end:], encoding="utf-8")


def main(arguments):
    if arguments not in ([], ["--write-doc"]):
        sys.exit("pouziti: external_cases.py [--write-doc]")
    sources, touched, rows, errors = collect()
    if errors:
        sys.exit("\n".join(errors))
    quotes = law_quotes()["quotes"]
    rules = rule_declarations(quotes)
    lines, doc = summary(sources, touched, rows, rules)
    czech, english = project_scope(sources, rules, quotes, json.loads(run("vety")))
    update_block(DOC, DOC_START, DOC_END, doc, bool(arguments))
    for path, overview in ((ROOT / "README.md", czech), (ROOT / "doc/what-lean-proves.md", english)):
        update_block(path, "<!-- rozsah:zacatek -->", "<!-- rozsah:konec -->", overview, bool(arguments))
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except CaseError as error:
        sys.exit(str(error))
