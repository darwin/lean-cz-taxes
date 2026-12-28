"""Shodne porovnani radku pro bezny model i zkousky zmen pravidel."""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from case_model import cell
from case_records import CaseError, check_case, require


@dataclass(frozen=True)
class Comparison:
    """Pripad s vybranymi selektory v poradi porovnani."""

    case: dict
    selectors: dict

    def values(self, lookup):
        """Precte porovnavane radky, i kdyz zmeneny model vraci jine hodnoty."""
        values = {}
        for row, selector in self.selectors.items():
            try:
                values[row] = lookup(selector)
            except (KeyError, IndexError, TypeError):
                raise CaseError(f"radek {row}: model nevypsal {selector!r}") from None
        return values

    def compare(self, lookup):
        return self.check_values(self.values(lookup))

    def check_values(self, values):
        """Overi hodnoty nezmeneneho modelu proti zdroji a zapsanym odchylkam."""
        model = self.case.get("odchylky", {}).get("model", {})
        for row, actual in values.items():
            expected = model.get(row, self.case["hodnoty"][row])
            if isinstance(actual, (int, Fraction)) and not isinstance(actual, bool) and isinstance(expected, (int, Decimal)):
                actual, expected = Fraction(actual), Fraction(expected)
            if actual != expected:
                noted = " podle zapsane odchylky" if row in model else ""
                shown = [float(v) if isinstance(v, Fraction) and v.denominator != 1 else v for v in (actual, expected)]
                raise CaseError(f"radek {row} ({self.selectors[row]}): model {shown[0]}, ocekavano{noted} {shown[1]}")
        return len(values), len(model)


def prepare(record, command, selectors, case):
    """Format pripadu a vyber radku se overi jednou pro vsechny vypocty."""
    rows = check_case(record, command, selectors, case)
    return Comparison(case, {row: selectors[row] for row in sorted(rows)})


def required_evidence(rules):
    """Kazde pravidlo musi mit vlastni doklad pro kazde deklarovane obdobi."""
    required = set()
    seen = set()
    for rule in rules:
        key = rule["id"]
        require(key not in seen and rule["overenoProObdobi"], f"Nejedinecna korekce nebo chybejici obdobi: {key}")
        seen.add(key)
        documents = rule.get("dokladyPodleRoku", {})
        required.update((key, documents.get(str(year), rule["doklad"]), year) for year in rule["overenoProObdobi"])
    return required


def evidence(name, case, selectors, changes, original):
    """Doklad musi zmenit i skutecne porovnany radek proti cistemu vypoctu."""
    found = set()
    for key, row in case["overujeKorekce"].items():
        year = case["obdobi"]
        require(any(c["id"] == key and c["overeno"] and year in c["overenoProObdobi"] and c["doklad"] == name
                    and cell(c["presne"]) != cell(c["podleFormulare"]) for c in changes),
                f"{key}: korekce chybi v dokladu nebo nezmenila hodnotu.")
        require(original(selectors[row]) != Fraction(case["hodnoty"][row]),
                f"{key}: radek {row} se shoduje i bez korekci.")
        found.add((key, name, year))
    return found
