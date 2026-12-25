"""Umele predpisy a citace pro testy kontrol nad znenimi."""

from . import ROOT  # noqa: F401 - zpristupni tools/

from check_references import Law, applicable_citations

ACT = "sb-2000-1"


def law(**versions):
    """Predpis z cest a textu. Zneni `v2024` plati od 1. 1. 2024."""
    nodes = [{f"norma/{path}": text for path, text in rows.items()} for rows in versions.values()]
    return Law([f"{name[1:]}-01-01" for name in versions], nodes, [{path: path for path in rows} for rows in nodes])


def quote(path, text, year, name="pravidlo", **changes):
    return {"ids": [name], "kind": "rule", "source": f"{ACT}_{year}-01-01", "path": f"norma/{path}", "text": text,
            "since": None, "until": None, "year": year, **changes}


def citations(laws, quotes):
    years = {act: {int(v[:4]): [v] for v in law.versions} for act, law in laws.items()}
    return applicable_citations(laws, years, quotes)
