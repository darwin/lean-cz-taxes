"""Deklarace dotcene vnejsimi pripady bez rocniho dokladu."""

from decimal import Decimal

from case_vat import vat_input_rules, vat_output_rules
import receipt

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
    "nemovitosti": [(PROPERTY, "gross settle localFactor inflation officeTax"), (PROPERTY_FILING, "filing payments singleLimit collectedFrom")],
    # Radky formulare opisuje CzForms z tiskopisu, o pravidla CzLaw se neopiraji.
    "prehled": [],
    "terminy": [(DEADLINES, "Deadline.of holidays isWorkingDay lastDay monthsAfter")],
    "pausalni-zaloha": [(FLAT, "monthlyByYear flatAdvance taxAdvance"), (HEALTH, "flatAdvance flatBase ratePct advanceParts"),
                        (PENSION, "flatAdvance flatMonthlyBase advanceFor ratePct")],
}
SURCHARGE_RULES = [(FLAT, "surchargeAmount surchargeIncomeLimit withSurcharge")]


def names(groups):
    return {prefix + name for prefix, listed in groups for name in listed.split()}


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


def depreciation_rules(cards, assets):
    """Odpisy v prikazu sro, ktery pracuje s kalendarnim rokem."""
    rules = "schedules eligible charge bounded allowedRatio"
    for card, asset in zip(cards, assets):
        if card["druh"] != "stavba":
            rules += " threshold"
        if card["druh"] == "m1" and card["zarazeno"] >= "2024-01-01":
            rules += " vehicleLimit"
            if "cenaVozidla" in card:
                rules += " priceRatio"
        if asset["zpusobile"] and not card.get("prerusit"):
            rules += " annual raised"
            if card["metoda"] == "mimoradna" and (card["skupina"] != 1 or card["zarazeno"] >= "2024-01-01"):
                rules += " earlyRate lateRate"
    return names([("CzLaw.Zdp.Odpisy.", rules)])


def input_rules(command, data):
    """Pravidla rozpoznatelna z prikazu a jeho vstupu."""
    if command == "dph":
        return vat_input_rules(data)
    if command == "sro":
        if "vyplacenyPodil" in data:
            return names([(COMPANY, "dividendBase dividendRate dividendWithholding")])
        if data.get("mesicniMzda") == 0:
            return names([(COMPANY, DISTRIBUTION)])
    return names(COMMAND_RULES[command])


def output_rules(command, data, output, result):
    """Dalsi pravidla podle vysledku prikazu."""
    if command == "dph":
        return vat_output_rules(data, output, result)
    if command == "sro" and data.get("majetek"):
        return depreciation_rules(data["majetek"], result["majetek"])
    if command == "nemovitosti":
        return property_rules(data, result)
    if command == "pausalni-zaloha":
        band = ("band-first", "band-second", "band-third")[data["pasmo"] - 1]
        declared = names(receipt.band_rules(data["rok"])[band])
        if "eetOff" in data:
            declared |= names(SURCHARGE_RULES)
        return declared
    return set()


def transfer_rules(row, path):
    if row["rezim"] != "plneniFondu":
        return set()
    rules = {COMPANY + "trustProfit"}
    if path == "osvobozenyMajetek":
        rules.add(COMPANY + "trustFree")
    return rules


def linked_rules(selector):
    """Pravidla propojeneho vypoctu hlidana az prectenim konkretniho radku."""
    declared = set()
    if selector.endswith((".souvisejici", ".osvobozeno")):
        declared.add(COMPANY + ("holdingCosts" if selector.endswith(".souvisejici") else "parentRelief"))
    if selector.endswith(".urazovePojisteni.sazbaPromile"):
        declared.update(names([(ACCIDENT, "annex rateOf")]))
    if ".urazovePojisteni.platby" in selector:
        declared.add(ACCIDENT + "payment")
        if selector.endswith(".castka"):
            declared.update(names([(ACCIDENT, "premium minimumPremium")]))
    if selector.endswith((".prispevkyNaSporeni", ".zaRok.sporeni")):
        declared.update(names(SAVINGS))
    return declared
