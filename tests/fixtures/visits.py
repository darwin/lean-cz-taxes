"""Prehrani ulozenych planu v mistnim CLI."""

import json
import subprocess

from . import ROOT


def query(path, command, *args, error=False):
    proc = subprocess.run([ROOT / "cz-tax", command, path, *args, "--json"],
                          text=True, encoding="utf-8", capture_output=True, timeout=90)
    if bool(proc.returncode) != error:
        raise AssertionError(f"{command} {path}: {proc.stderr or proc.stdout[:300]}")
    return json.loads(proc.stderr if error else proc.stdout)
