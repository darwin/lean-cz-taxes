"""Preklad z Markdownu na puvodni JSON. Vypocet, odvozeni variant i prenosy zustavaji v modelu a years.py."""

from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
import re

from model_cli import run_model
from scenario_reader import (ASSIGN, KEY, QUOTED, REMOVE, ScenarioError, Source, assigned_value, literal,
                             read_files, read_local, reference, statement_error)
from scenario_vat import CSV, ROW, import_csv, lower_tables, named_path, row_names, standalone
from years import YEARLY


def leaves(value, path="", names=None):
    """Seznam je jedna hodnota. Pri vypisu pojmenovane evidence vratime puvodni cesty."""
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from leaves(child, f"{path}.{key}" if path else key, names)
    elif isinstance(value, list) and names and path in names and len(names[path]) == len(value):
        for name, row in zip(names[path], value):
            yield from leaves({k: v for k, v in row.items() if k != "id"}, f"{path}.{name}", names)
    else:
        yield path, value


def within(path, parent):
    return path == parent or path.startswith(parent + ".")


def ancestors(path):
    while "." in path:
        path = path.rpartition(".")[0]
        yield path


@dataclass
class Fields:
    entries: dict = field(default_factory=dict)
    branches: dict = field(default_factory=dict)
    csv_sites: dict = field(default_factory=dict)
    csv_links: dict = field(default_factory=dict)

    def put(self, path, value, site):
        # Pri nacitani evidence neprochazime pro kazdou bunku vsechny dosavadni radky.
        other = self.branches.get(path, path)
        if other not in self.entries:
            other = next((p for p in ancestors(path) if p in self.entries), None)
        if other:
            previous = self.entries[other][1]
            raise site.error(f"Kolize s polem {other} z {previous.file}:{previous.line}.", path)
        self.entries[path] = value, site
        for parent in ancestors(path):
            self.branches.setdefault(parent, path)

    def copy(self):
        return Fields(dict(self.entries), dict(self.branches), dict(self.csv_sites), dict(self.csv_links))

    def as_object(self):
        result = {}
        for path, (value, _) in self.entries.items():
            *parents, key = path.split(".")
            target = result
            for parent in parents:
                target = target.setdefault(parent, {})
            target[key] = value
        return result

    def positions(self):
        return {key: site for key, (_, site) in self.entries.items()}

    def sources(self, base):
        """Sledujeme jen puvod poli. Rozbalene hodnoty ziskame od skutecneho konzumenta JSON."""
        sites = dict(base)
        branches = {parent for path in base for parent in ancestors(path)}
        for key, (value, source) in self.entries.items():
            for path, leaf in leaves(value, key):
                if leaf == {} and path in branches:
                    continue
                if leaf is None and path not in base and path not in branches:
                    raise source.error("Takové pole v základu není, nelze ho odebrat.", path)
                for parent in ancestors(path):
                    sites.pop(parent, None)
                if path in branches:
                    sites = {k: v for k, v in sites.items() if not within(k, path)}
                if leaf is None:
                    sites.pop(path, None)
                else:
                    sites[path] = source
        return sites


@dataclass
class Section:
    site: Source
    name: str
    base: str = ""
    inputs: Fields = field(default_factory=Fields)
    options: Fields = field(default_factory=Fields)
    sources: dict = field(default_factory=dict)
    imported: dict = field(default_factory=dict)
    subjects: dict = field(default_factory=dict)
    vat_names: dict = field(default_factory=dict)


@dataclass
class Document:
    site: Source
    series: bool
    data: dict
    version: int
    sections: list = field(default_factory=list)
    options: Fields = field(default_factory=Fields)
    skipped: list = field(default_factory=list)
    declarations: dict = field(default_factory=dict)
    surveys: dict = field(default_factory=dict)
    detached: dict = field(default_factory=dict)

    @property
    def linked(self):
        return self.data.get("druh") == "propojeny"

    def sites(self, part):
        return {**self.options.sources({}), **part.options.sources({}), **part.sources}

    def notes(self):
        """Podklady k vysledkum v poradi variant nebo let, mimo cisty vstup modelu."""
        return [{key: site.annotation() for key, site in self.sites(part).items()
                 if site.status == "odhad" or site.origin or site.confirmed}
                for part in self.sections]

    def pending(self):
        """Jen to, na co je treba se doptat. Nezname hodnoty nesmime poslat do vypoctu."""
        for part in self.sections:
            entry = {"rok": int(part.name) if self.series else self.data["rok"], "chybi": [], "odhady": []}
            if not self.series:
                entry["nazev"] = part.name
            if part.imported:
                entry["prevzato"] = part.imported
            for key, site in self.sites(part).items():
                if site.status in ("odhad", "chybi"):
                    group = "odhady" if site.status == "odhad" else "chybi"
                    entry[group].append({"pole": key, **site.position()})
            yield entry

    def select(self, names, ready, pending, parents):
        """Pri vyberu zachovame odkazy mezi vybranymi variantami. Ostatni zaklady rozbali Lean."""
        wanted = set(names)
        for name in wanted:
            if not any(s.name == name for s in self.sections):
                raise self.site.error(f"Varianta {name!r} v tomto scénáři není.")
        if parents and wanted:
            wanted.update([s.base for s in self.sections if s.name in wanted and s.base])
        kept = []
        missing = {}
        owners = {}
        complete = False
        for part, entry in zip(self.sections, self.pending()):
            if wanted and part.name not in wanted:
                continue
            if entry["chybi"] and ready:
                self.skipped.append(entry)
                continue
            kept.append(part)
            if not entry["chybi"]:
                complete = True
            for problem in entry["chybi"]:
                key = (problem["soubor"], problem["radek"], problem["sloupec"], problem["pole"])
                missing[key] = dict(problem, druh="chybi", zprava="Doplňte chybějící údaj.")
                owners.setdefault(key, []).append(("Rok " if self.series else "") + part.name)
        if not kept:
            raise self.site.error("Žádná varianta není bez otazníků. Seznam údajů zobrazí příkaz pending.")
        if missing and not pending:
            raise ScenarioError(*missing.values(), owners=list(owners.values()),
                                ready=complete and not self.series and not names)
        if self.series or len(kept) == len(self.sections):
            return
        selected = {s.name for s in kept}
        raw = self.data["varianty"]
        detached = {s.name for s in kept if s.base and s.base not in selected}
        expanded = {}
        if detached:
            try:
                values = run_model({"varianty": raw}, "rozbal", parse_float=Decimal)
            except ValueError as error:
                raise self.model_error(error) from None
            expanded = {v["nazev"]: v for v in values}
        self.data["varianty"] = [expanded[v["nazev"]] if v["nazev"] in detached else v
                                  for v in raw if v["nazev"] in selected]
        self.sections = kept
        if self.linked and "pruzkumy" in self.data:
            self.data["pruzkumy"] = [s for s in self.data["pruzkumy"] if s["zaklad"] in selected]
        for part in kept:
            if part.name in detached:
                self.detached[part.name] = part.base
                part.base = ""

    def model_error(self, error):
        """Spoji cestu v chybe rocniho vypoctu s puvodnim prikazem vcetne prevzatych hodnot."""
        message = str(error).removeprefix("chyba: ")
        message = message.replace(".dph: $.", ".dph.")
        site = self.site
        root = self.options.positions()
        year = re.match(r"rok (\d+): ", message)
        survey = re.search(r"\.pruzkumy\[(\d+)\](?:\.(\w+)(?:\[(\d+)\])?)?", message)
        index = re.search(r"\.varianty\[(\d+)\]|roky\[(\d+)\]", message)
        if year:
            section = next((s for s in self.sections if s.name == year[1]), None)
        elif index and int(index[1] or index[2]) < len(self.sections):
            section = self.sections[int(index[1] or index[2])]
        else:
            section = None
        if section:
            site = section.site
            root = {**root, **section.options.positions(), **section.inputs.csv_sites, **section.sources,
                    **section.inputs.positions()}
        if survey and int(survey[1]) < len(self.data.get("pruzkumy", [])):
            plan = self.data["pruzkumy"][int(survey[1])]
            definition = self.surveys[plan["nazev"]]
            site = definition.options.positions().get(survey[2], definition.site)
            if survey[2] == "volby" and survey[3] and int(survey[3]) < len(plan["volby"]):
                key = plan["volby"][int(survey[3])]["pole"]
                site = definition.inputs.positions()[key]
        match = re.search(r"(?:\$|roky\[\d+\])(?:\.\w+|\[\d+\])+", message)
        path = match[0] if match else None
        if path:
            key = re.sub(r"^(?:\$\.(?:varianty\[\d+\]\.?)?|roky\[\d+\]\.)", "", path)
            if self.linked:
                key = key.removeprefix("udaje.").removeprefix("subjekty.")
                root = {**self.declarations, **root}
            if section:
                logical = named_path(key, section.vat_names)
                if key != logical:
                    path = path.removesuffix(key) + logical
                    key = logical
            key = key.split("[")[0]
            while key:
                if key in root:
                    site = root[key]
                    break
                nearby = {where for name, where in root.items() if within(name, key)}
                if len(nearby) == 1:
                    site, = nearby
                    break
                key = key.rpartition(".")[0]
            prefix = year[0] if year else ""
            message = prefix + message.removeprefix(prefix + match[0]).lstrip(": ")
        return ScenarioError(site.issue(message, path, "model"))


YEAR = re.compile(r"rok\s+([0-9]{4})(?:\s+z\s+([0-9]{4}))?")
VARIANT = re.compile(rf"varianta\s+({QUOTED})(?:\s+z\s+({QUOTED}))?")
DECLARE = re.compile(rf"(osoba|domacnost|hypoteka|firma|sverenskyFond|zahranicniSubjekt)\s+({KEY})\s+({QUOTED})")
SURVEY = re.compile(rf"prozkoumej\s+({QUOTED})\s+z\s+({QUOTED})")
SURVEY_OPTIONS = {"subjekt", "cil", "seskupitPodle"}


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

IMPORT = re.compile(rf"prevezmi\s+({QUOTED})\s+variantu\s+({QUOTED})")


def frozen_variant(raw, site, name):
    """Cteme jen rozbalene rocni zadani z overeneho snimku. Jeho odkazy nesledujeme."""
    from snapshots import load_bytes
    try:
        snapshot = load_bytes(raw)
        result = snapshot["vysledek"]
        if "roky" in result:
            raise ValueError("Převzít lze pouze roční snímek.")
        if snapshot["vstup"].get("druh") == "propojeny":
            data = snapshot["vstup"]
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
                                  confirmed=info.get("potvrzeno", ""))
        return data, variant, sources
    except (ValueError, ArithmeticError) as error:
        raise site.error(str(error)) from None
    except (KeyError, AttributeError, IndexError, TypeError):
        raise site.error("Snímek nemá požadovanou strukturu.") from None


def take_year(section, site, match, root, fingerprints, corrections, version):
    path = reference(root, site, literal(match[1], site), "prevezmi")
    name = literal(match[2], site)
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
    if standalone(data):
        raise site.error("Pro převzetí do řady let vložte evidenci DPH do propojeného plánu.")
    if "?" not in (data.get("korekce"), corrections) and data.get("korekce", "formulare") != corrections:
        raise site.error(f"Soubor {relative} a řada let mají různé nastavení korekcí.")
    if data.get("korekce") == "?":
        raise ScenarioError(sources["korekce"].issue("Doplňte volbu korekcí v ročním scénáři.", "korekce", "chybi"))
    if data.get("druh") == "propojeny":
        section.subjects = data["subjekty"]
        variant = variant["udaje"]
        if not frozen:
            section.vat_names = doc.sections[0].vat_names
            section.inputs.csv_sites = doc.sections[0].inputs.csv_sites
        section.sources.update({key: location for key, location in sources.items() if ROW.match(key)})
    elif "spoluprace" in variant:
        raise site.error("V řadě let lze převzít jen jednu osobu bez spolupráce.")
    for key, value in leaves(variant):
        if key and (key != "nazev" or section.subjects):
            section.inputs.put(key, value, sources.get(key, fallback))
    if "odhad" in data:
        for key, value in leaves(data["odhad"], "odhad"):
            section.options.put(key, value, sources.get(key, fallback))
    section.imported = {"soubor": relative, "varianta": name, "typ": "snimek" if frozen else "scenar"}


def compile_document(path, root=None, fingerprints=None, *, names=(), ready=False, pending=False, parents=False,
                     imported_from=None, survey=None):
    root = Path(root).resolve() if root else Path(path).resolve().parent
    version, stream = read_files(path, root, fingerprints, imported_from=imported_from)
    start, header, included, _ = next(stream)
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
    for site, line, included, prefix in stream:
        if line is None:
            if included:
                stack.append(subject)
            else:
                subject = stack.pop()
            continue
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
            data.setdefault("subjekty", {})[subject] = {"druh": kind, "nazev": literal(label, site)}
            continue
        explore = SURVEY.fullmatch(line)
        if explore:
            if included or not document.linked:
                raise site.error("Průzkum patří na konec hlavního propojeného scénáře.")
            name, base = (literal(token, site) for token in explore.groups())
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
                name = literal(variant[1], site)
                base = literal(variant[2], site) if variant[2] else None
                if not name.strip() or len(name.splitlines()) != 1 or name != name.strip():
                    raise site.error("Název musí být neprázdný jednořádkový text bez krajních mezer.")
                if base is not None and base not in by_name:
                    raise site.error(f"Základ {base!r} není dřívější varianta.")
            if name in by_name:
                raise site.error(f"Opakovaný název {name!r}.")
            section = Section(site, name, base or "")
            if not series and not base:
                section.inputs = common.copy()
            document.sections.append(section)
            by_name[name] = section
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
            raise statement_error(site, line, "Očekávám variantu, rok, pouzij, prevezmi, odeber nebo pole = hodnota.",
                                  ("varianta", "rok", "pouzij", "prevezmi", "odeber"))
        key = prefix + (remove or assignment)[1]
        if exploring:
            if remove or included:
                raise site.error("V průzkumu uveďte přímo seznamy možností a jejich porovnání.")
            value, site = assigned_value(assignment, site, key)
            if site.status != "znamy":
                raise site.error("V průzkumu uveďte konkrétní možnosti.", key)
            if key in SURVEY_OPTIONS:
                section.options.put(key, value, site)
            else:
                section.inputs.put(scoped_path(document, key, site), value, site)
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

        if assignment and (csv := CSV.fullmatch(assignment[2])):
            if series:
                raise site.error("CSV s doklady načtěte v ročním scénáři.", key)
            import_csv(fields, key, site, csv[1], root, fingerprints, document.linked)
            continue
        if remove:
            if not section or not section.base:
                raise site.error("odeber lze použít jen ve změnách proti základu.", key)
            value = None
        else:
            value, site = assigned_value(assignment, site, key)
        fields.put(key, value, site)

    if not document.sections:
        raise start.error("Chybí rok." if series else 'Chybí varianta "Název".')
    data.update(document.options.as_object())
    if series and any(part.subjects for part in document.sections):
        for part in document.sections:
            if not part.subjects:
                raise part.site.error("V propojené řadě převezměte pro každý rok variantu se subjekty přes prevezmi.")
        data["druh"] = "propojeny"
    for part in document.sections:
        base = by_name.get(part.base)
        inherited = base.sources if base else {}
        if series:
            inherited = {key: site for key, site in inherited.items()
                         if not any(within(key, ".".join(p)) for p in YEARLY)}
            payload = "zmeny" if part.base else "varianta"
            values = part.inputs.as_object()
            if part.subjects:
                values = dict(subjekty=part.subjects, nazev=part.imported["varianta"], udaje=values)
            data["roky"].append({"rok": int(part.name), **part.options.as_object(), payload: values})
        else:
            reference = {"zaklad": part.base} if part.base else {}
            values = part.inputs.as_object()
            data["varianty"].append({"nazev": part.name, **reference,
                                     **({"udaje": values} if document.linked else values)})
        part.sources = {**part.inputs.sources(inherited), **part.sources}
        if not series:
            part.vat_names = row_names(part.sources, base)
            if base:
                # I prazdna povinna bunka odkazuje v potomkovi na puvodni radek CSV.
                for key, site in base.inputs.csv_sites.items():
                    if not any(path in part.inputs.entries for path in (key, *ancestors(key))):
                        part.inputs.csv_sites.setdefault(key, site)
        else:
            for path in part.vat_names:
                part.sources.pop(path, None)
    if not series:
        lower_tables(document)
    if document.surveys:
        data["pruzkumy"] = [survey_data(s) for s in document.surveys.values()]
    if survey is not None:
        if survey not in document.surveys:
            raise start.error("Průzkum v zadání chybí. Dostupné průzkumy – " + ", ".join(document.surveys))
        names = [document.surveys[survey].base]
        data["pruzkum"] = survey
    document.select(names, ready, pending, parents)
    return document
