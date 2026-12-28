"""Jedna mapa radku pro kontrolu, navod a zapis. Castky vraci alenka-model --epo."""

from dataclasses import dataclass, field
from decimal import Decimal

from epo_xml import FORMS_BY_YEAR, FULL, SHORT, SHORT_FORMS
from model_cli import EMPLOYMENT_INPUTS, run_model
from presentation import year_list
from private_files import read_private
from scenario_ledgers import LABELS, standalone
from scenarios import compile_document

INCOME = "Příjmy a základ daně"
DEDUCTIONS = "Odpočty a výpočet daně"
CREDITS = "Slevy a děti"
PAYMENTS = "Zálohy a vypořádání"
BUSINESS = "Příloha 1 · Samostatná činnost"
RENT = "Příloha 2 · Nájem"
INPUT = "Vyplnit"
RESULT = "Zkontrolovat"
MANUAL = "Doplnit ručně"


def amount(number):
    if isinstance(number, dict):
        return Decimal(number["citatel"]) / number["jmenovatel"]
    return number


@dataclass(frozen=True)
class Field:
    section: str
    row: str
    tag: str
    attr: str
    label: str
    expected: object
    action: str
    unit: str
    source: str
    index: int
    active: bool

    @property
    def key(self):
        return self.tag, self.index, self.attr

    @property
    def xml(self):
        index = f"[{self.index + 1}]" if self.tag in ("VetaA", "Vetac") else ""
        return f"{self.tag}{index}.{self.attr}"


@dataclass
class Plan:
    form: str
    year: int
    name: str
    sites: dict
    fields: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    manual: list = field(default_factory=list)
    gaps: list = field(default_factory=list)
    estimates: list = field(default_factory=list)
    hypothesis: str = ""

    def add(self, section, row, xml, label, expected, source="", *, unit="Kč", index=0, active=None, enter=None):
        if isinstance(row, tuple):
            row = row[self.form in SHORT_FORMS]
            if row is None:
                return
        if self.hypothesis and ((section == INCOME and row >= 40) or section in (DEDUCTIONS, CREDITS, PAYMENTS)):
            expected, active = None, True
        expected = amount(expected)
        if active is None:
            active = expected not in (0, None)
        if enter is None:
            enter = bool(source)
        action = INPUT if enter else RESULT
        if expected is None or (isinstance(expected, Decimal) and expected != int(expected)
                                and (xml not in ("S.da_dan16", "D.da_dan16", "D.da_slezap", "D.kc_solidzvys")
                                     or expected != round(expected, 2))):
            action = MANUAL
        locations = []
        for path in source.split():
            for key, site in self.sites.items():
                if key == path or key.startswith(path + ".") or path.startswith(key + "."):
                    locations.append(f"{key} · {site.file}:{site.line}")
        origin = ", ".join(dict.fromkeys(locations)) or source
        tag, attr = xml.split(".")
        self.fields.append(Field(section, str(row), "Veta" + tag, attr, label, expected, action, unit, origin,
                                 index, active))


def business(plan, data, result):
    s = data["osvc"]
    entries = sorted(result["cinnosti"], key=lambda item: -item["prijmy"])
    flat = result["pausal7"]
    add = plan.add
    add(BUSINESS, "B", "T.vyd7proc", "Výdaje procentem", "A" if flat else "N", "osvc.vydaje", unit="")
    names = {"remeslo": "řemeslo", "zivnost": "živnost", "najemObchodni": "nájem majetku", "jine": "jiná činnost"}
    for i, item in enumerate(entries):
        # Prvni cinnost je na VetaT, dalsi jsou opakovane vety s malym c.
        income, rate, cost = (("c.prijmy7", "c.sazba_dal", "c.vydaje7") if i else
                              ("T.pr_prij7", "T.pr_sazba", "T.pr_vyd7"))
        code = f"B.{i + 1}"
        path = item["pole"]
        n = max(0, i - 1)
        add(BUSINESS, code, income, f"Příjem · {names[path[5:]]}", item["prijmy"], path, index=n)
        if flat:
            add(BUSINESS, code, rate, "Sazba výdajů", item["procento"], path, unit="%", index=n)
            add(BUSINESS, code, cost, "Výdaje procentem", item["vydaje"], index=n)
        elif len(entries) == 1:
            add(BUSINESS, code, cost, "Skutečné výdaje", result["vydaje7"], "osvc.skutecneVydaje")
    # Souctove bunky oddilu B mohou ve starsim pracovnim XML chybet.
    add(BUSINESS, "B", "T.celk_pr_prij7", "Celkem příjmy", result["prijmy7"], active=False)
    add(BUSINESS, "B", "T.celk_pr_vyd7", "Celkem výdaje", result["vydaje7"], active=False)
    if len(entries) > 1:
        plan.manual.append("V oddílu B ověřte pořadí činností podle příjmů a kód každé činnosti.")
        if not flat:
            plan.gaps.append("Rozdělte skutečné výdaje mezi jednotlivé činnosti podle evidence.")
    else:
        plan.manual.append("V příloze 1 doplňte kód činnosti a počet měsíců podnikání.")
    if not flat:
        plan.manual.append("V příloze 1 vyberte způsob evidence a doplňte související tabulky.")
    add(BUSINESS, 101, "T.kc_prij7", "Příjmy z podnikání", result["prijmy7"], active=True)
    add(BUSINESS, 102, "T.kc_vyd7", "Výdaje z podnikání", result["vydaje7"], active=True)
    add(BUSINESS, 104, "T.kc_hosp_rozd", "Rozdíl příjmů a výdajů", amount(result["prijmy7"]) - amount(result["vydaje7"]), active=True)
    change = s.get("prechod", {})
    add(BUSINESS, 105, "T.kc_uhzvys", "Zvýšení základu", change.get("pohledavky", 0) + change.get("zasoby", 0),
        "osvc.prechod.pohledavky osvc.prechod.zasoby")
    add(BUSINESS, 106, "T.kc_uhsniz", "Snížení základu", change.get("dluhy", 0), "osvc.prechod.dluhy")
    if change:
        plan.manual.append("Zkontrolujte rozpis úprav základu daně v příloze 1.")
    add(BUSINESS, 113, "T.kc_zd7p", "Základ ze samostatné činnosti", result["podnikani"], active=True)


def income(plan, data, r):
    add = plan.add
    if "osvc" in data:
        business(plan, data, r)
    if "najem" in data:
        flat = r["pausal9"]
        add(RENT, "§ 9", "V.vyd9proc", "Výdaje procentem", "A" if flat else "N", "najem.vydaje", unit="")
        add(RENT, 201, "V.kc_prij9", "Příjmy z nájmu", r["prijmy9"], "najem.prijmy", active=True)
        add(RENT, 202, "V.kc_vyd9", "Výdaje z nájmu", r["vydaje9"], "" if flat else "najem.skutecneVydaje", active=True)
        add(RENT, 203, "V.kc_rozdil9", "Rozdíl příjmů a výdajů", r["najem"], active=True)
        add(RENT, 206, "V.kc_zd9p", "Základ z nájmu", r["najem"], active=True)
        plan.manual.append("Doplňte podíl příjmů z nájmu nemovitostí na ř. 201a a ověřte společné jmění.")
    sources = ["prace.vztahy" if key == "prace" else key for key in EMPLOYMENT_INPUTS if key in data]
    add(INCOME, (31, 22), "O.kc_prij6", "Příjmy ze zaměstnání", r["zamestnani"],
        " ".join(sources) or "zamestnani")
    if plan.year == 2020:
        add(INCOME, (32, 23), "O.kc_poj6", "Povinné pojistné", r["povinnePojistne"],
            "povinnePojistne" if "povinnePojistne" in data else " ".join(sources), enter=True)
        if "zamestnani" in data and "povinnePojistne" not in data:
            plan.manual.append("Ověřte dopočtené povinné pojistné podle potvrzení zaměstnavatele.")
    base = r["zamestnani"] + r.get("povinnePojistne", 0)
    add(INCOME, (34, None), "O.kc_zd6p", "Základ ze zaměstnání", base)
    add(INCOME, (36, 24), "O.kc_zd6", "Dílčí základ ze zaměstnání", base)
    add(INCOME, (37, None), "O.kc_zd7", "Samostatná činnost", r["podnikani"])
    add(INCOME, (38, None), "O.kc_zakldan8", "Kapitálový majetek", r["kapital"], "kapital")
    add(INCOME, (39, None), "O.kc_zd9", "Nájem", r["najem"])
    add(INCOME, (40, None), "O.kc_zd10", "Ostatní příjmy", r["ostatni"])
    add(INCOME, (41, None), "O.kc_uhrn", "Úhrn mimo zaměstnání", r["soucet"])
    add(INCOME, (42, None), "O.kc_zakldan23", "Základ daně", r["zaklad"], active=True)
    add(INCOME, (44, None), "O.kc_ztrata2", "Uplatněná ztráta", r["odecetZtraty"], "drivejsiZtraty")
    add(INCOME, (45, None), "O.kc_zakldan", "Po odečtení ztráty", r["poZtrate"])


def deductions(plan, data, r):
    add = plan.add
    full = plan.form not in SHORT_FORMS
    add(DEDUCTIONS, (46, 25), "S.kc_op15_8", "Uplatněné dary", r["dary"], "odpocty.dary")
    if isinstance(r["dary"], dict):
        plan.gaps.append("Odpočet darů vychází na část koruny. V EPO zvolte celé Kč a ověřte vliv na daň.")
    add(DEDUCTIONS, (47, 26), "S.kc_op28_5", "Uplatněné úroky", r["uroky"],
        "odpocty.uroky odpocty.urokyStare odpocty.urokyPodilPoLimitu")
    add(DEDUCTIONS, (47, 26), "S.m_uroky", "Doba placení úroků", r["mesiceUroku"] if r["uroky"] else 0,
        "odpocty.urokyMesicu odpocty.urokyStareMesicu odpocty.urokyDomacnostMesicu", unit="měs.")
    if plan.year <= 2023:
        add(DEDUCTIONS, (48, 27), "S.kc_op15_12", "Penzijní pojištění a spoření", r["penze"], "odpocty.penze")
        add(DEDUCTIONS, (49, 28), "S.kc_op15_13", "Životní pojištění", r["zivotniPojisteni"], "odpocty.zivotniPojisteni")
    elif r["sporeni"]:
        numbers = "48–51" if full else "27–30"
        plan.gaps.append(f"Rozdělte spoření a péči ({r['sporeni']} Kč) na ř. {numbers} podle potvrzení.")
    if data.get("odpocty"):
        plan.manual.append("Připojte příslušná potvrzení k uplatněným odpočtům.")
    add(DEDUCTIONS, (54, 31), "S.kc_odcelk", "Úhrn odpočtů", r["odpocty"])
    add(DEDUCTIONS, (55, None), "S.kc_zdsniz", "Snížený základ", r["snizeny"])
    add(DEDUCTIONS, (56, 32), "S.kc_zdzaokr", "Zaokrouhlený základ", r["zaokrouhleny"], active=True)
    add(DEDUCTIONS, (57, 33), "S.da_dan16" if full else "D.da_dan16", "Daň před zaokrouhlením", r["dan16"])
    if not data.get("zapocetZahranicniDane"):
        add(DEDUCTIONS, (58, None), "D.da_slezap", "Daň před slevami", r["dan16"])
    if plan.year == 2020:
        add(DEDUCTIONS, (59, 34), "D.kc_solidzvys", "Solidární zvýšení daně", r["solidarniZvyseni"])
    add(DEDUCTIONS, (60, 35 if plan.year == 2020 else 34), "D.da_celod13", "Daň po zaokrouhlení", r["dan"], active=True)
    add(DEDUCTIONS, (61, None), "D.kc_dztrata", "Daňová ztráta", r["ztrata"])


def credits(plan, data, r):
    add = plan.add
    add(CREDITS, (64, 36), "D.kc_op15_1a", "Sleva na poplatníka", r["poplatnik"], enter=True)
    if r["manzel"]:
        plan.manual.append("Doplňte identifikační údaje manžela nebo manželky.")
    for row, name, months, attr, value, count, source in [
        (("65a", 37), "Manžel", "m_vyzmanzl", "kc_op15_1c", r["manzel"] if not r["manzelZtpp"] else 0,
         r["mesiceManzela"], "osobni.mesiceManzela"),
        (("65b", 38), "Manžel se ZTP/P", "m_manz", "kc_manztpp", r["manzel"] if r["manzelZtpp"] else 0,
         r["mesiceManzela"], "osobni.mesiceManzela"),
        ((66, 39), "Invalidita I. nebo II.", "m_cinvduch", "kc_op15_1d", r["invalidita12"],
         r["mesiceInvalidity"], "osobni.invalidita osobni.mesiceInvalidity"),
        ((67, 40), "Invalidita III.", "m_invduch", "kc_op15_1e1", r["invalidita3"],
         r["mesiceInvalidity"], "osobni.invalidita osobni.mesiceInvalidity"),
        ((68, 41), "Průkaz ZTP/P", "m_ztpp", "kc_op15_1e2", r["ztpp"], r["mesiceZtpp"],
         "osobni.ztpp osobni.mesiceZtpp")]:
        add(CREDITS, row, "D." + months, name, count if value else 0, source, unit="měs.")
        add(CREDITS, row, "D." + attr, "Sleva · " + name, value)
    if plan.year <= 2023:
        add(CREDITS, (69, 42), "D.m_stud", "Student", r["mesiceStudia"], "osobni.student osobni.mesiceStudia", unit="měs.")
        add(CREDITS, (69, 42), "D.kc_stud", "Sleva na studenta", r["student"])
        add(CREDITS, ("69a", 43), "D.kc_dite_ms", "Sleva za umístění dítěte", r["skolkovne"], "osobni.skolkovne")
        if r["student"] or r["skolkovne"]:
            plan.manual.append("Doložte uplatněnou slevu potvrzením o studiu nebo o výdajích za umístění dítěte.")
    add(CREDITS, (70, 44), "D.uhrn_slevy35ba", "Úhrn slev", r["slevy"])
    add(CREDITS, (71, 45), "D.da_slevy35ba", "Daň po slevách", r["poSlevach"])
    months_by_order = {}
    for i, child in enumerate(r["deti"]):
        order = min(child["poradi"], 3)
        attr = "vyzdite_ztpp" if child["ztpp"] else "vyzdite_pocmes"
        label = f"{child['poradi']}. dítě" + (" se ZTP/P" if child["ztpp"] else "")
        suffix = str(order) if order > 1 else ""
        total = ("m_detiztpp" if child["ztpp"] else "m_deti") + suffix
        months_by_order[total] = months_by_order.get(total, 0) + child["mesicu"]
        add(CREDITS, "Děti", "A." + attr + suffix, label, child["mesicu"],
            "osobni.deti", index=i, unit="měs.", active=True)
    for attr, count in months_by_order.items():
        add(CREDITS, "Děti", "D." + attr, "Součet měsíců", count, unit="měs.", active=False)
    if r["deti"]:
        plan.manual.append("Doplňte údaje dětí a ověřte přiřazení měsíců jednotlivým dětem.")
    add(CREDITS, (72, 46), "D.kc_dazvyhod", "Zvýhodnění na děti", r["zvyhodneni"])
    add(CREDITS, (73, 47), "D.kc_slevy35c", "Uplatněná sleva na děti", r["slevaDeti"])
    add(CREDITS, (74, 48), "D.da_slevy35c", "Daň po slevě na děti", r["poDetech"])
    if plan.year == 2020:
        add(CREDITS, (75, 49), "D.kc_danbonus", "Daňový bonus", r["bonus"])
        return
    add(CREDITS, ("74a", None), "D.da_samzakl", "Daň ze samostatného základu", r["samostatna"])
    add(CREDITS, (75, None), "D.kc_dan_celk", "Daň celkem", r["celkem"])
    add(CREDITS, (76, 49), "D.kc_danbonus", "Daňový bonus", r["bonus"])
    add(CREDITS, (77, None), "D.kc_dan_po_db", "Daň po bonusu", max(r["celkem"] - r["bonus"], 0))
    add(CREDITS, ("77a", None), "D.kc_db_po_odpd", "Bonus po odpočtu daně", max(r["bonus"] - r["celkem"], 0))


def payments(plan, data, r):
    p = r["platby"]
    flat = "pausalniRezim" in data
    prefix = "pausalniRezim.zaplaceneZalohy." if flat else "platbyDane."
    paid = data["pausalniRezim"].get("zaplaceneZalohy", {}) if flat else data.get("platbyDane", {})
    # Radky 84 a 89 obsahuji i castky, ktere platce vyplatil pri rocnim zuctovani.
    settled = " rocniZuctovani" if "rocniZuctovani" in data else ""
    add = plan.add
    if p["zalohy"] is None:
        plan.gaps.append("Chybí skutečně zaplacené zálohy. Doplňte platby ve scénáři pro kontrolu salda.")
    if plan.form in SHORT_FORMS or plan.year == 2020:
        add(PAYMENTS, (76, 50), "D.kc_vyplbonus", "Vyplacené bonusy", p["bonusy"], prefix + "vyplaceneBonusy" + settled)
        add(PAYMENTS, (77, 51), "D.kc_rozdbonus", "Rozdíl bonusu", None if p["bonusy"] is None else r["bonus"] - p["bonusy"])
    add(PAYMENTS, (84, 52), "D.kc_zalzavc", "Sražené zálohy", p["zalohy"],
        prefix + "srazeneZalohy" + (" " + prefix + "vracenyPreplatek" if "vracenyPreplatek" in paid else "") + settled,
        active=bool(r["zamestnani"] or p["zalohy"]))
    add(PAYMENTS, (85, None), "D.kc_zalpred", "Další zaplacené zálohy", p["ostatni"], prefix + "ostatniDanoveZalohy")
    if plan.year != 2020:
        add(PAYMENTS, (86, None), "D.kc_pausal", "Paušální zálohy na daň", p["pausal"], prefix + "dan")
    add(PAYMENTS, ("87a" if plan.year == 2020 else 87, 53), "D.kc_sraz_6_4", "Zahrnutá srážková daň", p["srazka"], "zahrnoutSrazkuDpp")
    if plan.year != 2020:
        add(PAYMENTS, (89, None), "D.kc_vyplbonus", "Vyplacené bonusy", p["bonusy"], prefix + "vyplaceneBonusy" + settled)
    add(PAYMENTS, (91, 55), "D.kc_zbyvpred", "Doplatek (+) / přeplatek (−)", p["doplatek"], active=True)


def project(form, year, data, r, sites):
    if r is None:
        raise ValueError("Pro daň rovnou paušální dani model nesestavuje běžné přiznání.")
    full, short = FORMS_BY_YEAR[year]
    form = form or full
    if form not in (full, short):
        raise ValueError(f"Pro rok {year} zvolte {full} nebo {short}.")
    if form == short and (not r["zamestnani"] or r["platby"]["ostatni"] or
                          any(key in data for key in ("osvc", "kapital", "najem", "ostatni", "pausalniRezim",
                                                      "zapocetZahranicniDane", "samostatnyZaklad", "drivejsiZtraty"))):
        raise ValueError(f"{short} vyžaduje jen tuzemské zaměstnání bez dalších příjmů a záloh. Zvolte {full}.")
    plan = Plan(form, year, data.get("nazev", "1"), sites)
    plan.hypothesis = r.get("hypoteza", "")
    if plan.hypothesis:
        plan.gaps.append(f"Pracovní hypotéza {plan.hypothesis}. Ověřte § 10, zápočet, daň a saldo. "
                         "Od řádku 40 částky hlavní části nevyplňujeme.")
    if year == 2026:
        plan.notes.append("Rok 2026 byl ověřen ve formuláři. Popis XML 01.01.02 dosud uvádí roky 2024 a 2025.")
    for key, note in [
            ("ostatni", "Rozepište druhy ostatních příjmů a výdaje v příloze 2."),
            ("drivejsiZtraty", "Doplňte rozpis přenosů ztrát podle jednotlivých roků."),
            ("zapocetZahranicniDane", "Zkontrolujte zahraniční příjmy a zápočty po jednotlivých státech."),
            ("samostatnyZaklad", "Doplňte samostatný základ v příloze 4 a zkontrolujte započtení bonusu.")]:
        if data.get(key):
            plan.gaps.append(note)
    if any(item.get("zaklad", "obecny") == "obecny" for item in data.get("zapocetZahranicniDane", [])):
        plan.manual.append("V příloze 3 doplňte příjmy, zahraniční daň a limit zápočtu za každý stát.")
    if "derivaty" in data.get("ostatni", {}):
        plan.manual.append("Deriváty uveďte samostatně v příloze 2. Ověřte druh a kód podle doložených obchodů.")
    if len(r["deti"]) > 99:
        raise ValueError("Počet dětí přesahuje počet řádků v EPO.")
    if r["predepsana"] != r["celkem"]:
        plan.gaps.append("Předepsaná daň se podle § 38b liší od vypočtené. Ověřte saldo ve formuláři.")
    if r["zamestnani"]:
        plan.manual.append("Zkontrolujte potvrzení všech zaměstnavatelů a přiložte je k přiznání.")
    income(plan, data, r)
    deductions(plan, data, r)
    credits(plan, data, r)
    payments(plan, data, r)
    plan.manual.extend(["Doplňte údaje poplatníka, finanční úřad a případnou žádost o vrácení přeplatku.",
                        "V EPO spusťte přepočet a kontrolu chyb. Uložte pracovní XML pro zpětné porovnání."])
    return plan


def from_scenario(path, root, name, form, year=None, subject=None):
    """Vyber jedne osoby a roku. Derivace, opravy i pripadne odhady prenechame modelu."""
    document = None
    if path.suffix.lower() == ".json":
        from snapshot_format import VIEWS_SCHEMA, parse
        data = parse(read_private(path))
        if isinstance(data, dict) and ("vetve" in data or data.get("schema") == VIEWS_SCHEMA):
            raise ValueError("Porovnání výkladů nelze použít jako podklad pro EPO.")
        if not isinstance(data, dict):
            raise ValueError("Očekávám roční vstup JSON s variantami.")
        if name is not None and "varianty" in data:
            expanded = run_model({"varianty": data["varianty"]}, "rozbal", parse_float=Decimal)
            selected = [v for v in expanded if v.get("nazev") == name]
            if len(selected) != 1:
                raise ValueError("Zadaná varianta se ve scénáři nenachází.")
            data = dict(data, varianty=selected)
    else:
        document = compile_document(path, root, names=[name] if name is not None else [])
        data = document.data
    if ledger := standalone(data):
        raise ValueError(f"Samostatná {LABELS[ledger]} nemá údaje pro přiznání fyzické osoby. Spočítá ji příkaz {ledger}.")
    linked = data.get("druh") == "propojeny"
    if linked and (not subject or not name or "pruzkum" in data):
        raise ValueError("Pro EPO vyberte jedinou osobu a variantu pomocí --subjekt a --varianta.")
    if not linked and subject:
        raise ValueError("--subjekt patří jen k propojenému plánu.")
    if "roky" in data:
        raise ValueError("Pro přiznání vyberte samostatný roční scénář.")
    if "odhad" in data or type(data.get("rok")) is not int or data["rok"] not in FORMS_BY_YEAR:
        periods = year_list(sorted(FORMS_BY_YEAR))
        raise ValueError(f"Pro EPO vyberte roční scénář z období {periods} bez odhadu pravidel.")
    if year is not None and data["rok"] != year:
        raise ValueError(f"Nesouhlasí rok. Scénář je pro {data['rok']}, XML pro {year}.")
    if data.get("korekce", "formulare") != "formulare":
        raise ValueError("Pro srovnání s EPO použijte scénář s korekcemi formulare.")
    if not isinstance(data.get("varianty"), list) or len(data["varianty"]) != 1:
        raise ValueError("Zvolte jednu roční variantu pomocí --varianta.")
    try:
        if linked:
            result = run_model(dict(data, pruzkumy=[]), "--linked-epo", parse_float=Decimal)
            person = result["varianty"][0]["osoby"].get(subject)
            if not person or person["doklad"] is None or person["danPoBonusu"] is None:
                raise ValueError("EPO vyžaduje ID osoby s úplným ročním výpočtem daně.")
            if person.get("spoluprace"):
                raise ValueError("EPO nepokrývá rozdělení spolupráce podle § 13.")
            record = result["doklady"][person["doklad"]]
            sites = document.sites(document.sections[0]) if document else {}
            if any(site.status == "odhad" for site in sites.values()):
                raise ValueError("Před přenosem do EPO potvrďte odhady ve vybrané variantě.")
            sites = {k.removeprefix(subject + "."): v for k, v in sites.items() if k.startswith(subject + ".")}
            personal = dict(record["vstup"], nazev=subject)
            plan = project(form, data["rok"], personal, record["epo"], sites)
            if plan.gaps:
                raise ValueError("Neúplný podklad pro EPO. " + " ".join(plan.gaps))
            return plan
        output = run_model(data, "--epo", parse_float=Decimal)
    except ValueError as error:
        if document:
            raise document.model_error(error) from None
        raise
    if len(output["vysledky"]) != 1:
        raise ValueError("Přiznání vyžaduje samostatný scénář jedné osoby bez spolupráce.")
    variant, = output["vstup"]["varianty"]
    sites = document.sites(document.sections[0]) if document else {}
    plan = project(form, data["rok"], variant, output["vysledky"][0], sites)
    plan.estimates = [key for key, site in sites.items() if site.status == "odhad"]
    if plan.estimates:
        plan.gaps.append("Ověřte odhadované údaje – " + ", ".join(plan.estimates) + ".")
    return plan
