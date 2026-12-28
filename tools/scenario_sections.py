"""Pole varianty nebo roku a puvod hodnot po zdedeni a slozeni variant."""

from dataclasses import dataclass, field, replace
import re

from scenario_changes import ListChange, contested, list_site
from scenario_csv import PARENTS
from scenario_fields import ancestors, leaves, within
from scenario_ledgers import row_names
from scenario_names import load_catalog
from scenario_reader import Source
from scenario_values import KEY


BROKER_ROW = re.compile(rf"((?:{KEY}\.)?broker\.\w+\.{KEY})\.(\w+)")
# Castky v mene dokladu. Prepocet na koruny ma vlastni pole castkaKc nebo srazkaKc.
IN_CURRENCY = {"castka", "srazka", "pocatek", "konec", "prijmy", "vydaje", "cena", "vedlejsi", "sleva", "zaklad"}


def detailed(sites):
    """Seznam se dedi jako celek, ale u pomlckovych radku zname i mista jednotlivych poli."""
    result = {}
    for key, site in sites.items():
        result[key] = site
        for suffix, child in site.children:
            result[key + suffix] = child
    return result


@dataclass
class Fields:
    """Zapisy jedne vrstvy. Vedle hodnoty jeji misto, u skupiny cesta k prvnimu zapsanemu poli."""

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

    def leaf_entries(self):
        """Objekt zadany na jednom radku ma pro vsechna pole spolecne misto."""
        for key, (value, site) in self.entries.items():
            for path, leaf in leaves(value, key):
                yield path, leaf, site

    def flatten(self, base, layers):
        """Vic vrstev jako jedina zaplata proti zakladu, ktery je dan misty svych poli."""
        branches = {parent for path in base for parent in ancestors(path)}
        for layer in layers:
            for path, leaf, site in layer.leaf_entries():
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
        for path, leaf, source in self.leaf_entries():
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


@dataclass
class Section:
    """Jedna varianta, rok rady nebo zadani pruzkumu. Vlastni vstup a volby maji oddelene zapisy."""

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

    def complete(self, by_name, *, series=False):
        """Po spocitani zmen prirazdime kazdemu poli jeho puvod a radkum evidence jejich jmena."""
        base = by_name.get(self.base)
        inherited = base.sources if base else {}
        if series:
            inherited = yearly_sources(inherited, base and base.name)
        self.settle(inherited, by_name)
        check_currency(self, by_name)
        check_links(self)
        if series:
            for path in self.table_names:
                self.sources.pop(path, None)
            return
        self.table_names = row_names(self.sources, base)
        if base:
            # I prazdna povinna bunka odkazuje v potomkovi na puvodni radek CSV.
            for key, site in base.inputs.csv_sites.items():
                if not any(path in self.inputs.entries for path in (key, *ancestors(key))):
                    self.inputs.csv_sites.setdefault(key, site)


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
