"""Prikazy nad zdrojovymi dokumenty. Zadny prikaz nemeni vstupni soubory."""

from decimal import Decimal
from pathlib import Path
import sys

import report
import years
from cli_help import CliParser
from model_cli import DPFO, model_output, money_json, run_model
from scenarios import ScenarioError, Source, compile_document, leaves


def positions(sources):
    return {key: site.position() for key, site in sources.items()}


def display(value):
    """Cisla zobrazi stejne jako v zapisu scenare, vcetne presnych haleru."""
    if value is None:
        return "—"
    if type(value) in (int, Decimal):
        return format(value, ",f" if isinstance(value, Decimal) else ",d").replace(",", " ").replace(".", ",")
    return money_json(value)


def show(document, computed, as_json):
    """Hodnoty bere primo z rozbaleneho vstupu. Prenosy mezi roky maji vlastni doklad."""
    groups = []
    root = document.options.sources({})
    if document.series:
        for section, result in zip(document.sections, computed["roky"]):
            sources = {"rok": section.site, **section.options.sources({}), **section.sources}
            groups.append({"rok": result["rok"], **section.options.as_object(), "vstup": result["vstup"],
                           "prenosy": result["prenosy"], "poznamky": result["poznamky"], "puvod": positions(sources)})
        data = {"roky": groups, "korekce": document.data.get("korekce", "formulare")}
    else:
        root["rok"] = document.site
        for section, variant in zip(document.sections, computed["vstup"]["varianty"]):
            groups.append({"nazev": section.name, "vstup": variant,
                           "puvod": positions({"nazev": section.site, **section.sources})})
        data = dict(computed["vstup"], varianty=groups)
    data["puvod"] = positions(root)
    if as_json:
        return money_json(data)

    def fields(values, sources):
        for key, value in leaves(values):
            origin = sources.get(key)
            suffix = f"  ({origin['soubor']}:{origin['radek']}:{origin['sloupec']})" if origin else ""
            shown = str(value) if key in ("rok", "odhad.pravidlaRoku") else display(value)
            yield f"  {key} = {shown}{suffix}"

    lines = list(fields({k: data[k] for k in ("rok", "korekce", "odhad") if k in data}, data["puvod"]))
    for group, section in zip(groups, document.sections):
        lines.append(f"Rok {section.name}" if document.series else section.name)
        values = {**section.options.as_object(), **group["vstup"]}
        values.pop("nazev", None)
        if values:
            lines.extend(fields(values, group["puvod"]))
        for transfer in group.get("prenosy", []):
            lines.append(f"  ↳ {transfer['pole']} z roku {transfer['puvod']} ({transfer['zdroj']})")
        lines.extend(f"  {note}" for note in group.get("poznamky", []))
    return "\n".join(lines)


def diff(document, computed, as_json):
    """Zmeny skutecnych vstupu proti rodici a rozdily spocitane Leanem za kazdou osobu."""
    variants = computed["vstup"]["varianty"]
    by_name = {v["nazev"]: dict(leaves(v)) for v in variants}
    results = iter(computed["varianty"])
    comparisons = []
    for section, variant in zip(document.sections, variants):
        people = [next(results)]
        if "spoluprace" in variant:
            people.append(next(results))
        if not section.base:
            continue
        before, after = by_name[section.base], by_name[section.name]
        changed = [{"pole": key, "pred": before.get(key), "po": after.get(key)}
                   for key in sorted(before.keys() | after.keys())
                   if key != "nazev" and before.get(key) != after.get(key)]
        amounts = [{"nazev": p["nazev"], **p["rozdilProtiZakladu"]} for p in people if "rozdilProtiZakladu" in p]
        comparisons.append({"nazev": section.name, "zaklad": section.base, "zmeny": changed, "rozdily": amounts})
    if as_json:
        return money_json(comparisons)
    lines = []
    for c in comparisons:
        lines.append(f"{c['nazev']} proti variantě {c['zaklad']}")
        for change in c["zmeny"]:
            lines.append(f"  {change['pole']}: {display(change['pred'])} → {display(change['po'])}")
        for person in c["rozdily"]:
            label = f"{person['nazev']} – " if len(c["rozdily"]) > 1 else ""
            cash = person["tokPoOdvodech"]
            detail = "čistý tok nelze porovnat" if cash is None else f"rozdíl čistého toku {report.money(cash)}"
            lines.append(f"  {label}rozdíl odvodů {report.money(person['odvody'])}, {detail}")
    return "\n".join(lines) or "Žádná odvozená varianta."


def execute(args, document):
    data = document.data
    if document.series and args.command in ("run", "diff", "report"):
        raise document.site.error("Pro tuto řadu let použijte příkaz years.")
    if not document.series and args.command == "years":
        raise document.site.error("Pro tento roční scénář použijte příkaz run.")
    if not DPFO.is_file():
        raise document.site.error("V repozitáři nejprve spusťte lake build.")
    try:
        if args.command == "run":
            return model_output(data, "--json" if args.json else None).rstrip("\n")
        if args.command == "report":
            receipt, _, parts = report.build_data(data)
            return (report.html if args.html else report.markdown)(receipt["rok"], parts).rstrip("\n")
        if document.series:
            result = years.summary(years.compute(years.read_years(data)))
        else:
            result = run_model(data, parse_float=Decimal)
    except ValueError as error:
        raise document.model_error(error) from None

    if args.command == "compile":
        return money_json(data)
    if args.command == "years":
        return money_json(result) if args.json else years.text(result)
    if args.command == "show":
        return show(document, result, args.json)
    if args.command == "diff":
        return diff(document, result, args.json)
    info = {"roky": [r["rok"] for r in data["roky"]]} if document.series else {
        "rok": data["rok"], "varianty": [s.name for s in document.sections]}
    if args.json:
        return money_json({"ok": True, **info})
    return "V pořádku. " + ("Roky " + ", ".join(map(str, info["roky"])) if document.series else
                            f"Rok {info['rok']}, počet variant {len(info['varianty'])}.")


def main():
    parser = CliParser(description="Výpočet českých daní ze scénáře v Markdownu. Vstupní soubory zůstanou beze změny.",
                       epilog="Začněte příkazem ./cz-tax diff examples/scenare/osvc.md. "
                              "Návod najdete v doc/rychly-start.md.")
    commands = parser.add_subparsers(dest="command", title="Příkazy", metavar="PŘÍKAZ", required=True)
    for name, description in [
            ("check", "Ověřit zápis a vstupy v modelu"),
            ("compile", "Vypsat ověřený JSON se zachováním základů a změn"),
            ("show", "Ukázat rozbalené vstupy a jejich původ"),
            ("diff", "Porovnat odvozené varianty s jejich základy"),
            ("run", "Spočítat roční varianty"),
            ("report", "Sestavit zprávu o ročních variantách"),
            ("years", "Spočítat řadu navazujících let")]:
        sample = "roky" if name == "years" else "osvc"
        sub = commands.add_parser(name, help=description, description=description,
                                  epilog=f"Příklad: ./cz-tax {name} examples/scenare/{sample}.md")
        sub.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
        sub.add_argument("--root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady, výchozí je adresář scénáře")
        if name == "report":
            sub.add_argument("--html", action="store_true", help="HTML místo Markdownu")
        else:
            sub.add_argument("--json", action="store_true", help="strojový výstup a chyby v JSON")
    args = parser.parse_args()
    try:
        doc = compile_document(args.file, args.root)
        print(execute(args, doc))
    except (ValueError, OSError, ArithmeticError, RecursionError, RuntimeError) as error:
        if not isinstance(error, ScenarioError):
            error = Source(args.file.name).error(str(error))
        if getattr(args, "json", False):
            print(money_json({"ok": False, "chyby": list(error.issues)}), file=sys.stderr)
        else:
            print(error, file=sys.stderr)
        sys.exit(1)
