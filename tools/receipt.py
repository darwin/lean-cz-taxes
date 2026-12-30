#!/usr/bin/env python3
"""Pripoji k vypoctu z Leanu citace v ucinnych znenich a vyklady oznacene ve zdrojovem kodu."""

from collections import defaultdict
from decimal import Decimal
from functools import lru_cache
import json
import re
import sys

import proofs
from check_quotes import normalized, provision
from model_cli import MODEL, ROOT, cell_value, money_json
from source_batch import manifest, period_versions, version_key

DPFO = "CzLaw.Zdp.Dpfo."
WAGES = "CzLaw.Zdp.Mzdy."
FLAT = "CzLaw.Zdp.PausalniRezim."
HEALTH = "CzLaw.ZdravotniPojistne.Osvc."
PENSION = "CzLaw.SocialniPojistne.Osvc."

# Jmena pravnich deklaraci pro vetve, ktere vybral rocni vypocet.
RULES = {
    "annual": (DPFO, "filingReason"),
    "ordinary-filing": (DPFO, "Params.filingLimit Params.employeeLimit"),
    "filing-until-2026": (DPFO, "filingIncomeLimit employeeOtherLimit"),
    "filing-from-2027": (DPFO, "filingIncomeLimitFrom2027 employeeOtherLimitFrom2027"),
    "ordinary": (DPFO, "compute partial6 partial7 partial8 partial9 partial10 unusedLoss taxBase baseAfterLoss deductions reducedBase tax16Halere tax16 rateBasic rateHigh rateThreshold rateThresholdMultiple Params.averageWage Params.assessmentBase Params.conversionCoefficient credits35ba personalCredits creditTaxpayer childBenefit Result.annualBonus Result.taxComputed Result.taxDue assessedTax taxableIncome otherTaxableIncome unassessedTaxLimit unassessedIncomeLimit"),
    "advances": (DPFO, "taxForAdvances lastKnownLiability withoutAdvanceDuty advanceShare incomeTaxAdvances nextAdvances advanceExemptLimit advanceQuarterlyLimit advanceHalfYearPct advanceWaiverSharePct advanceHalfSharePct"),
    "personal": (DPFO, "Personal spouseCredit prorate"),
    "children": (DPFO, "Child Personal.children childrenBenefit childAmount bonusIncome bonusIncomeThreshold bonusIncomeMultiple bonusMin Params.minimumWage"),
    "first-child": (DPFO, "childFirst"),
    "second-child": (DPFO, "childSecond"),
    "third-child": (DPFO, "childThird"),
    "student": (DPFO, "creditStudent studentCredit prorate"),
    "preschool": (DPFO, "preschoolCredit preschoolMaximum Params.minimumWage Period.minimumWage"),
    "sales-registration": (DPFO, "salesRegistrationCredit creditSalesRegistration salesRegistrationPct"),
    "individual-savings": (DPFO, "individualSavingsCap Deductions.savings"),
    "spouse-test": (DPFO, "spouseIncomeLimit Personal.spouseIncome"),
    "spouse-credit": (DPFO, "creditSpouse"),
    "invalidity12": (DPFO, "creditInvalidity12 Personal.invalidity"),
    "invalidity3": (DPFO, "creditInvalidity3 Personal.invalidity"),
    "ztpp": (DPFO, "creditZtpp"),
    "business": (DPFO, "SelfEmployed SelfEmployed.income SelfEmployed.expenses"),
    "flat-expenses": (DPFO, "SelfEmployed.flatExpenses flatCraftPct flatCraftCap flatTradePct flatTradeCap flatBizRentPct flatBizRentCap flatOtherPct flatOtherCap"),
    "property": (DPFO, "PropertySale PropertySale.legacy PropertySale.ownershipAnniversary PropertySale.longOwned "
                       "PropertySale.longResident PropertySale.exempt propertySales PropertyIncome PropertyIncome.gain"),
    "foreign-credit": (DPFO, "GeneralSource.forAdvances ForeignIncome ForeignIncome.eligibleTax beforeCredit simpleCredit foreignCredit computeCredited"),
    "transition": (DPFO, "Transition SelfEmployed.transitionAdjustment"),
    "rent": (DPFO, "Rent Rent.expenses"),
    "flat-rent": (DPFO, "flatRentPct flatRentCap"),
    "capital": (DPFO, "Capital.income Capital.redemptionIncome partial8"),
    "securities": (DPFO, "securitiesExemptLimit Transfers.breakdown Transfers.withinLimit Transfers.gain Transfers.cost Transfers.excludedProceeds"),
    "crypto-2024": (DPFO, "Transfers.breakdown holdingTransfers Transfers.gain"),
    "crypto": (DPFO, "cryptoExemptLimit Transfers.breakdown cryptoHoldingCap cryptoTaxableShare holdingTransfers HoldingGroup.taxable Transfers.withinLimit Transfers.gain"),
    "shares": (DPFO, "ShareSale.longHeld shareSalesGroup"),
    "interests": (DPFO, "InterestSale.longHeld interestSalesGroup Transfers.breakdown Transfers.gain"),
    "dated-crypto": (DPFO, "HoldingGroup.addCrypto cryptoExemptionStart"),
    "cap2025": (DPFO, "cryptoHoldingCap cryptoTaxableShare holdingTransfers HoldingGroup.taxable"),
    "occasional": (DPFO, "Other.occasional exemptUpTo otherIncomeExemptLimit"),
    "derivatives": (DPFO, "DerivativeIncome DerivativeIncome.gain"),
    "gifts": (DPFO, "taxableGifts occasionalGiftLimit"),
    "gift": (DPFO, "Deductions.gifts giftDeduction Params.giftMaxPct giftMinPct giftMinAmount"),
    "retirement": (DPFO, "Deductions.retirement retirementCap"),
    "mortgage": (DPFO, "Deductions.interest Deductions.allocatedInterest Deductions.householdMonths mortgageCap mortgageInterestCap legacyMortgageCap"),
    "loss": (DPFO, "applyLosses lossUses"),
    "loss-carry": (DPFO, "applyLosses"),
    "separate": (DPFO, "separateRate separateTax offsetSeparate"),
    "payment": (DPFO, "TaxPayments.balance"),
    "settlement": (WAGES, "obstacles mustFile requestDeadline"),
    "settlement-later": (WAGES, "Group.signedLater declaredOnce"),
    "settlement-result": (WAGES, "wagesOnly settle settlementMinimum Settlement.total Settlement.payout Settlement.refund Settlement.topUp settlementDeadline"),
    "settlement-final": (WAGES, "finalWageTax"),
    "settlement-return": (WAGES, "Settlement.record"),
    "cooperation": (DPFO, "cooperate splitActivity spouseShareAnnualLimit spouseShareMonthlyLimit spouseSharePercent"),
    "small-wage": (DPFO, "wageThresholdDivisor wageThresholdUnit wageThreshold separateWage wageForReturn separateWageTax"),
    "agreements": (DPFO, "separateWageTax agreementThreshold agreementInsured agreementWages AgreementMonth.insured AgreementMonth.finalWithholding AgreementMonth.withheld AgreementMonth.slip"),
    "agreements-withholding": (DPFO, "agreementWithholdingRate"),
    "agreement-limits": (DPFO, "agreementThreshold wageThresholdDivisor wageThresholdUnit wageThreshold"),
    "payroll-bases": (WAGES, "earnings exempt savingsLimit component small social health declarations groups concurrent minimum supplement contributions overpayment"),
    "holiday-limit": (WAGES, "holidayLimit"),
    "payroll": (DPFO, "payslip grossAdvance monthlyRoundingUnit monthlyRateMultiple monthlyBonusMinimum"),
    "joint-wage": (DPFO, "AgreementMonth.slipWithWage"),
    "single-flat": (FLAT, "activityForBands admissibleBands withinBand incomeLimit firstBandLimit failedConditions incomeBand flatTaxBand onlyMinorOtherIncome earlierOtherLimit flatAdvance advancesTotal taxAdvance"),
    "flat": (FLAT, "activityForBands admissibleBands withinBand incomeLimit mostly qualifyingSharePct thirdBandLimit failedConditions incomeBand flatTaxBand onlyMinorOtherIncome otherIncomeLimit flatAdvance advancesTotal taxAdvance"),
    "craft-limit": (FLAT, "firstBandCraftLimit"),
    "trade-limit": (FLAT, "firstBandFlatRateLimit"),
    "basic-limit": (FLAT, "firstBandLimit secondBandLimit"),
    "qualified-second-limit": (FLAT, "secondBandFlatRateLimit"),
    "flat-tax": (FLAT, "flatTax annualAmount settlement"),
    "surcharged-advances": (FLAT, "liabilityWithSurcharge"),
    "flat-surcharge": (FLAT, "surchargeTotal surchargeAmount withSurcharge"),
    "failed-flat": (FLAT, "settleAfterFlat"),
    "balances": (FLAT, "PaidAdvances.balances"),
    "flat-health": (HEALTH, "flatAdvance flatBase ratePct advanceParts"),
    "flat-pension": (PENSION, "flatAdvance flatMonthlyBase advanceFor ratePct"),
    "health": (HEALTH, "assessmentBase baseSharePct annualMinimumBase averageWage minimumBase minimumMultiple minimumWagePct premiumBase premiumFor premium incomeBase ratePct"),
    "health-schedule": (HEALTH, "advanceBalance advanceDuty ordinaryAdvance"),
    "pension": (PENSION, "assessmentBase baseSharePct monthlyMinimumBase minimumBase maximumBase maximumMultiple participates premiumBase premiumFor Result.withEmploymentBase ratePct"),
    "pension-schedule": (PENSION, "PreviousReport reportedMonthlyBase scheduledAdvance advanceFor advanceMinimumBase settlement"),
    "pension-choices": (PENSION, "Choices Result.withChoices"),
    "secondary": (PENSION, "annualDecisiveAmount decisiveAmount decisiveTwelfth decisiveMultiple decisiveParts secondaryMinimumPct"),
    "main-minimum": (PENSION, "mainMinimumPct"),
    "starter-minimum": (PENSION, "starterMinimumPct"),
    "mixed": (PENSION, "computeMixed splitTaxBase mixedMinimumBase"),
    "pension-start": (PENSION, "StartHistory.reducedMinimum"),
    "pension-exemption": (PENSION, "StartHistory.advanceExempt"),
    "pension-discount": (PENSION, "retirementDiscount retirementDiscountPct retirementBase"),
    "obzp": ("CzLaw.ZdravotniPojistne.Obzp.", "liable monthlyPremium"),
    "employee-insurance": ("CzLaw.SocialniPojistne.Zamestnanec.", "employerRate employeeRate month year"),
    "employer-discount": ("CzLaw.SocialniPojistne.Zamestnanec.", "Discount.effective DiscountClaim.covers employerDiscountPct weeklyMinimum weeklyMaximum "
                          "wageMultiple hourlyWagePct monthlyHours limitAmount wageLimit hourlyWageLimit hoursLimit premiumDueDay "
                          "employerObstacles employerDiscount"),
    "employer-relief": (WAGES, "Group.positions firstEmployer employerRelief"),
    "employee-relief": (WAGES, "employeeRelief"),
    "pensioner-discount": ("CzLaw.SocialniPojistne.Zamestnanec.", "Discount.effective DiscountClaim.coversMonth pensionerDiscountPct "
                           "pensionerDiscount pensionerObstacles"),
    "pensioner-relief": (WAGES, "pensionerRelief"),
    "seasonal-discount": ("CzLaw.SocialniPojistne.Zamestnanec.", "Discount.effective DiscountClaim.covers seasonalDiscountPct seasonalRounding "
                          "seasonalLimit seasonalDiscount seasonalObstacles"),
    "seasonal-relief": (WAGES, "seasonalRelief"),
    "activity": ("CzLaw.SocialniPojistne.Zamestnanec.", "raisedRate raisedPart governing employerPremium"),
    "activity-bases": (WAGES, "specialWork splitBase bases"),
    "savings": ("CzLaw.SporeniNaStari.PovinnyPrispevek.", "Shift.qualifies Shift.eighths fullShift requiredShifts credited enoughShifts "
                "contributionPct contribution Claim.covers obstacles due dueDay"),
    "savings-payment": (WAGES, "savings receiveSavings withSavings"),
    "salary": ("CzLaw.ZdravotniPojistne.Zamestnanec.", "shares month"),
    "health-minimum": ("CzLaw.ZdravotniPojistne.Zamestnanec.", "withMinimum"),
}

# Nektere vyklady plati jen pro uzsi vetev nez zbytek stejneho modulu.
NOTE_GROUPS = {"ordinary.solidarity": "solidarity", "ordinary.solidarity-loss": "solidarity", "health.income-2020": "health-2020",
               "salary.annual-premium": "annual-premium", "health.annual-relief": "annual-relief", "flat.single": "single-flat",
               "ordinary.separate": "separate", "pension-counts.worked": "default-worked",
               "pension-counts.participation": "default-participation", "flat-pension.discount": "flat-tax",
               "salary.cost": "company"}

@lru_cache(maxsize=1)
def model_notes():
    """Vyklady ze zdrojovych textu modelu. Volajici je nesmi menit, do vystupu patri kopie."""
    notes = {}
    paths = [MODEL / "Main.lean"]
    for folder in ("CzLaw", "CzTax", "CzViews"):
        paths.extend(sorted((MODEL / folder).rglob("*.lean")))
    for path in paths:
        lines = path.read_text(encoding="utf-8").splitlines()
        inside = False
        for i, line in enumerate(lines):
            in_doc = inside or "/-" in line
            if "/-" in line or "-/" in line:
                inside = line.rfind("/-") > line.rfind("-/")
            if not line.lstrip().startswith("-- MODEL:"):
                continue
            match = re.fullmatch(r"\s*-- MODEL: \[([a-z][a-zA-Z0-9.-]*)\] (.+)", line)
            if not match or match[1] in notes:
                raise ValueError(f"{path.name}:{i+1}: chybí jedinečné ID výkladu")
            words = [match[2]]
            for following in lines[i+1:]:
                following = following.strip()
                if "-/" in words[-1] or not following or following.startswith(("-- MODEL:", "/-", "def ", "structure ", "let ")):
                    break
                if following.startswith("-- "):
                    words.append(following[3:])
                elif in_doc:
                    words.append(following)
                else:
                    break
            notes[match[1]] = {"text": " ".join(words).split("-/")[0].strip(),
                               "soubor": str(path.relative_to(MODEL)), "radek": i + 1}
    return notes


PATH = b'{"path": "'


@lru_cache(maxsize=None)
def provision_key(path):
    """Cesty se mezi jednotlivymi znenimi tehoz predpisu opakuji."""
    return provision(path.decode("utf-8"))


@lru_cache(maxsize=None)
def records(source):
    """Radky jednoho zneni podle ustanoveni. Pro jeden rok jich projdeme statisice, dekodujeme jen pouzite."""
    act, version = source.split("_")
    with (ROOT / "sources/esbirka" / act / (version + ".jsonl")).open("rb") as file:
        return {(provision_key(line[len(PATH):line.index(b'"', len(PATH))]) if line.startswith(PATH)
                 else provision(json.loads(line)["path"])): line for line in file}


@lru_cache(maxsize=None)
def node(source, key):
    """Cesta a normalizovany text ustanoveni, nebo None."""
    line = records(source).get(key)
    if line is None:
        return None
    row = json.loads(line)
    return row["path"], normalized(row["text"])


def witnesses(quotes, batch, year):
    sources = {}
    versions_by_act = defaultdict(list)
    for entry in batch["versions"]:
        act, _ = version_key(entry)
        versions_by_act[act].append(entry["effective"])
        sources[act.replace("/", "-") + "_" + entry["effective"]] = entry["eli"]
    periods = batch["periods"]
    active = {act: period_versions(versions_by_act[act], periods[str(year)]) for act in periods[str(year)]["acts"]}
    annual = {act.replace("/", "-") + "_" + date for period in periods.values()
              for act in period["acts"] for date in period_versions(versions_by_act[act], period)}
    for q in quotes:
        if q["year"] not in (None, year):
            continue
        source, path = q["source"], q["path"]
        act, reference_date = source.split("_")
        # Cl. IV body 3 a 4 zakona c. 386/2020 Sb. zachovavaji zneni § 15 odst. 4
        # pro starsi bytove potreby i v nasledujicich letech.
        if (year > 2020 and source == "sb-1992-586_2020-11-03" and provision(path) == "norma/par_15/odst_4"
                and {DPFO + "legacyMortgageCap", DPFO + "Deductions.householdMonths"}.intersection(q["ids"])):
            pass
        elif source in annual and act.replace("-", "/") in active:
            key = provision(path)
            _, ref_text = node(source, key)
            versions = active[act.replace("-", "/")]
            # Vlastni zneni ma prednost, jinak posledni prokazatelne shodny uzel v danem roce.
            dates = sorted(versions, key=lambda date: (source == act + "_" + date, date), reverse=True)
            for date in dates:
                candidate = act + "_" + date
                if (q["since"] and date < q["since"]) or (q.get("until") and date > q["until"]):
                    continue
                found = node(candidate, key)
                if found and found[1] == ref_text:
                    source, path = candidate, found[0]
                    break
            else:
                continue
        elif ((source in annual and act.replace("-", "/") not in active)
              # Vyslovne urceny rok pouziti muze predchazet novele (dary za rok 2024).
              or (q["year"] is None and reference_date > periods[str(year)]["through"])
              or (q["since"] or "") > periods[str(year)]["through"]
              or (q.get("until") or "9999") < periods[str(year)]["from"]):
            continue
        label = " ".join(part.replace("par_", "§ ").replace("odst_", "odst. ").replace("pism_", "písm. ").replace("bod_", "bod ").replace("cl_", "čl. ")
                         for part in path.split("/") if part.startswith(("par_", "odst_", "pism_", "bod_", "cl_")))
        yield q["ids"], {"druh": q["kind"], "ustanoveni": label or path, "zneni": source,
                         "eli": sources[source] + "/" + path, "text": q["text"]}


RESOLVED = {}


def citations(quotes, year, needed=None):
    """Ucinnost overime jen u potrebnych uryvku. Pri dalsim stejnem vyberu pouzijeme hotove citace.
    Volajici je nesmi menit, do vystupu patri kopie."""
    if needed is not None:
        quotes = [q for q in quotes if needed.intersection(q["ids"])]
    known = RESOLVED.get(year)
    if known is None or known[0] != quotes:
        known = RESOLVED[year] = (quotes, tuple(witnesses(quotes, manifest(), year)))
    return known[1]


# Vyhlasene parametry roku, ktere predpoklad nahrazuje.
ASSUMED = {DPFO + name for name in ("Period.minimumWage", "WageYear.assessmentBase", "WageYear.conversionCoefficient",
                                    "AgreementYear.threshold")}


def indexed_citations(quotes, year, needed):
    """U odhadu (needed je None) zahrneme i vsechny nahrazene deklarace mimo vybrane varianty."""
    by_name = defaultdict(list)
    replaced = set()
    for ids, citation in citations(quotes, year, needed):
        if needed is None and ASSUMED.intersection(ids):
            replaced.update(ids)
            continue
        for name in ids:
            if citation not in by_name[name]:
                by_name[name].append(citation)
    return by_name, replaced - by_name.keys()


def band_rules(year):
    """Doklad i prehled zaloh uvadeji vedle volby zakladu take konstantu prislusneho roku."""
    suffix = "2023" if year == 2023 else "Later"
    return {
        "band-first": ((FLAT, "firstBandTaxAdvance"), (PENSION, "firstBandMonthlyBase firstBandIncreasePct monthlyMinimumBase mainMinimumPct"),
                       (HEALTH, "annualMinimumBase minimumMultiple minimumWagePct averageWage"),
                       (DPFO, "Params.averageWage Params.assessmentBase Params.conversionCoefficient")),
        "band-second": ((FLAT, "secondBandTaxAdvance"), (PENSION, f"secondBandMonthlyBase secondBandMonthlyBase{suffix}"),
                        (HEALTH, "secondBandBase")),
        "band-third": ((FLAT, "thirdBandTaxAdvance"), (PENSION, f"thirdBandMonthlyBase thirdBandMonthlyBase{suffix}"),
                       (HEALTH, "thirdBandBase")),
    }


def annual_rules(data, quotes):
    # Odhad cituje pravidla obdobi, ze ktereho vychazi. Predpoklad sam citaci nema,
    # proto doklad vynecha citace vyhlasenych hodnot, ktere predpoklad nahradil.
    estimate = data.get("odhad")
    year = estimate["pravidlaRoku"] if estimate else data["rok"]
    bands = band_rules(year)
    notes = model_notes()
    if estimate:
        by_name, omitted = indexed_citations(quotes, year, None)
    used, assumptions = set(), set()
    for variant in data["varianty"]:
        groups = set(variant.pop("skupiny"))
        # Podklady dalsich vypoctu do dokladu nepatri.
        variant.pop("meze")
        variant.pop("mesicuCinnosti")
        ids = {DPFO + "p" + str(year)}
        for group in groups & RULES.keys():
            ns, names = RULES[group]
            ids.update(ns + name for name in names.split())
        for group in groups & bands.keys():
            for ns, names in bands[group]:
                ids.update(ns + name for name in names.split())
        if "ordinary" in groups:
            ids.add("CzLaw.DanovyRad.Rounding.roundUpFromHalere")
        if year <= 2021 and DPFO + "creditTaxpayer" in ids:
            ids.remove(DPFO + "creditTaxpayer")
            ids.add(DPFO + "creditTaxpayer" + str(year))
        if year == 2020:
            groups.add("solidarity")
            ids.difference_update(DPFO + k for k in ("rateHigh", "childSecond", "childThird", "mortgageInterestCap", "legacyHousing"))
            if "ordinary" in groups:
                ids.update(DPFO + k for k in ("incomeTax", "solidarity", "solidarityRate"))
            if "children" in groups:
                ids.update(DPFO + k for k in ("cappedBonus", "annualBonusMaximum"))
                if "second-child" in groups:
                    ids.add(DPFO + "earlierSecond")
                if "third-child" in groups:
                    ids.add(DPFO + "earlierThird")
            if "pension" in groups:
                groups.add("pension-2020")
                ids.update(PENSION + k for k in ("mainRelief", "secondaryRelief", "pandemicReduction"))
            if "health" in groups:
                groups.add("health-2020")
                ids.update(HEALTH + k for k in ("creditedAdvance", "ordinaryAdvance", "postponed"))
        if year <= 2021 and "payroll" in groups:
            ids.add(DPFO + "earlierMonthlyMaximum")
            for group, rule in (("second-child", "earlierSecond"), ("third-child", "earlierThird")):
                if group in groups:
                    ids.add(DPFO + rule)
        if year < 2023:
            for current, earlier in (("filingIncomeLimit", "earlierIncomeLimit"), ("employeeOtherLimit", "earlierEmployeeLimit"),
                                     ("unassessedIncomeLimit", "earlierIncomeLimit")):
                if DPFO + current in ids:
                    ids.remove(DPFO + current)
                    ids.add(DPFO + earlier)
        if "health-minimum" in groups:
            ids.add(DPFO + "Params.minimumWage")
        if "advances" in groups:
            ids.add("CzLaw.DanovyRad.Rounding.roundAdvanceUp")
            if "surcharged-advances" in groups:
                ids.difference_update({DPFO + "lastKnownLiability", DPFO + "nextAdvances"})
        if "flat-tax" in groups:
            ids.update(ns + name for ns in (PENSION, HEALTH) for name in ("flatPremium", "flatPremiumBase"))
        if estimate:
            ids -= omitted
        active = {v["id"] for v in variant.get("pouziteVyklady", [])}
        if active - notes.keys():
            raise ValueError(f"Chybí popis výkladu {sorted(active - notes.keys())}")
        for view in variant.get("pouziteVyklady", []):
            ids.update(view["pravidla"])
        selected = sorted(active | {key for key, note in notes.items()
                                    if not note["soubor"].startswith("CzViews/") and
                                    not (key == "derivatives.scope" and any(v.startswith("derivatives.") for v in active)) and
                                    NOTE_GROUPS.get(key, key.partition(".")[0]) in groups})
        variant.update(radky={k: cell_value(v) for k, v in variant["radky"].items()},
                       deklarace=sorted(ids), vyklady=selected)
        used.update(ids)
        assumptions.update(selected)

    if not estimate:
        by_name, _ = indexed_citations(quotes, year, used)
    else:
        data = dict(data, odhad=dict(estimate, nahrazeneDeklarace=sorted(omitted)))
    missing = used - by_name.keys()
    if missing:
        raise ValueError(f"Chybí časově příslušné citace pro {sorted(missing)}")
    return dict(data, schema=1, pravidla={key: [dict(c) for c in by_name[key]] for key in sorted(used)},
                vyklady={key: dict(notes[key]) for key in sorted(assumptions)})


def receipt(data, evidence):
    return proofs.attach(annual_rules(data, evidence["quotes"]), evidence["vety"])


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin, parse_float=Decimal)
        print(money_json(receipt(payload["data"], payload)))
    except (OSError, KeyError, ValueError) as error:
        sys.exit(f"Doklad nelze sestavit: {error}")
