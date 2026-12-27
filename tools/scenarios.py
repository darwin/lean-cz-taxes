"""Preklad z Markdownu na puvodni JSON. Vypocet, odvozeni variant i prenosy zustavaji v modelu a years.py."""

from collections import Counter
from dataclasses import dataclass, field, replace
from decimal import Decimal
from difflib import SequenceMatcher
from itertools import chain
from os.path import commonprefix
from pathlib import Path
import re

from cli_help import ChoiceError, closest
from model_cli import money_json, run_model
from scenario_names import dictionary, field_path, field_value, input_names, leading_name, load_catalog, person
from scenario_reader import ASSIGN, REMOVE, ScenarioError, Source, plain_path, read_files, read_local, reference, statement_error
from scenario_values import (CHANGES, ITEMS, KEY, LABEL, PATH, QUOTED, TITLE, Change, assigned_value, route, text_value,
                             written)
from scenario_changes import ListChange, contested, list_site, lower_changes
from scenario_csv import CSV, PARENTS, YEAR_TABLES, import_csv
from scenario_ledgers import LABELS, ROW, lower_tables, named_path, row_names, standalone
from scenario_matrix import LOWEST, OFFER_START, Matrix, read_offer


def displayed_fields(value, positions, names=None, subjects=None):
    """Ve snimku jsou mista jen u polozek s poznamkou. Prvni radek ji mit nemusi."""
    indexed = {key[:m.start()] for key in positions for m in re.finditer(r"\[\d+\]", key)}
    for path, leaf in leaves(value, names=names, indexed=indexed):
        yield path, field_path(path, subjects, czech=True), field_value(path, leaf, subjects, czech=True)


def displayed_changes(changes, subjects=None, names=({}, {})):
    """Rozdil se pocita na vnitrnich datech. Ceske nazvy dosadime az pri vypisu, ze seznamu ukazeme jen zmenene radky."""
    for change in changes:
        for row in row_changes(change, names):
            path = row["pole"]
            yield dict(pole=field_path(path, subjects, czech=True),
                       pred=field_value(path, row["pred"], subjects, czech=True),
                       po=field_value(path, row["po"], subjects, czech=True))


def row_changes(change, names):
    """U seznamu radku staci zmenena pole a pridane nebo odebrane radky. Jinou hodnotu ukazeme celou."""
    path, sides = change["pole"], (change["pred"], change["po"])
    if not all(isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows) for rows in sides):
        yield change
        return
    labels = [known.get(path, ()) for known in names]
    if all(len(label) == len(rows) for label, rows in zip(labels, sides)):
        old, new = ({"." + name: {k: v for k, v in row.items() if k != "id"} for name, row in zip(label, rows)}
                    for label, rows in zip(labels, sides))
        found = [(label, old.get(label), new.get(label)) for label in {**old, **new}]
    else:
        found = changed_rows(*sides)
    for label, before, after in found:
        if before is None or after is None:
            yield dict(pole=path + label, pred=before, po=after)
            continue
        for inner in input_changes(before, after):
            yield from row_changes(dict(inner, pole=f"{path}{label}.{inner['pole']}"), names)


def changed_rows(before, after):
    """Radky beze jmena parujeme podle obsahu. Odebrany radek ma poradi z puvodniho seznamu, ostatni z noveho."""
    texts = [[money_json(row) for row in rows] for rows in (before, after)]
    for kind, i, end, j, stop in SequenceMatcher(None, *texts, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        pairs = {i + a: j + b for a, b in similar_rows(before[i:end], after[j:stop])}
        for a in range(i, end):
            yield (f"[{pairs[a]}]", before[a], after[pairs[a]]) if a in pairs else (f"[{a}]", before[a], None)
        yield from ((f"[{b}]", None, after[b]) for b in range(j, stop) if b not in pairs.values())


def similar_rows(before, after):
    """Dvojice radku se stejnou aspon polovinou poli. Drzime poradi, shoda ve vzacne hodnote vazi vic nez v bezne."""
    if len(before) * len(after) > 40_000:
        return zip(range(len(before)), range(len(after))) if len(before) == len(after) else ()
    old_rows, new_rows = ([{(key, money_json(value)) for key, value in row.items()} for row in rows]
                          for rows in (before, after))
    seen = Counter(chain(*old_rows, *new_rows))
    table = [[(0, ())] * (len(after) + 1)]
    for i, old in enumerate(old_rows):
        line = [(0, ())]
        for j, new in enumerate(new_rows):
            options = [table[-1][j + 1], line[j]]
            if 2 * len(old & new) >= max(len(old), len(new)):
                score, pairs = table[-1][j]
                options.append((score + sum(1 / seen[field] for field in old & new), (*pairs, (i, j))))
            line.append(max(options, key=lambda option: option[0]))
        table.append(line)
    return table[-1][-1][1]


def leaves(value, path="", names=None, indexed=()):
    """Seznam je jedna hodnota. Pri vypisu vratime puvodni cesty k pojmenovanym i pomlckovym radkum."""
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from leaves(child, f"{path}.{key}" if path else key, names, indexed)
    elif isinstance(value, list) and names and path in names and len(names[path]) == len(value):
        for name, row in zip(names[path], value):
            yield from leaves({k: v for k, v in row.items() if k != "id"}, f"{path}.{name}", names, indexed)
    elif isinstance(value, list) and path in indexed:
        for i, row in enumerate(value):
            yield from leaves(row, f"{path}[{i}]", names, indexed)
    else:
        yield path, value


def input_changes(before, after, *, skip_name=False):
    a, b = dict(leaves(before)), dict(leaves(after))
    return [{"pole": key, "pred": a.get(key), "po": b.get(key)}
            for key in sorted(a.keys() | b.keys())
            if not (skip_name and key == "nazev") and a.get(key) != b.get(key)]


def within(path, parent):
    return path == parent or path.startswith(parent + ".")


def ancestors(path):
    while "." in path:
        path = path.rpartition(".")[0]
        yield path


def detailed(sites):
    """Seznam se dedi jako celek, ale u pomlckovych radku zname i mista jednotlivych poli."""
    result = {}
    for key, site in sites.items():
        result[key] = site
        for suffix, child in site.children:
            result[key + suffix] = child
    return result


def single_values(sites):
    """Mista jednotlivych hodnot. Seznam ani radek, jehoz casti maji vlastni mista, uz sam zadnou nenese."""
    split = {key[:place.start()] for key in sites if "[" in key for place in re.finditer(r"[.\[]", key)}
    return {key: site for key, site in sites.items() if key not in split}


def same_entry(sites):
    """Jeden zapis muze v seznamu platit pro vic poli. Overit ho staci jednou, pod jejich spolecnou cestou."""
    groups = {}
    for path, site in sites.items():
        groups.setdefault((path.partition("[")[0], site.entry()), []).append(path)
    for paths in groups.values():
        general = {re.sub(r"\[\d+\]", "[]", path) for path in paths}
        if len(paths) == 1:
            yield paths[0], paths
        elif len(general) == 1:
            # Stejne pole ve vic radcich zapiseme s prazdnym vyberem.
            yield general.pop(), paths
        else:
            yield "".join(commonprefix([re.findall(r"\[\d+\]|\.?[^.\[]+", path) for path in paths])), paths


def unresolved(sites, status):
    return {key: site.unresolved() for key, site in sites.items() if site.status == status}


def places(sites):
    """Mista pro vypis. U poli jednoho zapisu uvedeme jen to, co maji spolecne."""
    result = []
    for path, keys in same_entry(sites):
        first, *others = (sites[key].position() for key in keys)
        result.append({"pole": path, **{k: v for k, v in first.items() if all(other.get(k) == v for other in others)}})
    return result


def model_source(path, sites, fallback, subjects, *, detached=False):
    """Radek muze patrit sousednimu poli. Z nej prebirame jen volbu nazvu skupiny."""
    key = path
    written = field_path(path, subjects, czech=True)
    czech = None
    if detached and subjects:
        # Samotne rozbaleni nezna druh subjektu. I u nepovoleneho pole ukazeme puvodni zapis.
        owner, dot, field = path.partition(".")
        if dot and not person(subjects, owner):
            alias = owner + "." + leading_name(field, dictionary("osoba", True)[0])
            if alias != path and any(within(k, alias) for k in sites) and not any(within(k, path) for k in sites):
                key = written = alias
                czech = True

    def renamed(where):
        return bool(where.spelling) or any(within(written, name) for name in where.aliases)

    site = fallback
    while key:
        if key in sites:
            site = sites[key]
            if czech is None:
                czech = renamed(site)
            break
        if key.endswith("]"):
            key = key.rpartition("[")[0]
            continue
        nearby = {where for name, where in sites.items() if within(name, key)}
        if nearby and czech is None:
            czech = any(renamed(where) for where in nearby)
        if len(nearby) == 1:
            site, = nearby
            break
        key = key.rpartition(".")[0]
    if czech is not None:
        return replace(site, spelling=written if czech and written != path else "")
    return site


@dataclass
class Fields:
    entries: dict = field(default_factory=dict)
    branches: dict = field(default_factory=dict)
    csv_sites: dict = field(default_factory=dict)
    csv_links: dict = field(default_factory=dict)
    lists: dict = field(default_factory=dict)

    def put(self, path, value, site, scope=""):
        # Pri nacitani evidence neprochazime pro kazdou bunku vsechny dosavadni radky.
        other = self.branches.get(path, path)
        if other not in self.entries:
            other = next((p for p in ancestors(path) if p in self.entries), None)
        if other:
            previous = self.entries[other][1]
            name = previous.spelling or scope + other
            raise site.error(f"Kolize s polem {name} z {previous.file}:{previous.line}.", scope + path)
        self.entries[path] = value, site
        for parent in ancestors(path):
            self.branches.setdefault(parent, path)

    def change_list(self, path, steps, value, site):
        """Zapisy pro jeden zdedeny seznam patri k sobe. Zda se nekde potkavaji, pozna az Lean podle zakladu."""
        if path not in self.entries or not isinstance(self.entries[path][0], ListChange):
            self.put(path, ListChange(), site)
        self.entries[path][0].add(steps, value, site)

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

    def flatten(self, base, layers):
        """Vic vrstev jako jedina zaplata proti zakladu, ktery je dan misty svych poli."""
        branches = {parent for path in base for parent in ancestors(path)}
        for layer in layers:
            for key, (value, site) in layer.entries.items():
                for path, leaf in leaves(value, key):
                    if leaf == {} and (path in branches or path in self.branches):
                        continue
                    # Do skupiny, kterou jedna vrstva odebrala, muze dalsi neco zapsat. Ostatni jeji pole zustanou odebrana.
                    for parent in ancestors(path):
                        if parent in self.entries:
                            _, removed = self.entries.pop(parent)
                            self.entries.update({p: (None, removed) for p in base if within(p, parent) and not within(path, p)})
                    if path in branches or path in self.branches:
                        self.entries = {p: entry for p, entry in self.entries.items() if p == path or not within(p, path)}
                    if leaf is not None or path in base or path in branches:
                        self.entries[path] = leaf, site
                        for parent in ancestors(path):
                            self.branches.setdefault(parent, path)
                    else:
                        self.entries.pop(path, None)
            self.csv_sites.update(layer.csv_sites)
            self.csv_links.update(layer.csv_links)

    def attach(self, base):
        """Zmena zdedene hodnoty ma dve mista, vlastni radek a zapis v zakladu."""
        for key, (value, site) in self.entries.items():
            if key in self.lists:
                self.entries[key] = value, list_site(key, *self.lists[key], detailed(base))
            elif site.shift and key in base:
                self.entries[key] = value, site.onto(base[key])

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


def yearly_sources(sites, source_year):
    """Mista poli, ktera zdedi dalsi rok. Hodnoty prenasi expandedYears v Leanu podle stejneho seznamu."""
    yearly = load_catalog()["neprenasiSe"]
    result = {key: site for key, site in sites.items() if not any(within(key, path) for path in yearly)}
    if source_year == "2020":
        for old, new in (("uroky", "urokyStare"), ("urokyMesicu", "urokyStareMesicu")):
            if site := result.pop("odpocty." + old, None):
                result["odpocty." + new] = site
    return result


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
    table_names: dict = field(default_factory=dict)
    confirmations: list = field(default_factory=list)
    # Varianty za znamenkem +, jejich spoctene zmeny a jmena vsech variant, jejichz radky vysledek obsahuje.
    added: list = field(default_factory=list)
    joined: dict = field(default_factory=dict)
    layers: tuple = ()
    # Slozena varianta ma v `inputs` celou zaplatu proti zakladu. Vlastni radky a mista, ke kterym patri, zustanou tady.
    own: Fields = None
    inherited: dict = field(default_factory=dict)
    # Pruzkum tu ma otazky z radku kdyby a volba.
    axes: list = field(default_factory=list)

    def combination(self, name, base, added, values):
        """Slozena varianta nad zakladem pruzkumu. Hodnoty zkousenych poli jsou jeji vlastni radky."""
        part = Section(self.site, name, base.name, added=added, layers=(*base.layers, *added))
        for path, (value, site) in values.items():
            part.inputs.put(path, value, site)
        return part

    def statements(self, key):
        """Mista vsech vlastnich zapisu, ktere meni jedno pole. V seznamu jich muze byt vic."""
        return self.own.lists[key][1] if key in self.own.lists else [self.own.entries[key][1]]

    def rivals(self, other, key, by_name):
        """Mista tehoz pole ve variantach, ze kterych `other` nevychazi. Prepsany zapis uz neplati."""
        present = [by_name[name] for name in self.layers[:self.layers.index(other.name)]]
        present = [part for part in present if key in part.own.entries]
        return [part.own.entries[key][1] for part in present if part.name not in other.layers
                and not any(part.name in later.layers for later in present if later is not part)]

    def contribution(self, other, sources, by_name):
        """Vlastni radky pridane varianty s hodnotami ve vysledku skladani a mista vsech poli po nich."""
        layer = Fields(csv_sites=other.own.csv_sites, csv_links=other.own.csv_links)
        # O techto mistech rozhodne az vlastni radek slozene varianty. Muze je i odebrat.
        disputed = {key: None for (name, key), entry in self.joined.items() if name == other.name and contested(entry["po"])}
        for key, (value, site) in other.own.entries.items():
            if place := next((place for place in disputed if within(key, place)), None):
                disputed[place] = site
                continue
            entry = self.joined.get((other.name, key))
            if entry and "casti" in entry:
                sites = [site for name in entry["slozky"] for site in by_name[name].statements(key)]
                value, site = entry["po"], list_site(key, entry["casti"], sites, detailed(other.inherited))
            elif entry:
                shift = replace(site.shift, before=entry["pred"], exact=entry.get("presne"))
                value, site = entry["po"], replace(site, shift=shift).onto(sources[key])
            elif value is None and not any(within(path, key) for path in sources):
                # Totez pole uz odebrala jina varianta.
                continue
            else:
                for rival in self.rivals(other, key, by_name):
                    site = site.agreed(rival)
            layer.entries[key] = value, site
        return layer, {**layer.sources(sources), **disputed}

    def settle(self, inherited, by_name):
        """K vlastnim radkum pripoji mista v zakladu. Radky skladanych variant stoji mezi zakladem a vlastnimi."""
        layers, sources = [], inherited
        for name in self.added:
            layer, sources = self.contribution(by_name[name], sources, by_name)
            layers.append(layer)
        self.inherited = sources
        self.inputs.attach(sources)
        self.sources = {**self.inputs.sources(sources), **self.sources}
        self.own = self.inputs
        if self.added:
            self.inputs = Fields()
            self.inputs.flatten(inherited, [*layers, self.own])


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
    # Zadani pruzkumu, ktere rozbali model propojeneho planu. Kombinace celych variant z `matrices` jsou bezne oddily.
    surveys: dict = field(default_factory=dict)
    matrices: dict = field(default_factory=dict)
    matrix: Matrix = None
    detached: dict = field(default_factory=dict)

    @property
    def linked(self):
        return self.data.get("druh") == "propojeny"

    @property
    def calculation(self):
        """Stejny dalsi prikaz po kontrole v terminalu i v JSON."""
        return "years" if self.series else standalone(self.data) or "run"

    def purpose(self, requested):
        """Cil vybraneho pruzkumu urci porovnavanou velicinu, dokud ji uzivatel nevybere sam."""
        return self.matrix.purpose(requested) if self.matrix else requested

    def survey_names(self):
        """Vsechny pruzkumy v poradi, v jakem stoji ve scenari."""
        found = {**self.surveys, **{name: matrix.survey for name, matrix in self.matrices.items()}}
        return sorted(found, key=lambda name: found[name].site.line)

    def layers(self, parts=None):
        """Vlastni udaje variant nebo let ve tvaru vstupniho JSON. Odvozene nesou jen zmeny proti zakladu."""
        for part in self.sections if parts is None else parts:
            values = part.inputs.as_object()
            if self.series:
                if part.subjects:
                    values = dict(subjekty=part.subjects, nazev=part.imported["varianta"], udaje=values)
                yield {"rok": int(part.name), **part.options.as_object(), "zmeny" if part.base else "varianta": values}
            else:
                reference = {"zaklad": part.base} if part.base else {}
                yield {"nazev": part.name, **reference, **({"udaje": values} if self.linked else values)}

    def export(self, czech):
        """Az po overeni zmenime zapis. Puvod ani rozbalene hodnoty do prekladu nepatri."""
        return money_json(input_names(self.data, czech=True) if czech else self.data)

    def sites(self, part, survey=None):
        """Volba pruzkumu nahradi puvodni pole vcetne radku a odhadu. Zmena proti odhadu zustava odhadem."""
        sites = {**self.options.sources({}), **part.options.sources({}), **part.sources}
        return detailed(survey.inputs.sources(sites) if survey and survey.base == part.name else sites)

    def broker_field(self, key, prefix="broker."):
        return (key.partition(".")[2] if self.linked else key).startswith(prefix)

    def notes(self):
        """Podklady k vysledkum v poradi variant nebo let, mimo cisty vstup modelu."""
        survey = self.surveys.get(self.data.get("pruzkum"))

        def locate(key):
            path = key.partition(".")[2] if self.linked else key
            return path.startswith(("broker.", "ostatni.skupinyDerivatu.", "volbaVykladu.", "zapocetZahranicniDane"))

        def described(sites):
            values = single_values(sites)
            result = {key: site.position() if locate(key) else site.annotation() for key, site in sites.items()
                      if locate(key) or key in values and (site.status == "odhad" or site.origin or site.confirmed or site.shift)}
            for path, keys in same_entry(unresolved(values, "odhad")):
                for key in keys if len(keys) > 1 else ():
                    result[key]["spolecnaCesta"] = path
            return result
        return [described(self.sites(part, survey)) for part in self.sections]

    def pending(self, handover=False):
        """Jen to, na co je treba se doptat. Nezname hodnoty nesmime poslat do vypoctu."""
        for part in self.sections:
            entry = {"rok": int(part.name) if self.series else self.data["rok"], "chybi": [], "odhady": []}
            if not self.series:
                entry["nazev"] = part.name
            if part.imported:
                entry["prevzato"] = part.imported
            sites = self.sites(part)
            values = single_values(sites)
            if handover:
                last = max((s.confirmed for s in values.values()), default="")
                entry["posledniPotvrzeni"] = places({k: s for k, s in values.items() if last and s.confirmed == last})
            if not self.series:
                prefixes = [k + "." for k, s in self.data["subjekty"].items() if s["druh"] == "osoba"] if self.linked else [""]
                for prefix in prefixes:
                    field = prefix + "volbaVykladu.kontrakty"
                    if field not in sites and any(within(key, prefix + "broker.kontrakty") for key in sites):
                        entry.setdefault("otevreneVyklady", []).append(dict(
                            pole=field, **part.site.position(), zprava="Ověřte plnění příkazem kontrakty a porovnejte vyklady."))
                    field = prefix + "volbaVykladu.seskupeni"
                    if field not in sites and any(within(key, prefix + "ostatni.skupinyDerivatu") for key in sites):
                        entry.setdefault("otevreneVyklady", []).append(dict(
                            pole=field, **part.site.position(), zprava="Porovnejte obě možnosti příkazem vyklady."))
            entry.update(chybi=places(unresolved(values, "chybi")), odhady=places(unresolved(values, "odhad")))
            for item in part.confirmations:
                # Vyslovny otaznik zustava chybejicim udajem i u dopocitatelneho pole.
                if missing := next((x for x in entry["chybi"] if x["pole"] == item["pole"]), None):
                    missing.update(item)
                    continue
                site = sites.get(item["pole"], sites.get(item["pole"].partition("[")[0], part.site))
                target = field_path(item["pole"].removesuffix("Presne"), self.data.get("subjekty"), czech=True)
                entry.setdefault("otevreneVyklady", []).append(dict(
                    **site.position(), **item, otazka="foreignCredit.rounding",
                    zprava=f"Použijte vyklady nebo potvrďte celé Kč v {target}."))
            yield entry

    def credit_pending(self, pending, names):
        if self.series or not any(self.broker_field(k, ("broker.", "zapocetZahranicniDane"))
                                  for part in self.sections for k in part.sources):
            return
        data = {k: self.data[k] for k in ("rok", "varianty", "druh") if k in self.data}
        try:
            checks = run_model(data, "broker", parse_float=Decimal)
        except ValueError as error:
            raise self.model_error(error) from None
        for part, result in zip(self.sections, checks):
            if isinstance(result, list):
                part.confirmations = result
            elif pending and (not names or part.name in names):
                if not any(site.status == "chybi" for site in self.sites(part).values()):
                    raise self.model_error(result)

    def select(self, names, ready, pending, parents, views):
        """Pri vyberu zachovame odkazy mezi vybranymi variantami. Ostatni zaklady rozbali Lean."""
        wanted = set(names)
        for name in names:
            if not any(s.name == name for s in self.sections):
                hint = closest(name, (s.name for s in self.sections))
                raise self.site.error(ChoiceError(f"Varianta {name!r} v tomto scénáři není.", hint,
                                                 " Názvy variant zobrazí příkaz otazky."), command=None if hint else "pending")
        if parents and wanted and "pruzkum" not in self.data:
            wanted.update([s.base for s in self.sections if s.name in wanted and s.base])
        kept = []
        missing = {}
        owners = {}
        complete = False
        for part, entry in zip(self.sections, self.pending()):
            if wanted and part.name not in wanted:
                continue
            problems = list(entry["chybi"])
            if not views and not pending:
                problems.extend(v for v in entry.get("otevreneVyklady", []) if "moznosti" in v)
            if problems and ready:
                self.skipped.append(entry)
                continue
            kept.append(part)
            if not problems:
                complete = True
            sites = self.sites(part) if problems else {}
            for problem in problems:
                key = (problem["soubor"], problem["radek"], problem["sloupec"], problem["pole"])
                missing[key] = dict(problem, druh="chybi", zprava=problem.get("zprava", "Doplňte chybějící údaj."))
                site = sites.get(problem["pole"])
                if site and site.spelling:
                    missing[key]["zadano"] = site.spelling
                    missing[key]["zprava"] += f" Zadáno jako {site.spelling}."
                owners.setdefault(key, []).append(("Rok " if self.series else "") + part.name)
        if not kept:
            if any(not entry["chybi"] and entry.get("otevreneVyklady") for entry in self.skipped):
                raise self.site.error("Pro jeden výsledek potvrďte celé Kč u zápočtu. Pro porovnání použijte vyklady.", command="vyklady")
            raise self.site.error("Žádná varianta není bez otazníků. Seznam údajů zobrazí příkaz otazky.", command="pending")
        if missing and not pending:
            # Udaj jedne varianty chybi i ve vsech kombinacich s ni. Prvni z nich je ta nejjednodussi.
            raise ScenarioError(*missing.values(), owners=[found[:1] if self.matrix else found for found in owners.values()],
                                ready=complete and not self.series and not names,
                                command="pending" if any(m.get("stav") == "chybi" for m in missing.values()) else "vyklady")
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
            def retained(s):
                candidates = s.get("kandidati", [])
                return (s["zaklad"] in selected and
                        (s["nazev"] == self.data.get("pruzkum") or not isinstance(candidates, list)
                         or all(isinstance(k, str) and k in selected for k in candidates)))
            self.data["pruzkumy"] = [s for s in self.data["pruzkumy"] if retained(s)]
        for part in kept:
            if part.name in detached:
                self.detached[part.name] = part.base
                part.base = ""

    def model_error(self, error):
        """Spoji cestu v chybe rocniho vypoctu s puvodnim prikazem vcetne prevzatych hodnot."""
        if isinstance(error, ChoiceError):
            return ScenarioError(self.site.issue(error, kind="model"))
        message = str(error).removeprefix("chyba: ")
        year = re.match(r"rok \d+: ", message)
        prefix = year[0] if year else ""
        lines = re.split(r"\n(?=\$\.|roky\[)", message.removeprefix(prefix))
        return ScenarioError(*(self.model_issue(prefix + line) for line in lines))

    def model_issue(self, message):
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
        match = re.search(r"(?:\$|roky\[\d+\])(?:\.\w+|\[\d+\])+", message)
        path = match[0] if match else None
        key = plain_path(path or "")
        if self.linked:
            key = key.removeprefix("udaje.").removeprefix("subjekty.")
        if section and self.series:
            # Pri spojeni pozic ma kazda udalost jediny zdrojovy rok pro daneho vlastnika.
            if event := re.match(r"(?:\w+\.)?broker\.kontrakty\.\w+", key):
                section = next((s for s in self.sections if any(within(k, event[0]) for k in s.sources)), section)
        if section:
            site = section.site
            root = {**section.inputs.csv_links, **section.inputs.csv_sites, **self.sites(section),
                    **section.inputs.positions()}
        if survey and int(survey[1]) < len(self.data.get("pruzkumy", [])):
            plan = self.data["pruzkumy"][int(survey[1])]
            definition = self.surveys[plan["nazev"]]
            site = definition.options.positions().get(survey[2], definition.site)
            if survey[2] == "volby" and survey[3] and int(survey[3]) < len(plan["volby"]):
                choice = plan["volby"][int(survey[3])]["pole"]
                site = definition.inputs.positions()[choice]
        if path:
            if self.linked:
                root = {**self.declarations, **root}
            if section:
                logical = named_path(key, section.table_names)
                if key != logical:
                    path = path.removesuffix(key) + logical
                    key = logical
            subjects = section.subjects if section and section.subjects else self.data.get("subjekty")
            site = model_source(key, root, site, subjects, detached=bool(section and section.name in self.detached))
            prefix = year[0] if year else ""
            message = prefix + message.removeprefix(prefix + match[0]).lstrip(": ")
        # Lean vraci navrh neznameho klice jako soucast chyby inputObj.
        issue = site.issue(message, path, "model")
        if hint := re.fullmatch(r"neznámý klíč\. Možná jste mysleli `(\w+)`\.", message.removeprefix(prefix)):
            issue["navrh"] = hint[1]
        return issue


YEAR = re.compile(r"rok\s+([0-9]{4})(?:\s+z\s+([0-9]{4}))?")
VARIANT = re.compile(rf"varianta\s+({TITLE})(?:\s+z\s+({TITLE})((?:\s*\+\s*{TITLE})*))?")
ADDED = re.compile(rf"\+\s*({TITLE})")
SUBJECT_KINDS = ("osoba", "domacnost", "hypoteka", "firma", "sverenskyFond", "zahranicniSubjekt")
SUBJECT = rf"({'|'.join(SUBJECT_KINDS)})\s+"
DECLARE = re.compile(rf"{SUBJECT}({KEY})\s+({LABEL})")
SURVEY = re.compile(rf"prozkoumej\s+({TITLE})\s+z\s+({TITLE})")
SURVEY_OPTIONS = {"subjekt", "cil", "seskupitPodle", "kandidati", "firmy", "minimalniPrirustek"}


BROKER_ROW = re.compile(rf"((?:{KEY}\.)?broker\.\w+\.{KEY})\.(\w+)")
# Castky v mene dokladu. Prepocet na koruny ma vlastni pole castkaKc nebo srazkaKc.
IN_CURRENCY = {"castka", "srazka", "pocatek", "konec", "prijmy", "vydaje", "cena", "vedlejsi", "sleva", "zaklad"}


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


def entered(part, by_name, path):
    """Hodnota zadana v teto vrstve nebo v nejblizsim zakladu, ktery ji uvadi."""
    steps = re.findall(r"[^.\[\]]+", path)
    while part:
        for i in range(len(steps), 0, -1):
            if found := part.inputs.entries.get(".".join(steps[:i])):
                value = found[0]
                try:
                    for step in steps[i:]:
                        value = value[int(step) if isinstance(value, list) else step]
                    return value
                except (LookupError, TypeError, ValueError):
                    break
        part = by_name.get(part.base)
    return None


def check_currency(part, by_name):
    """Castku s Kc u dokladu v cizi mene by vypocet bez upozorneni vynasobil kurzem."""
    sites = detailed(part.sources)
    for key, site in sites.items():
        row, _, name = key.rpartition(".")
        if not site.crowns or name not in IN_CURRENCY:
            continue
        # Platba a rocni cast maji menu dokladu, oprava menu opravovaneho dokladu.
        owners = [re.sub(r"\.(platby|rocniCasti)(\.\w+|\[\d+\])$", "", row)]
        if ledger := re.fullmatch(r"(.*\bdph)\.opravy(?:\.\w+|\[\d+\])", row):
            original = entered(part, by_name, row + ".puvodni")
            owners = [f"{ledger[1]}.{table}.{original}" for table in ("prodeje", "nakupy")]
        for owner in owners:
            currency = owner + ".mena" in sites and entered(part, by_name, owner + ".mena")
            if currency and currency not in ("CZK", "?"):
                raise site.error(f"Částka je v měně {currency}. Zadejte ji bez Kč.", key)


def check_links(part):
    """Poplatek v CSV musi odkazovat na udalost zadanou ve vypisu nebo v zakladu."""
    links = {key: site for key, site in part.inputs.csv_links.items() if ".broker." in "." + key}
    present = {match[1] for key in part.sources if links
               and (match := BROKER_ROW.match(key)) and match[2] not in PARENTS}
    for key, site in links.items():
        if key not in present:
            raise site.error("K této položce chybí událost se stejným ID.", key)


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
        if document.broker_field(key, ("broker.udalosti.", "broker.kontrakty.", "broker.zustatky.", "broker.pohyby.",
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

    def complete(part):
        base = by_name.get(part.base)
        inherited = base.sources if base else {}
        if series:
            inherited = yearly_sources(inherited, base and base.name)
        part.settle(inherited, by_name)
        check_currency(part, by_name)
        check_links(part)
        if not series:
            part.table_names = row_names(part.sources, base)
            if base:
                # I prazdna povinna bunka odkazuje v potomkovi na puvodni radek CSV.
                for key, site in base.inputs.csv_sites.items():
                    if not any(path in part.inputs.entries for path in (key, *ancestors(key))):
                        part.inputs.csv_sites.setdefault(key, site)
        else:
            for path in part.table_names:
                part.sources.pop(path, None)

    for part in document.sections:
        complete(part)
    for item in document.matrices.values():
        item.check_fields()
    matrix = document.matrix = document.matrices.get(survey)
    composed = matrix and not matrix.modelled
    if composed:
        document.sections = matrix.adopt(complete)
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
