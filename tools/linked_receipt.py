"""Citace, predpoklady a vety pro spolecny doklad propojenych subjektu."""

from itertools import chain


REMITTED = ("CzLaw.SocialniPojistne.Zamestnanec.remittance", "CzLaw.SocialniPojistne.Zamestnanec.Remittance.shares",
            "CzLaw.ZdravotniPojistne.Zamestnanec.remittances", "CzLaw.Zdp.Mzdy.monthlyAdvances",
            "CzLaw.Zdp.Mzdy.monthlyWithholding", "CzLaw.Zdp.Mzdy.advancePayments")
REMITTANCE_NOTES = ("remittance.payroll-office", "remittance.shares", "remittance.insurer", "remittance.bonus",
                    "remittance.settlement", "remittance.health-shift")
ACCIDENT = tuple("CzLaw.UrazovePojisteni.Zamestnavatel." + rule for rule in ("premium", "minimumPremium", "dueDay", "payment"))
ACCIDENT_NOTES = ("accident.cap", "accident.rounding", "accident.due")


def special_work(wages):
    """Mzda jednoho cloveka je castka, objekt nebo seznam obdobi."""
    periods = chain.from_iterable(w if isinstance(w, list) else [w] for w in wages.values())
    return any(isinstance(period, dict) and "narocnaPrace" in period for period in periods)


class References:
    """Vsechny varianty sdileji jednu sadu deklaraci a poznamek nad ramec osobnich dokladu."""

    def __init__(self):
        self.rules = set()
        self.notes = set()

    def dppo(self, *names):
        self.rules.update("CzLaw.Zdp.Dppo." + name for name in names)

    def company(self, year, trial, key, firm):
        if firm["dan"] is not None:
            self.dppo("linkedAssessment", "assess", "corporateRate", "corporateBase", "corporateRounding",
                      "corporateTax", "filing", "knownTax", "installments", "credited")
            if firm["evidenceZtrat"]["drivejsi"]:
                self.dppo("forward", "continuity", "ownershipLimit", "activityLimit")
        if firm.get("osvobozeno"):
            self.dppo("holdingCosts", "indirectRate", "adjustment")
        if firm.get("mzdoveMesice"):
            self.rules.add("CzLaw.SocialniPojistne.Zamestnanec.employerMonth")
            self.notes.add("salary.employer")
            if year >= 2023 and special_work(trial["udaje"][key]["mzda"]):
                self.rules.add("CzLaw.SocialniPojistne.Zamestnanec.employerPremium")
                self.notes.add("activity.rounding")
        if report := firm.get("mzdoveOdvody"):
            self.rules.update(REMITTED)
            self.rules.update(p["splatnost"]["deklarace"] for p in report["platby"])
            self.notes.update(REMITTANCE_NOTES)
            if year == 2020:
                self.notes.add("remittance.waiver")
        if insurance := firm.get("urazovePojisteni"):
            self.rules.update(ACCIDENT)
            self.rules.add(insurance["deklaraceSazby"])
            self.notes.update(ACCIDENT_NOTES)
            if "okec" in trial["udaje"][key]["urazovePojisteni"]:
                self.rules.add("CzLaw.UrazovePojisteni.Zamestnavatel.rateOf")
                self.notes.update(("accident.code", "accident.hazardous"))

    def transfer(self, payment, subjects):
        mode = payment["rezim"]
        if "statZdroje" in payment:
            if mode == "zahranicniPodil":
                self.notes.add("holding.foreign")
            return
        if mode == "plneniFondu":
            self.dppo("trustProfit", "trustFree", "trustWithholding")
            self.notes.add("trust.origin")
        elif subjects[payment["prijemce"]]["druh"] != "osoba":
            self.dppo("parentRelief", "minimumParticipation", "holdingAnniversary")
            self.notes.add("holding.domestic")
        if payment.get("srazkaDne"):
            self.dppo("withholdingDay", "remittanceDue")
        if payment.get("zaklad38s"):
            self.dppo("restoredBase")
            self.notes.add("holding.gross")
        if payment["srazka"] is not None and mode in ("srazka", "dodatecnaSrazka", "plneniFondu"):
            self.dppo("dividendWithholding", "dividendRate")

    def variant(self, trial, result):
        if trial.get("hypoteky"):
            self.rules.add("CzLaw.Zdp.Dpfo.legacyHousing")
        firms = trial.get("firmy", {})
        funds = trial.get("fondy", {})
        for key, firm in chain(firms.items(), funds.items()):
            self.company(result["rok"], trial, key, firm)
        if funds:
            self.dppo("validManagers")
        # I nevyplaceny podil a pozdejsi kontrola drzby maji vlastni podklady v predpisu.
        outstanding = (t for firm in firms.values() for p in firm["platby"] if not p["zaplaceno"] for t in p["prijemci"])
        checks = (t for firm in firms.values() for t in firm["kontrolyDrzby"])
        for payment in chain(trial.get("prevody", []), outstanding, checks):
            self.transfer(payment, result["subjekty"])

    def attach(self, result, quotes):
        if not self.rules:
            return
        from receipt import indexed_citations, model_notes
        year = result.get("odhad", {}).get("pravidlaRoku", result["rok"])
        by_name, _ = indexed_citations(quotes, year, self.rules)
        rules = result["pravidla"]
        for name in self.rules:
            for citation in by_name.get(name, ()):
                group = rules.setdefault(name, [])
                if citation not in group:
                    group.append(dict(citation))
        missing = self.rules - rules.keys()
        if missing:
            raise ValueError(f"Chybí časově příslušné citace pro {sorted(missing)}.")
        result["pravidla"] = dict(sorted(rules.items()))
        notes = model_notes()
        result["vyklady"].update({key: dict(notes[key]) for key in sorted(self.notes)})


def attach_receipts(result, evidence):
    import proofs
    from receipt import annual_rules
    quotes = evidence["quotes"]
    options = {k: result[k] for k in ("rok", "odhad") if k in result}
    docs = annual_rules(dict(options, varianty=[dict(row) for row in result["doklady"]]), quotes)
    result["doklady"] = docs["varianty"]
    result["pravidla"], result["vyklady"] = docs["pravidla"], docs["vyklady"]
    references = References()
    for trial in result["varianty"]:
        references.variant(trial, result)
    references.attach(result, quotes)
    proofs.attach(result, evidence["vety"])
