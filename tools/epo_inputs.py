"""Rocni vstup modelu z vyplneneho priznani. Prevezmeme jen zadane udaje, dopoctene radky zustanou ke kontrole."""

from epo_xml import FORMS_BY_YEAR, SHORT_FORMS, value
from presentation import year_list

# Tabulka B prilohy 1 uvadi jen sazbu. Druhy se stejnou sazbou vydaju pocita model stejne.
KINDS = {80: "remeslo", 60: "zivnost", 40: "jine", 30: "najemObchodni"}
SAVINGS = ("S.kc_op15_12", "S.kc_op15_13", "S.kc_op15_inpr", "S.kc_op15_pece")
ADVANCES = ("D.kc_zalpred", "D.kc_pausal", "D.kc_sraz_6_4", "D.kc_sraz_rezehp", "D.kc_sraz367", "D.kc_sraz385", "D.kc_konkurs")
SHARES = ("T.kc_pod_so", "T.kc_vyd_so", "T.kc_pod_vaso", "T.kc_vyd_vaso", "T.kc_pod_komp")
# Zaklad po vyneti a pred nim. Bez vynateho prijmu muze formular opsat puvodni castku.
EXEMPTIONS = (("W.kc_vynprij_6", "O.kc_zd6"), ("W.kc_vynprij", "O.kc_uhrn"), ("O.kc_prij6vyn", "O.kc_prij6"),
              ("O.kc_vynprij_6", "O.kc_zd6"), ("O.kc_vynprij", "O.kc_uhrn"), ("T.kc_zd7vyn", "T.kc_zd7p"))
UNSUPPORTED = {
    "S.kc_op15_14": "Odborové příspěvky", "S.kc_dalsivzd": "Zkoušky dalšího vzdělávání", "S.kc_op34_4": "Odpočet na výzkum a vývoj",
    "S.kc_podvzdel": "Odpočet na odborné vzdělávání", "S.kc_op_dal": "Další odčitatelné částky",
    "D.da_slevy": "Slevy podle § 35", "D.kc_sleva_exe": "Slevu za zastavenou exekuci",
    "D.sleva_rp": "Slevu podle § 35a nebo 35b", "D.kc_sleva_eet": "Slevu na evidenci tržeb"}
# Sleva za umisteni ditete ma strop ve vysi minimalni mzdy, nejnizsi byla v roce 2020. Mensi dily uhrnu model nezkrati.
PRESCHOOL_PART = 14600


def months(count, taken=()):
    return [month for month in range(1, 13) if month not in taken][:count]


def form_year(form):
    year = int(form.find("VetaD").get("rok"))
    if form.tag not in FORMS_BY_YEAR.get(year, ()):
        raise ValueError(f"Přiznání {form.tag} za rok {year} nepřepočítáme. "
                         f"Podporujeme roky {year_list(sorted(FORMS_BY_YEAR))} s formulářem pro daný rok.")
    return year


class Inputs:
    """Zadani pro model a pole, ktera z priznani prevzalo (`copied`) nebo ktera porovnat nejde (`skipped`).

    `limits` jsou neoverene casti priznani, `hints` mozne duvody rozdilu. Ty ukazeme, jen kdyz neco nesedi.
    """

    def __init__(self, form):
        self.form, self.year = form, form_year(form)
        self.copied, self.skipped, self.limits, self.hints = set(), set(), [], []
        self.data = {"nazev": "Přiznání"}
        self.employment()
        parts = {"osvc": self.business(), "najem": self.rent(), "kapital": {"ostatni": self.take("O.kc_zakldan8")},
                 # Radek 40 prevezmeme cely. Druh bez osvobozeni ho nezmeni.
                 "ostatni": {"cpBezTestu": self.take("O.kc_zd10")},
                 "odpocty": self.deductions(), "osobni": self.personal(), "platbyDane": self.payments()}
        for key, part in parts.items():
            if key == "platbyDane" or any(amount for name, amount in part.items() if name != "vydaje"):
                self.data[key] = part
        if loss := self.take("O.kc_ztrata2"):
            self.data["drivejsiZtraty"] = [{"rok": self.year - 1, "zustatek": loss, "uplatnit": loss}]
        self.foreign()
        if any(self.filled(after) is not None and self.read(after) != self.read(before) for after, before in EXEMPTIONS):
            self.hints.append("Vynětí zahraničních příjmů Alenka nepočítá.")
        self.limits += [f"{label} Alenka nepočítá." for name, label in UNSUPPORTED.items() if self.filled(name)]

    def filled(self, name, item=None):
        tag, attr = name.split(".")
        return value(self.form.find("Veta" + tag) if item is None else item, attr)

    def read(self, name, item=None):
        """Prazdne pole je pro prevod nula. Zadane udaje maji podle schemat jen cela cisla."""
        number = self.filled(name, item) or 0
        if number != int(number):
            raise ValueError(f"Pole Veta{name} nemá celé číslo.")
        return int(number)

    def take(self, name):
        self.copied.add("Veta" + name)
        return self.read(name)

    def skip(self, *names):
        self.skipped.update("Veta" + name for name in names)

    def employment(self):
        salary, abroad = self.take("O.kc_prij6"), self.take("O.kc_dan_zah")
        self.data["zamestnani"] = salary - abroad
        if abroad:
            self.skip("O.kc_prij6")
        if self.year == 2020 and salary:
            self.data["povinnePojistne"] = self.take("O.kc_poj6")

    def business(self):
        flat = self.filled("T.vyd7proc") == "A"
        income, up, down = self.read("T.kc_prij7"), self.take("T.kc_uhzvys"), self.take("T.kc_uhsniz")
        lines = [(self.read("T.pr_sazba"), self.read("T.pr_prij7"))]
        lines += [(self.read("c.sazba_dal", item), self.read("c.prijmy7", item)) for item in self.form.findall("Vetac")]
        lines = [(KINDS.get(rate), amount) for rate, amount in lines if amount]
        kinds = {kind: sum(amount for other, amount in lines if other == kind) for kind, _ in lines}
        if flat and len(kinds) < len(lines):
            self.hints.append("Činnosti se stejnou sazbou výdajů sčítáme. Kvůli zaokrouhlení se ř. 102 může lišit o několik korun.")
        # Poradi cinnosti ani jejich pocet model nezna. Vydaje vsech cinnosti overi radek 102.
        self.skip("c", "T.vyd7proc", "T.pr_prij7", "T.pr_sazba", "T.pr_vyd7")
        reason = None
        if any(map(self.read, SHARES)):
            reason = "Rozdělení příjmů se spolupracující osobou ani podíl společníka nepřepočítáme."
        elif flat and (None in kinds or income and not kinds):
            reason = "V oddílu B přílohy 1 chybí známá sazba výdajů."
        elif flat and down:
            reason = "Snížení základu na ř. 106 u výdajů procentem nepočítáme."
        if reason:
            self.skip("T")
            self.limits.append(reason + " Základ ze samostatné činnosti (ř. 113) jsme převzali.")
            return self.balance("zivnost", income, self.take("O.kc_zd7"))
        if flat:
            data = dict(kinds, vydaje="pausal")
        else:
            data = self.records("zivnost", "T.kc_prij7", "T.kc_vyd7", "T.kc_hosp_rozd", self.read("T.kc_cisobr"))
        if up or down:
            data["prechod"] = {"pohledavky": up, **({"dluhy": down} if down else {})}
        return data

    def rent(self):
        self.skip("V.vyd9proc")
        if self.read("V.kc_zvysukon9") or self.read("V.kc_snizukon9"):
            self.skip("V")
            self.limits.append("Úpravu základu z nájmu (ř. 204 a 205) nepočítáme. Základ z nájmu (ř. 206) jsme převzali.")
            return self.balance("prijmy", self.read("V.kc_prij9"), self.take("O.kc_zd9"))
        if self.filled("V.vyd9proc") == "A":
            return {"prijmy": self.take("V.kc_prij9"), "vydaje": "pausal"}
        return self.records("prijmy", "V.kc_prij9", "V.kc_vyd9", "V.kc_rozdil9")

    def balance(self, key, income, base):
        """Dilci zaklad prevezmeme jako rozdil prijmu a skutecnych vydaju. Prijem nechame, rozhoduje o danovem bonusu."""
        income = max(income, base, 0)
        return {key: income, "vydaje": "skutecne", "skutecneVydaje": income - base}

    def records(self, key, income, cost, profit, turnover=0):
        """Skutecne vydaje. V ucetnictvi zustavaji prijmy i vydaje prazdne a priznani vychazi z vysledku hospodareni."""
        if not self.read(income) and not self.read(cost):
            self.skip(income, cost)
            return self.balance(key, turnover, self.take(profit))
        return {key: self.take(income), "vydaje": "skutecne", "skutecneVydaje": self.take(cost)}

    def foreign(self):
        """Prilohy 3 a 4. Zahranicni dan v nich uz omezila smlouva, model proto dostane sazbu 100 %."""
        taxes = [{"stat": f"list {number}", "dan": self.read("L.da_zahr", item), "sazbaSmlouvy": 100,
                  "prijem": max(self.read("L.kc_prijzap", item) - self.read("L.kc_vydzap", item), 0)}
                 for number, item in enumerate(self.form.findall("VetaL"), 1)]
        taxes = [item for item in taxes if item["dan"]]
        business, rent, capital, other = (self.data.get(key, {}) for key in ("osvc", "najem", "kapital", "ostatni"))
        rest = sum(business.get(kind, 0) for kind in KINDS.values()) + rent.get("prijmy", 0) + capital.get("ostatni", 0)
        if sum(item["prijem"] for item in taxes) > rest + other.get("cpBezTestu", 0):
            self.limits.append("Zápočet daně zaplacené v zahraničí ze zaměstnání Alenka nepočítá.")
            taxes = []
        for item in taxes:
            # Model chce oddelit prijmy podle § 10. Na vysi zapoctu rozdeleni nic nemeni.
            if (part := item["prijem"] - rest) > 0:
                item.update(prijem10=part, dan10=0 if rest else item["dan"])
            rest = max(rest - item["prijem"], 0)
        if income := sum(map(self.read, ("Z.kc_zd48", "Z.kc_zd410h", "Z.kc_zd410f"))):
            self.data["samostatnyZaklad"] = {"zahranicniDividendy": income}
            if tax := self.read("Z.kc_zahr415"):
                taxes.append({"stat": "příloha 4", "zaklad": "samostatny", "prijem": self.read("Z.kc_uh415"), "dan": tax,
                              "sazbaSmlouvy": 100})
        if taxes:
            self.data["zapocetZahranicniDane"] = taxes

    def deductions(self):
        result = {"dary": self.take("S.kc_op15_8")}
        interest, count = self.take("S.kc_op28_5"), self.take("S.m_uroky")
        if interest:
            # Datum uveru priznani neuvadi. Limit starsich uveru je vyssi, uplatnene uroky proto nezkrati neopravnene.
            result.update(urokyStare=interest, urokyStareMesicu=count or 12)
        if not interest or not count:
            self.skip("S.m_uroky")
        if self.year <= 2023:
            result.update(penze=self.take("S.kc_op15_12"), zivotniPojisteni=self.take("S.kc_op15_13"))
        else:
            result["sporeni"] = sum(map(self.take, SAVINGS))
        return result

    def personal(self):
        result = {}
        spouse, disabled = self.take("D.m_vyzmanzl"), self.take("D.m_manz")
        if spouse or disabled:
            result.update({"manzel" if self.year <= 2023 else "manzelSDitetemDo3": True,
                           "mesiceManzela": months(spouse or disabled), "manzelZtpp": bool(disabled)})
        lower, higher = self.take("D.m_cinvduch"), self.take("D.m_invduch")
        if lower or higher:
            result.update(invalidita="1-2" if lower else "3", mesiceInvalidity=months(lower or higher))
        if spouse and disabled or lower and higher:
            self.limits.append("Změnu průkazu ZTP/P nebo stupně invalidity během roku Alenka nepočítá.")
        if count := self.take("D.m_ztpp"):
            result.update(ztpp=True, mesiceZtpp=months(count))
        if count := self.take("D.m_stud"):
            result.update(student=True, mesiceStudia=months(count))
        if total := self.take("D.kc_dite_ms"):
            result["skolkovne"] = [min(PRESCHOOL_PART, total - paid) for paid in range(0, total, PRESCHOOL_PART)]
        result["deti"] = self.children()
        return result

    def children(self):
        """Poradi ma byt v kazdem mesici jedinecne, mesice proto rozdavame postupne. Treti a dalsi dite ma stejnou castku."""
        self.skip("A")
        result, taken = [], {}
        for item in self.form.findall("VetaA"):
            for order in (1, 2, 3):
                for name in ("vyzdite_pocmes", "vyzdite_ztpp"):
                    count, place = self.read("A." + name + (str(order) if order > 1 else ""), item), order
                    while order == 3 and 12 - len(taken.get(place, ())) < count <= 12:
                        place += 1
                    if chosen := months(count, taken.setdefault(place, [])):
                        taken[place] += chosen
                        result.append({"poradi": place, "ztpp": name == "vyzdite_ztpp", "mesice": chosen})
        return result

    def payments(self):
        """Vsechny zalohy a srazky snizi doplatek stejne. Ve zkracenem priznani zna model jen srazene zalohy."""
        self.skip(*ADVANCES)
        withheld, other = self.take("D.kc_zalzavc"), sum(map(self.take, ADVANCES))
        if other and self.form.tag in SHORT_FORMS:
            self.skip("D.kc_zalzavc")
            withheld, other = withheld + other, 0
        return {"srazeneZalohy": withheld, "ostatniDanoveZalohy": other, "vyplaceneBonusy": self.take("D.kc_vyplbonus")}
