"""Pruzkum celych variant. Kazda kombinace je obycejna slozena varianta, skladani i vypocet zustavaji v modelu."""

from dataclasses import dataclass, field
from decimal import Decimal
from itertools import chain, count, product
from math import prod
import re

from cli_help import ChoiceError, closest
from model_cli import money_json, run_model
from presentation import display
import review
from scenario_changes import clash_places, common_path, inner_path
from scenario_fields import related
from scenario_names import diagnostic, field_path, field_value
from scenario_reader import ScenarioError, Source, plain_path
from scenario_sections import Section
from scenario_values import CHANGES, FLAGS, QUOTED, WORD, Change, offset, text_value

LIMIT = 1024
# Samostatna slova z a nebo oddeluji nazvy. Uvnitr nazvu je chranime uvozovkami stejne jako v hlavicce varianty.
NAME_WORD = rf"(?!(?:z|nebo)(?![\w.-])){WORD}"
NAME = rf"(?:{QUOTED}|{NAME_WORD}(?:[ \t]+{NAME_WORD})*)"
OPTIONS = rf"{NAME}(?:\s+nebo\s+{NAME})*"
OFFER = re.compile(rf"(kdyby|volba)\s+({OPTIONS}(?:\s*,\s*{OPTIONS})*)")
OFFER_START = re.compile(r"(kdyby|volba)(?=\s|$)")
OFFER_HELP = ('Za {0} uveďte názvy variant bez uvozovek nebo v rovných uvozovkách, například {0} "Nová zakázka", "Dražší materiál". '
              "Možnosti, které se vylučují, spojte slovem nebo.")
# Cil a volby pro vyber mezi pojmenovanymi kandidaty, ktery kombinace nezkousi.
LOWEST = "nejnizsiVyplata"
PAYOUT = ("kandidati", "firmy", "minimalniPrirustek")
# Slova, ktera by ctecka bez uvozovek nevzala jako text.
RESERVED = {*FLAGS, "null", "NaN", "Infinity", "zdroj", "potvrzeno"}
# Jednotky zmeny ve tvarech pro jednu, dve az ctyri a vic.
UNITS = {"procent": ("%", "%", "%"), "dnu": ("den", "dny", "dnů"), "mesicu": ("měsíc", "měsíce", "měsíců")}
# Co s duvodem stretu, ktery uvedl Lean.
ADVICE = (("jinou hodnotu", "Posuny zapište pomocí += nebo -=, ty se sečtou."), ("odebírá", "Není-li odeber nutné, vynechte ho."),
          ("pevnou částku", "Podíl v % nahraďte částkou."))


@dataclass(frozen=True)
class Axis:
    """Samostatna otazka pruzkumu. Plati nejvys jedna z variant, jinak zustane zaklad. Pole ma vzdy jednu ze svych hodnot."""
    site: Source
    options: tuple
    situation: bool
    path: str = ""

    def entry(self, i):
        """Jedna z hodnot pole a misto jejiho zapisu. U zmeny k nemu patri i jeji zneni."""
        value = self.options[i]
        return value, self.site.changed(change_text(value).replace("= ", "", 1)) if isinstance(value, Change) else self.site


@dataclass
class Cell:
    """Jedna kombinace. `picks` ma pro kazdou otazku poradi vybrane moznosti, None je zaklad. Bez zmeny nema vlastni oddil.
    `variant` je varianta scenare se stejnym obsahem."""
    picks: tuple
    layers: list
    section: Section = None
    variant: Section = None
    issues: list = field(default_factory=list)


class Setting(str):
    """Zapis hodnoty pole. Mezi nazvy variant se od nich lisi oddelovacem."""


def joined(texts):
    """Varianty spojuje znamenko + jako v hlavicce, hodnoty poli carka."""
    names = [text for text in texts if not isinstance(text, Setting)]
    return ", ".join([*([" + ".join(names)] if names else []), *(text for text in texts if isinstance(text, Setting))])


def read_offer(line, site, survey, by_name):
    """Carka oddeluje samostatne otazky, slovo nebo moznosti, ktere se vylucuji."""
    keyword = OFFER_START.match(line)[1]
    if not OFFER.fullmatch(line):
        raise site.error(OFFER_HELP.format(keyword))
    groups = [[[]]]
    for token in re.compile(rf'{QUOTED}|,|[^\s,"]+').finditer(line, len(keyword)):
        if token[0] == ",":
            groups.append([[]])
        elif token[0] == "nebo":
            groups[-1].append([])
        else:
            groups[-1][-1].append(token)
    base = by_name[survey.base]
    used = {name for axis in survey.axes for name in axis.options}
    for group in groups:
        names = []
        for words in group:
            start, end = words[0].start(), words[-1].end()
            at = offset(site, line, start)
            name = text_value(line[start:end], at)
            check_option(name, keyword, at, base, by_name)
            if name in used:
                raise at.error(f"Varianta {name!r} je v průzkumu dvakrát.")
            used.add(name)
            names.append(name)
        survey.axes.append(Axis(site, tuple(names), keyword == "kdyby"))


def check_option(name, keyword, site, base, by_name):
    """Moznost musi k zakladu neco pridat a mit s nim spolecny koren, jinak ji nejde slozit."""
    part = by_name.get(name)
    if not part:
        raise site.error(ChoiceError(f"Varianta {name!r} není dřívější varianta.", closest(name, by_name)))
    if name in base.layers:
        raise site.error(f"Varianta {name!r} už je v základu průzkumu, nic by nezměnila.")
    if not part.base:
        raise site.error(f"Varianta {name!r} nic nemění. Za {keyword} patří jen varianty odvozené pomocí z.")
    if part.layers[0] != base.layers[0]:
        raise site.error(f"Varianta {name!r} vychází z varianty {part.layers[0]!r}, základ průzkumu z varianty {base.layers[0]!r}. "
                         "Kombinovat lze jen varianty odvozené ze stejného základu.")


def change_text(change):
    """Zapis zmeny tak, jak se pise ve scenari."""
    (marker, step), = change.items()
    sign = next(sign for sign, name in CHANGES.items() if name == marker)
    if isinstance(step, dict):
        (unit, amount), = step.items()
        one, few, many = UNITS[unit]
        return f"{sign} {display(amount)} " + (one if amount == 1 else few if 1 < amount < 5 else many)
    return f"{sign} {display(step)}"


def value_text(value):
    """Hodnota tak, aby ji slo ze zpravy opsat zpatky do scenare."""
    if isinstance(value, str):
        return value if re.fullmatch(r"[^\W\d_]\w*", value) and value not in RESERVED else money_json(value)
    if isinstance(value, list):
        # Jedinou castku by mezera rozdelila na dve polozky. Desetinne carky vyzaduji mezi polozkami strednik.
        items = [money_json(item) if len(value) == 1 and type(item) in (int, Decimal) else value_text(item) for item in value]
        return "[" + ("; " if any("," in item for item in items) else ", ").join(items) + "]"
    return display(value) if isinstance(value, (bool, int, Decimal)) else money_json(value)


def quoted(name):
    return money_json(name)


def unused(name, taken):
    """Obsazene jmeno rozlisi poradove cislo."""
    return next(title for title in chain([name], (f"{name} ({n})" for n in count(2))) if title not in taken)


def content(layers, values):
    """Cim se kombinace lisi od zakladu. Poradi pripojenych variant ani zapisu na vysledku nic nemeni."""
    return frozenset(layers), frozenset((path, money_json(value)) for path, (value, _) in values.items())


class Matrix:
    """Pruzkum s okolnostmi, volbami a hodnotami poli. `variants` jsou varianty scenare."""

    def __init__(self, survey, variants, subjects):
        self.survey, self.variants, self.subjects = survey, variants, subjects
        self.name, self.base = survey.name, variants[survey.base]
        self.options = survey.options.as_object()
        grouped = self.options.get("seskupitPodle", [])
        self.fields = [Axis(site, tuple(values) if isinstance(values, list) else (), path in grouped, path)
                       for path, (values, site) in survey.inputs.entries.items()]
        self.axes = [*survey.axes, *self.fields]
        # Samotne hodnoty poli propojeneho planu kombinuje model. Jeho radky dostanou kombinace az po vypoctu.
        self.modelled = subjects is not None and not survey.axes
        self.check_options(grouped)
        self.cells = list(self.arrange())
        self.check_overlap()

    def option_error(self, key, message):
        raise self.survey.options.entries[key][1].error(message, key)

    def check_options(self, grouped):
        """Volby porovnani. Typ a rozsah hodnot overi az vypocet."""
        goal = self.options.get("cil")
        for key in PAYOUT:
            if key in self.options:
                self.option_error(key, f"{key} patří k cíli nejnizsiVyplata, bez řádků kdyby a volba a jen v propojeném plánu.")
        if goal is not None and (goal not in review.GOALS or goal == LOWEST):
            self.option_error("cil", "Vyberte cíl nejnizsiDan" + (f", nejvyssiCistyPrijem nebo {LOWEST}." if self.modelled else
                                                                  " nebo nejvyssiCistyPrijem."))
        if self.subjects is None:
            if "subjekt" in self.options:
                self.option_error("subjekt", "Roční scénář má jediného poplatníka, subjekt vynechte.")
        else:
            for key, what in (("subjekt", "osobu nebo domácnost, jejíž výsledek porovnáváte"),
                              ("cil", "nejnizsiDan nebo nejvyssiCistyPrijem")):
                if key not in self.options:
                    raise self.survey.site.error(f"Průzkum v propojeném plánu vyžaduje {key}. Uveďte {what}.", key)
            if self.subjects.get(self.options["subjekt"], {}).get("druh") not in ("osoba", "domacnost"):
                self.option_error("subjekt", "Vyberte osobu nebo domácnost.")
        if not self.axes:
            raise self.survey.site.error("Průzkum nic nemění. Doplňte kdyby, volba nebo pole se seznamem možností.")
        known = [axis.path for axis in self.fields]
        if not isinstance(grouped, list) or any(path not in known for path in grouped) or len(set(grouped)) != len(grouped):
            self.option_error("seskupitPodle", "Uveďte jen pole, která průzkum mění, každé jednou.")
        for axis in self.fields:
            if not axis.options:
                raise axis.site.error("V průzkumu uveďte neprázdný seznam možností.", axis.path)
            if len({money_json(value) for value in axis.options}) != len(axis.options):
                raise axis.site.error("Stejná možnost je v seznamu dvakrát.", axis.path)

    def arrange(self):
        """Moznost prinese i varianty, ze kterych vychazi. Je-li mezi nimi jina moznost, zkousime ji jen spolecne s ni."""
        counts = [len(axis.options) + (not axis.path) for axis in self.axes]
        if (total := prod(counts)) > LIMIT:
            raise self.survey.site.error(f"{' × '.join(map(str, counts))} = {display(total)} překračuje {display(LIMIT)} kombinací. "
                                         "Zužte výběr.")
        ranges = [(*(() if axis.path else (None,)), *range(len(axis.options))) for axis in self.axes]
        known = self.known()
        for number, picks in enumerate(product(*ranges)):
            layers = list(dict.fromkeys(name for option in self.chosen(picks) for name in self.variants[option].layers
                                        if name not in self.base.layers))
            if any(name in layers and not (i is not None and name in self.variants[axis.options[i]].layers)
                   for axis, i in zip(self.axes, picks) if not axis.path for name in axis.options):
                continue
            values = {axis.path: axis.entry(i) for axis, i in zip(self.axes, picks) if axis.path}
            section = self.survey.combination(f"{self.name}\n{number}", self.base, layers, values) if layers or values else None
            yield Cell(picks, layers, section, known.get(content(layers, values)) if section else None)

    def known(self):
        """Varianty scenare podle obsahu. Kombinaci muze byt i varianta, kterou uzivatel z nabidnute hlavicky vlozil do scenare."""
        pasted, named = {}, {}
        for part in self.variants.values():
            if self.base.name in part.layers[:-1]:
                added = [name for name in part.layers if name not in self.base.layers]
                pasted.setdefault(content(added[:-1], part.inputs.entries), part)
                named[content(added, {})] = part
        return {**pasted, **named}

    def check_overlap(self):
        """Hodnota zkouseneho pole by zmenu z varianty bez upozorneni prepsala. Secist jde jen pevne posuny na obou stranach."""
        added = dict.fromkeys(name for cell in self.cells for name in cell.layers)
        for axis in self.fields:
            for name in added:
                for path, (value, site) in self.variants[name].inputs.entries.items():
                    shifts = (value, *axis.options) if path == axis.path else ()
                    if related(path, axis.path) and not (shifts and all(isinstance(v, Change) and v.fixed for v in shifts)):
                        raise axis.site.error(f"Pole mění i varianta {name!r} ({site.file}:{site.line}), hodnoty z průzkumu by její "
                                              "zápis přepsaly. Na obou místech použijte pevné posuny pomocí += nebo -=, ty se sečtou.",
                                              axis.path)

    def chosen(self, picks):
        """Nazvy zapnutych variant, bez hodnot poli."""
        return [axis.options[i] for axis, i in zip(self.axes, picks) if i is not None and not axis.path]

    def path_text(self, axis):
        return field_path(axis.path, self.subjects, czech=True)

    def option_text(self, axis, i):
        """Nazev varianty, nebo radek s hodnotou pole tak, jak se pise ve scenari."""
        value = axis.options[i]
        if not axis.path:
            return value
        text = change_text(value) if isinstance(value, Change) else (
            "= " + value_text(field_value(axis.path, value, self.subjects, czech=True)))
        return Setting(f"{self.path_text(axis)} {text}")

    def option_texts(self, axes, picks):
        """Nazvy zvolenych moznosti v poradi otazek pruzkumu."""
        return [self.option_text(axis, i) for axis, i in zip(axes, picks) if i is not None]

    def answer(self, axis, i):
        """Moznost bez nazvu pole, ktery uz stoji vedle. Znamenko zustane jen u zmeny."""
        text = self.option_text(axis, i)
        return text.removeprefix(self.path_text(axis) + " ").removeprefix("= ") if axis.path else text

    def texts(self, picks):
        return [self.option_text(axis, i) for axis, i in zip(self.axes, picks) if i is not None]

    def label(self, cell, taken):
        """Jmeno varianty samo oznacuje vzdy tutez variantu. Znamenko + uvnitr jmena chranime uvozovkami."""
        texts = self.texts(cell.picks)
        if not self.fields and len(texts) == 1:
            texts.insert(0, self.base.name)
        return unused(joined([quoted(text) if "+" in text and text in self.variants else text for text in texts]), taken)

    def header(self, cell):
        """Hlavicka, ktera z kombinace udela dalsi variantu scenare. Zmenena pole patri pod ni."""
        # Cislo z modelu se po zmene pruzkumu posune a muze ho uz mit varianta vlozena drive.
        name = unused(cell.section.name, self.variants) if self.modelled else cell.section.name
        lines = [f"varianta {quoted(name)} z " + " + ".join(map(quoted, (self.base.name, *cell.layers)))]
        lines.extend("    " + self.option_text(axis, i) for axis, i in zip(self.axes, cell.picks) if axis.path)
        return "\n".join(lines)

    def dependent(self):
        """Moznosti, ktere vychazeji z jine moznosti, a proto se zkouseji jen spolecne s ni."""
        axes = {name: axis for axis in self.axes if not axis.path for name in axis.options}
        for name, axis in axes.items():
            if needed := [other for other in axes if other in self.variants[name].layers and axes[other] is not axis]:
                yield name, needed

    def definition(self):
        """Pruzkum pro vystup ve stejnem tvaru, v jakem model propojeneho planu vraci pruzkum poli."""
        return dict(nazev=self.name, zaklad=self.base.name, **self.options,
                    kdyby=[list(axis.options) for axis in self.survey.axes if axis.situation],
                    volba=[list(axis.options) for axis in self.survey.axes if not axis.situation],
                    volby=[{"pole": axis.path, "hodnoty": list(axis.options)} for axis in self.fields])

    def purpose(self, requested="auto"):
        """Cil pruzkumu urcuje velicinu, dokud ji uzivatel nevybere sam."""
        return review.GOALS.get(self.options.get("cil"), requested) if requested == "auto" else requested

    def conflicts(self, document, found):
        """Dve varianty se stretnou v kazde kombinaci, ve ktere jsou spolu. Ohlasime je jednou, u hlavicky pruzkumu."""
        groups = {}
        for cell, clash in found:
            names = tuple(sorted({place["varianta"] for place in clash["mista"]}))
            groups.setdefault((names, clash["duvod"], clash["mista"][0]["pole"]), []).append((cell, clash))
        for (names, why, _), entries in groups.items():
            # Trojice, ktera obsahuje uz ohlasenou dvojici, nic noveho nerika.
            if any(set(other) < set(names) for other, _, _ in groups):
                continue
            cell, clash = min(entries, key=lambda entry: len(entry[0].layers))
            advice = [text for reason, text in ADVICE if reason in why]
            if len({axis.situation for axis, i in zip(self.axes, cell.picks) if i is not None and not axis.path}) == 1:
                advice.insert(0, "Vylučují-li se, spojte je na jednom řádku slovem nebo.")
            path = common_path([entry["pole"] for _, entry in entries])
            yield self.survey.site.issue(" ".join([f"Varianty {clash_places(document, clash)[0]} nelze v průzkumu spojit, "
                                                   f"{why.rstrip('.')}.", *advice]), inner_path(document, path))

    def check_fields(self):
        """Pole musi byt uz v zakladu, jinak by stejnou chybou skoncila kazda kombinace."""
        for axis in self.fields:
            if not any(path == axis.path or path.startswith((axis.path + ".", axis.path + "[")) for path in self.base.sources):
                raise axis.site.error("Pole v základu průzkumu není. Zapište ho nejdřív tam.", axis.path)

    def ready(self):
        return [cell for cell in self.cells if cell.section and not cell.issues]

    def adopt(self):
        """Oddily pro vypocet. Predky zakladu potrebuje Lean k jeho rozbaleni, vyber je pak zase vynecha."""
        parents = [self.base]
        while parents[0].base:
            parents.insert(0, self.variants[parents[0].base])
        taken = set(self.variants)
        for cell in self.cells:
            if cell.variant:
                cell.section.name, cell.section.site = cell.variant.name, cell.variant.site
            elif cell.section:
                cell.section.name = self.label(cell, taken)
                taken.add(cell.section.name)
        for cell in self.ready():
            try:
                cell.section.complete(self.variants)
            except ScenarioError as error:
                cell.issues = list(error.issues)
        return [*parents, *(cell.section for cell in self.ready())]

    def admit(self, document):
        """Nepripustna kombinace nezastavi ostatni. Chyba v zakladu nebo v samotne variante ale patri k jejimu zapisu."""
        try:
            found = run_model(document.data, "pripustnost")
        except ValueError as error:
            raise document.model_error(error) from None
        cells = {cell.section.name: cell for cell in self.ready()}
        rejected = set()
        for part, message in zip(document.sections, found):
            if message is None:
                continue
            error = document.model_error(ValueError(diagnostic(document.data, message)))
            cell = cells.get(part.name)
            if not cell or cell.variant:
                raise error
            cell.issues = refusal(document, error)
            rejected.add(part.name)
        document.sections = [part for part in document.sections if part.name not in rejected]
        document.data["varianty"] = [v for v in document.data["varianty"] if v["nazev"] not in rejected]

    def receive(self, document, rows):
        """Radky, ktere rozbalil model, maji stejne poradi jako kombinace. Nepripustne nesou misto vysledku duvod."""
        for i, (cell, row) in enumerate(zip(self.cells, rows)):
            cell.section.name = row["nazev"]
            if "chyba" in row:
                message = row["chyba"].replace(f"$.volby[{i}]", "$.varianty[0]")
                cell.issues = refusal(document, document.model_error(ValueError(diagnostic(document.data, message))))


def refusal(document, error):
    """Duvod nepripustne kombinace. Poradi varianty v prekladu by uzivateli nic nereklo, kombinaci pojmenuje tabulka."""
    return [dict(issue, pole=inner_path(document, plain_path(issue.get("pole", "")))) for issue in error.issues]
