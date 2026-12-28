"""Prelozeny scenar, vyber variant a prirazeni otazek i chyb k puvodnim podkladum."""

from dataclasses import dataclass, field, replace
from decimal import Decimal
from os.path import commonprefix
import re

from cli_help import ChoiceError, closest
from model_cli import money_json, run_model
from scenario_fields import within
from scenario_ledgers import named_path, standalone
from scenario_matrix import Matrix
from scenario_names import dictionary, field_path, input_names, leading_name, person
from scenario_reader import ScenarioError, Source, plain_path
from scenario_sections import Fields, Section, detailed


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
class Document:
    """Vstup pro model je v data. Oddily navic uchovavaji mista zapisu pro otazky a diagnostiku."""

    site: Source
    series: bool
    data: dict
    version: int
    sections: list[Section] = field(default_factory=list)
    options: Fields = field(default_factory=Fields)
    skipped: list = field(default_factory=list)
    declarations: dict = field(default_factory=dict)
    # Zadani pruzkumu, ktere rozbali model propojeneho planu. Kombinace celych variant z `matrices` jsou bezne oddily.
    surveys: dict[str, Section] = field(default_factory=dict)
    matrices: dict[str, Matrix] = field(default_factory=dict)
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

    def local_path(self, key):
        """Cesta uvnitr jednoho subjektu, bez jeho ID."""
        return key.partition(".")[2] if self.linked else key

    def notes(self):
        """Podklady k vysledkum v poradi variant nebo let, mimo cisty vstup modelu."""
        survey = self.surveys.get(self.data.get("pruzkum"))

        def locate(key):
            return self.local_path(key).startswith(("broker.", "ostatni.skupinyDerivatu.", "volbaVykladu.", "zapocetZahranicniDane"))

        def described(sites):
            values = single_values(sites)
            result = {}
            for key, site in sites.items():
                if locate(key):
                    result[key] = site.position()
                elif key in values and (site.status == "odhad" or site.origin or site.confirmed or site.shift):
                    result[key] = site.annotation()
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
        if self.series or not any(self.local_path(k).startswith(("broker.", "zapocetZahranicniDane"))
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

    def requested_variants(self, names, parents):
        """Pri porovnani pridame k vybranym variantam jejich prime zaklady."""
        wanted = set(names)
        if not wanted:
            return wanted
        bases = {section.name: section.base for section in self.sections}
        for name in names:
            if name not in bases:
                hint = closest(name, bases)
                raise self.site.error(ChoiceError(f"Varianta {name!r} v tomto scénáři není.", hint,
                                                 " Názvy variant zobrazí příkaz otazky."), command=None if hint else "pending")
        if parents and "pruzkum" not in self.data:
            wanted |= {base for name, base in bases.items() if name in wanted and base}
        return wanted

    def select(self, names, ready, pending, parents, views):
        """Podle prikazu ohlasime chybejici hodnoty, preskocime nehotove varianty nebo je ponechame pro otazky."""
        wanted = self.requested_variants(names, parents)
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
        if not self.series and len(kept) != len(self.sections):
            self.retain_variants(kept)

    def retain_variants(self, kept):
        """Zachovame odkazy mezi vybranymi variantami. Ostatni zaklady rozbali Lean."""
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
        prefix = year[0] if year else ""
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
            message = prefix + message.removeprefix(prefix + match[0]).lstrip(": ")
        # Lean vraci navrh neznameho klice jako soucast chyby inputObj.
        issue = site.issue(message, path, "model")
        if hint := re.fullmatch(r"neznámý klíč\. Možná jste mysleli `(\w+)`\.", message.removeprefix(prefix)):
            issue["navrh"] = hint[1]
        return issue
