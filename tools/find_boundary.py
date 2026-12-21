#!/usr/bin/env python3
"""Najde hranici celoletni hlavni zivnosti se 60% vydaji a porovna ji s vetou Lean."""

import argparse
import json
import subprocess

from model_cli import MODEL_BIN, run_model
from scan import Series, metric, reached


def scenarios(receipts):
    ordinary = {"osvc": {"zivnost": receipts, "vydaje": "pausal"},
                "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
    flat = {"osvc": {"zivnost": receipts}, "pausalniRezim": {"pasmo": 1}}
    return [ordinary, flat]


def boundary(year):
    cert = json.loads(subprocess.check_output([MODEL_BIN, "hranice-zivnost", str(year)], text=True))
    options = {"rok": year, "korekce": "zadne"}
    series = Series(options, scenarios(0), "osvc.zivnost")
    saving = metric(series, 0, "odvody", 1)

    def point(r):
        ordinary, flat = (v["odvody"] for v in series.at(r))
        return {"trzby": r, "bezne": ordinary, "pausalni": flat, "uspora": ordinary-flat}
    intervals = reached(series, saving, 1, 0, cert["maximum"], 1000)
    if len(intervals) != 1 or intervals[0][0] == 0 or intervals[0][1] != cert["maximum"]:
        raise ValueError("Úspora prvního pásma nezačíná jedinou hranicí uvnitř pásma")
    hi = intervals[0][0]
    if hi != cert["hranice"]:
        raise ValueError(f"Nález {hi} Kč nesouhlasí s větou {cert['veta']}")
    inputs = run_model(dict(options, varianty=scenarios(hi)), "--json")
    if "flat-tax" not in run_model(dict(options, varianty=scenarios(cert["maximum"])))["varianty"][1]["skupiny"]:
        raise ValueError(f"První pásmo není přípustné při {cert['maximum']} Kč")
    return {"rok": year, "pred": point(hi-1), "od": point(hi), "do": cert["maximum"], "veta": cert["veta"],
            "vyklady": {name: note["text"] for name, note in inputs["vyklady"].items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rok", type=int, choices=(2021, 2022, 2023, 2024, 2025, 2026, 2027), default=2026)
    print(json.dumps(boundary(parser.parse_args().rok), ensure_ascii=False))
