"""Shodne porovnani radku pro bezny model i zkousky zmen pravidel."""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from case_records import CaseError, check_case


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
