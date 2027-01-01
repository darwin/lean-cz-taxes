"""Deklarace dotcene vnejsimi pripady DPH podle vstupnich dokladu a vysledku modelu."""


def declarations(topic, listed):
    return {f"CzLaw.Dph.{topic}.{name}" for name in listed.split()}


def domestic_rules(data, domestic):
    """Tuzemske priznani a narok na odpocet z beznych nakupu."""
    rules = "periods quarterlyAt deadline line balance status"
    if data.get("prodeje") or data.get("nakupy"):
        rules += " rates standardRate"
    if data.get("prodeje"):
        rules += " included price taxPoint advances settle remaining"
    if data.get("nakupy"):
        rules += " entitlement"
    if domestic:
        rules += " claimLimit latestPeriod"
        if any(x.get("uplatneni") for x in domestic):
            rules += " permitted"
    if data.get("ctvrtletne"):
        rules += " quarterLimit2024 admissible" if data["rok"] <= 2024 else " quarterLimit admissible"
    return declarations("Tuzemsko", rules)


def opening_rules(purchases, opened):
    rules = "carLimit carLimited carTax" if any(x.get("vybranyAutomobil") for x in purchases) else ""
    if opened:
        rules += " eligible within recentMonths opening"
        if any(x.get("majetek") for x in opened):
            rules += " remaining span movableYears"
    return declarations("Majetek", rules)


def cross_border_rules(data, foreign, abroad):
    """Sluzby prijate ze zahranici a poskytnute do zahranici."""
    foreign = [x for x in foreign if x.get("plneni") != "zbozi"]
    abroad = [x for x in abroad if x.get("druh") != "zbozi"]
    if not (foreign or abroad):
        return set()
    declared = declarations("MistoPlneni", "general place")
    declared |= declarations("PrijateSluzby", "Step.amount prepaid completionDay statusDay identifiedFrom events")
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
        declared |= declarations("PrijateSluzby", services)
    if abroad:
        declared.add("CzLaw.Dph.MistoPlneni.inTurnover")
        declared |= declarations("PoskytnuteSluzby", "identifies reported declares ownYearEnds ownScope")
        if any("dic" in x for x in abroad):
            declared |= declarations("PoskytnuteSluzby", "reportPeriod reportTotal")
    return declared


def goods_rules(result):
    """Dovoz vychazi z celni hodnoty. U porizeni z EU se den priznani urcuje az u zdaneneho nakupu."""
    rules = ""
    for purchase in result.get("nakupy", []):
        if "dovoz" in purchase:
            rules += " Import.base"
        elif "odkud" in purchase:
            rules += " scope"
            if purchase["odkud"] == "jinyStatEU" and purchase["dodavatel"] == "registrovanyVEu":
                rules += " acquisitionLimit taxableFrom taxedAcquisition"
                if any(step["radek"] in (3, 4) for step in purchase["udalosti"]):
                    rules += " declaredOn acquiredOn"
    for sale in result.get("prodeje", []):
        if "kam" in sale:
            rules += " exemption"
        if sale.get("rezim") in ("dodaniDoEu", "vyvoz"):
            rules += " suppliedOn"
        if sale.get("rezim") == "dodaniDoEu":
            rules += " declaredOn"
    if result.get("souhrnnaHlaseni"):
        rules += " reportPeriod reportDeadline"
    return declarations("Zbozi", rules)


def partial_deduction_rules(sales, purchases):
    exempt = [x for x in sales if x.get("rezim", "zdanitelne") != "zdanitelne"]
    cut = [x for x in purchases if x["ucel"] == "kraceny"]
    partial = cut + [x for x in purchases if "pomer" in x or "skutecnyPomer" in x]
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
    return declarations("Kraceni", shares)


def reverse_charge_rules(data, assumed):
    declared = set()
    if any("preneseni" in x for x in data.get("prodeje", []) + data.get("nakupy", [])):
        declared |= declarations("Preneseni", "selected selectedLimit obstacle settlement")
    if any(x.get("uplatneni") for x in assumed):
        declared.add("CzLaw.Dph.PrijateSluzby.claimable")
    if {x["puvodni"] for x in data.get("opravy", [])} & {x["id"] for x in assumed}:
        declared.add("CzLaw.Dph.PrijateSluzby.ownCorrection")
    return declared


def vat_input_rules(data):
    """Samotny obrat pro registraci nema priznani ani jednotlive doklady."""
    declared = declarations("Registrace", "Registration.starts crossings immediateLimit turnoverLimit")
    if data["rok"] <= 2024:
        declared.discard("CzLaw.Dph.Registrace.immediateLimit")
        if "plneni" in data:
            declared.add("CzLaw.Dph.Tuzemsko.application")
    if "plneni" in data:
        return declared
    sales, purchases = data.get("prodeje", []), data.get("nakupy", [])
    abroad = [x for x in sales if x.get("odberatel", "tuzemsky") != "tuzemsky" or "plneni" in x]
    foreign = [x for x in purchases if x.get("dodavatel", "tuzemsky") != "tuzemsky"]
    assumed = [x for x in purchases if "preneseni" in x and not x.get("dan")]
    opened = [x for x in purchases if "zbyvaKRegistraci" in x]
    special = foreign + assumed + opened
    domestic = [x for x in purchases if x not in special]
    declared |= domestic_rules(data, domestic)
    declared |= opening_rules(purchases, opened)
    declared |= cross_border_rules(data, foreign, abroad)
    declared |= partial_deduction_rules(sales, purchases)
    declared |= reverse_charge_rules(data, assumed)
    return declared


def debt_step_rules(step, old, revised):
    """Rozhoduje obdobi plneni, u vyzev take den doruceni opravy."""
    late = step.get("doruceno", step["datum"]) >= "2027"
    reason = step["duvod"]
    if reason == "exekuce":
        return "Ground.waiting " + ("longEnforcement" if old else "shortEnforcement")
    if reason == "odhad":
        estimate = "longEstimate" if old else "shortEstimate"
        return "Ground.waiting " + estimate + (" smallestRevision" if revised else "")
    if reason == "zastavenaJinaExekuce":
        return "Ground.waiting thirdMonth recent"
    if reason == "jinaExekuce":
        return "Ground.waiting thirdMonth shortEnforcement"
    if reason == "vyzvy":
        limits = "shortReminder smallClaim yearlyClaims" if late else "longReminder smallClaim2026 yearlyClaims2026"
        return "Ground.waiting smallEnough withinYear onTime " + limits
    return ""


def bad_debt_rules(sales):
    """Pravidla oprav dane z nezaplacenych prodeju."""
    topic = "NedobytnePohledavky"
    declared = declarations(topic, "wording Ground.available effective Receivable.lost Receivable.portion Receivable.after "
                                   "extended limit correctionYears additionalYears issueLimit issueDays")
    for sale in sales:
        steps = sale["nedobytnost"]
        old = sale["datum"] < "2025"
        for step in steps:
            declared |= declarations(topic, debt_step_rules(step, old, len(steps) > 1))
    return declared


def small_claim_rules(year):
    """Nabidka opravy po dvou vyzvach u nezaplaceneho prodeje, ktery uvadi jen splatnost."""
    limits = "shortReminder smallClaim" if year >= 2027 else "longReminder smallClaim2026"
    return declarations("NedobytnePohledavky", "wording Ground.available Ground.waiting smallEnough extended limit correctionYears " + limits)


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
    return declarations("JednoSpravniMisto", rules)


def unpaid_purchase_rules(data, result):
    """Opravy z neuhrazenych nakupu podle splatnosti a skutecnych zmen odpoctu."""
    purchases = data.get("nakupy", [])
    due = [x for x in purchases if "splatnost" in x or "splatky" in x]
    late = any(x["datum"] >= "2027" for x in due)
    rules = "grace lapse " + ("shortGrace" if late else "longGrace") if due else ""
    changed = [e for x in result["nakupy"] for e in x.get("neuhrazeno", {}).get("zmeny", [])]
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
        rules += " increaseLimit" + (" increaseYears" if any(x["datum"] < "2025" for x in purchases) else "")
    if any(step.get("postoupeno") for x in purchases for step in x.get("nedobytnost", [])):
        rules += " assigned"
    return declarations("Pohledavky", rules)


def closing_rules(purchases):
    closed = [x for x in purchases if "zbyvaKeZruseni" in x or x.get("majetek")]
    rules = "closing" if closed else ""
    if any(x.get("vUzivani") for x in closed):
        rules += " idleMonths recentMonths smallClaim"
    if any(x.get("majetek") for x in closed):
        rules += " indicator remaining span" + (" immovableYears" if any(x.get("nemovitost") for x in closed) else "")
        rules += " movableYears" if any(x.get("majetek") and not x.get("nemovitost") for x in closed) else ""
    if any("dluhKeZruseni" in x for x in purchases):
        rules += " unpaid owed debtYears"
    return {"CzLaw.Dph.Tuzemsko.standing"} | declarations("Majetek", rules)


def adjustment_rules(purchases, output):
    compact = output.replace(" ", "")
    rules = "indicator adjustment tolerance remaining span"
    rules += " immovableYears" if '"lhutaLet":10' in compact else " movableYears"
    rules += " single" if '"jednorazova":true' in compact else " annual adjustable"
    if any("hodnotaOpravy" in x for x in purchases):
        rules += " majorRepair"
    return declarations("Majetek", rules)


def vat_output_rules(data, output, result):
    """Znacky ve vystupu se mohou objevit i uvnitr jednotlivych dokladu."""
    if isinstance(result, str):
        return set()
    declared = goods_rules(result)
    purchases = data.get("nakupy", [])
    if '"vyrovnani"' in output:
        declared |= declarations("Majetek", "levelled levelling")
    if '"neuhrazeno"' in output:
        declared |= unpaid_purchase_rules(data, result)
    if '"zmeny"' in output:
        unpaid = [x for x in data.get("prodeje", []) if "nedobytnost" in x]
        if unpaid:
            declared |= bad_debt_rules(unpaid)
    if '"moznaOprava"' in output:
        declared |= small_claim_rules(data["rok"])
    if '"zruseniRegistrace"' in output:
        declared |= closing_rules(purchases)
    if '"uprava"' in output:
        declared |= adjustment_rules(purchases, output)
    if '"prodejDoEu"' in output:
        declared |= consumer_rules(data, result)
    if '"kontrolniHlaseni"' in output:
        control = "stated statementPeriod statementDeadline amendment"
        if '"nasledna"' in output:
            control += " subsequentDeadline"
        declared |= declarations("KontrolniHlaseni", control)
    return declared
