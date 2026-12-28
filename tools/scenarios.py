"""Preklad z Markdownu na puvodni JSON. Vypocet, odvozeni variant i prenosy zustavaji v modelu a years.py."""

from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import re

from cli_help import ChoiceError, closest
from model_cli import run_model
from scenario_changes import lower_changes
from scenario_csv import check_manual_row, import_csv
from scenario_document import Document
from scenario_fields import leaves
from scenario_ledgers import LABELS, ROW, lower_tables, standalone
from scenario_matrix import LOWEST, OFFER_START, Matrix, read_offer
from scenario_names import field_path, field_value, input_names
from scenario_reader import ASSIGN, REMOVE, ScenarioError, Source, read_files, read_local, reference, statement_error
from scenario_sections import Fields, Section, detailed
from scenario_values import (CHANGES, ITEMS, KEY, LABEL, PATH, QUOTED, TITLE, Change, assigned_value, route, text_value,
                             written)


YEAR = re.compile(r"rok\s+([0-9]{4})(?:\s+z\s+([0-9]{4}))?")
VARIANT = re.compile(rf"varianta\s+({TITLE})(?:\s+z\s+({TITLE})((?:\s*\+\s*{TITLE})*))?")
ADDED = re.compile(rf"\+\s*({TITLE})")
SUBJECT_KINDS = ("osoba", "domacnost", "hypoteka", "firma", "sverenskyFond", "zahranicniSubjekt")
SUBJECT = rf"({'|'.join(SUBJECT_KINDS)})\s+"
DECLARE = re.compile(rf"{SUBJECT}({KEY})\s+({LABEL})")
SURVEY = re.compile(rf"prozkoumej\s+({TITLE})\s+z\s+({TITLE})")
IMPORT = re.compile(rf"prevezmi\s+({PATH})\s+variantu\s+({LABEL})")
SURVEY_OPTIONS = {"subjekt", "cil", "seskupitPodle", "kandidati", "firmy", "minimalniPrirustek"}
YEAR_DATES = {"mesicPrehledu", "lhutaPriznani"}


def start_document(stream, version, *, selecting):
    first, included = next(stream)
    if not first.line:
        raise first.site.error("Před pouzij uveďte rok nebo roky.")
    start, header = first.site, first.line
    series = header == "roky"
    if series and selecting:
        raise start.error("Výběr variant vyžaduje roční scénář. Řada let musí zůstat souvislá.")
    if included or (not series and not re.fullmatch(r"rok\s+[0-9]{4}", header)):
        raise statement_error(start, header, "Uveďte rok 2026 nebo roky pro navazující období. Před nimi může být verze 1.",
                              ("rok", "roky", "verze"))
    data = {"roky": []} if series else {"rok": int(header.split()[1]), "varianty": []}
    return Document(start, series, data, version)


def title_error(line):
    """Uzivatel uz uvozovky nekdy napsal, jen jine nebo s necim navic."""
    if re.search("[„“”‚‘’«»']", line):
        return "Název uzavřete do rovných uvozovek, například varianta \"Příjem z práce\"."
    if "+" in re.sub(QUOTED, "", line):
        if line.startswith("prozkoumej"):
            return "Průzkum má jediný základ. Varianty, které má zkoušet, zapište pod něj za kdyby nebo volba."
        return ('Varianty složte až za základem, například varianta Obojí z Základ + "Vyšší mzda" + Zakázka. '
                "Patří-li + do názvu, uzavřete název do uvozovek.")
    if '"' in line:
        return "Za názvem v uvozovkách smí následovat jen z a název základu."
    return 'Nejasný název uzavřete do uvozovek, například varianta "Příjem z práce" z Základ.'


def command_error(site, line, exploring):
    """U chybne hlavicky ukazeme jeji zapis, u neznameho prikazu nabidneme nejblizsi platny."""
    if re.match(r"(varianta|prozkoumej)\s", line):
        return site.error(title_error(line))
    if re.match(r"rok\s+[0-9]{4}\s+z\s.*\+", line):
        return site.error("Rok navazuje na jediný předchozí rok, například rok 2027 z 2026. Skládat lze jen varianty.")
    if re.match(r"prevezmi\s", line):
        return site.error('Uveďte soubor a variantu, například prevezmi "plán firmy.md" variantu Základ.')
    if re.match(SUBJECT, line):
        if (words := line.split()[1:]) and not re.fullmatch(KEY, words[0]):
            return site.error(f"ID {words[0]!r} musí začínat písmenem. Obsahuje jen písmena bez diakritiky, "
                              "číslice a podtržítko.")
        return site.error('Uveďte ID a název. Název s interpunkcí uzavřete do uvozovek, třeba firma a "A, s.r.o.".')
    if exploring:
        return statement_error(site, line, "V průzkumu očekávám kdyby, volba nebo pole se seznamem možností.",
                               ("kdyby", "volba", "prozkoumej"))
    return statement_error(site, line, "Očekávám variantu, rok, pouzij, prevezmi, odeber, pole = hodnota nebo pole += změna.",
                           ("varianta", "rok", "pouzij", "prevezmi", "odeber"))


def added_variants(names, base, by_name, site):
    """Varianty za znamenkem + pridaji jen vlastni radky. Vse, co samy dedi, uz proto ve vysledku musi byt."""
    layers = by_name[base].layers
    for name in names:
        part = by_name.get(name)
        if not part:
            raise site.error(ChoiceError(f"Varianta {name!r} za + není dřívější varianta.", closest(name, by_name)))
        if name in layers:
            raise site.error(f"Řádky varianty {name!r} už výsledek obsahuje, podruhé je nepřidávejte.")
        if not part.base:
            raise site.error(f"Varianta {name!r} nic nemění. Za + patří jen varianty odvozené pomocí z.")
        if other := next((other for other in part.layers if other != name and other not in layers), None):
            advice = "Přidejte před ni i tu." if by_name[other].base else "Skládat lze jen varianty odvozené ze stejného základu."
            raise site.error(f"Varianta {name!r} vychází z varianty {other!r}. {advice}")
        layers = (*layers, name)
    return layers


def variant_header(site, variant, by_name):
    name = text_value(variant[1], site)
    base = text_value(variant[2], site) if variant[2] else None
    added = [text_value(token, site) for token in ADDED.findall(variant[3] or "")]
    if not name.strip() or len(name.splitlines()) != 1 or name != name.strip():
        raise site.error("Název musí být neprázdný jednořádkový text bez krajních mezer.")
    if base is not None and base not in by_name:
        hint = "" if variant[1].startswith('"') else " Patří-li z do názvu, uzavřete název do uvozovek."
        if added and not variant[2].startswith('"'):
            hint = " Patří-li + do názvu, uzavřete název do uvozovek."
        raise site.error(f"Základ {base!r} není dřívější varianta.{hint}")
    if name in by_name:
        raise site.error(f"Opakovaný název {name!r}.")
    layers = added_variants(added, base, by_name, site) if base else ()
    return Section(site, name, base or "", added=added, layers=(*layers, name))


def assignment_value(command, match, key, choices=False, selected=False):
    sign = match[2][:-1]
    if not command.rows:
        return assigned_value(match, command.site, key, choices, selected)
    if sign == "-":
        raise command.site.error(f"Řádky odeberte výběrem, tedy odeber {key}[pole = hodnota].", key)
    values, children = [], []
    for i, row in enumerate(command.rows):
        fields = Fields()
        scope = f"{key}[{i}]."
        children.append((f"[{i}]", row[0].site))
        for item in row:
            entry = ASSIGN.fullmatch(item.line)
            if not entry:
                raise item.site.error("Do objektu v seznamu patří jen pole a skupiny polí.", f"{key}[{i}]")
            name = item.prefix + entry[1]
            if entry[2] not in ("=", ":") or "[" in name:
                raise item.site.error("Za pomlčkou je celý nový řádek, hodnoty zapište pomocí =. Řádek ze základu změníte "
                                      f"výběrem, tedy {key}[pole = hodnota].", scope + name)
            value, source = assignment_value(item, entry, scope + name)
            fields.put(name, value, source, scope)
        values.append(fields.as_object())
        children.extend((f"[{i}].{name}", site) for name, site in detailed(fields.sources({})).items())
    site = replace(command.site, status="znamy", children=tuple(children))
    return Change({ITEMS[match[2]]: values}) if sign else values, site


def scoped_path(document, key, site):
    ids = document.data["subjekty"]
    if key.partition(".")[0] in ids:
        return key
    first = next(iter(ids))
    if len(ids) == 1 and ids[first]["druh"] == "osoba":
        return f"{first}.{key}"
    raise site.error(f"Neznámé ID nebo chybějící označení subjektu. Začněte např. {first}.", key)


def input_path(document, key, site, subject=None):
    if document.linked:
        key = f"{subject}.{key}" if subject else scoped_path(document, key, site)
    path = field_path(key, document.data.get("subjekty"))
    return path, replace(site, spelling=key) if path != key else site


def check_without_base(site, path, steps, operator):
    """Bez zakladu lze zadat jen celou hodnotu."""
    if steps:
        changed, instead = "Výběr řádků mění zděděný seznam", "řádky celé"
    elif operator in CHANGES:
        changed, instead = f"{operator} mění zděděnou hodnotu", "hodnotu pomocí ="
    elif operator in ITEMS:
        changed, instead = f"{operator} mění zděděný seznam", "seznam pomocí :"
    else:
        return
    raise site.error(f"{changed}, patří do varianty nebo roku s odkazem z. Tady zapište {instead}.", path)


def convert_value(document, key, value, site):
    try:
        converted = field_value(key, value, document.data.get("subjekty"))
    except ValueError as error:
        raise site.error(str(error), key) from None
    # Pri zadani cele osoby jednim objektem se muze prejmenovat i vic skupin na jednom radku.
    if document.linked and "." not in key and isinstance(value, dict):
        site = replace(site, aliases=tuple(key + "." + name for name in value.keys() - converted.keys()))
    return converted, site


def frozen_variant(raw, site, name):
    """Cteme jen rozbalene rocni zadani z overeneho snimku. Jeho odkazy nesledujeme."""
    from snapshot_format import VIEWS_SCHEMA, load_bytes
    try:
        snapshot = load_bytes(raw)
        if snapshot["schema"] == VIEWS_SCHEMA:
            raise ValueError("Porovnání výkladů nelze převzít do řady let.")
        result = snapshot["vysledek"]
        if "roky" in result:
            raise ValueError("Převzít lze pouze roční snímek.")
        if snapshot["vstup"].get("druh") == "propojeny":
            data = input_names(snapshot["vstup"], replay=True)
            if data.get("pruzkum"):
                raise ValueError("Převzít lze pojmenovanou variantu ročního plánu bez průzkumu.")
            data = dict(data, varianty=run_model({"varianty": data["varianty"]}, "rozbal", parse_float=Decimal))
        else:
            data = result["vstup"]
        if type(data.get("rok")) is not int:
            raise ValueError("Chybí rok převzatého snímku.")
        matches = [(i, v) for i, v in enumerate(data["varianty"]) if v.get("nazev") == name]
        if len(matches) != 1:
            raise ValueError(f"Snímek musí obsahovat právě jednu variantu {name!r}.")
        i, variant = matches[0]
        notes = snapshot["udaje"][i] if "udaje" in snapshot else {}
        sources = {}
        for key, info in notes.items():
            status = info["stav"]
            if status not in ("znamy", "odhad"):
                raise ValueError(f"Neplatný stav údaje {key} ve snímku.")
            sources[key] = Source(site.file, status=status, origin=info.get("zdroj", ""),
                                  confirmed=info.get("potvrzeno", ""), shared=info.get("spolecnaCesta", key))
        return data, variant, sources
    except (ValueError, ArithmeticError) as error:
        raise site.error(str(error)) from None
    except (KeyError, AttributeError, IndexError, TypeError):
        raise site.error("Snímek nemá požadovanou strukturu.") from None


def take_year(section, site, match, root, fingerprints, corrections, version):
    path = reference(root, site, text_value(match[1], site), "prevezmi")
    name = text_value(match[2], site)
    relative = path.relative_to(root).as_posix()
    frozen = path.suffix.lower() == ".json"
    fallback = Source(relative, status="znamy")
    if frozen:
        data, variant, sources = frozen_variant(read_local(path, root, site, fingerprints), fallback, name)
    else:
        # Otazniky vsech prevzatych roku hlasime spolecne az po sestaveni rady.
        doc = compile_document(path, root, fingerprints, names=[name], pending=True, imported_from=(version, site))
        data = doc.data
        variant, = data["varianty"]
        sources = doc.sites(doc.sections[0])
    if data["rok"] != int(section.name):
        raise site.error(f"Soubor {relative} je pro rok {data['rok']}, očekávám rok {section.name}.")
    if ledger := standalone(data):
        raise site.error("Pro převzetí do řady let vložte evidenci DPH do propojeného plánu." if ledger == "dph" else
                         f"Do řady let nelze převzít {LABELS[ledger]}.")
    if "?" not in (data.get("korekce"), corrections) and data.get("korekce", "formulare") != corrections:
        raise site.error(f"Soubor {relative} a řada let mají různé nastavení korekcí.")
    if data.get("korekce") == "?":
        raise ScenarioError(sources["korekce"].issue("Doplňte volbu korekcí v ročním scénáři.", "korekce", "chybi"))
    if data.get("druh") == "propojeny":
        section.subjects = data["subjekty"]
        variant = variant["udaje"]
        if not frozen:
            section.table_names = doc.sections[0].table_names
            section.inputs.csv_sites = doc.sections[0].inputs.csv_sites
        section.sources.update({key: location for key, location in sources.items() if ROW.match(key)})
    elif "spoluprace" in variant:
        raise site.error("V řadě let lze převzít jen jednu osobu bez spolupráce.")
    for key, value in leaves(variant):
        if key and (key != "nazev" or section.subjects):
            source = sources.get(key, fallback)
            if frozen and isinstance(value, list):
                children = tuple((path[len(key):], s) for path, s in sources.items() if path.startswith(key + "["))
                source = replace(source, children=children)
            section.inputs.put(key, value, source)
    if "odhad" in data:
        for key, value in leaves(data["odhad"], "odhad"):
            section.options.put(key, value, sources.get(key, fallback))
    section.imported = {"soubor": relative, "varianta": name, "typ": "snimek" if frozen else "scenar"}


class CommandReader:
    """Pri cteni drzi spolecne udaje, prave otevreny oddil a subjekt. Kazdy prebirany rok ma vlastni ctecku."""

    def __init__(self, document, root, fingerprints):
        self.document = document
        self.root = root
        self.fingerprints = fingerprints
        self.by_name = {}
        self.common = Fields()
        self.section = None
        self.subject = None

    @property
    def exploring(self):
        # Od prvniho pruzkumu uz zadna dalsi varianta nasledovat nesmi.
        return bool(self.document.surveys)

    def read(self, stream):
        enclosing = []
        for command, included in stream:
            site, line = command.site, command.line
            if not line:
                # Pri navratu z pouzij zase plati subjekt volajiciho souboru.
                if included:
                    enclosing.append(self.subject)
                else:
                    self.subject = enclosing.pop()
                continue
            if declaration := DECLARE.fullmatch(line):
                self.declare(site, declaration, enclosing[-1] if enclosing else None)
                continue
            if survey := SURVEY.fullmatch(line):
                self.start_survey(site, survey, included)
                continue
            year, variant = YEAR.fullmatch(line), VARIANT.fullmatch(line)
            if year or variant:
                self.start_section(site, year, variant, included)
                continue
            if take := IMPORT.fullmatch(line):
                self.import_year(site, take, included)
                continue
            self.read_field(command, included)
        if not self.document.sections:
            raise self.document.site.error("Chybí rok." if self.document.series else 'Chybí varianta "Název".')
        self.document.data.update(self.document.options.as_object())
        return self.by_name

    def declare(self, site, declaration, enclosing):
        document = self.document
        if self.section or document.series or enclosing:
            raise site.error("Subjekty deklarujte v úvodu ročního plánu, mimo jiný subjekt a varianty.")
        if not document.linked and self.common.entries:
            key, (_, previous) = next(iter(self.common.entries.items()))
            raise previous.error("Před společné údaje vložte hlavičku osoby nebo firmy.", key)
        kind, subject, label = declaration.groups()
        if previous := document.declarations.get(subject):
            raise site.error(f"Stejné ID je už v {previous.file}:{previous.line}.", subject)
        document.declarations[subject] = site
        document.data["druh"] = "propojeny"
        document.data.setdefault("subjekty", {})[subject] = {"druh": kind, "nazev": text_value(label, site)}
        self.subject = subject

    def start_survey(self, site, survey, included):
        if self.document.series:
            raise site.error("Průzkum patří do ročního scénáře. V řadě let převezměte vybranou variantu příkazem prevezmi.")
        if included:
            raise site.error("Průzkum patří na konec hlavního scénáře, ne do vloženého podkladu.")
        name, base = (text_value(token, site) for token in survey.groups())
        if base not in self.by_name or name in self.document.surveys or not name.strip():
            raise site.error("Průzkum vyžaduje jedinečný název a existující základ.")
        self.section = Section(site, name, base)
        self.document.surveys[name] = self.section

    def start_section(self, site, year, variant, included):
        if self.exploring:
            raise site.error("Uveďte všechny varianty před průzkumy.")
        if included:
            raise site.error("Vložený podklad smí obsahovat jen údaje a další pouzij.")
        if year:
            if not self.document.series:
                raise site.error("Pro více navazujících let uveďte před prvním rokem příkaz roky.")
            name, base = year.groups()
            if self.section and int(name) != int(self.section.name) + 1:
                raise site.error("Roky musejí následovat bezprostředně po sobě.")
            if base and (not self.section or base != self.section.name):
                raise site.error("Rok lze odvodit jen z předchozího roku řady.")
            section = Section(site, name, base or "")
        else:
            if self.document.series:
                raise site.error("V řadě začněte nový rok příkazem rok, každý má jednu variantu.")
            section = variant_header(site, variant, self.by_name)
            if not section.base:
                section.inputs = self.common.copy()
        self.document.sections.append(section)
        self.by_name[section.name] = section
        self.section = section
        self.subject = None

    def import_year(self, site, take, included):
        section = self.section
        if included or not self.document.series or not section or section.base:
            raise site.error("prevezmi patří přímo pod samostatný rok řady bez odkazu z.")
        if section.imported or section.inputs.entries or "odhad" in section.options.as_object():
            raise site.error("Pro rok už bylo zadáno převzetí, vlastní vstup nebo odhad parametrů.")
        corrections = self.document.options.as_object().get("korekce", "formulare")
        take_year(section, site, take, self.root, self.fingerprints, corrections, self.document.version)

    def read_field(self, command, included):
        site, line = command.site, command.line
        assignment = ASSIGN.fullmatch(line)
        # Pole volba ma i evidence DPH, za nim ale vzdy stoji rovnitko.
        if OFFER_START.match(line) and not assignment:
            if not self.exploring or included:
                raise site.error('kdyby a volba patří přímo pod hlavičku průzkumu, například prozkoumej "Co mě čeká" z "Základ".')
            read_offer(line, site, self.section, self.by_name)
            return
        target = REMOVE.fullmatch(line) or assignment
        if not target:
            raise command_error(site, line, self.exploring)
        key, steps = route(command.prefix + target[1], site)
        if self.exploring:
            if not assignment or included:
                raise site.error("V průzkumu uveďte přímo seznamy možností a jejich porovnání.")
            self.survey_field(command, assignment, key, steps)
        else:
            self.input_field(command, assignment, key, steps, included)

    def survey_field(self, command, assignment, key, steps):
        site = command.site
        if steps or assignment[2] in ITEMS:
            raise site.error("V průzkumu vyberte celé pole. Jednotlivé řádky a položky seznamu změňte v odvozené variantě.",
                             key + written(steps))
        if key in SURVEY_OPTIONS:
            fields = self.section.options
            if assignment[2] in CHANGES:
                raise site.error("Volbu průzkumu zapište pomocí =.", key)
        else:
            fields = self.section.inputs
            key, site = input_path(self.document, key, site)
        value, site = assignment_value(replace(command, site=site), assignment, key, choices=True)
        if site.status != "znamy" or any(child.status in ("odhad", "chybi") for _, child in site.children):
            raise site.error("V průzkumu uveďte konkrétní možnosti.", key)
        if key == "seskupitPodle" and isinstance(value, list):
            value = [field_path(path, self.document.data.get("subjekty")) for path in value]
        fields.put(key, value, site)

    def target(self, key, site, included, *, remove):
        """Volby dokumentu a roku maji vlastni mista. Jen vstupnim polim doplnime subjekt a prevedeme nazvy."""
        section, document = self.section, self.document
        top = key.partition(".")[0]
        if section and section.imported and top not in YEAR_DATES:
            raise site.error("K převzaté variantě lze přidat jen mesicPrehledu a lhutaPriznani.", key)
        if top in {"nazev", "zaklad", "rok", "varianty", "varianta", "zmeny", "roky"}:
            raise site.error("Pro jméno, základ nebo rok použijte hlavičku.", key)
        if top == "korekce" or (top == "odhad" and not document.series):
            if section or included or remove:
                raise site.error("Volba patří před první variantu nebo první rok řady.", key)
            return document.options, key, site
        if document.series and (top == "odhad" or top in YEAR_DATES):
            if not section or included or remove:
                raise site.error("Volbu roku zadejte přímo pod hlavičku daného roku.", key)
            return section.options, key, site
        if document.series and not section:
            raise site.error("Nejprve vyberte rok.", key)
        if document.linked and not self.subject and not section:
            raise site.error("Společné údaje patří pod hlavičku subjektu.", key)
        key, site = input_path(document, key, site, self.subject)
        return section.inputs if section else self.common, key, site

    def input_field(self, command, assignment, key, steps, included):
        fields, key, site = self.target(key, command.site, included, remove=not assignment)
        full = key + written(steps)
        if not assignment:
            if not self.section or not self.section.base:
                raise site.error("odeber lze použít jen ve změnách proti základu.", full)
            value = None
        elif assignment[2] == "=" and re.match(r"csv\s", assignment[3]):
            if steps:
                raise site.error("Z CSV načtete jen celé pole, ne vybrané řádky. Vybraným řádkům zapište hodnoty.", full)
            import_csv(fields, key, site, assignment[3], self.root, self.fingerprints, self.document)
            return
        else:
            if not self.section or not self.section.base or fields is self.section.options:
                check_without_base(site, full, steps, assignment[2])
            value, site = assignment_value(replace(command, site=site), assignment, full, selected=bool(steps))
            if not steps and not isinstance(value, Change):
                value, site = convert_value(self.document, key, value, site)
        check_manual_row(fields, key, site, linked=self.document.linked)
        if steps or isinstance(value, Change) and not value.keys().isdisjoint(ITEMS.values()):
            fields.change_list(key, steps, value, site)
        else:
            fields.put(key, value, site)


def survey_data(section):
    options = section.options.as_object()
    choices = [{"pole": k, "hodnoty": v} for k, (v, _) in section.inputs.entries.items()]
    return dict(nazev=section.name, zaklad=section.base, volby=choices, **options)


def write_surveys(document):
    """Pred vypoctem zmen slouzi volby i k dohledani chyb. Po nem je zapiseme znovu s dosazenymi hodnotami."""
    if document.surveys:
        document.data["pruzkumy"] = [survey_data(s) for s in document.surveys.values()]


def prepare_sections(document, by_name):
    """Pred spocitanim zmen musi byt zname vsechny kombinace, vcetne tech z nevybranych pruzkumu."""
    if document.series and any(part.subjects for part in document.sections):
        for part in document.sections:
            if not part.subjects:
                raise part.site.error("V propojené řadě převezměte pro každý rok variantu se subjekty přes prevezmi.")
        document.data["druh"] = "propojeny"
    for name, part in list(document.surveys.items()):
        if document.linked and not part.axes and part.options.as_object().get("cil") == LOWEST:
            continue
        matrix = Matrix(part, by_name, document.data.get("subjekty"))
        document.matrices[name] = matrix
        if not matrix.modelled:
            del document.surveys[name]
    write_surveys(document)
    lower_changes(document)
    for part in document.sections:
        part.complete(by_name, series=document.series)
    for matrix in document.matrices.values():
        matrix.check_fields()


def write_inputs(document, by_name):
    """Znacky zmen uz nahradily hodnoty. Pojmenovane radky prevedeme na seznamy v poradi zapisu."""
    data = document.data
    data["roky" if document.series else "varianty"] = list(document.layers())
    if document.matrices and (ledger := standalone(data)):
        name = document.survey_names()[0]
        raise document.matrices[name].survey.site.error(f"Průzkum porovnává daň z příjmů a odvody, samostatná {LABELS[ledger]} ho nemá.")
    if not document.series:
        lower_tables(document)
    for plan in document.surveys.values():
        plan.inputs.attach(by_name[plan.base].sources)
    write_surveys(document)


def survey_variants(document, survey):
    """Pro pruzkum, ktery rozvine Lean, ponechame zaklad a pripadne pojmenovane kandidaty."""
    surveys = document.survey_names()
    if survey not in surveys:
        available = "Dostupné průzkumy – " + ", ".join(surveys) if surveys else "Zadání žádný průzkum neobsahuje."
        raise document.site.error(ChoiceError("Průzkum v zadání chybí.", closest(survey, surveys), " " + available))
    plan = next(s for s in document.data["pruzkumy"] if s["nazev"] == survey)
    names = [plan["zaklad"]]
    candidates = plan.get("kandidati")
    if isinstance(candidates, list) and all(isinstance(k, str) for k in candidates):
        names.extend(candidates)
    document.data["pruzkum"] = survey
    return names


def compile_document(path, root=None, fingerprints=None, *, names=(), ready=False, pending=False, parents=False,
                     imported_from=None, survey=None, views=False):
    """Nejdriv prelozime vsechny oddily vcetne zmen, teprve potom omezime vyber podle prikazu."""
    root = Path(root).resolve() if root else Path(path).resolve().parent
    version, stream = read_files(path, root, fingerprints, imported_from=imported_from)
    document = start_document(stream, version, selecting=bool(names or ready or survey))
    by_name = CommandReader(document, root, fingerprints).read(stream)
    prepare_sections(document, by_name)

    matrix = document.matrix = document.matrices.get(survey)
    composed = matrix and not matrix.modelled
    if composed:
        document.sections = matrix.adopt()
    write_inputs(document, by_name)

    if composed:
        names = [matrix.base.name, *(cell.section.name for cell in matrix.ready())]
    elif survey is not None:
        names = survey_variants(document, survey)
    document.credit_pending(pending, names)
    document.select(names, ready=ready, pending=pending, parents=parents and not matrix, views=views)
    if composed and not views:
        matrix.admit(document)
    return document
