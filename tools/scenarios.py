"""Preklad z Markdownu na puvodni JSON. Vypocet, odvozeni variant i prenosy zustavaji v modelu a years.py."""

from dataclasses import dataclass, field, replace
import re

from scenario_reader import ASSIGN, FIELD, QUOTED, ScenarioError, Source, literal, read_files
from years import YEARLY


def leaves(value, path=""):
    """Cesty k hodnotam. Seznam se v modelu vzdy nahradi jako celek."""
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from leaves(child, f"{path}.{key}" if path else key)
    else:
        yield path, value


def within(path, parent):
    return path == parent or path.startswith(parent + ".")


@dataclass
class Fields:
    entries: dict = field(default_factory=dict)

    def put(self, path, value, site):
        for other, (_, previous) in self.entries.items():
            if within(other, path) or within(path, other):
                raise site.error(f"Kolize s polem {other} z {previous.file}:{previous.line}.", path)
        self.entries[path] = value, site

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
        for key, (value, source) in self.entries.items():
            for path, leaf in leaves(value, key):
                affected = [k for k in sites if within(k, path) or within(path, k)]
                if leaf == {} and any(k.startswith(path + ".") for k in affected):
                    continue
                if leaf is None and not any(within(k, path) for k in affected):
                    raise source.error("Takové pole v základu není, nelze ho odebrat.", path)
                for k in affected:
                    del sites[k]
                if leaf is not None:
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


@dataclass
class Document:
    site: Source
    series: bool
    data: dict
    sections: list = field(default_factory=list)
    options: Fields = field(default_factory=Fields)

    def model_error(self, error):
        """Spoji cestu v chybe rocniho vypoctu s puvodnim prikazem vcetne prevzatych hodnot."""
        message = str(error).removeprefix("chyba: ")
        site = self.site
        root = self.options.positions()
        year = re.match(r"rok (\d+): ", message)
        index = re.search(r"\.varianty\[(\d+)\]|roky\[(\d+)\]", message)
        if year:
            section = next((s for s in self.sections if s.name == year[1]), None)
        elif index and int(index[1] or index[2]) < len(self.sections):
            section = self.sections[int(index[1] or index[2])]
        else:
            section = None
        if section:
            site = section.site
            root = {**root, **section.options.positions(), **section.sources, **section.inputs.positions()}
        match = re.search(r"(?:\$|roky\[\d+\])(?:\.\w+|\[\d+\])+", message)
        path = match[0] if match else None
        if path:
            key = re.sub(r"^(?:\$\.(?:varianty\[\d+\]\.?)?|roky\[\d+\]\.)", "", path).split("[")[0]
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
            message = prefix + message.removeprefix(prefix + path).lstrip(": ")
        return ScenarioError(site.issue(message, path, "model"))


YEAR = re.compile(r"rok\s+([0-9]{4})(?:\s+z\s+([0-9]{4}))?")
VARIANT = re.compile(rf"varianta\s+({QUOTED})(?:\s+z\s+({QUOTED}))?")
REMOVE = re.compile(rf"odeber\s+({FIELD})")


def compile_document(path, root=None, fingerprints=None):
    stream = iter(read_files(path, root, fingerprints))
    start, header, included = next(stream)
    series = header == "roky"
    if included or (not series and not re.fullmatch(r"rok\s+[0-9]{4}", header)):
        raise start.error("Začněte řádkem rok 2026 nebo slovem roky pro navazující období.")
    data = {"roky": []} if series else {"rok": int(header.split()[1]), "varianty": []}
    document = Document(start, series, data)
    by_name = {}
    common = Fields()
    section = None
    missing = {}
    for site, line, included in stream:
        year = YEAR.fullmatch(line)
        variant = VARIANT.fullmatch(line)
        if year or variant:
            if included:
                raise site.error("Vložený podklad smí obsahovat jen údaje a další pouzij.")
            if year:
                if not series:
                    raise site.error("Pro více navazujících let začněte dokument slovem roky.")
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
                section.inputs.entries.update(common.entries)
            document.sections.append(section)
            by_name[name] = section
            continue

        remove = REMOVE.fullmatch(line)
        assignment = ASSIGN.fullmatch(line)
        if not (remove or assignment):
            raise site.error("Očekávám variantu, rok, pouzij, odeber nebo pole = hodnota.")
        key = (remove or assignment)[1]
        top = key.split(".")[0]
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

        if remove:
            if not section or not section.base:
                raise site.error("odeber lze použít jen ve změnách proti základu.", key)
            value = None
        elif assignment[2] == "?":
            missing[site] = site.issue("Doplňte chybějící údaj.", key, "chybi")
            value = "?"
        else:
            value = literal(assignment[2], replace(site, column=site.column + assignment.start(2)), key)
        fields.put(key, value, site)

    if missing:
        raise ScenarioError(*missing.values())
    if not document.sections:
        raise start.error("Chybí rok." if series else 'Chybí varianta "Název".')
    data.update(document.options.as_object())
    for part in document.sections:
        inherited = by_name[part.base].sources if part.base else {}
        if series:
            inherited = {key: site for key, site in inherited.items()
                         if not any(within(key, ".".join(p)) for p in YEARLY)}
            payload = "zmeny" if part.base else "varianta"
            data["roky"].append({"rok": int(part.name), **part.options.as_object(), payload: part.inputs.as_object()})
        else:
            reference = {"zaklad": part.base} if part.base else {}
            data["varianty"].append({"nazev": part.name, **reference, **part.inputs.as_object()})
        part.sources = part.inputs.sources(inherited)
    return document
