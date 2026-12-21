"""Vlastni sazba vypoctovych stran EPO. Obsah poli pochazi vyhradne ze spolecne mapy."""

from html import escape

from epo import formatted
from epo_fields import BUSINESS, INPUT, MANUAL, RENT
from epo_transfer import STATES
from epo_xml import SHORT_FORMS


# Poradi a barvy poli odpovidaji obrazovkam elektronickeho formulare.
# Barva v EPO nerozhoduje o tom, zda se hodnota zadava primo nebo pres pomocnou tabulku.
WHITE = {"33", "35", "38", "52", "53", "62", "62a", "63", "78", "81", "85", "86", "88", "90",
         "101", "102", "107", "108", "109", "110", "112", "201", "201a", "202", "204", "205"}
EMPTY = "(neobsazeno)"


def annotation(row):
    if "stav" in row:
        return row["stav"], STATES[row["stav"]]
    return {INPUT: "input", MANUAL: "manual"}.get(row["akce"], "result"), row["akce"]


def table(*rows, heading=""):
    title = f"<h3>{heading}</h3>" if heading else ""
    return title + '<div class="ledger">' + "".join(rows) + "</div>"


class Form:
    """Kazde obsazene pole odkazuje na stejny zaznam jako polozka prehledu."""

    def __init__(self, data):
        self.early = data["rok"] == 2020
        self.old = data["rok"] <= 2023
        self.short = data["formular"] in SHORT_FORMS
        self.check = "pocty" in data
        self.rows = data["radky"]
        self.by_row = {(r["radek"], r["jednotka"]): i for i, r in enumerate(self.rows)}
        self.by_xml = {r["xml"]: i for i, r in enumerate(self.rows)}
        self.sections = []
        self.business = any(r["oddil"] == BUSINESS for r in self.rows)
        self.rent = any(r["oddil"] == RENT for r in self.rows)

    def field(self, index, color="calc", unit=""):
        suffix = f'<span class="currency">{escape(unit)}</span>' if unit else ""
        if index is None:
            return f'<span class="box {color}">{suffix}</span>'
        row = self.rows[index]
        state, status = annotation(row)
        name = f"Ř. {row['radek']} · {row['nazev']}"
        expected = formatted(row, "scenar")
        actual = formatted(row, "epo") if self.check else ""
        label = f"{name} · {status} · Scénář {expected}" + (f" · EPO {actual}" if self.check else "")
        issue = self.check and state != "shoda"
        symbol = {"input": "✎", "manual": "?", "rozdil": "!", "neovereno": "?", "odchylka": "≈"}.get(state, "")
        marker = f'<span class="mark">{symbol}</span>' if symbol else ""

        def value(text):
            return escape(text.removesuffix(" " + row["jednotka"]))

        if issue:
            content = (f'<span class="xml-value"><small>EPO</small> {value(actual)}</span>'
                       f'<span class="plan-value"><small>Scénář</small> {value(expected)}</span>')
        else:
            content = f'<span>{value(actual if self.check else expected)}</span>'
        return (f'<button type="button" class="box {color} {state}" data-field="{index}" '
                f'data-xml="{escape(row["xml"])}" aria-label="{escape(label)}" aria-haspopup="dialog" '
                f'title="{escape(label)}">{marker}<span class="figures">{content}</span>{suffix}</button>')

    def side(self, number, index):
        if number == "37" and self.business:
            return '<a href="#priloha-1">Příloha 1</a>'
        if number == "39" and self.rent:
            return '<a href="#priloha-2">Příloha 2</a>'
        if index is None:
            return ""
        if number in {"31", "84", "87", "89"}:
            return f'<button type="button" data-detail="{index}">Podklad k § 6</button>'
        if number in {"46", "47"}:
            return f'<button type="button" data-detail="{index}">Podklad k ř. {number}</button>'
        return ""

    def line(self, number, title, *, months=False, wide=False):
        number = str(number)
        index = self.by_row.get((number, "Kč"))
        month = self.by_row.get((number, "měs."))
        info = index if index is not None else month
        label = f'{number} {title}'
        if info is not None:
            label = (f'<button type="button" class="caption" data-detail="{info}" '
                     f'aria-haspopup="dialog">{label} <i aria-hidden="true">i</i></button>')
        else:
            label = f'<span class="caption">{label}</span>'
        if months:
            label += self.field(month, "white") if months is True else '<span class="box"></span>'
        color = "white" if number in ({"35"} if self.short else WHITE) else "calc"
        box = self.field(index, "" if title == EMPTY else color, unit="Kč" if self.short and title != EMPTY else "")
        aside = "" if wide or self.short else f'<span class="margin">{self.side(number, index)}</span>'
        classes = (" months" if months else "") + (" wide" if wide else "")
        return f'<div class="entry{classes}" data-line="{number}">{label}{box}{aside}</div>'

    def lines(self, specs, **options):
        return "".join(self.line(n, name, **options) for n, name in specs)

    def paired(self, *pairs):
        # Zkracene priznani ma dva sloupce a jine poradi radku.
        return "".join('<div class="pair">' + "".join(pair) + "</div>" for pair in pairs)

    def section(self, slug, name, content, nav=None):
        self.sections.append((slug, name, content, nav or name))

    def full_income(self):
        self.section("zaklad", "2. ODDÍL – Dílčí základ daně, základ daně, ztráta",
                     table('<div class="entry labels"><span></span><span>poplatník</span><span></span></div>',
                           self.lines([
                               (31, "Úhrn příjmů od všech zaměstnavatelů"),
                               (32, "Povinné pojistné" if self.early else EMPTY),
                               (33, "Zahraniční daň zaplacená z příjmů podle § 6 odst. 13"),
                               (34, "Dílčí základ daně ze zaměstnání"),
                               (35, "Příjmy ze závislé činnosti plynoucí ze zahraničí")]),
                           heading="1. Výpočet dílčího základu daně ze závislé činnosti (§ 6)") +
                     table(self.lines([
                         (36, "Dílčí základ daně ze závislé činnosti podle § 6 (ř. 34)"),
                         (37, "Samostatná činnost podle § 7, základ daně nebo ztráta (ř. 113 přílohy č. 1)"),
                         (38, "Dílčí základ daně z kapitálového majetku podle § 8"),
                         (39, "Nájem podle § 9, základ daně nebo ztráta (ř. 206 přílohy č. 2)"),
                         (40, "Dílčí základ daně z ostatních příjmů podle § 10 (ř. 209 přílohy č. 2)"),
                         (41, "Úhrn dílčích základů daně z řádků 37 až 40"),
                         (42, "Základ daně (ř. 36 + kladná část ř. 41)"),
                         (43, EMPTY),
                         (44, "Uplatněná daňová ztráta z dřívějších období"),
                         (45, "Základ daně po odpočtu ztráty (ř. 42 − ř. 44)")]),
                           heading="2. Dílčí základy daně podle § 6 až § 10, základ daně a ztráta"),
                     "2. Základ daně a ztráta")

    def deductions(self):
        line = self.line
        gifts = "Dary a jiná bezúplatná plnění (§ 15 odst. 1)"
        interest = "Odpočet úroků (§ 15 odst. 3 a 4)"
        pension = "Penzijní připojištění, doplňkové penzijní spoření a penzijní pojištění"
        life, investment, care = "Soukromé životní pojištění", "Dlouhodobý investiční produkt", "Pojištění dlouhodobé péče"
        if self.old:
            investment, care = "Odborové příspěvky", "Úhrada za zkoušky dalšího vzdělávání"
        if self.short:
            self.section("zaklad", "2. ODDÍL – Základ daně ze závislé činnosti (§ 6)",
                         table(self.paired((line(22, "Úhrn příjmů od všech zaměstnavatelů"), line(23, "Povinné pojistné" if self.early else EMPTY)),
                                           (line(24, "Základ daně ze závislé činnosti"),))),
                         "2. Základ daně")
            self.section("odpocty", "3. ODDÍL – Nezdanitelné části základu daně",
                         table(self.paired((line(25, gifts), line(28, life)),
                                           (line(26, interest, months=True), line(29, investment)),
                                           (line(27, pension), line(30, care))),
                               line(31, "Celkem nezdanitelné části základu daně (ř. 25 až 30)"),
                               line(32, "Snížený základ daně zaokrouhlený dolů na stovky Kč (ř. 24 − ř. 31)")),
                         "3. Nezdanitelné části")
            self.section("dan", "4. ODDÍL – Daň celkem",
                         table(self.lines([(33, "Daň podle § 16"), (34, "Solidární zvýšení daně podle § 16a"),
                                           (35, "Daň celkem zaokrouhlená nahoru na celé Kč")])) if self.early else
                         table(self.paired((line(33, "Daň podle § 16"), line(34, "Daň zaokrouhlená nahoru na celé Kč")))),
                         "4. Daň celkem")
        else:
            self.section("odpocty", "3. ODDÍL – Nezdanitelné části, odčitatelné položky a výpočet daně",
                         table('<div class="entry labels months"><span>Částka podle příslušného ustanovení</span>'
                               '<span>Počet měsíců</span><span></span><span></span></div>',
                               line(46, gifts, months="blank"), line(47, interest, months=True),
                               self.lines([(48, pension), (49, life), (50, investment), (51, care),
                                           (52, "Odpočet na výzkum a vývoj"), (53, "Podpora odborného vzdělávání"),
                                           (54, "Úhrn nezdanitelných částí a odčitatelných položek (ř. 46 až 53)"),
                                           (55, "Základ daně po odpočtech (ř. 45 − ř. 54)"),
                                           (56, "Základ daně zaokrouhlený dolů na stovky Kč"), (57, "Daň podle § 16")],
                                          months="blank")), "3. Odpočty a výpočet daně")
            self.section("dan", "4. ODDÍL – Daň celkem, ztráta",
                         table(self.lines([(58, "Daň podle § 16 (ř. 57 nebo ř. 330 přílohy č. 3)"), (59, "Solidární zvýšení daně podle § 16a" if self.early else EMPTY),
                                           (60, "Celková daň zaokrouhlená nahoru na celé Kč"),
                                           (61, "Daňová ztráta v celých Kč bez záporného znaménka")])),
                         "4. Daň celkem a ztráta")

    def children(self):
        # Pozici v tabulce urcuje opakovana veta, sloupec urcuje poradi a ZTP/P.
        columns = [(n, disability) for n in ("", "2", "3") for disability in (False, True)]
        count = sum(key.startswith("VetaA[") for key in self.by_xml)
        rows = ['<div class="pupil headings"><span class="personal"><span>Příjmení</span><span>Jméno</span>'
                '<span>Rodné číslo</span><span>Datum narození</span></span><span>První dítě</span>'
                '<span>Druhé dítě</span><span>Třetí a další</span></div>',
                '<div class="pupil"><span>Počet měsíců</span>' +
                '<span>bez ZTP/P</span><span>se ZTP/P</span>' * 3 + '</div>']
        for i in range(1, max(count, 4) + 1):
            cells = []
            for n, disability in columns:
                suffix = "ztpp" if disability else "pocmes"
                key = f"VetaA[{i}].vyzdite_{suffix}{n}"
                cells.append(self.field(self.by_xml.get(key), "white"))
            identity = '<span class="personal empty"><span></span><span></span><span></span><span></span></span>'
            rows.append(f'<div class="pupil">{identity}{"".join(cells)}</div>')
        totals = "".join(self.field(self.by_xml.get("VetaD.m_deti" + ("ztpp" if d else "") + n)) for n, d in columns)
        rows.append(f'<div class="pupil"><span>Celkem</span>{totals}</div>')
        return table(*rows, heading="Tab. č. 2 – Děti ve společně hospodařící domácnosti")

    def credits(self):
        line = self.line
        taxpayer, spouse = "Základní sleva na poplatníka", "Sleva na manžela nebo manželku"
        disabled, card = "Základní sleva na invaliditu", "Sleva pro držitele průkazu ZTP/P"
        paid = "Měsíční daňové bonusy vyplacené zaměstnavatelem"
        intro = table(line(35, "Sleva za zastavenou exekuci")) if self.short else table(self.lines([
            (62, "Součet slev podle § 35 odst. 1"), ("62a", "Sleva za zastavenou exekuci"),
            (63, "Sleva podle § 35a nebo § 35b")]))
        if self.early:
            intro = "" if self.short else table(self.lines([(62, "Součet slev podle § 35 odst. 1"),
                                                          (63, "Sleva podle § 35a nebo § 35b")]))
        intro += table('<div class="identity"><span>Příjmení</span><span></span><span>Jméno</span>'
                       '<span></span><span>Titul</span><span></span></div>'
                       '<div class="identity"><span>Rodné číslo</span><span></span><span>Datum narození</span>'
                       '<span></span></div>', heading="Tab. č. 1 – Údaje o manželce nebo manželovi")
        student = "Sleva na studenta" if self.old else EMPTY
        preschool = "Sleva za umístění dítěte" if self.old else EMPTY
        head = ('<div class="entry labels months"><span>Slevy podle § 35ba odst. 1</span>'
                '<span>Počet měsíců</span><span></span><span></span></div>')
        if self.short:
            relief = table(
                self.paired((line(36, taxpayer, months="blank"), line(40, "Rozšířená sleva na invaliditu", months=True)),
                            (line(37, spouse, months=True), line(41, card, months=True)),
                            (line(38, spouse + " se ZTP/P", months=True), line(42, student, months=True if self.old else "blank")),
                            (line(39, disabled, months=True), line(43, preschool, months="blank"))),
                line(44, f"Úhrn slev na dani (ř. {36 if self.early else 35} až {43 if self.old else 41})"), line(45, "Daň po slevách"),
                heading="Slevy podle § 35ba odst. 1 · počet měsíců a částka")
            bonus = table(self.paired((line(46, "Zvýhodnění na vyživované děti"), line(49, "Daňový bonus")),
                                      (line(47, "Sleva na děti do výše daně"), line(50, paid)),
                                      (line(48, "Daň po slevě na děti (ř. 45 − ř. 47)"),
                                       line(51, "Rozdíl na bonusu (ř. 49 − ř. 50)"))))
        else:
            relief = table(head, line(64, taxpayer, months="blank"),
                           self.lines([("65a", spouse), ("65b", spouse + " se ZTP/P"), (66, disabled),
                                       (67, "Rozšířená sleva na invaliditu"), (68, card)], months=True),
                           line(69, student, months=True if self.old else "blank"),
                           self.lines([("69a", preschool), ("69b", EMPTY),
                                       (70, "Úhrn slev na dani podle § 35, § 35a, § 35b a § 35ba"),
                                       (71, "Daň po uplatnění slev (ř. 60 − ř. 70)")], months="blank"))
            bonus = table(self.lines([
                (72, "Daňové zvýhodnění na vyživované děti"), (73, "Sleva na děti do výše daně z ř. 71"),
                (74, "Daň po slevě na děti (ř. 71 − ř. 73)")]))
            if self.early:
                bonus += table(self.lines([(75, "Daňový bonus"), (76, paid), (77, "Rozdíl na daňovém bonusu")]))
            else:
                bonus += table(self.lines([
                    ("74a", "Daň ze samostatného základu podle § 16a (ř. 414 přílohy č. 4)"),
                    (75, "Daň celkem (ř. 74 + ř. 74a)"), (76, "Daňový bonus (ř. 72 − ř. 73)"),
                    (77, "Daň po zohlednění bonusu"), ("77a", "Bonus po odpočtu daně")]))
        self.section("slevy", "5. ODDÍL – Uplatnění slev na dani a daňového zvýhodnění",
                     intro + relief + self.children() + bonus, "5. Slevy a zvýhodnění na děti")

    def payments(self):
        wage = "Sražené zálohy na daň z příjmů ze závislé činnosti po uplatnění slev"
        withheld = "Srážková daň podle § 36 odst."
        balance = "Zbývá doplatit (+) nebo bylo zaplaceno více (−)"
        if self.short:
            rows = [(52, wage), (53, withheld + (" 7" if self.early else " 6")), (54, withheld + (" 8" if self.early else " 7")), (55, balance)]
        else:
            # Tuto cast ukazujeme prazdnou jen pro orientaci mezi oddily 5 a 7.
            self.section("dodatecne", "6. ODDÍL – Dodatečné DAP",
                         table(self.lines([(78, "Poslední známá daň"), (79, "Zjištěná daň"),
                                           (80, "Rozdíl zjištěné a poslední známé daně"),
                                           (81, "Poslední známá daňová ztráta"), (82, "Zjištěná daňová ztráta"),
                                           (83, "Rozdíl zjištěné a poslední známé ztráty")])),
                         "6. Dodatečné DAP · mimo kontrolu")
            rows = [(84, wage), (85, "Ostatní zálohy zaplacené poplatníkem"),
                    (86, "Daň stanovená paušální částkou podle § 7a" if self.early else "Zálohy na daň v paušálním režimu podle § 38lk"),
                    (87, withheld + " 6"), ("87a", withheld + " 7"), (88, "Zajištění daně plátcem podle § 38e"),
                    (89, "Sražená daň podle § 38f odst. 12" if self.early else "Součet vyplacených měsíčních daňových bonusů včetně doplatku"),
                    (90, "Zaplacená daň nebo záloha podle § 38gb odst. 2"), (91, balance)]
        number = 6 if self.short else 7
        self.section("placeni", f"{number}. ODDÍL – Placení daně", table(self.lines(rows)),
                     f"{number}. Placení daně")

    def activities(self):
        head = ('<div class="activity"><span>Druh činnosti</span><span>Sazba výdajů</span>'
                '<span>Příjmy</span><span>Výdaje</span></div>')
        lines = []
        for i, row in enumerate(self.rows):
            if not row["xml"].endswith((".pr_prij7", ".prijmy7")):
                continue
            key = row["radek"]
            title = escape(row["nazev"].removeprefix("Příjem · "))
            rate = self.field(self.by_row.get((key, "%")), "white", unit="%")
            costs = self.by_xml.get(row["xml"].replace(".pr_prij7", ".pr_vyd7").replace(".prijmy7", ".vydaje7"))
            lines.append(f'<div class="activity"><span>{key} · {title}</span>{rate}{self.field(i, "white")}'
                         f'{self.field(costs)}</div>')
        income = self.field(self.by_xml.get("VetaT.celk_pr_prij7"))
        costs = self.field(self.by_xml.get("VetaT.celk_pr_vyd7"))
        return table(head, *lines, f'<div class="activity"><span>Celkem</span><span></span>{income}{costs}</div>',
                     heading="B. Druh činnosti")

    def attachments(self):
        header = '<div class="entry labels wide"><span></span><span>poplatník</span></div>'
        if self.business:
            method = self.field(self.by_xml.get("VetaT.vyd7proc"), "white")
            body = ('<h3>1. Výpočet dílčího základu daně ze samostatné činnosti (§ 7)</h3>'
                    f'<div class="method">Uplatňuji výdaje procentem z příjmů {method}</div>')
            body += table(header, self.lines([
                (101, "Příjmy ze samostatné činnosti podle § 7"), (102, "Související výdaje podle § 7"),
                (103, EMPTY), (104, "Rozdíl příjmů a výdajů (ř. 101 − ř. 102) nebo výsledek hospodaření"),
                (105, "Úpravy zvyšující výsledek hospodaření nebo rozdíl příjmů a výdajů"),
                (106, "Úpravy snižující výsledek hospodaření nebo rozdíl příjmů a výdajů"),
                (107, "Příjmy rozdělené na spolupracující osobu"), (108, "Výdaje rozdělené na spolupracující osobu"),
                (109, "Příjmy připadající na vás při spolupráci"), (110, "Výdaje připadající na vás při spolupráci"),
                (111, EMPTY), (112, "Podíl společníka v. o. s. nebo komplementáře"),
                (113, "Dílčí základ daně nebo ztráta ze samostatné činnosti (přenáší se na ř. 37)")], wide=True))
            self.section("priloha-1", "Příloha 1 – Samostatná činnost", body + self.activities(),
                         "Příloha 1 · Samostatná činnost")
        if self.rent:
            method = self.field(self.by_xml.get("VetaV.vyd9proc"), "white")
            body = ('<h3>1. Výpočet dílčího základu daně z nájmu (§ 9)</h3>'
                    f'<div class="method">Uplatňuji výdaje procentem z příjmů {method}</div>')
            body += table(header, self.lines([
                (201, "Celkové příjmy z nájmu podle § 9"), ("201a", "Z toho příjmy z nájmu nemovitostí"),
                (202, "Výdaje související s nájmem"), (203, "Rozdíl příjmů a výdajů (ř. 201 − ř. 202)"),
                (204, "Úpravy zvyšující rozdíl příjmů a výdajů"), (205, "Úpravy snižující rozdíl příjmů a výdajů"),
                (206, "Dílčí základ daně nebo ztráta z nájmu (přenáší se na ř. 39)")], wide=True))
            self.section("priloha-2", "Příloha 2 – Nájem", body, "Příloha 2 · Nájem")

    def render(self):
        if not self.short:
            self.full_income()
        self.deductions()
        self.credits()
        self.payments()
        self.attachments()
        links = "".join(f'<a href="#{slug}">{name}</a>' for slug, _, _, name in self.sections)
        content = "".join(f'<article id="{slug}"><h2>{name}</h2>{body}</article>'
                          for slug, name, body, _ in self.sections)
        return links, content
