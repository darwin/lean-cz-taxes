"""Spusti model jineho dodavatele jako ctenare, ktery jen odpovi podle schematu. Nastroje ani soubory nema.

Zaznam pro tools/second_reading.py uklada volajici. Tady je jen to, cim se dodavatele lisi."""

import json
from pathlib import Path
import subprocess
import tempfile

# Bez vestavenych pokynu a nastroju. Nastroj finish jen odevzda odpoved podle schematu.
AGENT = """---
name: ctenar
description: Rozhoduje případy jen podle textu zadání.
tools: ["finish"]
excludeDefaultComponents: true
commandExecutionPolicy: "off"
---

# System Prompt

Rozhoduj jen podle textu zadání.
"""


def json_lines(text):
    return [json.loads(line) for line in text.split("\n") if line.startswith("{")]


def failure(result):
    return ValueError("Druhý čtenář neodpověděl. " + (result.stderr or result.stdout)[-1500:])


def ask_openai(prompt, model, effort, folder):
    """Codex bez nastaveni uzivatele, site a prava zapisu."""
    schema, answer, work = folder / "schema.json", folder / "odpoved.json", folder / "slozka"
    result = subprocess.run(
        ["codex", "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
         "--sandbox", "read-only", "--web-search", "disabled", "--no-subagents", "--model", model, "--effort", effort,
         "--json", "--output-schema", schema, "-o", answer, "-C", work, "-"],
        input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=work)
    if result.returncode or not answer.exists():
        raise failure(result)
    events = json_lines(result.stdout)
    used = {event["item"]["type"] for event in events if "item" in event} - {"agent_message", "reasoning"}
    usage = next((event["usage"] for event in reversed(events) if "usage" in event), None)
    return json.loads(answer.read_text(encoding="utf-8")), usage, used


def ask_google(prompt, model, effort, folder):
    """Antigravity CLI s agentem, ktery umi jen odpovedet."""
    work = folder / "slozka"
    (work / ".agents/agents").mkdir(parents=True)
    (work / ".agents/agents/ctenar.md").write_text(AGENT, encoding="utf-8")
    result = subprocess.run(
        ["agy", "--agent", "ctenar", "--sandbox", "--disable-slash-commands", "--model", model, "--effort", effort,
         "--output-format", "stream-json", "--json-schema", folder / "schema.json", "--print-timeout", "10m", "-p", prompt],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", cwd=work)
    events = json_lines(result.stdout)
    final = next((event["result"] for event in events if event["event"] == "result"), {})
    if result.returncode or not final.get("structured_output"):
        raise failure(result)
    started = next((event["init"].get("model") for event in events if event["event"] == "init"), None)
    if started not in (None, model):
        raise ValueError(f"Místo modelu {model} odpověděl {started}")
    steps = [event["step_update"] for event in events if event["event"] == "step_update"]
    used = {step.get("tool_name", step["step_type"]) for step in steps} - {"user_input", "agent_response", "finish"}
    return final["structured_output"], final.get("usage"), used


def provider(model):
    """Prikaz a funkce podle jmena modelu. Antigravity nabizi i Claude, ten ale pravidla pise."""
    if model.startswith("gemini-"):
        return "agy", ask_google
    if model.startswith("gpt-"):
        return "codex", ask_openai
    raise ValueError(f"Model {model} druhým čtenářem být nemůže. Použijte gemini-… nebo gpt-….")


def version(model):
    command, _ = provider(model)
    result = subprocess.run([command, "--version"], capture_output=True, text=True, encoding="utf-8", check=True)
    return f"{command} {result.stdout.split()[-1]}"


def ask(prompt, schema, model, effort):
    """Odpoved podle schematu a spotreba, jak ji uvedl dodavatel. Odpoved, pri ktere model pouzil nastroj, neplati."""
    _, run = provider(model)
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "slozka").mkdir()
        (folder / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
        answer, usage, used = run(prompt, model, effort, folder)
    if used:
        raise ValueError(f"Druhý čtenář použil nástroje ({', '.join(sorted(used))}), odpověď proto neplatí")
    return answer, usage
