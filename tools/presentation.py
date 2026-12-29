"""Spolecna prezentace vypoctu. Strojove nazvy zustavaji soucasti dokladu."""

from decimal import Decimal
import re
import unicodedata

import review
from model_cli import cell_value, exact_value, money_json

LABELS = {"danPoBonusu": "daň po bonusu", "danDppMimoPriznani": "daň DPP mimo přiznání",
          "danMzdyMimoPriznani": "daň ze mzdy mimo přiznání", "zdravotni": "zdravotní pojistné", "duchodove": "důchodové pojistné",
          "obzp": "pojistné OBZP", "socialniZamestnance": "sociální pojistné zaměstnance",
          "zdravotniZamestnance": "zdravotní pojistné zaměstnance", "odvody": "odvody", "tokPoOdvodech": "zbude"}

HEADLINES = {"osoba": ("danPoBonusu", "vyplaty", "tokPoOdvodech"),
             "domacnost": ("danPoBonusu", "vyplaty", "tokPoOdvodech"),
             "firma": ("naklad", "dan", "poDani", "nerozdeleno", "ostatnimHrube", "vyplaty"),
             "sverenskyFond": ("dan", "poDani", "vyplaty", "vyplaceno", "zbyvaZisk", "zbyvaMajetek")}

HEADERS = {"danPoBonusu": "Daň", "danDppMimoPriznani": "Daň DPP mimo přiznání",
           "danMzdyMimoPriznani": "Daň ze mzdy mimo přiznání",
           "zdravotni": "Zdravotní", "duchodove": "Důchodové", "obzp": "OBZP",
           "socialniZamestnance": "Soc. zam.", "zdravotniZamestnance": "Zdrav. zam.",
           "odvody": "Odvody", "tokPoOdvodech": "Zbude", "danCelkem": "Daň celkem",
           "doplatekDane": "Doplatek DPFO"}


def year_list(years, *, compact=True):
    """Rozsah pouzijeme jen pro souvislou radu serazenych roku."""
    if compact and len(years) > 1 and all(b == a + 1 for a, b in zip(years, years[1:])):
        return f"{years[0]}–{years[-1]}"
    return ", ".join(map(str, years))


def grouped(value):
    """Seskupeni tisicu bez zmeny presnosti v textu samostatnych nastroju."""
    return f"{value:,}".replace(",", " ")


def display(value):
    """Cisla zobrazi stejne jako v zapisu scenare, vcetne presnych haleru."""
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "ano" if value else "ne"
    if type(value) in (int, Decimal):
        return format(value, ",f" if isinstance(value, Decimal) else ",d").replace(",", " ").replace(".", ",")
    return money_json(value)


def change_text(change):
    """Zneni zmeny s puvodni hodnotou. U casti seznamu mu predchazi vyber, treba [mesic = 7..12] +5 000 Kč k 40 000."""
    text, before = change["zapis"], change["pred"]
    joint = {"-": "od", "=": "místo"}.get(text[0], "k")
    return " ".join(filter(None, (change.get("vyber"), text, joint, before if isinstance(before, str) else display(before))))


def amount(value):
    """Koruny s haleri pro tabulky hranic a zpravy."""
    if value is None:
        return "-"
    if value == int(value):
        return display(int(value))
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def money(value):
    return "neuvedeno" if value is None else amount(value) + " Kč"


def more_or_less(delta):
    """Pokracovani slova zbude, treba o 31 896 Kč více. Neznamy rozdil musi osetrit volajici."""
    return "stejně" if delta == 0 else f"o {money(abs(delta))} {'více' if delta > 0 else 'méně'}"


def numeric(value):
    """Zaporne castky maji stejne minus v tabulce vysledku i v rozdilech."""
    return display(value).replace("-", "−")


def signed(value):
    if value is None:
        return "—"
    return ("+" if value > 0 else "") + numeric(value)


def unbroken(text):
    """Dlouhy text se na strance zalomi, ale cislo s mezerami zustane na jednom radku."""
    return re.sub(r"(?<=\d) (?=\d{3}(?!\d)|Kč)", "\u00a0", text)


def correction_value(value):
    """Desetinne zobrazeni bez zaokrouhleni. Delka zapisu koeficientu muze vyzadovat zlomek."""
    if not isinstance(value, dict):
        return display(value)
    numerator, denominator = value["citatel"], value["jmenovatel"]
    for places in (2, 4, 6):
        scale = 10 ** places
        scaled, remainder = divmod(abs(numerator) * scale, denominator)
        if not remainder:
            whole, fraction = divmod(scaled, scale)
            sign = "−" if numerator < 0 else ""
            return f"{sign}{display(whole)},{fraction:0{places}d}"
    return exact_value(value)


def capitalized(text):
    """Jen prvni pismeno. Vestavene capitalize by zmensilo i zkratky a Kč."""
    return text[0].upper() + text[1:]


def purpose_label(control):
    return capitalized(review.PURPOSES[control["ucel"]][1])


def amount_label(control):
    return capitalized(review.beside_amount(review.PURPOSES[control["ucel"]][1]))


# Poradi je soucasti prezentace. Vzory s # zastupuji rok, mesic, platce nebo poradi.
GROUPS = {
    "Daň z příjmů": [
        *(f"dílčí základ § {i}" for i in range(6, 11)),
        "úprava základu § 23/8", "nevyužitá letošní ztráta", "ztráta #: uplatněno", "ztráta #: pro další rok",
        "základ daně § 5", "nezdanitelné části § 15", "základ zaokr. § 16/2", "daň § 16",
        "povinné pojistné § 6/12", "základ zaokr. § 16", "solidární zvýšení § 16a",
        "daň včetně solidárního zvýšení", "daň po slevě na dítě § 35c",
        "samostatný základ § 16a", "daň ze samostatného základu § 16a", "zápočet § 38f: obecný základ",
        "zápočet § 38f: samostatný základ", "zápočet § 38f: nezapočteno", "sleva na manžela § 35bb",
        "sleva na manžela § 35ba", "sleva na studenta § 35ba", "sleva na studenta § 35bc", "školkovné § 35bb",
        "školkovné § 35bd", "sleva na evidenci tržeb § 35be",
        "nárok na slevy § 35ba", "uplatněné slevy § 35ba", "daň po slevách § 35ba",
        "nárok na zvýhodnění § 35c", "uplatněná sleva na dítě", "roční nárok na bonus",
        "daň poplatníka § 16ab", "předepsaná daň § 38b", "roční daň minus nárok na bonus", "podat přiznání § 38g"],
    "Ostatní příjmy": [
        "nemovitosti: příjem z prodeje", "nemovitosti: osvobozený příjem", "nemovitosti: základ § 10",
        "nemovitost #: osvobozeno od",
        *(f"{kind}: {name}" for kind in ("CP", "krypto", "podíly") for name in
          ("osvobozeno", "po testu příjmy", "po testu výdaje", "ostatní příjmy", "ostatní výdaje"))],
    "Mzdy a dohody": [
        "mzda #: záloha před slevami", "mzda #: záloha po slevách", "mzda #: bonus na dítě",
        "mzda #: sociální zaměstnance", "mzda #: zdravotní základ", "mzda #: doplatek zdravotního",
        "mzda #: zdravotní zaměstnance", "mzda #: čistá mzda", "mzda #: náklad zaměstnavatele",
        "mzda #: druh daně", "mzda #: srážka", "DPP #/#: účast", "DPP #/#: druh daně", "DPP #/#: srážka",
        "DPP #/#: záloha", "DPP #/#: bonus", "DPP #/#: pojistné", "DPP #/#: čistá odměna", "DPP #/#: náklad",
        "mzdy: rozhodný příjem DPP", "mzdy: rozhodný příjem DPČ",
        "mzdy: sociální základy", "mzdy: přeplatek", "mzdy: vráceno", "mzdy: úhrn záloh", "mzdy: úhrn bonusů",
        "mzdy: sociální zaměstnance", "mzdy: zdravotní zaměstnance", "mzdy: úhrn čistých mezd",
        "mzdy: sociální zaměstnavatele", "mzdy: zdravotní zaměstnavatele", "mzdy: pojistné zaměstnavatele",
        "mzdy: náklad zaměstnavatele", "mzdy: daň mimo roční DPFO", "DPP: daň mimo roční DPFO",
        "mzdy a DPP: úhrn srážek"],
    "Slevy na pojistném": [
        *(f"slevy na pojistném: {name}" for name in
          ("zaměstnanec před slevou", "sleva zaměstnance", "zaměstnanec po slevě", "měsíce slevy zaměstnance",
           "zaměstnavatel před slevou", "sleva zaměstnavatele", "zaměstnavatel po slevě", "měsíce slevy zaměstnavatele",
           "měsíce bez slevy"))],
    "Zvýšená sazba pojistného": [
        *(f"zvýšená sazba: {name}" for name in
          ("běžný základ", "záchranáři a hasiči", "práce 4. kategorie", "měsíce", "pojistné navíc"))],
    "Povinný příspěvek na spoření": [
        *(f"příspěvek na spoření: {name}" for name in ("za rok", "měsíce", "měsíce bez příspěvku"))],
    "Roční zúčtování": [
        "zúčtování: provede plátce", "zúčtování: poslední plátce", "zúčtování: mzdy celkem", "zúčtování: daň po všech slevách",
        "zúčtování: sražené zálohy", "zúčtování: rozdíl na dani", "zúčtování: roční bonus",
        "zúčtování: vyplacené měsíční bonusy", "zúčtování: rozdíl na bonusu", "zúčtování: vyplaceno",
        "zúčtování: konečná daň po bonusu"],
    "Paušální režim": [
        "paušální: příjmy § 7a/1", "paušální: splněn příjmový limit § 2a/1",
        "paušální: měsíců v režimu § 7a/5", "paušální: paušální daň § 7a/5", "paušální: saldo při řádné úhradě",
        "paušální: rozhodné příjmy § 2a/5", "paušální: přípustná pásma § 2a/5", "paušální: zvolené pásmo § 2a/1",
        "paušální: oznámené pásmo § 38ldb", "paušální: měsíců v režimu § 7a/6", "paušální: měsíční záloha § 38lk",
        "paušální: přirážka za rok § 2b a § 16ab/4", "paušální: úhrn záloh § 38lk",
        "paušální: daň rovna paušální § 7a/1", "paušální: posuzovaná pásma § 7a", "paušální: důvody § 7a",
        "paušální: pásmo paušální daně § 7a/6", "paušální: paušální daň § 7a/6",
        "paušální: důchodové pojistné § 5b/3", "paušální: zdravotní pojistné § 3a/5",
        "paušální: daň a pojistné za rok", "paušální: rozdíl ročního modelu proti zálohám",
        "paušální: saldo při řádné úhradě stejného pásma"],
    "Zdravotní pojistné": [
        "zdravotní: měsíců s minimem § 3a", "zdravotní: 50 % základu § 7", "zdravotní: minimální základ § 3a",
        "zdravotní: vyměřovací základ § 3a", "zdravotní: pojistné OSVČ § 2", "zdravotní: záloha #",
        "zdravotní: započtené zálohy § 28c", "zdravotní: součet povinných záloh", "zdravotní: doplatek/přeplatek", "OBZP: měsíc #", "OBZP: rok"],
    "Důchodové pojistné": [
        "důchodové: druh činnosti § 9", "důchodové: měsíců činnosti § 5b", "důchodové: měsíců pro účast § 10",
        "důchodové: měsíců výkonu § 9", "důchodové: příjem vedlejší pro účast § 10",
        "důchodové: daňový základ hlavní § 5b", "důchodové: daňový základ vedlejší § 5b",
        "důchodové: rozhodná částka § 10", "důchodové: účast na pojištění § 10", "důchodové: přihláška k účasti § 10/4",
        "důchodové: 50 % základu § 7", "důchodové: 55 % základu § 7", "důchodové: minimální základ § 5b", "důchodové: určený základ § 5b/1",
        "důchodové: vyměřovací základ § 5b", "důchodové: před slevou", "důchodové: poměrný základ § 14bb",
        "důchodové: před snížením", "důchodové: snížení za březen až srpen",
        "důchodové: sleva § 14bb", "důchodové: pojistné OSVČ § 7/1", "důchodové: navíc proti povinnému",
        "důchodové: zproštění záloh za zahájení § 14/9", "důchodové: záloha #", "důchodové: součet povinných záloh",
        "důchodové: doplatek/přeplatek"],
    "Vypořádání a zálohy": [
        "z paušálních záloh: daň (ř. 86)", "z paušálních záloh: důchodové", "z paušálních záloh: zdravotní",
        "vypořádání: doplatek/přeplatek DPFO", "vypořádání: doplatek/přeplatek důchodové",
        "vypořádání: doplatek/přeplatek zdravotní", "doplatek/přeplatek DPFO (ř. 91)",
        "zálohy § 38a: poslední známá povinnost", "zálohy § 38a: počet v dalším období", "zálohy § 38a: výše jedné zálohy"],
    "Kolik zbude": [
        "peněžní tok po roční DPFO", "peněžní tok po DPFO a pojistném", "peněžní tok při řádné úhradě stejného pásma"],
}
# Doklad tyto radky nazyva penezni tok. Zprava u nich navazuje na castku, ktera zbude.
REMAINING = {"penezni tok po rocni DPFO": "Zbude po roční DPFO před pojistným",
             "penezni tok po DPFO a pojistnem": "Zbude po DPFO a pojistném",
             "penezni tok pri radne uhrade stejneho pasma": "Zbude při řádné úhradě stejného pásma"}


def plain_key(text):
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


ROWS = {plain_key(label): (group, i, label) for group, labels in GROUPS.items() for i, label in enumerate(labels)}
INDEX = re.compile(r"(?<=mzda )\d+|(?<=ztrata )\d+|(?<=nemovitost )\d+|(?<=zaloha )\d+$|(?<=mesic )\d+$|(?<=DPP )\d+|(?<=/)\d+(?=:)")
WORDS = {plain_key(w): w for w in "prvním měsícem nároku méně než tři směny účinností podmínky netrvaly dobu pozdní oznámení předčasné týdenní hodin hodinový výdělek odpracovaná dřívější jiného zaměstnavatele sezónní odměna už uplatněna žádný základu pojistného starobní důchodce plátce žádná mzda bez povinné přiznání poplatník podá žádosti doklady hlavní vedlejší výjimka zaměstnance paušální daň daňová ztráta příjmy další souběh plátců prohlášení nesplnění chybí srážka záloha samostatná mzdě písm pásmo zaměstnání úhrn až".split()}


def row_value(key, value):
    if isinstance(value, str):
        return re.sub("[a-z]+", lambda m: WORDS.get(m[0], m[0]), value)
    number = correction_value(value)
    if ": mesicu " in key or ": pocet " in key or key.endswith(": posledni platce") or ": pasmo " in key or " pasmo §" in key or " pasma §" in key:
        return number
    return number + " Kč"


def calculation(record, complete=True):
    """Neprislusne radky jsou null. Nulu zachovame i pro nulovy bonus ci zalohu."""
    groups = {g: [] for g in GROUPS}
    for key, value in record["radky"].items():
        if isinstance(value, str):
            value = cell_value(value)
        if value is None or (not complete and key.startswith("penezni tok")):
            continue
        pattern = INDEX.sub("#", key)
        group, rank, label = ROWS.get(pattern, ("Další údaje", 0, pattern))
        numbers = INDEX.findall(key)
        for n in numbers:
            label = label.replace("#", n, 1)
        if label.startswith(("zdravotní: ", "důchodové: ", "paušální: ", "zúčtování: ")):
            label = label.split(": ", 1)[1]
        label = REMAINING.get(key, label)
        if ": mesicu " in key:
            label = label.replace("měsíců", "počet měsíců", 1)
        groups.setdefault(group, []).append((rank, tuple(map(int, numbers)), capitalized(label), row_value(key, value)))
    for group, rows in groups.items():
        if rows:
            yield group, [(label, value) for _, _, label, value in sorted(rows)]


def row_cell(record, key):
    value = record["radky"].get(key)
    return cell_value(value) if isinstance(value, str) else value


def paid_cash(record, *, personal=True, compact=False):
    """Rozdil vysvetlime jen pri shode obou toku s rocnim vysledkem a uhrnem zaloh."""
    from fractions import Fraction

    delta = row_cell(record, "pausalni: rozdil rocniho modelu proti zaloham")
    paid = row_cell(record, "pausalni: uhrn zaloh § 38lk")
    cash = row_cell(record, "penezni tok pri radne uhrade stejneho pasma")
    net = record["castky"]["tokPoOdvodech"]
    if not delta or None in (paid, cash, net):
        return ""
    actual = Fraction(cash["citatel"], cash["jmenovatel"]) if isinstance(cash, dict) else Fraction(cash)
    if actual - Fraction(net) != delta or record["castky"]["odvody"] - paid != delta:
        return ""
    if compact and personal:
        change = "méně" if delta < 0 else "více"
        return f"Po úhradě záloh zbude {correction_value(cash)} Kč (o {display(abs(delta))} Kč {change})."
    direction = "vyšší" if delta < 0 else "nižší"
    difference = f'Paušální zálohy ({display(paid)} Kč) jsou o {display(abs(delta))} Kč {direction} než roční odvody.'
    # U domacnosti nebo dalsich automatickych prijmu neni tok z osobniho dokladu vysledkem celeho planu.
    return (f'Při řádné úhradě ve stejném pásmu zbude {correction_value(cash)} Kč. ' if personal else '') + difference


def advance_gap(note):
    """Z vysvetleni uhrady jen rozdil zaloh proti odvodum, bez zustatku."""
    return note[note.index("Paušální zálohy ("):]


# Duvody z radku § 7a citelne i bez znalosti tabulky.
FLAT_FAILURES = {"prijmy nad pasmo": "příjmy z podnikání nad hranicí pásma", "prijmy nad limit": "příjmy z podnikání nad limitem",
                 "zamestnani": "příjmy ze zaměstnání", "uhrn § 8 az 10": "příjmy podle § 8 až 10 nad limitem"}


def flat_failures(reasons):
    return ", ".join(FLAT_FAILURES.get(reason, reason) for reason in reasons.split(", "))


def flat_notices(record, purpose, complete, *, personal=True):
    if reasons := row_cell(record, "pausalni: duvody § 7a"):
        yield ("pausalni.nesplneno", "Paušální daň se nepoužije, varianta se zdaní běžně. "
                                     f"Nesplněné podmínky § 7a – {flat_failures(reasons)}.")
    elif row_cell(record, "pausalni: dan rovna pausalni § 7a/1") is not None:
        yield "pausalni.pasmo", "Paušální režim předpokládá splnění podmínek vstupu do zvoleného pásma."
        if purpose == "tok" and complete and (cash := paid_cash(record, personal=personal)):
            yield "pausalni.uhrada", cash


def correction_status(data):
    if data["korekce"] == "zadne":
        return "Bez korekcí"
    changes = [c for v in data["varianty"] for c in v["korekce"]]
    if any(not c["overeno"] for c in changes):
        return "Korekce podle formulářů · některé změny nejsou pro tento rok ověřené"
    if changes:
        return "Korekce podle formulářů · změněné hodnoty jsou v rozpisu"
    if any(v["omezeniKorekci"] for v in data["varianty"]):
        return "Korekce podle formulářů · omezený rozsah"
    return "Korekce podle formulářů · beze změny hodnot"


def conditions(record):
    notes = [message for _, message in flat_notices(record, None, False)]
    if record.get("pouziteVyklady"):
        notes.append("Výsledek závisí na zvoleném výkladu.")
    return notes


def summary_line(name, base, purpose, delta, estimated=False):
    if delta is None:
        return ""
    start = ("Odhad · " if estimated else "") + f"„{name}“ oproti „{base}“"
    if purpose == "tok":
        return f"{start} · po odvodech zbude {more_or_less(delta)}."
    label = "saldo daně" if purpose == "doplatek" else review.PURPOSES[purpose][1]
    if not delta:
        return f"{start} · {label} se nemění."
    return f"{start} · {label} {signed(delta)} Kč."


def tax_base_change(base, variant):
    key = "zaklad dane § 5"
    before, after = (row_cell(v, key) for v in (base, variant))
    if before is None or after is None or before == after:
        return ""
    return f"Základ daně podle § 5 · {correction_value(before)} Kč → {correction_value(after)} Kč"


def component_changes(base, variant, complete=True):
    """Rozdil rozepiseme jen tehdy, kdyz muzeme porovnat vsechny jeho slozky. Neuplny soucet slozek nahradi pomlcka."""
    rows = []
    total = 0
    before, after = base["castky"], variant["castky"]
    for key in LABELS:
        if key in ("odvody", "tokPoOdvodech") or before[key] == after[key]:
            continue
        if before[key] is None or after[key] is None:
            return []
        delta = after[key] - before[key]
        rows.append((HEADERS[key], numeric(before[key]), numeric(after[key]), signed(delta)))
        total += delta
    if not rows or total != variant["rozdilProtiZakladu"]["odvody"]:
        return []
    sums = (numeric(v["odvody"]) if complete else "—" for v in (before, after))
    return rows + [("Odvody", *sums, signed(total))]


def settlement(record, source):
    """Rozpis jen pro dolozene platby a pouze pri shode s vysledkem Leanu."""
    paid = source.get("platbyDane")
    balance = record["platby"]["doplatekDane"]
    if done := record.get("rocniZuctovani"):
        paid = dict(paid or {}, srazeneZalohy=done["srazeneZalohy"], vyplaceneBonusy=done["vyplaceneBonusy"])
        if not done["podavaPriznani"]:
            items = [("Sražené zálohy", done["srazeneZalohy"]), ("Vyplacené měsíční bonusy", -done["vyplaceneBonusy"]),
                     ("Vyplaceno při ročním zúčtování", -done["vyplaceno"])]
            return [(label, (signed(value) if i else display(value)) + " Kč")
                    for i, (label, value) in enumerate(items) if value or not i] + [
                ("Konečná daň po bonusu", "= " + numeric(record["castky"]["danPoBonusu"]) + " Kč")]
    if not paid or balance is None:
        return []
    tax = record["castky"]["danPoBonusu"]
    payments = paid["srazeneZalohy"] + paid.get("ostatniDanoveZalohy", 0)
    items = [("Roční daň po bonusu", tax)]
    for name, value in (("Vyplacené bonusy", paid.get("vyplaceneBonusy")),
                        ("Vrácený přeplatek", paid.get("vracenyPreplatek")),
                        ("Vyplaceno při ročním zúčtování", done and done["vyplaceno"]),
                        ("Zaplacené zálohy", -payments)):
        if value:
            items.append((name, value))
    if sum(value for _, value in items) != balance:
        return []
    result = "Zbývá doplatit" if balance > 0 else "Přeplatek" if balance < 0 else "Vyrovnáno"
    return [(label, (signed(value) if i else display(value)) + " Kč") for i, (label, value) in enumerate(items)] + [
        (result, "= " + display(balance).replace("-", "−") + " Kč")]
