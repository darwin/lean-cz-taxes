"""Prikazy nad zdrojovymi dokumenty. Zadny prikaz nemeni vstupni soubory."""

from decimal import Decimal
from pathlib import Path
import sys

import completion
import doctor
import epo
import matrix_report
import review
import scenario_catalog
import scenario_init
import scenario_ledgers
import scenario_property
import scenario_vat
import scenario_views as views
import years
from cli_help import ScenarioParser
from cli_names import COMMANDS, OPTIONS, add_cli_command, add_option
from model_cli import build_receipt, model_output, money_json, require_model, run_model, verified_binary, with_quotes
from private_files import OutsideError, saved_message, write_private
from progress import Progress
from scenario_names import field_path
from scenario_reader import ScenarioError, Source, diagnostic_fields, model_path_error
from terminal import safe, terminal


def positions(sources):
    from scenarios import detailed
    return {key: site.position() for key, site in detailed(sources).items()}


def pending(document, as_json, term, handover=False):
    entries = list(document.pending(handover))
    if as_json:
        return money_json({"verzeScenare": document.version, "oddily": entries})
    for entry, section in zip(entries, document.sections):
        subjects = section.subjects or document.data.get("subjekty")
        for key in views.PENDING_GROUPS:
            for site in entry.get(key, []):
                site["pole"] = field_path(site["pole"], subjects, czech=True)
    entries = views.pending_groups(entries)
    if term:
        return views.pending(term, entries)
    lines = []
    for entry in entries:
        title = entry.get("nazev") or entry.get("prevzato", {}).get("varianta")
        lines.append(str(entry["rok"]) + (" / " + title if title else ""))
        for key, label in (("chybi", "Chybí"), ("odhady", "Odhad")):
            for site in entry[key]:
                lines.append(f"  {label} – {views.pending_label(site)} ({views.location(site, status=False)})")
        for site in entry.get("otevreneVyklady", []):
            lines.append(f"  Výklad – {views.pending_label(site)}. {site['zprava']}")
        for site in entry.get("posledniPotvrzeni", []):
            lines.append(f"  Potvrzeno – {site['pole']} ({views.location(site)})")
        if not any(entry.get(k) for k in views.PENDING_GROUPS):
            lines.append("  Bez označených odhadů a otazníků.")
    return "\n".join(lines)


def show(document, computed, as_json, term):
    """Hodnoty bere primo z rozbaleneho vstupu. Prenosy mezi roky maji vlastni doklad."""
    from scenarios import displayed_fields
    groups = []
    root = document.options.sources({})
    if document.series:
        for section, result in zip(document.sections, computed["roky"]):
            sources = {"rok": section.site, **section.options.sources({}), **section.sources}
            groups.append({"rok": result["rok"], **section.options.as_object(), "vstup": result["vstup"],
                           "prenosy": result["prenosy"], "poznamky": result["poznamky"], "puvod": positions(sources),
                           **({"prevzato": section.imported} if section.imported else {})})
        data = {"roky": groups, "korekce": document.data.get("korekce", "formulare")}
    else:
        root["rok"] = document.site
        audits = {v["nazev"]: v["broker"] for v in computed.get("varianty", []) if "broker" in v}
        for section, variant in zip(document.sections, computed["vstup"]["varianty"]):
            groups.append({"nazev": section.name, "vstup": variant,
                           "puvod": positions({"nazev": section.site, **section.sources})})
            if section.name in audits:
                groups[-1]["broker"] = audits[section.name]
            if section.table_names:
                groups[-1]["jmenaRadku"] = section.table_names
        data = dict(computed["vstup"], varianty=groups)
    data["verzeScenare"] = document.version
    data["puvod"] = positions(root)
    if document.skipped:
        data["vynechane"] = document.skipped
    if as_json:
        return money_json(data)

    if term:
        return views.show(term, data, groups, document)

    def fields(values, sources, names=None):
        for path, key, value in displayed_fields(values, sources, names):
            origin = sources.get(path)
            suffix = f"  ({views.location(origin)})" if origin else ""
            shown = str(value) if key in ("rok", "odhad.pravidlaRoku") else views.display(value)
            yield f"  {key} = {shown}{suffix}"

    lines = [f"Verze scénáře {document.version}"]
    lines.extend(fields({k: data[k] for k in ("rok", "korekce", "odhad") if k in data}, data["puvod"]))
    if document.skipped:
        lines.append("Vynechané varianty – " + ", ".join(entry["nazev"] for entry in document.skipped))
    for group, section in zip(groups, document.sections):
        lines.append(f"Rok {section.name}" if document.series else section.name)
        if section.imported:
            lines.append("  " + years.reference_label(section.imported))
        values = {**section.options.as_object(), **group["vstup"]}
        values.pop("nazev", None)
        if values:
            lines.extend(fields(values, group["puvod"], section.table_names))
        lines.extend("  " + text for text in views.broker_totals(group))
        for transfer in group.get("prenosy", []):
            lines.append(f"  ↳ {transfer['pole']} z roku {transfer['puvod']} ({transfer['zdroj']})")
        lines.extend(f"  {note}" for note in group.get("poznamky", []))
    return "\n".join(lines)


def diff(document, computed, control, args, term):
    """Zmeny skutecnych vstupu proti rodici a rozdily spocitane Leanem za kazdou osobu."""
    from scenarios import displayed_changes, input_changes
    variants = computed["vstup"]["varianty"]
    by_name = {v["nazev"]: v for v in variants}
    results = iter(enumerate(computed["varianty"]))
    seen = {}
    purpose = control["ucel"]
    field, label = review.PURPOSES[purpose]
    comparisons = []
    for section, variant in zip(document.sections, variants):
        people = [next(results)]
        if "spoluprace" in variant:
            people.append(next(results))
        seen[section.name] = people
        if not section.base:
            continue
        base = seen[section.base]
        before, after = by_name[section.base], by_name[section.name]
        changed = input_changes(before, after, skip_name=True)
        indices = [i for i, _ in base + people]
        comparable = all(control["polozky"][i]["srovnatelne"] for i in indices)
        changes = []
        if comparable:
            i, person = people[0]
            if purpose not in ("tok", "odvody"):
                value = control["polozky"][i]["hodnota"] - control["polozky"][base[0][0]]["hodnota"]
                delta = {field: value}
                if purpose == "duchodove":
                    row = "duchodove: ucast na pojisteni § 10"
                    before_status, after_status = (v["radky"].get(row) for v in (base[0][1], person))
                    if before_status != after_status:
                        delta["ucast"] = {"pred": before_status, "po": after_status}
            else:
                delta = person["rozdilProtiZakladu"]
            changes.append({"nazev": person["nazev"], **delta})
        comparisons.append({"nazev": section.name, "zaklad": section.base, "zmeny": changed, "rozdily": changes,
                            "ucel": purpose, "srovnatelne": comparable,
                            **({"vynechane": document.skipped} if document.skipped else {}),
                            "upozorneni": [n for n in control["upozorneni"] if n["index"] in indices]})
    if args.json:
        return money_json(comparisons)
    for comparison in comparisons:
        comparison["zmeny"] = list(displayed_changes(comparison["zmeny"]))
    if term:
        return views.diff(term, computed, comparisons, control, args.detail)
    from presentation import money
    lines = []
    for c in comparisons:
        lines.append(f"{c['nazev']} proti variantě {c['zaklad']}")
        for change in c["zmeny"]:
            lines.append(f"  {change['pole']}: {views.display(change['pred'])} → {views.display(change['po'])}")
        if not c["srovnatelne"]:
            lines.append("  Odvody ani čistý tok nelze porovnat." if purpose in ("odvody", "tok")
                         else f"  Nelze porovnat ({label}).")
            continue
        delta = c["rozdily"][0]
        if purpose not in ("tok", "odvody"):
            lines.append(f"  {label}, rozdíl {money(delta[field])}")
            if "ucast" in delta:
                lines.append(f"  účast na pojištění {delta['ucast']['pred'] or '—'} → {delta['ucast']['po'] or '—'}")
        else:
            cash = delta["tokPoOdvodech"]
            detail = "čistý tok nelze porovnat" if cash is None else f"rozdíl čistého toku {money(cash)}"
            lines.append(f"  rozdíl odvodů {money(delta['odvody'])}, {detail}")
    return review.with_warnings("\n".join(lines) or "Žádná odvozená varianta.", control)


def incomplete_error(control, document, file):
    """U Markdownu ukazeme oddil varianty, u hotoveho JSON zname jen soubor a pole."""
    issues = []
    for n in control["upozorneni"]:
        if n["druh"] != "predpoklad":
            section = control["polozky"][n["index"]]["oddil"]
            site = document.sections[section].site if document else Source(file.name)
            issues.append({**site.position(), **n, "zprava": f"{n['rok']} / {n['nazev']}: {n['zprava']}"})
    return ScenarioError(*issues)


def vat_scenarios(data, args):
    from presentation import display
    from legal_form import text
    calculated = scenario_vat.calculate(data, args.formy)
    result = calculated["varianty"]
    if args.json:
        return money_json({"rok": data["rok"], "varianty": result})
    lines = []
    for vat in result:
        name = vat["nazev"]
        state, cash = vat["konecRoku"], vat["penize"]
        end = f" do {state['platceDo']}" if "platceDo" in state else ""
        start = f"plátcovství od {state['platceOd']}{end}" if state["platceOd"] else "plátcovství nevzniká"
        lines += [name, f"Obrat {display(state['obrat'])} Kč, {start}",
                  f"Fakturace {display(cash['fakturace'])} Kč, inkaso {display(cash['inkaso'])} Kč, tok {display(cash['tok'])} Kč",
                  *scenario_vat.status_lines(vat)]
        for period in vat["priznani"]:
            lines.append(f"{period['od']} až {period['do']}  výstup {display(period['vystup'])} Kč  "
                         f"odpočet {display(period['odpocet'])} Kč  daň {display(period['vlastniDan'])} Kč  "
                         f"nadměrný odpočet {display(period['nadmernyOdpocet'])} Kč  lhůta {period['lhuta']['den']}" +
                         ("  identifikovaná osoba" if "podava" in period else ""))
            forms = {int(k): row for k, row in period["radky"].items() if isinstance(row, dict)}
            for number, row in sorted(forms.items()):
                if "doklady" not in row:
                    lines.append(f"  ř. {number}  {scenario_vat.reduced_row(number, row)}")
                for entry in row.get("doklady", []):
                    amounts = (f"hodnota {display(entry['zaklad'])} Kč" if "hodnota" in row else
                               f"základ {display(entry['zaklad'])} Kč  DPH {display(entry['dan'])} Kč" +
                               ("  krácený odpočet" if entry.get("kraceny") else ""))
                    lines.append(f"  ř. {number}  {entry['id']}  {entry['druh']}  {amounts}")
        if args.formy:
            lines.append(text(vat["srovnani"]))
        lines.append("")
    return "\n".join(lines).rstrip()


def execute(args, document, term, notify):
    data = document.data
    require_model()
    ledger = scenario_ledgers.standalone(data)
    if ledger and args.command not in (ledger, "check", "show", "compile", "years"):
        raise document.site.error(f"Pro výpočet samostatné evidence použijte příkaz {ledger}.")
    if args.command == "report" and args.share:
        from shared_report import generate
        notify("Připravuji výběr ke sdílení")
        return generate(document, args)
    if args.command == "kontrakty":
        from contracts import inspect
        return inspect(document, args)
    if args.command == "dukaz":
        import certificate
        return certificate.execute(args, document, notify)
    if args.command == "vyklady" or getattr(args, "vyklady", False):
        from interpretations import execute as compare_views
        notify("Porovnávám výklady")
        try:
            return compare_views(args, document)
        except ValueError as error:
            if model_path_error(error):
                raise document.model_error(error) from None
            raise
    if args.command == "prehled" and not document.series:
        import health_report
        try:
            return health_report.execute(args, document, term)
        except ValueError as error:
            raise document.model_error(error) from None
    if document.linked:
        if args.command == "nemovitosti":
            raise document.site.error("Propojený plán nemovitosti nepočítá, evidence patří do vlastního scénáře.")
        from linked import execute as execute_linked
        return execute_linked(args, document, notify, term)
    if getattr(args, "subjekt", []) or getattr(args, "ucel", "") in review.LINKED_PURPOSES:
        raise document.site.error("Výběr subjektu a tento účel vyžadují propojený plán.")
    if document.series and args.command in ("run", "diff", "report", "dph", "nemovitosti", "prehled"):
        raise document.site.error("Pro tuto řadu let použijte příkaz roky.")
    if not document.series and args.command == "years":
        command = ledger or "spocitej"
        raise document.site.error(f"Pro tento roční scénář použijte příkaz {command}.")
    try:
        if args.command == "dph":
            return vat_scenarios(data, args)
        if args.command == "nemovitosti":
            result = scenario_property.calculate(data)
            return (money_json({k: result[k] for k in ("rok", "varianty")}) if args.json else scenario_property.text(result))
        if ledger:
            result = scenario_ledgers.module(ledger).checked(data, args.ucel, document.notes(), document.skipped)
            control = result["kontrola"]
        elif document.series:
            result = years.evaluate(years.read_years(data, document.notes()), args.ucel, document, notify)
            control = result["kontrola"]
        else:
            notify("Počítám varianty")
            if args.command == "report" or (args.command == "run" and not args.souhrn and (args.json or args.vety)):
                result, quotes = with_quotes(data)
            else:
                result = run_model(data, parse_float=Decimal)
            control = review.annual(result, document.purpose(args.ucel))
            review.annotate(control, document.notes(), document.skipped)
    except ValueError as error:
        raise document.model_error(error) from None

    if args.strict:
        review.require(control)
    outcome = matrix_report.Outcome(document, control) if document.matrix else None
    matrix = {"matice": outcome.json()} if outcome else {}
    if args.command == "compile":
        return document.export(args.czech_names)
    if args.command == "show":
        return show(document, result, args.json, term)
    if args.command == "run":
        if args.souhrn:
            from scenario_summary import annual
            return money_json(dict(annual(result, control, document), **matrix))
        if args.json:
            return money_json(dict(build_receipt(result, quotes, document.notes()), kontrola=control, **matrix))
        surveys = document.survey_names()
        if outcome:
            output = matrix_report.annual(term, outcome, result, control, args.detail)
            if args.detail:
                output += "\n\n" + ("\n\n".join(views.breakdown(term, result, control, True)) if term else model_output(data).rstrip("\n"))
        elif term:
            output = views.run(term, result, control, args.detail, surveys)
        else:
            output = review.present(model_output(data).rstrip("\n"), control)
            output += "\nDostupné průzkumy (--pruzkum) · " + ", ".join(surveys) if surveys else ""
        if args.vety:
            import proofs
            output += proofs.appendix(build_receipt(result, quotes, document.notes()), term=term)
        return output
    if args.command == "report":
        import report
        receipt, _, parts = report.build_data(result, quotes, control, notify, document.notes(), outcome)
        return report.render(receipt, parts, args.html, outcome).rstrip("\n")
    if args.command == "years":
        if term:
            return views.series(term, result, args.detail)
        return money_json(result) if args.json else review.present(years.text(result), control)
    if args.command == "diff":
        return diff(document, result, control, args, term)
    info = {"roky": [r["rok"] for r in data["roky"]]} if document.series else {
        "rok": data["rok"], "varianty": [s.name for s in document.sections]}
    if surveys := document.survey_names():
        info["pruzkumy"] = surveys
    if args.json:
        return money_json({"ok": True, "verzeScenare": document.version, **info, "kontrola": control, **matrix})
    if outcome:
        return matrix_report.check(term, outcome, data["rok"], control)
    if term:
        return views.check(term, info, control)
    prefix = "V pořádku. " if control["srovnatelne"] else "Vstup lze spočítat jen v omezeném rozsahu. "
    summary = "Roky " + ", ".join(map(str, info["roky"])) if document.series else (
        f"Rok {info['rok']}, počet variant {len(info['varianty'])}.")
    if surveys:
        summary += " Dostupné průzkumy (--pruzkum) · " + ", ".join(surveys)
    return review.with_warnings(prefix + summary, control)


def selection(parser, allow_ready=True, linked=False, parents=False):
    group = parser.add_mutually_exclusive_group()
    add_option(group, "varianta", metavar="NÁZEV", action="append", default=[],
               help="jen pojmenovaná roční varianta, lze opakovat" + (". Přidá i její přímý základ" if parents else ""))
    if allow_ready:
        description = "přeskočit roční varianty s otazníkem"
        if linked:
            description += " a mimo porovnání výkladů také varianty s nepotvrzenými celými Kč pro zápočet"
        add_option(group, "ready", action="store_true", help=description)
    if linked:
        add_option(group, "pruzkum", metavar="NÁZEV", help="všechny kombinace jednoho průzkumu")
        subject_option(parser)


def subject_option(parser):
    add_option(parser, "subjekt", action="append", default=[], metavar="ID",
               help="zobrazení a kontrola účelu pro zvolené ID, lze opakovat")


def view_options(parser, standalone=False):
    if not standalone:
        add_option(parser, "vyklady", action="store_true", help="porovnat výklady derivátů nebo zápočtu")
    add_option(parser, "obe_korekce", action="store_true",
               help="porovnat výklady s korekcemi podle formulářů i bez nich")


def command_parser():
    parser = ScenarioParser(
        prog="berne",
        description="Ze scénáře v Markdownu spočítáte české daně a pojistné. Vstupní soubory zůstanou beze změny.",
        epilog="Začněte příkazem ./berne porovnej examples/scenare/osvc.md. Návod najdete v doc/rychly-start.md.")
    parser.add_argument("--version", nargs=0, action=doctor.Version, help="verze, revize zdrojů a otisk sestaveného modelu")
    commands = parser.add_subparsers(dest="command", title="Příkazy", metavar="PŘÍKAZ")
    vat = add_cli_command(commands, "dph", help="Vyčíslit DPH z dokladů a porovnat inkaso",
                          epilog="Příklad: ./berne dph examples/scenare/dph.md --formy")
    vat.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    add_option(vat, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    add_option(vat, "formy", action="store_true", help="porovnat OSVČ a s.r.o. ze stejné evidence")
    vat.add_argument("--json", action="store_true", help="strojový výstup a chyby")
    add_option(vat, "subjekt", action="append", default=[], metavar="ID", help="plátce v propojeném plánu")
    selection(vat)
    homes = add_cli_command(commands, "nemovitosti", help="Spočítat daň z nemovitých věcí a řádky přiznání",
                            epilog="Příklad: ./berne nemovitosti examples/scenare/nemovitosti.md")
    homes.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    add_option(homes, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    homes.add_argument("--json", action="store_true", help="strojový výstup a chyby")
    selection(homes)
    health = add_cli_command(commands, "prehled", help="Vypsat řádky přehledu pro zdravotní pojišťovnu",
                             description="Řádky přehledu OSVČ pro zdravotní pojišťovnu z roční varianty. Nic neodesílá.",
                             epilog="Příklad: ./berne prehled examples/scenare/osvc.md")
    health.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    add_option(health, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    add_option(health, "subjekt", action="append", default=[], metavar="ID", help="jen osoba v propojeném plánu, lze opakovat")
    health.add_argument("--json", action="store_true", help="strojový výstup a chyby")
    selection(health)
    scenario_init.add_command(commands)
    scenario_catalog.add_command(commands)
    epo.add_command(commands)
    for name, description in [
            ("pending", "Vypsat otazníky, odhady a u ročních variant také otevřené volby výkladu"),
            ("check", "Ověřit zápis a vstupy v modelu"),
            ("compile", "Vypsat ověřený JSON se zachováním základů a změn"),
            ("show", "Ukázat verzi scénáře, rozbalené vstupy a jejich původ"),
            ("diff", "Porovnat odvozené varianty s jejich základy"),
            ("run", "Spočítat roční varianty"),
            ("vyklady", "Porovnat výklady derivátů nebo zahraničního zápočtu ze stejných podkladů"),
            ("report", "Sestavit zprávu o ročních variantách"),
            ("years", "Spočítat řadu navazujících let")]:
        sample = {"years": "roky", "vyklady": "vyklady"}.get(name, "osvc")
        options = " --ucel dan --obe-korekce" if name == "vyklady" else ""
        sub = add_cli_command(commands, name, help=description, description=description,
                              epilog=f"Příklad: ./berne {COMMANDS[name][0]} examples/scenare/{sample}.md{options}")
        sub.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
        add_option(sub, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady, výchozí je adresář scénáře")
        if name in ("run", "diff", "years", "vyklady"):
            sub.add_argument("--detail", action="store_true", help="v terminálu doplnit podrobný rozpis")
        if name == "run":
            add_option(sub, "souhrn", action="store_true", help="s --json vrátit částky a kontrolu bez úplného dokladu")
        if name == "compile":
            add_option(sub, "czech_names", action="store_true",
                       help="vypsat české názvy polí a voleb, bez této volby zachovat JSON pro dosavadní skripty")
        if name == "pending":
            add_option(sub, "predani", action="store_true", help="přidat poslední výslovně potvrzená pole každého oddílu")
        if name in ("run", "vyklady"):
            add_option(sub, "vety", action="store_true", help="přidat věty k pravidlům do textového výstupu")
        if name != "years":
            selection(sub, name != "pending", linked=name != "pending", parents=name == "diff")
        else:
            subject_option(sub)
        if name != "pending":
            review.add_options(sub, linked=name != "vyklady")
        if name in ("vyklady", "report", "diff"):
            view_options(sub, name == "vyklady")
        if name == "report":
            sub.add_argument("--html", action="store_true", help="HTML místo Markdownu")
            add_option(sub, "share", action="store_true",
                       help="jen výsledek pro jednu nebo dvě volby --varianta, v propojeném plánu pro jeden --subjekt. "
                            "Obsahuje částky a názvy vybraných variant.")
            add_option(sub, "out", type=Path, metavar="SOUBOR", help="nová soukromá zpráva bez přepsání")
        else:
            sub.add_argument("--json", action="store_true", help="strojový výstup a chyby v JSON")
    inspect = add_cli_command(commands, "kontrakty", help="Ověřit průběh opcí a futures a hotovost na účtech",
                              description="Kontrola kontraktů a zůstatků podle účtu a měny. "
                                          "Přítomnost zůstatků vyžádáte přes investicniVypis.overitHotovost = ano.")
    inspect.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    add_option(inspect, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    selection(inspect, allow_ready=False)
    subject_option(inspect)
    add_option(inspect, "strict", action="store_true",
               help="odmítnout vynechané kontrakty, nesoulad se zadanými zůstatky i neposouzené pohyby")
    inspect.add_argument("--json", action="store_true", help="pohyby podle ID včetně původu polí")
    proof = add_cli_command(commands, "dukaz", help="Ověřit výsledky ročních variant jádrem Leanu",
                            description="Ke každé roční variantě sestaví větu o jejím výsledku a nechá ji ověřit jádrem Leanu.",
                            epilog="Příklad: ./berne dukaz examples/scenare/osvc.md")
    proof.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    add_option(proof, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    add_option(proof, "out", type=Path, metavar="SOUBOR.lean", help="uložit ověřený důkaz do nového soukromého souboru")
    proof.add_argument("--json", action="store_true", help="strojový výstup a chyby")
    selection(proof)
    group = commands.add_parser("snimek", help="Vytvořit nebo porovnat snímky (snapshot, compare)",
                                epilog="Anglicky použijte přímo berne snapshot nebo berne compare.")
    actions = group.add_subparsers(title="Snímky výpočtu", metavar="PŘÍKAZ", required=True)
    snapshot = actions.add_parser("vytvor", help="Uložit soukromý snímek vstupu, dokladů a verze modelu",
                                  epilog="Příklad: ./berne snimek vytvor examples/scenare/osvc.md --vystup ~/plan.json")
    snapshot.add_argument("file", type=Path, metavar="SCÉNÁŘ", help="Markdown nebo vstupní JSON, roční i víceletý")
    add_option(snapshot, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    add_option(snapshot, "out", type=Path, metavar="SNÍMEK.json", help="nový soukromý soubor, jinak standardní výstup")
    snapshot.add_argument("--json", action="store_true", help="strojové potvrzení a chyby")
    selection(snapshot, linked=True)
    view_options(snapshot)
    review.add_options(snapshot, linked=True)
    compare = actions.add_parser("porovnej", help="Přepočítat uložené zadání nebo porovnat dva snímky",
                                 epilog="Příklad: ./berne snimek porovnej ~/plan.json")
    compare.add_argument("file", type=Path, metavar="SNÍMEK.json", help="výchozí snímek")
    compare.add_argument("other", type=Path, nargs="?", metavar="NOVÝ.json", help="další snímek místo přepočtu")
    compare.add_argument("--detail", action="store_true", help="v terminálu vypsat i jednotlivé změny")
    compare.add_argument("--json", action="store_true", help="strojový výstup a chyby")
    # Puvodni jednoslovne prikazy sdileji i napovedu a volby se stejnou vetvi snimku.
    for alias, child in (("snapshot", snapshot), ("compare", compare)):
        child.set_defaults(command=alias)
        commands.choices[alias] = child
    add_cli_command(commands, "build", help="Sestavit model a ověřit věty v Leanu")
    diagnostics = add_cli_command(commands, "doctor", help="Ověřit místní instalaci a zkušební výpočet")
    diagnostics.add_argument("--json", action="store_true", help="kontroly v JSON")
    shell = add_cli_command(commands, "completion", help="Vypsat skript pro doplňování příkazů v shellu")
    shell.add_argument("shell", choices=completion.SHELLS, help="shell, ve kterém příkaz používáte")
    return parser, commands.choices


def next_command(args, document, command=None):
    """V napovede zachovame vyber, ucel i bezpecne uvozovky pro cestu."""
    from shlex import join
    if not command:
        command = "years" if document.series else scenario_ledgers.standalone(document.data) or "run"
    parts = [sys.argv[0], COMMANDS[command][0]]
    for key in ("root", "varianta", "subjekt", "pruzkum", "ready", "ucel", "strict"):
        if command == "years" and key in ("pruzkum", "ready", "varianta"):
            continue
        if command in scenario_ledgers.TABLES and key in ("pruzkum", "ucel", "strict"):
            continue
        value = getattr(args, key, None)
        if not value or (key == "ucel" and value == "auto"):
            continue
        for item in value if isinstance(value, list) else [value]:
            parts.append(OPTIONS[key][0])
            if item is not True:
                if str(item).startswith("-"):
                    parts[-1] += "=" + str(item)
                else:
                    parts.append(str(item))
    if str(args.file).startswith("-"):
        parts.append("--")
    return join([*parts, str(args.file)])


def main():
    verified_binary.cache_clear()
    parser, commands = command_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_start()
        return
    if getattr(args, "souhrn", False) and (not args.json or args.detail or args.vety):
        commands["run"].error("Pro --souhrn použijte --json bez --detail a --vety.")
    if getattr(args, "obe_korekce", False) and args.command != "vyklady" and not args.vyklady:
        commands[args.command].error("Pro --obe-korekce zadejte také --vyklady.")
    if getattr(args, "share", False):
        if not 1 <= len(args.varianta) <= 2 or len(set(args.varianta)) != len(args.varianta):
            commands["report"].error("Pro --ke-sdileni vyberte jednu nebo dvě různé varianty pomocí --varianta.")
        if args.vyklady:
            commands["report"].error("Pro --ke-sdileni uložte výklad ve scénáři a vynechte --vyklady.")
    if args.command == "build":
        try:
            from build_model import build
            sys.exit(build())
        except KeyboardInterrupt:
            sys.exit(130)
        except (OSError, ValueError) as error:
            commands["build"].error(f"Nelze spustit Lake nebo ověřit sestavení. Viz doc/rychly-start.md. {error}")
    if args.command == "katalog":
        try:
            print(scenario_catalog.output(args))
        except (ValueError, OSError) as error:
            commands["katalog"].error(str(error))
        return
    if args.command == "completion":
        print(completion.script(args.shell, parser, commands))
        return
    machine = (getattr(args, "json", False) or args.command == "compile" or
               (args.command == "epo" and getattr(args, "html", False)) or
               (args.command == "snapshot" and not args.out))
    plain = machine or getattr(args, "plain", False)
    no_color = getattr(args, "no_color", False)
    term = terminal(sys.stdout, plain=plain, no_color=no_color)
    errors = terminal(sys.stderr, plain=plain, no_color=no_color)
    if args.command == "init":
        sys.exit(scenario_init.run(args, term, errors))
    if args.command == "doctor":
        sys.exit(doctor.run(args.json, term))
    doc = None
    status = 0
    try:
        with Progress(None if getattr(args, "no_progress", False) else errors) as notify:
            if args.command == "epo":
                output, status = epo.execute(args, term, notify)
            elif args.command == "compare":
                from snapshots import execute_compare
                output = execute_compare(args, term, notify)
            elif args.command == "snapshot":
                from snapshots import execute_snapshot, read_input
                data, files, doc = read_input(args.file, args.root, args.varianta, args.ready, args.pruzkum, args.vyklady)
                output = execute_snapshot(args, data, files, doc, term, notify)
            else:
                from scenarios import compile_document
                listing = args.command == "pending"
                doc = compile_document(args.file, args.root, names=getattr(args, "varianta", []),
                                       ready=getattr(args, "ready", False), pending=listing, parents=args.command == "diff",
                                       survey=getattr(args, "pruzkum", None),
                                       views=args.command == "vyklady" or getattr(args, "vyklady", False))
                output = pending(doc, args.json, term, args.predani) if listing else execute(args, doc, term, notify)
        if args.command == "report" and args.out:
            write_private(args.out, output + "\n")
            output = safe(f"Zpráva uložena do {args.out}.")
        if getattr(args, "out", None) and not getattr(args, "json", False):
            output = saved_message(output, args.out, term)
        if args.command == "check" and not args.json:
            output += "\n" + (term.line(review.CHECK_SCOPE, "dim") if term else review.CHECK_SCOPE)
        if term and args.command == "check":
            output += "\n" + term.pair("Výpočet", next_command(args, doc), "dim", "accent")
        if term and args.command == "pending":
            output += "\n\n" + term.line("Úplnost pro vybranou otázku ověří příkaz over s volbou --ucel.", "dim")
        print(output)
        if status:
            sys.exit(status)
    except KeyboardInterrupt:
        sys.exit(130)
    except BrokenPipeError:
        raise
    except (ValueError, OSError, ArithmeticError, RecursionError, RuntimeError) as error:
        control = error.control if isinstance(error, review.Incomplete) else None
        if control is not None:
            error = incomplete_error(control, doc, args.file)
        elif isinstance(error, OutsideError):
            error = ScenarioError({"druh": error.kind, "zprava": str(error)})
        elif not isinstance(error, ScenarioError):
            site = doc.site if doc else Source(args.file.name)
            error = site.error(str(error).removeprefix("chyba: "))
        if getattr(args, "json", False):
            failure = {"ok": False, "chyby": list(error.issues)}
            if control is not None:
                failure["kontrola"] = diagnostic_fields(control)
            print(money_json(failure), file=sys.stderr)
        else:
            print(views.diagnostic(errors, error, control) if errors else error, file=sys.stderr)
            if errors and args.command in ("run", "diff", "check", "years", "report"):
                message = error.issues[0]["zprava"]
                target = next((name for name in ("years", "run", "dph", "nemovitosti", "vyklady")
                               if f"příkaz {COMMANDS[name][0]}" in message or
                               f"použijte {COMMANDS[name][0]}" in message.lower()), None)
                if target and target != args.command:
                    print(errors.line(next_command(args, doc, target), "accent"), file=sys.stderr)
        sys.exit(1)
