"""Pojmenovane radky evidence DPH a prevod na seznamy."""

from decimal import Decimal
import re

from model_cli import run_model
from presentation import display
from scenario_csv import BROKER_TABLES, COLUMNS, PARENTS
from scenario_values import KEY


TABLES = tuple(name for name in COLUMNS if name not in PARENTS and name not in BROKER_TABLES)
# Seznamy uvnitr dokladu, ktere lze zapsat pojmenovanymi radky. Rocni casti a splatky nemaji vlastni tabulku CSV.
NESTED = {"prodeje": ("platby", "rocniCasti"), "nakupy": ("platby", "uplatneni", "vyuziti", "splatky", "rocniCasti")}
ROW = re.compile(rf"((?:{KEY}\.)?dph\.({'|'.join(TABLES)}))\.({KEY})(?:\.({KEY})(?:\.({KEY}))?)?")


def row_names(sources, base):
    """JSON objekty v Leanu jsou serazene podle klice. Poradi dokladu urcuje prvni zapis v podkladech."""
    order = {}
    for key, site in sources.items():
        match = ROW.match(key)
        if not match:
            continue
        path, table, name, column, child = match.groups()
        if column in NESTED.get(table, ()):
            if not child:
                continue
            path, name = f"{path}.{name}.{column}", child
        if base and path in base.sources and base.sources[path].status != "chybi":
            raise site.error("Jednotlivý řádek nelze změnit v seznamu JSON. Pojmenujte řádky už v základu.", key)
        order.setdefault(path, {})[name] = None
    # Odebrani prvniho pole nesmi presunout zbytek dokladu za jiny doklad.
    result = {}
    for path, names in order.items():
        old = base.vat_names.get(path, ()) if base else ()
        keep = {name: None for name in old if name in names}
        result[path] = list({**keep, **names})
    return result


def named_path(key, names):
    """Prevede indexy z chyby modelu zpet na jmena dokladu i vnorenych plateb."""
    while match := re.search(r"\[(\d+)\]", key):
        rows = names.get(key[:match.start()], ())
        index = int(match[1])
        if index >= len(rows):
            break
        key = key[:match.start()] + "." + rows[index] + key[match.end():]
    return key


def as_list(part, path, table, records):
    result = []
    order = part.vat_names.get(path, ())
    for name in dict.fromkeys((*order, *records)):
        key = f"{path}.{name}"
        row = records[name]
        if not isinstance(row, dict):
            source = part.sources.get(key, part.site)
            if source.status == "chybi":
                result.append(row)
                continue
            raise source.error("Pojmenovaný řádek vyžaduje jednotlivá pole.", key)
        row = dict(row)
        if "id" in row:
            source = next((site for k, site in part.sources.items()
                           if k == key + ".id" or k.startswith(key + ".id.")), part.site)
            raise source.error("ID je už v názvu řádku. Pole id vynechte.", key)
        nested = [child for child in NESTED.get(table, ()) if isinstance(row.get(child), dict)]
        if nested and len(row) == len(nested):
            site = part.inputs.csv_links.get(key, part.site)
            raise site.error("K těmto položkám chybí doklad se stejným ID.", key)
        for child in nested:
            row[child] = as_list(part, f"{key}.{child}", child, row[child])
        if table in ("prodeje", "nakupy", "opravy"):
            row = {"id": name, **row}
        result.append(row)
    return result


def named_tables(variant, linked):
    owners = variant["udaje"].items() if linked else [("", variant)]
    for owner, values in owners:
        if not isinstance(values, dict) or not isinstance(values.get("dph"), dict):
            continue
        ledger = values["dph"]
        for table in TABLES:
            if isinstance(ledger.get(table), dict):
                yield owner, ledger, table


def lower_tables(document):
    """Pro zmeneny seznam pouzijeme rozbalenou hodnotu z Leanu. Zbytek zustava zaplatou proti zakladu."""
    variants = document.data["varianty"]
    updates = [(i, *entry) for i, variant in enumerate(variants) for entry in named_tables(variant, document.linked)]
    expanded = variants
    if any(document.sections[i].base for i, *_ in updates):
        try:
            expanded = run_model({"varianty": variants}, "rozbal", parse_float=Decimal)
        except ValueError as error:
            raise document.model_error(error) from None
    for i, owner, ledger, table in updates:
        values = expanded[i]["udaje"][owner] if owner else expanded[i]
        path = (owner + "." if owner else "") + "dph." + table
        ledger[table] = as_list(document.sections[i], path, table, values["dph"][table])


def standalone(data):
    return (isinstance(data, dict) and "druh" not in data and isinstance(data.get("varianty"), list)
            and any(isinstance(v, dict) and "dph" in v for v in data["varianty"]))


def calculate(data, forms=False):
    """Jedno rozbaleni a kontrola evidence pro vypis, snimek i overeni zadani."""
    if "odhad" in data or "rok" not in data:
        raise ValueError("DPH vyžaduje vyhlášený rok bez odhadu.")
    if set(data) - {"rok", "varianty", "korekce"}:
        raise ValueError("U evidence DPH zadejte rok a varianty.")
    inputs = run_model({"varianty": data["varianty"]}, "rozbal", parse_float=Decimal)
    result = []
    for i, record in enumerate(inputs):
        item = dict(record)
        name = item.pop("nazev")
        if not isinstance(item.get("dph"), dict) or set(item["dph"]) & {"rok", "plneni", "doklad"}:
            raise ValueError(f"{name} vyžaduje evidenci v poli dph bez vlastního roku.")
        if not forms and set(item) != {"dph"}:
            raise ValueError(f"{name} obsahuje pole mimo dph. Pro porovnání právních forem použijte příkaz dph s volbou --formy.")
        try:
            vat = run_model({"rok": data["rok"], **item["dph"]}, "dph", parse_float=Decimal)
        except ValueError as error:
            message = str(error).removeprefix("chyba: ")
            suffix = message[1:] if message.startswith("$") else ": " + message
            raise ValueError(f"$.varianty[{i}].dph{suffix}") from None
        variant = {"nazev": name, **vat}
        if forms:
            from legal_form import compare, read_business
            variant["srovnani"] = compare(read_business({"rok": data["rok"], **item}, vat))
        result.append(variant)
    return {"rok": data["rok"], "varianty": result, "vstup": {"rok": data["rok"], "varianty": inputs}}


def assumed(vat):
    """Doklady, u kterych model okolnost jen predpoklada."""
    for kind, table in (("Prodej", "prodeje"), ("Nákup", "nakupy")):
        for entry in vat[table]:
            if "predpoklad" in entry:
                field = "dodavatel" if table == "nakupy" else "misto" if entry["rezim"] == "mimoTuzemsko" else "odberatel"
                yield kind, f"dph.{table}.{entry['id']}.{field}", entry


def status_lines(vat):
    """Identifikovana osoba, preneseni danove povinnosti, souhrnna a kontrolni hlaseni a doklady s predpokladem."""
    lines = []
    if who := vat.get("identifikovanaOsoba"):
        lines.append(f"Identifikovaná osoba od {who['od']}" + (f" do {who['do']}" if who["do"] else "") +
                     (f", přihláška do {who['prihlaskaDo']}" if who["prihlaskaDo"] else ""))
    return lines + opening_lines(vat) + reduction_lines(vat) + adjustment_lines(vat) + overdue_lines(vat) + closing_lines(vat) + transfer_lines(vat) + report_lines(vat) + statement_lines(vat) + [f"{kind} {entry['id']} · {entry['predpoklad']}" for kind, _, entry in assumed(vat)]


def reduced_row(number, row):
    """Radky 34, 51 az 53 a 60, ktere nevznikaji z jednotlivych dokladu."""
    if number == 51:
        return f"mimo koeficient  s nárokem {display(row['sNarokem'])} Kč  bez nároku {display(row['bezNaroku'])} Kč"
    if number == 34:
        return f"oprava odpočtu z nezaplacených nákupů {display(row['opravaOdpoctu'])} Kč, údaj výslednou daň nemění"
    if number == 52:
        return f"krácený odpočet {display(row['odpocet'])} Kč z {display(row['kraceny'])} Kč, koeficient {row['koeficient']} %"
    if number == 60:
        parts = ", ".join(f"{x['id']} {display(x['castka'])} Kč" for x in row["majetek"])
        return f"úprava odpočtu z majetku {display(row['uprava'])} Kč ({parts})"
    return f"roční vypořádání {display(row['zmena'])} Kč, koeficient {row['koeficient']} %"


def reduction_lines(vat):
    """Vyporadaci koeficient, ktery platce pouzije i pristi rok, a rocni opravy pomerneho odpoctu."""
    lines = []
    if cut := vat.get("kraceni"):
        lines.append(f"Vypořádací koeficient {cut['vyporadaciKoeficient']} %  s nárokem {display(cut['sNarokem'])} Kč  "
                     f"bez nároku {display(cut['bezNaroku'])} Kč" +
                     (f"  zálohový {cut['zalohovyKoeficient']} %" if cut["zalohovyKoeficient"] is not None else ""))
    for entry in vat["nakupy"]:
        if (share := entry.get("pomer")) and share["skutecny"] is not None:
            lines.append(f"Nákup {entry['id']} · poměr {share['uplatneny']} %, skutečný {share['skutecny']} %, "
                         f"oprava odpočtu {display(share['oprava'])} Kč")
    return lines


def opening_lines(vat):
    """Odpocet z nakupu pred registraci a duvod, proc nevznikl."""
    lines = []
    for entry in vat["nakupy"]:
        if opened := entry.get("registrace"):
            years = f", zbývá {opened['zbyvaLet']} z {opened['lhutaLet']} let" if "zbyvaLet" in opened else ""
            lines.append(f"Nákup {entry['id']} · odpočet při registraci {opened['datum']} {display(opened['odpocet'])} Kč{years}" +
                         (f". {opened['duvod']}" if opened["duvod"] else ""))
    return lines


def adjustment_lines(vat):
    """Vyrovnani odpoctu u zbozi a uprava u majetku i to, ze letos zadna nevysla."""
    lines = []
    for entry in vat["nakupy"]:
        for change in entry.get("vyrovnani", []):
            cut = f", před krácením {display(change['kraceny'])} Kč" if change["kraceny"] else ""
            lines.append(f"Nákup {entry['id']} · vyrovnání odpočtu {change['datum']} {display(change['castka'])} Kč{cut}" +
                         (f". {change['duvod']}" if change["duvod"] else ""))
        if change := entry.get("uprava"):
            whole = "za všechny zbývající roky" if change["jednorazova"] else "za rok"
            lines.append(f"Nákup {entry['id']} · úprava odpočtu {whole} {display(change['castka'])} Kč, "
                         f"zbývá {change['zbyvaLet']} z {change['lhutaLet']} let")
    return lines


def overdue_lines(vat):
    """Odpocet vraceny a obnoveny podle placeni a nakupy, u kterych bez splatnosti nejde vraceni posoudit."""
    lines = []
    for entry in vat["nakupy"]:
        for change in entry.get("neuhrazeno", {}).get("zmeny", []):
            amount = f"{display(abs(change['odpocet']))} Kč" + (" před krácením" if change.get("kraceny") else "")
            lines.append(f"Nákup {entry['id']} · {change['datum']} " + (
                f"zvýšení odpočtu po zaplacení {amount}, nejpozději do {change['nejpozdeji']}" if change["odpocet"] > 0
                else f"snížení odpočtu kvůli nezaplacené ceně {amount}"))
    if undated := vat.get("neuhrazeneNakupy", {}).get("bezSplatnosti"):
        lines.append(f"Bez údajů zaplaceno a splatnost nepoznáme, zda se odpočet vrací: {', '.join(undated)}")
    return lines


HELD = {"zasoby": "zásoby", "vUzivani": "drobný majetek", "majetek": "dlouhodobý majetek", "dluh": "neuhrazený nákup"}


def closing_lines(vat):
    """Snizeni odpoctu pri zruseni registrace po nakupech a nakupy, u kterych se predpoklada, ze z nich nic nezbylo."""
    if not (closed := vat.get("zruseniRegistrace")):
        return []
    lines = [f"Zrušení registrace, plátce do {closed['platceDo']}  snížení odpočtu z majetku {display(closed['zMajetku'])} Kč  "
             f"z neuhrazených nákupů {display(closed['zDluhu'])} Kč"]
    for entry in vat["nakupy"]:
        if change := entry.get("zruseni"):
            rest = (f", zbývá {change['zbyvaLet']} z {change['lhutaLet']} let" if "zbyvaLet" in change else
                    f", {change['mesicu']} z 12 měsíců" if "mesicu" in change else "")
            debt = f", z dluhu {display(change['zDluhu'])} Kč" if change["zDluhu"] and change["druh"] != "dluh" else ""
            lines.append(f"Nákup {entry['id']} · {HELD[change['druh']]}, odpočet {display(change['odpocet'])} Kč, snížení "
                         f"{display(change['zDluhu'] if change['druh'] == 'dluh' else change['snizeni'])} Kč{rest}{debt}")
    if closed["neuvedeno"]:
        lines.append(f"Bez údaje zbyvaKeZruseni, bereme jako spotřebované: {', '.join(closed['neuvedeno'])}")
    return lines


def transfer_lines(vat):
    """Kdo priznava dan u dokladu, kde pripadalo v uvahu preneseni danove povinnosti."""
    return [f"{kind} {entry['id']} · {entry['preneseni']['duvod']}" for kind, table in (("Prodej", "prodeje"), ("Nákup", "nakupy"))
            for entry in vat[table] if "preneseni" in entry]


def part_name(code):
    return f"{code[0]}.{code[1]}"


def statement_lines(vat):
    """Kontrolni hlaseni jednim radkem, pod nim nasledna a pole, bez kterych ho nejde vyplnit."""
    lines = []
    for report in vat.get("kontrolniHlaseni", []):
        period = f"{report['od']} až {report['do']}"
        for entry in (report, *report.get("nasledna", [])):
            label = (f"Kontrolní hlášení {period}" if entry is report else
                     f"Následné kontrolní hlášení {period}  zjištěno {entry['zjisteno']}")
            due = report["lhuta"]["den"] if entry is report else entry["podatDo"]
            parts = "  ".join(part_name(code) + (f" řádků {len(rows)}" if isinstance(rows, list) else " souhrn")
                              for code, rows in entry["casti"].items())
            lines.append(f"{label}  {parts}  lhůta {due}")
            lines += [f"  doplňte dph.{gap['pole']}" + (f", {gap['zprava']}" if "zprava" in gap else "") for gap in entry["chybi"]]
    if quarterly := next((r["predpoklad"] for r in vat.get("kontrolniHlaseni", []) if "predpoklad" in r), None):
        lines.append(quarterly)
    return lines


def report_lines(vat):
    return [f"Souhrnné hlášení {report['od']} až {report['do']}  {row['dic']}  kód {row['kod']}  "
            f"počet {row['pocet']}  hodnota {display(row['hodnota'])} Kč  lhůta {report['lhuta']['den']}"
            for report in vat.get("souhrnnaHlaseni", []) for row in report["radky"]]


def assumption_notices(vat, prefix=""):
    """Predpoklady o dodavateli, miste plneni a pravni forme pro kontrolu uplnosti."""
    return [dict(id="dph." + ("dodavatel" if field.endswith(".dodavatel") else "mistoPlneni"), druh="predpoklad",
                 pole=prefix + field, zprava=entry["predpoklad"]) for _, field, entry in assumed(vat)] + [
        dict(id="dph.pravnickaOsoba", druh="predpoklad", pole=prefix + "dph.pravnickaOsoba", zprava=report["predpoklad"])
        for report in [r for r in vat.get("kontrolniHlaseni", []) if "predpoklad" in r][:1]] + [
        dict(id="dph.splatnost", druh="predpoklad", pole=f"{prefix}dph.nakupy.{name}.splatnost",
             zprava="Nákup počítáme jako včas zaplacený. Doplňte zaplaceno, nebo splatnost. Dlužník odpočet po lhůtě vrací.")
        for name in vat.get("neuhrazeneNakupy", {}).get("bezSplatnosti", [])]


def checked(data, purpose, notes, skipped=()):
    import review
    if purpose not in ("auto", "dph"):
        raise ValueError("Samostatná evidence DPH se ověřuje bez výběru účelu.")
    result = calculate(data)
    items = [dict(rok=data["rok"], nazev=v["nazev"], oddil=i, uplne=True, srovnatelne=True,
                  hodnota=v["penize"]["tok"]) for i, v in enumerate(result["varianty"])]
    notices = [dict(n, rok=data["rok"], nazev=v["nazev"], index=i)
               for i, v in enumerate(result["varianty"]) for n in assumption_notices(v)]
    control = dict(ucel="dph", uplne=True, srovnatelne=True, polozky=items, upozorneni=notices)
    review.annotate(control, notes, skipped)
    return dict(result, druh="dph", kontrola=control)
