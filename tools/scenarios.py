"""Preklad z Markdownu na puvodni JSON. Vypocet, odvozeni variant i prenosy zustavaji v modelu a years.py."""

from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import re

from cli_help import ChoiceError, closest
from model_cli import run_model
from scenario_changes import lower_changes
from scenario_csv import CSV, YEAR_TABLES, import_csv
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
SURVEY_OPTIONS = {"subjekt", "cil", "seskupitPodle", "kandidati", "firmy", "minimalniPrirustek"}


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


def survey_data(section):
    options = section.options.as_object()
    choices = [{"pole": k, "hodnoty": v} for k, (v, _) in section.inputs.entries.items()]
    return dict(nazev=section.name, zaklad=section.base, volby=choices, **options)


def scoped_path(document, key, site):
    ids = document.data["subjekty"]
    if key.partition(".")[0] in ids:
        return key
    first = next(iter(ids))
    if len(ids) == 1 and ids[first]["druh"] == "osoba":
        return f"{first}.{key}"
    raise site.error(f"Neznámé ID nebo chybějící označení subjektu. Začněte např. {first}.", key)


def input_path(data, key, site):
    path = field_path(key, data.get("subjekty"))
    return path, replace(site, spelling=key) if path != key else site


IMPORT = re.compile(rf"prevezmi\s+({PATH})\s+variantu\s+({LABEL})")


def frozen_variant(raw, site, name):
    """Cteme jen rozbalene rocni zadani z overeneho snimku. Jeho odkazy nesledujeme."""
    from snapshots import VIEWS_SCHEMA, load_bytes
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


def compile_document(path, root=None, fingerprints=None, *, names=(), ready=False, pending=False, parents=False,
                     imported_from=None, survey=None, views=False):
    root = Path(root).resolve() if root else Path(path).resolve().parent
    version, stream = read_files(path, root, fingerprints, imported_from=imported_from)
    first, included = next(stream)
    if not first.line:
        raise first.site.error("Před pouzij uveďte rok nebo roky.")
    start, header = first.site, first.line
    series = header == "roky"
    if series and (names or ready or survey):
        raise start.error("Výběr variant vyžaduje roční scénář. Řada let musí zůstat souvislá.")
    if included or (not series and not re.fullmatch(r"rok\s+[0-9]{4}", header)):
        raise statement_error(start, header, "Uveďte rok 2026 nebo roky pro navazující období. Před nimi může být verze 1.",
                              ("rok", "roky", "verze"))
    data = {"roky": []} if series else {"rok": int(header.split()[1]), "varianty": []}
    document = Document(start, series, data, version)
    by_name = {}
    common = Fields()
    section = None
    subject = None
    stack = []
    exploring = False
    for command, included in stream:
        if not command.line:
            if included:
                stack.append(subject)
            else:
                subject = stack.pop()
            continue
        site, line = command.site, command.line
        declaration = DECLARE.fullmatch(line)
        if declaration:
            if section or series or (stack and stack[-1]):
                raise site.error("Subjekty deklarujte v úvodu ročního plánu, mimo jiný subjekt a varianty.")
            if not document.linked and common.entries:
                key, (_, previous) = next(iter(common.entries.items()))
                raise previous.error("Před společné údaje vložte hlavičku osoby nebo firmy.", key)
            kind, subject, label = declaration.groups()
            if previous := document.declarations.get(subject):
                raise site.error(f"Stejné ID je už v {previous.file}:{previous.line}.", subject)
            document.declarations[subject] = site
            data["druh"] = "propojeny"
            data.setdefault("subjekty", {})[subject] = {"druh": kind, "nazev": text_value(label, site)}
            continue
        explore = SURVEY.fullmatch(line)
        if explore:
            if series:
                raise site.error("Průzkum patří do ročního scénáře. V řadě let převezměte vybranou variantu příkazem prevezmi.")
            if included:
                raise site.error("Průzkum patří na konec hlavního scénáře, ne do vloženého podkladu.")
            name, base = (text_value(token, site) for token in explore.groups())
            if base not in by_name or name in document.surveys or not name.strip():
                raise site.error("Průzkum vyžaduje jedinečný název a existující základ.")
            section = Section(site, name, base)
            document.surveys[name] = section
            exploring = True
            continue
        year = YEAR.fullmatch(line)
        variant = VARIANT.fullmatch(line)
        if year or variant:
            if exploring:
                raise site.error("Uveďte všechny varianty před průzkumy.")
            subject = None
            if included:
                raise site.error("Vložený podklad smí obsahovat jen údaje a další pouzij.")
            if year:
                if not series:
                    raise site.error("Pro více navazujících let uveďte před prvním rokem příkaz roky.")
                name, base = year.groups()
                if section and int(name) != int(section.name) + 1:
                    raise site.error("Roky musejí následovat bezprostředně po sobě.")
                if base and (not section or base != section.name):
                    raise site.error("Rok lze odvodit jen z předchozího roku řady.")
            else:
                if series:
                    raise site.error("V řadě začněte nový rok příkazem rok, každý má jednu variantu.")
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
            section = Section(site, name, base or "")
            if not series:
                section.added = added
                section.layers = (*(added_variants(added, base, by_name, site) if base else ()), name)
                if not base:
                    section.inputs = common.copy()
            document.sections.append(section)
            by_name[name] = section
            continue

        # Pole volba ma i evidence DPH, za nim ale vzdy stoji rovnitko.
        if OFFER_START.match(line) and not ASSIGN.fullmatch(line):
            if not exploring or included:
                raise site.error('kdyby a volba patří přímo pod hlavičku průzkumu, například prozkoumej "Co mě čeká" z "Základ".')
            read_offer(line, site, section, by_name)
            continue

        take = IMPORT.fullmatch(line)
        if take:
            if included or not series or not section or section.base:
                raise site.error("prevezmi patří přímo pod samostatný rok řady bez odkazu z.")
            if section.imported or section.inputs.entries or "odhad" in section.options.as_object():
                raise site.error("Pro rok už bylo zadáno převzetí, vlastní vstup nebo odhad parametrů.")
            corrections = document.options.as_object().get("korekce", "formulare")
            take_year(section, site, take, root, fingerprints, corrections, version)
            continue

        remove = REMOVE.fullmatch(line)
        assignment = ASSIGN.fullmatch(line)
        if not (remove or assignment):
            if re.match(r"(varianta|prozkoumej)\s", line):
                raise site.error(title_error(line))
            if re.match(r"rok\s+[0-9]{4}\s+z\s.*\+", line):
                raise site.error("Rok navazuje na jediný předchozí rok, například rok 2027 z 2026. Skládat lze jen varianty.")
            if re.match(r"prevezmi\s", line):
                raise site.error('Uveďte soubor a variantu, například prevezmi "plán firmy.md" variantu Základ.')
            if re.match(SUBJECT, line):
                if (words := line.split()[1:]) and not re.fullmatch(KEY, words[0]):
                    raise site.error(f"ID {words[0]!r} musí začínat písmenem. Obsahuje jen písmena bez diakritiky, "
                                     "číslice a podtržítko.")
                raise site.error('Uveďte ID a název. Název s interpunkcí uzavřete do uvozovek, třeba firma a "A, s.r.o.".')
            if exploring:
                raise statement_error(site, line, "V průzkumu očekávám kdyby, volba nebo pole se seznamem možností.",
                                      ("kdyby", "volba", "prozkoumej"))
            raise statement_error(site, line, "Očekávám variantu, rok, pouzij, prevezmi, odeber, pole = hodnota nebo pole += změna.",
                                  ("varianta", "rok", "pouzij", "prevezmi", "odeber"))
        key, steps = route(command.prefix + (remove or assignment)[1], site)
        operator = assignment[2] if assignment else ""
        if exploring:
            if remove or included:
                raise site.error("V průzkumu uveďte přímo seznamy možností a jejich porovnání.")
            if steps or operator in ITEMS:
                raise site.error("V průzkumu vyberte celé pole. Jednotlivé řádky a položky seznamu změňte v odvozené variantě.",
                                 key + written(steps))
            option = key in SURVEY_OPTIONS
            if not option:
                key, site = input_path(data, scoped_path(document, key, site) if document.linked else key, site)
            if option and operator in CHANGES:
                raise site.error("Volbu průzkumu zapište pomocí =.", key)
            value, site = assignment_value(replace(command, site=site), assignment, key, choices=True)
            if site.status != "znamy" or any(child.status in ("odhad", "chybi") for _, child in site.children):
                raise site.error("V průzkumu uveďte konkrétní možnosti.", key)
            if option:
                if key == "seskupitPodle" and isinstance(value, list):
                    value = [field_path(path, data.get("subjekty")) for path in value]
                section.options.put(key, value, site)
            else:
                section.inputs.put(key, value, site)
            continue
        top = key.split(".")[0]
        if section and section.imported and top not in {"mesicPrehledu", "lhutaPriznani"}:
            raise site.error("K převzaté variantě lze přidat jen mesicPrehledu a lhutaPriznani.", key)
        if top in {"nazev", "zaklad", "rok", "varianty", "varianta", "zmeny", "roky"}:
            raise site.error("Pro jméno, základ nebo rok použijte hlavičku.", key)
        if top == "korekce" or (top == "odhad" and not series):
            if section or included or remove:
                raise site.error("Volba patří před první variantu nebo první rok řady.", key)
            fields = document.options
        elif series and top in {"odhad", "mesicPrehledu", "lhutaPriznani"}:
            if not section or included or remove:
                raise site.error("Volbu roku zadejte přímo pod hlavičku daného roku.", key)
            fields = section.options
        elif series and not section:
            raise site.error("Nejprve vyberte rok.", key)
        else:
            fields = section.inputs if section else common
            if document.linked:
                if subject:
                    key = f"{subject}.{key}"
                elif section:
                    key = scoped_path(document, key, site)
                else:
                    raise site.error("Společné údaje patří pod hlavičku subjektu.", key)
            key, site = input_path(data, key, site)

        if operator == "=" and re.match(r"csv\s", assignment[3]):
            if steps:
                raise site.error("Z CSV načtete jen celé pole, ne vybrané řádky. Vybraným řádkům zapište hodnoty.", key + written(steps))
            csv = CSV.fullmatch(assignment[3])
            if not csv:
                raise site.error('Za csv uveďte cestu. Cestu s mezerami uzavřete do uvozovek.', key)
            ledger, _, table = key.rpartition(".")
            if series and (ledger != "broker" or table not in YEAR_TABLES):
                raise site.error("CSV s doklady načtěte v ročním scénáři.", key)
            import_csv(fields, key, site, csv[1], root, fingerprints, data.get("subjekty"))
            continue
        full = key + written(steps)
        derived = section and section.base and fields is not section.options
        if not derived and not remove and (steps or operator in (*CHANGES, *ITEMS)):
            changed, instead = (("Výběr řádků mění zděděný seznam", "řádky celé") if steps else
                                (f"{operator} mění zděděnou hodnotu", "hodnotu pomocí =") if operator in CHANGES else
                                (f"{operator} mění zděděný seznam", "seznam pomocí :"))
            raise site.error(f"{changed}, patří do varianty nebo roku s odkazem z. Tady zapište {instead}.", full)
        if remove:
            if not section or not section.base:
                raise site.error("odeber lze použít jen ve změnách proti základu.", full)
            value = None
        else:
            value, site = assignment_value(replace(command, site=site), assignment, full, selected=bool(steps))
            try:
                kept = steps or isinstance(value, Change)
                converted = value if kept else field_value(key, value, data.get("subjekty"))
            except ValueError as error:
                raise site.error(str(error), key) from None
            # Pri zadani cele osoby jednim objektem se muze prejmenovat i vic skupin na jednom radku.
            if document.linked and "." not in key and isinstance(value, dict) and not kept:
                site = replace(site, aliases=tuple(key + "." + name for name in value.keys() - converted.keys()))
            value = converted
        if document.local_path(key).startswith(("broker.udalosti.", "broker.kontrakty.", "broker.zustatky.", "broker.pohyby.",
                                                "broker.mezisoucty.", "broker.konecnePozice.")):
            parts = key.split(".")
            end = 4 if document.linked else 3
            event = ".".join(parts[:end + 2] if parts[end:end + 1] in (["poplatky"], ["nakladyKontraktu"]) else parts[:end])
            if event in fields.csv_sites:
                previous = fields.csv_sites[event]
                raise site.error(f"Stejné ID je už v CSV této varianty v {previous.file}:{previous.line}.", key)
        if steps or isinstance(value, Change) and not value.keys().isdisjoint(ITEMS.values()):
            fields.change_list(key, steps, value, site)
        else:
            fields.put(key, value, site)

    if not document.sections:
        raise start.error("Chybí rok." if series else 'Chybí varianta "Název".')
    data.update(document.options.as_object())
    if series and any(part.subjects for part in document.sections):
        for part in document.sections:
            if not part.subjects:
                raise part.site.error("V propojené řadě převezměte pro každý rok variantu se subjekty přes prevezmi.")
        data["druh"] = "propojeny"
    for name, part in list(document.surveys.items()):
        if document.linked and not part.axes and part.options.as_object().get("cil") == LOWEST:
            continue
        matrix = document.matrices[name] = Matrix(part, by_name, data.get("subjekty"))
        if not matrix.modelled:
            del document.surveys[name]
    if document.surveys:
        data["pruzkumy"] = [survey_data(s) for s in document.surveys.values()]
    lower_changes(document, data.get("pruzkumy", []))

    for part in document.sections:
        part.complete(by_name, series=series)
    for item in document.matrices.values():
        item.check_fields()
    matrix = document.matrix = document.matrices.get(survey)
    composed = matrix and not matrix.modelled
    if composed:
        document.sections = matrix.adopt()
    data["roky" if series else "varianty"] = list(document.layers())
    if document.matrices and (ledger := standalone(data)):
        name = document.survey_names()[0]
        raise document.matrices[name].survey.site.error(f"Průzkum porovnává daň z příjmů a odvody, samostatná {LABELS[ledger]} ho nemá.")
    if not series:
        lower_tables(document)
    for plan in document.surveys.values():
        plan.inputs.attach(by_name[plan.base].sources)
    if document.surveys:
        data["pruzkumy"] = [survey_data(s) for s in document.surveys.values()]
    if survey is not None:
        if survey not in document.survey_names():
            available = "Dostupné průzkumy – " + ", ".join(document.survey_names()) if document.survey_names() else (
                "Zadání žádný průzkum neobsahuje.")
            raise start.error(ChoiceError("Průzkum v zadání chybí.", closest(survey, document.survey_names()), " " + available))
        if composed:
            names = [matrix.base.name, *(cell.section.name for cell in matrix.ready())]
        else:
            plan = next(s for s in data["pruzkumy"] if s["nazev"] == survey)
            names = [plan["zaklad"]]
            candidates = plan.get("kandidati")
            if isinstance(candidates, list) and all(isinstance(k, str) for k in candidates):
                names.extend(candidates)
            data["pruzkum"] = survey
    document.credit_pending(pending, names)
    document.select(names, ready, pending, parents and not matrix, views)
    if composed and not views:
        matrix.admit(document)
    return document
