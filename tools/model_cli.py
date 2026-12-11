"""Volani sestaveneho modelu pro lokalni porovnani scenaru."""

import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DPFO = ROOT / ".lake/build/bin/dpfo"


def run_model(data, command="--data"):
    proc = subprocess.run([DPFO, command, "-"], input=json.dumps(data, ensure_ascii=False),
                          text=True, encoding="utf-8", capture_output=True)
    if proc.returncode:
        raise ValueError(proc.stderr.strip())
    return json.loads(proc.stdout)


def read_scenarios(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    run_model(data)
    return data


def differences(before, after):
    return {k: (None if before[k] is None and after[k] is None else (after[k] or 0) - (before[k] or 0))
            for k in before}

