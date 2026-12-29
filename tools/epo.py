"""Prikazy pro mistni praci s priznanim fyzickych osob."""

from itertools import groupby
from pathlib import Path

import epo_xml
from cli_names import add_cli_command, add_option
from model_cli import money_json
from presentation import numeric, signed, year_list
from private_files import OutsideError, write_private
from scenario_reader import Source
from terminal import Terminal

STYLES = {"shoda": "ok", "rozdil": "error", "odchylka": "warn", "neovereno": "warn"}


def form_periods():
    """Stejne dvojice formularu jako pri vyberu pro vypocet, seskupene pro napovedu a dokumentaci."""
    forms = epo_xml.FORMS_BY_YEAR
    for (full, short), years in groupby(sorted(forms), forms.get):
        yield year_list(list(years)), full, short


def add_command(commands):
    periods = ", ".join(f"{years} {full}/{short}" for years, full, short in form_periods())
    group = add_cli_command(commands, "epo", help="Porovnat, připravit nebo přepočítat přiznání EPO",
                            description="Práce s přiznáním v místním souboru bez odesílání.",
                            epilog=f"Podporujeme plné i zkrácené přiznání ({periods}). Návod najdete v doc/epo.md.")
    actions = group.add_subparsers(dest="operation", title="Příkazy EPO", metavar="PŘÍKAZ", required=True)
    for name, title in [("check", "Porovnat přiznání se scénářem"),
                        ("guide", "Vypsat postup vyplnění a kontrolní částky"),
                        ("export", "Připravit nový pracovní soubor XML")]:
        sub = add_cli_command(actions, name, help=title, description=title,
                              epilog="Návod, podporovaná období a omezení najdete v doc/epo.md.")
        sub.add_argument("file", type=Path, metavar="SCÉNÁŘ", help="roční scénář v Markdownu nebo JSON")
        if name == "check":
            sub.add_argument("xml", type=Path, metavar="PŘIZNÁNÍ", help="rozepsané nebo podané přiznání z EPO (XML, P7S)")
        add_option(sub, "subjekt", action="append", metavar="ID", help="jedna osoba v propojeném plánu")
        add_option(sub, "varianta", action="append", metavar="NÁZEV", help="při více variantách vyberte jednu")
        add_option(sub, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
        add_option(sub, "formular", type=str.upper, choices=tuple(epo_xml.ORDER), metavar="KÓD",
                   help=f"plné/zkrácené přiznání podle roku ({periods}). "
                        "Výchozí je formulář z načteného XML, bez něj plné přiznání.")
        add_option(sub, "out", type=Path, metavar="SOUBOR", required=name == "export",
                   help="nový soukromý soubor, existující soubor nelze přepsat")
        formats = sub.add_mutually_exclusive_group()
        formats.add_argument("--json", action="store_true", help="výsledek nebo potvrzení exportu v JSON")
        if name != "export":
            formats.add_argument("--html", action="store_true", help="samostatná stránka pro prohlížeč a tisk")
        else:
            add_option(sub, "base", type=Path, metavar="SOUBOR.xml", help="výchozí pracovní XML stejného roku")
            add_option(sub, "fu", metavar="ČÍSLO", help="číslo cílového finančního úřadu")
            sub.add_argument("--nace", metavar="KÓD", action="append", default=[],
                             help="kód činnosti, opakujte v pořadí podle návodu")
    returns = add_cli_command(actions, "recalculate", help="Přepočítat podané přiznání bez scénáře",
                              description="Z přiznání převezme zadané údaje, dopočtené řádky spočítá a porovná. "
                                          "Bez --detail nevypíše částky, jména ani názvy souborů.",
                              epilog="Návod najdete v doc/epo.md.")
    returns.add_argument("file", type=Path, nargs="*", metavar="PŘIZNÁNÍ",
                         help="soubory z EPO (XML, P7S), bez cesty jedno přiznání ze standardního vstupu")
    returns.add_argument("--detail", action="store_true", help="vypsat všechny porovnané řádky s částkami")
    returns.add_argument("--json", action="store_true", help="výsledek v JSON")
    add_option(returns, "friend", action="store_true", help="podat výsledek jako vzkaz pro kamaráda (jen v textu)")
    clean = add_cli_command(actions, "anonymize", help="Připravit XML pro přepočet pod jménem Josef Novák",
                            description="Na standardní výstup vypíše XML pro přepočet bez původních identifikátorů a příloh. "
                                        "Částky a údaje o slevách v něm zůstanou. XML nesdílejte ani nepodávejte.",
                            epilog="Příklad: ./alenka epo anonymizuj priznani.xml | ./alenka epo prepocitej")
    clean.add_argument("file", type=Path, metavar="PŘIZNÁNÍ", help="jedno přiznání z EPO (XML, P7S)")


def formatted(row, key):
    value = row[key]
    if value is None:
        return "—"
    if isinstance(value, str):
        return {"A": "Ano", "N": "Ne"}[value]
    return (numeric(value) + " " + row["jednotka"]).rstrip()


def render(data, term):
    from epo_transfer import STATES
    term = term or Terminal(150, False)
    check = "pocty" in data
    lines = [term.line(f"{data['formular']} · {data['rok']} · {data['varianta']}", "bold")]
    if "zapsano" in data:
        lines.append(term.line(f"Pracovní XML uloženo. Počet změněných polí je {data['zapsano']}.", "ok"))
    if check:
        title = "Pokryté řádky souhlasí" if data["ok"] else "Přiznání vyžaduje kontrolu"
        lines.append(term.line(title, "ok" if data["ok"] else "warn"))
        lines.append(term.line("  ·  ".join(f"{label} {data['pocty'][key]}" for key, label in STATES.items())))
    for notice in data["omezeni"] + data["poznamky"]:
        lines.append(term.pair("!", notice, "warn"))
    if check:
        headers = ["Ř.", "Položka", "Scénář", "EPO", "Rozdíl", "Stav"]
        if data["pocty"]["rozdil"] or data["pocty"]["odchylka"]:
            lines.append(term.line("Rozdíl = EPO − scénář", "dim"))
    else:
        headers = ["Ř.", "Položka", "Hodnota", "Postup"]
    for section, items in groupby(data.get("radky", []), lambda row: row["oddil"]):
        rows, notes, styles = [], [], {}
        for i, row in enumerate(items):
            cells = [row["radek"], row["nazev"], formatted(row, "scenar")]
            if check:
                cells.extend([formatted(row, "epo"), signed(row["rozdil"]), STATES[row["stav"]]])
                styles[i, 5] = STYLES[row["stav"]]
                if row["stav"] != "shoda":
                    notes.append(term.pair("ř. " + row["radek"],
                                           " · ".join(filter(None, (row["duvod"], row["puvod"], row["xml"])))))
            else:
                cells.append(row["akce"])
                if row["puvod"]:
                    notes.append(term.pair("ř. " + row["radek"], row["puvod"], "dim"))
            rows.append(cells)
        # Pri shode staci v uzkem terminalu jeden sloupec s castkou.
        compact = (0, 1, 2, 5) if check and not notes else ()
        table = term.table(headers, rows, right=(2, 3, 4) if check else (2,), compact=compact, styles=styles)
        lines.extend(["", term.line(section, "accent"), table])
        lines.extend(dict.fromkeys(notes))
    lines += ["", term.line("Ruční kontrola", "bold")]
    lines.extend(term.pair("·", item) for item in data["rucne"])
    return "\n".join(lines)


def execute(args, term, notify):
    if args.operation == "anonymize":
        from epo_recalculation import anonymize
        try:
            return anonymize(epo_xml.read(args.file)), 0
        except ValueError as error:
            # I nazev souboru muze obsahovat identifikator poplatnika.
            raise OutsideError(str(error)) from None
    if args.operation == "recalculate":
        import epo_recalculation
        return epo_recalculation.execute(args, term, notify)
    import epo_transfer
    from epo_fields import from_scenario
    notify("Načítám přiznání")
    source = args.xml if args.operation == "check" else getattr(args, "base", None)
    try:
        base = epo_xml.read(source) if source else None
        if base is not None and args.formular and base.tag != args.formular:
            raise ValueError("Formulář v XML neodpovídá volbě --formular.")
    except ValueError as error:
        raise Source(source.name).error(str(error)) from None
    form = base.tag if base is not None else args.formular
    year = int(base.find("VetaD").get("rok")) if base is not None else None
    notify("Počítám vybranou variantu")
    if len(args.varianta or []) > 1 or len(args.subjekt or []) > 1:
        raise ValueError("Pro EPO vyberte právě jednu variantu a nejvýše jednu osobu.")
    plan = from_scenario(args.file, args.root, (args.varianta or [None])[0], form, year,
                         (args.subjekt or [None])[0])
    notify("Připravuji řádky přiznání")
    if args.operation == "export":
        xml, data = epo_transfer.export(plan, base, args.fu, args.nace)
        write_private(args.out, xml)
    elif args.operation == "check":
        data = epo_transfer.compare(plan, base)
    else:
        data = epo_transfer.guide(plan)
    if getattr(args, "html", False):
        import epo_html
        output = epo_html.render(data)
    else:
        output = money_json(data) if args.json else render(data, None if args.out else term)
    if args.out and args.operation != "export":
        write_private(args.out, output + "\n")
        output = money_json({"ok": data.get("ok", True)}) if args.json else "Přehled EPO uložen."
    return output, 0 if data.get("ok", True) else 1
