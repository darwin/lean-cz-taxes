"""Deklarace dotcene vnejsimi pripady bez rocniho dokladu."""

from decimal import Decimal
import json

from case_records import form_number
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
    "dph": [("CzLaw.Dph.Registrace.", "Registration.starts crossings immediateLimit turnoverLimit")],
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


def input_rules(command, data):
    """Pravidla rozpoznatelna z prikazu a jeho vstupu."""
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
    return declared


def output_rules(command, data, output):
    """Dalsi pravidla podle vysledku prikazu."""
    declared = set()
    if command == "pausalni-zaloha":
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
    return declared
