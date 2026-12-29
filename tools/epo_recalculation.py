"""Prepocet podaneho priznani bez scenare. Vystup bez --detail nema castky, jmena ani nazvy souboru."""

from decimal import Decimal

import epo_xml
from doctor import version_info, version_text
from epo import STYLES, formatted
from epo_fields import project
from epo_inputs import EXEMPTIONS, UNSUPPORTED, Inputs
from epo_transfer import STATES, compare, unmapped
from model_cli import money_json, run_model, verified_model
from presentation import signed
from progress import track
from terminal import Terminal

RESULTS = {"sedi": ("Sedí", "ok"), "nesedi": ("Nesedí", "error"), "neuplne": ("Neúplné", "warn"),
           "nelze": ("Nelze přepočítat", "error")}
# Osobni udaje, prilohy a rozpisy, ktere overi az navazujici radek. Prilohy 3 a 4 se promitnou do radku 60 a 74a.
QUIET = {"Veta" + code for code in "A C E F G H I J L M U W X Y Z b d e UA UB UC UD UE T1 T2 T3 T4 T5 T6".split()}
# Radky bez vlivu na vypocet, mezisoucty a pole, o kterych mluvi jine hlaseni.
QUIET |= {"Veta" + name for name in """
    D.kod_popl D.prop_zahr D.kc_csprij D.da_slezap D.kc_pzdp D.kc_zjidp D.kc_rozdil_dp D.kc_pzzt D.kc_zjizt D.kc_rozdil_zt
    O.kc_prij6zahr O.celk_sl4 O.celk_sl5 S.m_dalsi T.kc_cisobr T.kc_odpcelk T.kc_odpnem T.celk_pr_prij7 T.celk_pr_vyd7
    V.kc_par9_nem V.kc_rezerv_k V.kc_rezerv_z V.kc_prij10 V.kc_vyd10 V.kc_zd10p V.uhrn_prijmy10 V.uhrn_vydaje10 V.uhrn_rozdil10
""".split()} | {"Veta" + name for name in (*UNSUPPORTED, *(after for after, _ in EXEMPTIONS))}


def scale(row):
    """Hruba velikost odlisi zaokrouhleni od skutecneho rozdilu a castku z priznani neprozradi."""
    if row["stav"] == "neovereno":
        return "v přiznání chybí"
    if row["jednotka"] != "Kč":
        return "jiný počet měsíců"
    size = abs(row["rozdil"])
    return "méně než 1 Kč" if size < 1 else "do 10 Kč" if size <= 10 else "víc než 10 Kč"


def public(row, detail):
    """Hodnoty z priznani vypiseme jen na vyzadani."""
    data = {key: row[key] for key in ("radek", "nazev", "xml", "stav")}
    if not detail:
        return dict(data, velikost=scale(row))
    return dict(data, alenka=row["scenar"], priznani=row["epo"], rozdil=row["rozdil"], jednotka=row["jednotka"], duvod=row["duvod"])


def recalculate(form, detail=False):
    inputs = Inputs(form)
    try:
        output = run_model({"rok": inputs.year, "varianty": [inputs.data]}, "--epo", parse_float=Decimal)
    except ValueError as error:
        # Hlaseni modelu muze opakovat hodnoty z priznani.
        message = str(error).removeprefix("chyba: ") if detail else "Model převzaté údaje odmítl. Důvod ukáže --detail."
        raise ValueError(message) from None
    result, = output["vysledky"]
    plan = project(form.tag, inputs.year, output["vstup"]["varianty"][0], result, {})
    known = QUIET | inputs.copied | inputs.skipped
    unknown = {name for name in unmapped(form, plan.fields) if not {name, name.split(".")[0]} & known}
    limits = inputs.limits + [f"Pole {name} Alenka nezná." for name in sorted(unknown)]
    if result["predepsana"] != result["celkem"]:
        inputs.skip("D.kc_zbyvpred")
        limits.append("Takto nízkou daň § 38b nepředepisuje. Doplatek proto neporovnáváme.")
    plan.fields = [f for f in plan.fields if not {f.tag, f"{f.tag}.{f.attr}"} & inputs.skipped]
    rows = []
    for row in compare(plan, form)["radky"]:
        # Nevyplneny radek s nulou neni rozdil. Shoda prevzateho udaje nic neoveruje, jeho zmenu ale ukazeme.
        empty = row["epo"] is None and not row["scenar"]
        if not empty and (row["stav"] != "shoda" or row["xml"] not in inputs.copied):
            rows.append(row)
    wrong = [row for row in rows if row["stav"] != "shoda"]
    limits += inputs.hints * bool(wrong)
    if limits or not rows or (wrong and all(row["stav"] == "neovereno" for row in wrong)):
        status = "neuplne"
    else:
        status = "nesedi" if wrong else "sedi"
    return {"vysledek": status, "souhlasi": len(rows) - len(wrong), "dopoctenych": len(rows), "omezeni": limits,
            "radky": [public(row, detail) for row in (rows if detail else wrong)]}


def content(form):
    """Stejne priznani mivame v XML i v potvrzeni. Lisit se smi jen udaje o osobe a prilohy."""
    return [(item.tag, sorted(item.attrib.items())) for item in form if item.tag not in ("VetaP", "VetaB", "Prilohy")]


def evaluate(paths, detail, notify):
    """Necitelny soubor ostatni nezastavi. Bez nazvu souboru odkazuje vysledek na jejich poradi v prikazu."""
    found = []
    for number, path in enumerate(track(paths, "Přepočítávám přiznání", notify), 1):
        data, record = None, {"soubory": [number]}
        try:
            form = epo_xml.read(path)
            data = content(form)
            if same := next((old for seen, old in found if seen == data), None):
                same["soubory"].append(number)
                continue
            record.update(formular=form.tag, rok=int(form.find("VetaD").get("rok")))
            record.update(recalculate(form, detail))
        except ValueError as error:
            record.update(vysledek="nelze", duvod=str(error))
        found.append((data, record))
    return [record for _, record in found]


def listed(numbers, names):
    """Poradi souboru v prikazu, s --detail i jejich nazvy."""
    files = [f"{number} ({names[number - 1]})" if names else str(number) for number in numbers]
    return ("soubory " if len(files) > 1 else "soubor ") + ", ".join(files)


def summary(returns, names, term):
    """U cele slozky priznani je na konci hned videt, ktere soubory otevrit."""
    matched = sum(record["vysledek"] == "sedi" for record in returns)
    lines = [term.pair("Souhrn", f"Sedí {matched} z {len(returns)} přiznání.")]
    for result, (label, style) in RESULTS.items():
        numbers = sorted(number for record in returns if record["vysledek"] == result for number in record["soubory"])
        if numbers and result != "sedi":
            lines.append(term.pair(label, listed(numbers, names), style))
    return [*lines, ""]


def render(data, detail, term, names=None):
    term = term or Terminal(150, False)
    returns, lines = data["priznani"], []
    several = sum(len(record["soubory"]) for record in returns) > 1
    for record in returns:
        files = listed(record["soubory"], names)
        title = f"Přiznání za rok {record['rok']} ({record['formular']})" if "rok" in record else files[0].upper() + files[1:]
        lines.append(term.line(title + f" · {files}" * (several and "rok" in record), "bold"))
        label, style = RESULTS[record["vysledek"]]
        if record["vysledek"] == "nelze":
            lines += [term.pair(label, record["duvod"], style), ""]
            continue
        lines.append(term.pair(label, f"Souhlasí {record['souhlasi']} z {record['dopoctenych']} dopočtených hodnot.", style))
        lines.extend(term.pair("!", text, "warn") for text in record["omezeni"])
        rows = record["radky"]
        if detail:
            headers = ["Ř.", "Položka", "Alenka", "Přiznání", "Rozdíl", "Stav"]
            cells = [[row["radek"], row["nazev"], formatted(row, "alenka"), formatted(row, "priznani"), signed(row["rozdil"]),
                      STATES[row["stav"]]] for row in rows]
            styles = {(i, 5): STYLES[row["stav"]] for i, row in enumerate(rows)}
            lines += [term.line("Rozdíl = přiznání − Alenka", "dim"), term.table(headers, cells, right=(2, 3, 4), styles=styles)]
        elif rows:
            lines.append(term.table(["Ř.", "Položka", "Rozdíl"], [[row["radek"], row["nazev"], row["velikost"]] for row in rows]))
            lines.append(term.line("Začněte prvním řádkem, další na něj mohou navazovat.", "dim"))
        lines.append("")
    if len(returns) > 1:
        lines += summary(returns, names, term)
    note = ("Výpis obsahuje částky z přiznání, nikomu ho neposílejte." if detail else
            f"Výpis neobsahuje částky, jména ani názvy souborů. Částky{' a názvy' * several} ukáže --detail.")
    return "\n".join([*lines, term.line(note), term.line(version_text(data["verze"]), "dim")])


def execute(args, term, notify):
    # Chybejici sestaveni zastavi cely prikaz, neni to vada zadneho z priznani.
    version = version_info(*verified_model())
    returns = evaluate(args.file, args.detail, notify)
    data = {"ok": all(record["vysledek"] == "sedi" for record in returns), "verze": version, "priznani": returns}
    names = [path.name for path in args.file] if args.detail else None
    return money_json(data) if args.json else render(data, args.detail, term, names), 0 if data["ok"] else 1
