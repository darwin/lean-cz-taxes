"""Pruchod rozsahem jednoho pole varianty: hodnoty castek, skoky na korunu a useky se stalou sazbou.

Castky modelu jsou po castech linearni funkce vstupu, do kterych zaokrouhleni vnasi drobne schody.
Pruchod proto povazuje usek za primku, kdyz se hodnota uprostred lisi od primky nejvys o toleranci.
Pred hledanim zmen stavu hranic rozdeli rozsah v mistech, kde se meni mez pausalniho pasma.
Mezi vzorky muze kratky usek prehlednout. Zmenu sazby zuzi na usek,
na kterem uz odchylku od primky neodlisi od zaokrouhleni.
"""

from copy import deepcopy
from decimal import Decimal
from fractions import Fraction

from model_cli import single_person_batch
from sensitivity import cash_change, field, number, set_amount

AMOUNTS = ("odvody", "tokPoOdvodech", "danPoBonusu", "zdravotni", "duchodove")
# Schod dane ze zakladu zaokrouhleneho na stovky je nejvys 23 Kc, pojistne se zaokrouhluje na koruny.
TOLERANCE = 40
BATCH = 2000
# Nejvetsi pocet hodnot, ktere pruchod spocita po korune kolem jednoho cile.
EXACT_LIMIT = 20000


class Series:
    """Castky vsech variant v zavislosti na jednom poli. Vysledky si pamatuje a model vola po davkach."""

    def __init__(self, options, scenarios, path, cash="auto"):
        self.options, self.scenarios, self.path, self.cash = options, scenarios, path, cash
        self.start = []
        for scenario in scenarios:
            parent, key = field(scenario, path, create=True)
            value = parent.get(key, 0) if isinstance(parent, dict) else parent[key]
            self.start.append(number(value))
        self.key = key
        self.cache = {}
        self.status = {}
        self.bands = {}
        self.boundaries = {}
        self.names = None

    def changed(self, scenario, start, x):
        altered = deepcopy(scenario)
        set_amount(altered, self.path, Decimal(x))
        return altered

    def load(self, xs):
        missing = sorted(set(xs) - self.cache.keys())
        for i in range(0, len(missing), BATCH):
            chunk = missing[i:i + BATCH]
            variants = [self.changed(s, start, x) for x in chunk for s, start in zip(self.scenarios, self.start)]
            try:
                assessed = single_person_batch(dict(self.options, varianty=variants))["varianty"]
            except ValueError as error:
                # Tutez vadu pole hlasi model u kazde hodnoty davky. Staci prvni z nich.
                raise ValueError(str(error).removeprefix("chyba: ").partition("\n")[0]) from None
            width = len(self.scenarios)
            for j, x in enumerate(chunk):
                self.record(x, assessed[j * width:(j + 1) * width])

    def record(self, x, people):
        """Jedna hodnota pole pro vsechny varianty, vcetne jiz spocitaneho vychoziho bodu."""
        if self.names is None:
            self.names = [v["nazev"] for v in people]
        row = []
        for start, v in zip(self.start, people):
            amounts = dict(v["castky"])
            if amounts["tokPoOdvodech"] is not None:
                amounts["tokPoOdvodech"] += cash_change(self.path, self.key, Decimal(x) - start, self.cash)
            row.append(amounts)
        self.cache[x] = row
        self.status[x] = [{h["id"]: h["splneno"] for h in v["hranice"]} for v in people]
        self.bands[x] = [{h["id"]: (h["mez"], h["deklarace"]) for h in v["hranice"]
                          if h["id"].startswith("pasmo")} for v in people]
        for v in people:
            self.boundaries.update((h["id"], h) for h in v["hranice"])

    def boundary(self, x, variant, name):
        info = self.boundaries[name]
        limit, rule = self.bands[x][variant].get(name, (info["mez"], info["deklarace"]))
        return {"id": name, "ustanoveni": info["ustanoveni"], "deklarace": rule, "mez": limit}

    def coverage(self, lo, hi):
        return "uplny" if len(self.cache) == hi - lo + 1 else "priblizny"

    def at(self, x):
        self.load([x])
        return self.cache[x]


class UnreachableBoundary(ValueError):
    """Platny vstup, od ktereho nelze pri pevnem zakladu dojit k hranici."""


def crossing(series, variant, boundary, limit=10 ** 10):
    """Hleda zmenu stavu po korunach nebo halerich. Pred kazdym krokem nabidne body do spolecne davky."""
    start = series.start[variant]
    cents = series.key == "cpPrijmy" and (start % 1 or number(boundary["hodnota"]) % 1)
    scale = 100 if cents else 1
    series.load([start])
    state = series.status[start][variant].get(boundary["id"])
    if state is None:
        return None
    up = state != (boundary["druh"] == "prah")
    maximum = int(((limit - start) if up else start) * scale)

    def point(offset):
        return start + Decimal(offset if up else -offset) / scale

    def changed(offset):
        return series.status[point(offset)][variant].get(boundary["id"]) != state

    def bracket(offsets, lo):
        # Pri neplatnem pokusu puvodni zaklad nemenime. Zuzime hledani k prvni
        # zmene nebo k prvnimu nepripustnemu kroku, podle toho, co prijde driv.
        points = [point(o) for o in offsets]
        yield points
        try:
            series.load(points)
        except ValueError as error:
            # Sledujeme cestu a jmeno pole, ne ceske zneni hlaseni.
            if ".pojistne.duchodovyUrcenyZaklad " not in str(error):
                raise
            if len(offsets) == 1:
                return lo, offsets[0], True
            mid = len(offsets) // 2
            return (yield from bracket(offsets[:mid], lo)) or (yield from bracket(offsets[mid:], offsets[mid - 1]))
        for offset in offsets:
            if changed(offset):
                return lo, offset, False
            lo = offset
        return None

    step = max(1, int(abs(number(boundary["rezerva"])) * scale))
    # Kdyz pole meni sledovanou velicinu primo, sousedni body kolem rezervy
    # uz v prvni davce rozlisi dosazeni meze a jeji prekroceni.
    ladder = [o for o in (step - 1, step, step + 1) if 0 < o <= maximum]
    total = 0
    while total < maximum:
        total = min(maximum, total + step)
        ladder.append(total)
        step *= 2
    found = yield from bracket(sorted(set(ladder)), 0)
    if not found:
        return None
    lo, hi, blocked = found
    while hi - lo > 1:
        # Pod pevnym zakladem muze byt cely konec davky neplatny. Tam pulime po jednom.
        count = 2 if blocked else min(64, hi - lo)
        inner = [lo + (hi - lo) * k // count for k in range(1, count)]
        lo, hi, blocked = (yield from bracket(inner, lo)) or (inner[-1], hi, blocked)
    if blocked:
        raise UnreachableBoundary("Hranice je mimo přípustný rozsah při zadaném duchodovyUrcenyZaklad.")
    return tuple(sorted((plain(point(lo)), plain(point(hi)))))


def metric(series, variant, amount, against=None):
    """Sledovana castka jedne varianty, pripadne jeji rozdil proti jine variante."""
    missing = f"varianta {{}} nemá částku {amount}, doplňte chybějící vstupy nebo zvolte jinou --castka"

    def value(x):
        row = series.cache[x]
        result = row[variant][amount]
        if result is None:
            raise ValueError(missing.format(variant + 1))
        if against is not None:
            other = row[against][amount]
            if other is None:
                raise ValueError(missing.format(against + 1))
            result -= other
        return Fraction(result)
    return value


def plain(value):
    """Cela castka jako cele cislo, halere jako presne desetinne cislo."""
    value = Fraction(value)
    return int(value) if value.denominator == 1 else Decimal(value.numerator) / Decimal(value.denominator)


def status_flips(series, points):
    """Hodnoty pole, za kterymi nektera hranice modelu zmeni stav. Hleda mezi sousednimi body pruchodu."""
    found = set()
    for a, b in zip(points, points[1:]):
        for i, (first, last) in enumerate(zip(series.status[a], series.status[b])):
            for name in first.keys() & last.keys():
                lo, hi = a, b
                while first[name] != last[name] and hi - lo > 1:
                    inner = sorted({lo + (hi - lo) * k // 64 for k in range(1, 64)} - {lo, hi})
                    series.load(inner)
                    for mid in inner:
                        if series.status[mid][i].get(name) != first[name]:
                            hi = mid
                            break
                        lo = mid
                if first[name] != last[name]:
                    found.add(lo)
    return found


def breakpoints(series, values, lo, hi, step, tolerance=TOLERANCE, extra=()):
    """Serazene body, mezi kterymi se zadna ze sledovanych castek neodchyli od primky o vic nez toleranci.

    Sousedni body vzdalene o korunu mohou oznacovat skok. `extra` jsou dalsi hodnoty, ktere krok nesmi minout.
    """
    points = set(range(lo, hi, step)) | {hi}
    for x in extra:
        points.update(p for p in (x, x + 1) if lo <= p <= hi)
    points = sorted(points)
    series.load(points)
    # Pri zmene jedne slozky prijmu muze splneni podilu zmenit samotnou mez
    # pasma. Na obou stranach pak muze byt pasmo splneno, ale mezitim nikoli.
    # Mez i pravidlo pro podil prebira pruchod z rocniho modelu.
    pending = list(zip(points, points[1:]))
    while pending:
        splits = [(a, (a + b) // 2, b) for a, b in pending if b - a > 1 and series.bands[a] != series.bands[b]]
        series.load(m for _, m, _ in splits)
        points.extend(m for _, m, _ in splits)
        pending = [pair for a, m, b in splits for pair in ((a, m), (m, b))]
    points.sort()
    for x in status_flips(series, points):
        points += [x, x + 1]
    points = sorted(set(points))
    series.load(points)
    pending = list(zip(points, points[1:]))
    while pending:
        mids = {(a, b): (a + b) // 2 for a, b in pending if b - a > 1}
        series.load(mids.values())
        following = []
        for (a, b), m in mids.items():
            bent = False
            for value in values:
                line = value(a) + Fraction(value(b) - value(a)) * (m - a) / (b - a)
                if abs(value(m) - line) > tolerance:
                    bent = True
            if bent:
                points.append(m)
                following += [(a, m), (m, b)]
        pending = following
    return sorted(set(points))


def jumps(points, value, tolerance=TOLERANCE):
    """Sousedni koruny, mezi kterymi se castka zmeni o vic nez toleranci."""
    return [(a, b, value(b) - value(a)) for a, b in zip(points, points[1:])
            if b - a == 1 and abs(value(b) - value(a)) > tolerance]


def segments(points, value, tolerance=TOLERANCE):
    """Useky mezi zlomy se sazbou zmeny castky. Zlom je skok nebo bod, ve kterem se zmeni sklon."""
    def deviation(s, k, i):
        a, m, b = points[s], points[k], points[i]
        return abs(value(m) - value(a) - Fraction(value(b) - value(a)) * (m - a) / (b - a))

    def segment(s, i, jump=False):
        a, b = points[s], points[i]
        change = value(b) - value(a)
        return {"od": a, "do": b, "zacatek": plain(value(a)), "konec": plain(value(b)), "zmena": plain(change), "skok": jump,
                "sazba": float(round(Fraction(change) / (b - a) * 100, 2))}

    result, s, i = [], 0, 1
    while i < len(points):
        a, b = points[i - 1], points[i]
        if b - a == 1 and abs(value(b) - value(a)) > tolerance:
            if i - 1 > s:
                result.append(segment(s, i - 1))
            result.append(segment(i - 1, i, True))
            s, i = i, i + 1
            continue
        inner = range(s + 1, i)
        if len(inner) > 96:
            inner = sorted(set(range(s + 1, i, len(inner) // 64)) | set(range(i - 32, i)))
        worst = max(inner, key=lambda k: deviation(s, k, i), default=None)
        if worst is not None and deviation(s, worst, i) > tolerance:
            result.append(segment(s, worst))
            s, i = worst, worst + 1
            continue
        i += 1
    if len(points) - 1 > s:
        result.append(segment(s, len(points) - 1))
    return result


def reached(series, value, target, lo, hi, step, at_most=False, tolerance=TOLERANCE, extra=()):
    """Souvisle intervaly hodnot pole, na kterych castka dosahne cile. Hranice urci po korune."""
    def holds(x):
        return value(x) <= target if at_most else value(x) >= target
    points = breakpoints(series, [value], lo, hi, step, tolerance, extra)
    exact = set()
    for a, b in zip(points, points[1:]):
        low, high = sorted((value(a), value(b)))
        if b - a > 1 and low - tolerance <= target <= high + tolerance:
            # Primka s odchylkou do tolerance muze cil protnout jen tam, kde je k nemu bliz nez tolerance.
            if high - low > 2 * tolerance:
                rate = Fraction(value(b) - value(a), b - a)
                near = sorted(a + (Fraction(target) + shift - value(a)) / rate for shift in (-2 * tolerance, 2 * tolerance))
                first, last = max(a, int(near[0])), min(b, int(near[1]) + 1)
            else:
                first, last = a, b
            if last - first > EXACT_LIMIT:
                raise ValueError(f"Cíl {target} leží v pásmu zaokrouhlení na úseku {first} až {last}; zadej užší rozsah")
            exact.update(range(first, last + 1))
    series.load(exact)
    known = sorted(set(points) | exact)
    intervals, start = [], None
    for i, x in enumerate(known):
        if holds(x):
            if start is None:
                start = x
        elif start is not None:
            intervals.append((start, known[i - 1]))
            start = None
    if start is not None:
        intervals.append((start, known[-1]))
    return intervals
