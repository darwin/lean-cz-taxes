#!/usr/bin/env python3
"""Najde hranici celoletni hlavni zivnosti se 60% vydaji a porovna ji s vetou Lean."""

import argparse
import json
import subprocess

from model_cli import DPFO, run_model


def scenarios(receipts):
    ordinary = {"osvc": {"zivnost": receipts, "vydaje": "pausal"},
                "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
    flat = {"osvc": {"zivnost": receipts}, "pausalniRezim": {"pasmo": 1}}
    return [ordinary, flat]


def boundary(year):
    cert = json.loads(subprocess.check_output([DPFO, "hranice-zivnost", str(year)], text=True))
    def point(r):
        pair = run_model({"rok": year, "varianty": scenarios(r)})["varianty"]
        ordinary, flat = (v["castky"]["odvody"] for v in pair)
        if "flat-tax" not in pair[1]["skupiny"]:
            raise ValueError(f"První pásmo není přípustné při {r} Kč")
        return {"trzby": r, "bezne": ordinary, "pausalni": flat, "uspora": ordinary-flat}
    lo, hi = 0, cert["maximum"]
    if point(lo)["uspora"] > 0 or point(hi)["uspora"] <= 0:
        raise ValueError("Na koncích pásma chybí obě strany hranice")
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if point(mid)["uspora"] > 0:
            hi = mid
        else:
            lo = mid
    if hi != cert["hranice"]:
        raise ValueError(f"Nález {hi} Kč nesouhlasí s větou {cert['veta']}")
    inputs = run_model({"rok": year, "varianty": scenarios(hi)}, "--json")
    return {"rok": year, "pred": point(lo), "od": point(hi), "do": cert["maximum"], "veta": cert["veta"],
            "vyklady": {name: note["text"] for name, note in inputs["vyklady"].items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rok", type=int, choices=(2025, 2026), default=2026)
    print(json.dumps(boundary(parser.parse_args().rok), ensure_ascii=False))

