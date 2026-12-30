"""Jednotne nazvy, hodnoty a odkazy na podklady pro terminal i soukromou zpravu."""

from pathlib import Path
import re

import proofs
import review
from linked_review import GROUPS, PURPOSES, active_survey, checked, comparable_delta, subject
from matrix_report import markdown, refusals
from model_cli import money_json
from presentation import HEADLINES, display, numeric, signed, unbroken, year_list
from report_components import asset, themed
from scenario_fields import displayed_changes, displayed_fields
from scenario_names import field_path, field_value
from scenario_vat import status_lines
from scenario_views import location, notices
from terminal import safe
from view_descriptions import decision_lines, description

LABEL = dict(danPoBonusu="Daň po bonusu", danCelkem="Daň celkem v ČR", odvody="Odvody v ČR",
             tokPoOdvodech="Zbude", tokBrokera="Tok z výpisu brokera", hrubaMzda="Hrubá mzda", vyplaty="Přijato po srážkách",
             hrubePodily="Přijato hrubého", srazka="Srážka z příjmů", socialniZamestnance="Sociální ze mzdy",
             zdravotniZamestnance="Zdravotní ze mzdy", zdravotni="Zdravotní OSVČ", duchodove="Důchodové OSVČ",
             doplatekDane="Doplatek", zahraniciPoSrazce="Samostatně zadaná dividenda po srážce", naklad="Náklady na mzdy", dan="DPPO",
             poDani="Výsledek po dani", nerozdeleno="Zbývá ze staršího zisku", ostatnimHrube="Ostatním hrubého",
             vyplaceno="Vyplaceno hrubého", zbyvaZisk="Zbývá ze zisku", zbyvaMajetek="Zbývá z majetku")
MODE = dict(zahranicniPodil="zahraniční podíl", zahranicniMatka="platba zahraniční matce",
            zahranicniOsvobozeni="doložené osvobození", danPlatce="daň plátce podle § 38s", srazka="srážka", bezVyplaty="bez výplaty", osvobozeno="osvobozeno",
            podminene="podmíněné osvobození", chybiPodklady="chybí podklady k osvobození",
            dodatecnaSrazka="dodatečná srážka", poruseniDrzby="porušení držby, ověřte § 38s",
            plneniFondu="plnění z fondu")

REMITTANCE = dict(socialni="sociální pojistné", zdravotni="zdravotní pojistné", zalohy="zálohy na daň", srazky="srážková daň",
                  sporeni="příspěvky na spoření")
INSURER = dict(vzp="VZP", vozp="VoZP", cpzp="ČPZP", ozp="OZP", zpskoda="ZP Škoda", zpmv="ZP MV ČR", rbp="RBP")


def money(value, sign=False):
    if value is None:
        return "—"
    return (signed(value) if sign else display(value)) + " Kč"


def choice(value):
    if isinstance(value, bool):
        return display(value)
    return money_json(value) if not isinstance(value, str) else value


def choices(result, options):
    subjects = result["subjekty"]
    return {field_path(k, subjects, czech=True): field_value(k, v, subjects, czech=True) for k, v in options.items()}


def assumptions(result, row):
    for key, person in row["osoby"].items():
        if person["doklad"] is not None:
            for view in result["doklady"][person["doklad"]].get("pouziteVyklady", []):
                yield key + " · " + view["id"]
                yield from description(dict(view, puvod=person.get("puvodVykladu", {})), subjects=result["subjekty"])


def origins(result, row):
    base = result.get("zakladPruzkumu", row)
    positions = result["puvod"].get(base["nazev"], {})
    names = result.get("jmenaRadku", {}).get(base["nazev"])
    subjects = result["subjekty"]
    for path, name, value in displayed_fields(row["udaje"], positions, names, subjects):
        source = positions.get(path)
        if path in row.get("volby", {}):
            source = result.get("puvodVoleb", {}).get(path)
        yield f"{name} = {choice(value)}" + (f"  ({location(source)})" if source else "")
    for target, paths in row["odvozeno"].items():
        yield target + "  ←  " + ", ".join(field_path(path, subjects, czech=True) for path in paths)


def payment_notes(row, key):
    for payment in row["firmy"][key]["platby"]:
        if not payment["zaplaceno"]:
            decision = row["udaje"][key]["rozhodnuti"][payment["rozhodnuti"]]
            due = decision["platby"][payment["id"]]["den"]
            yield f"{key} · {payment['id']} · čeká na výplatu {due} · {money(payment['castka'])}"
        if payment["zbytek"]:
            yield f"{key} · {payment['id']} · zbytek po zaokrouhlení {money(payment['zbytek'])}"


def remittances(key, report, detail=False):
    """Odvody ze mzdy za rok, neshody s uhradami a na zadost kazda mesicni platba se splatnosti."""
    year = report["zaRok"]
    kinds = ", ".join(f"{name} {money(year[kind])}" for kind, name in REMITTANCE.items() if kind in year)
    yield f"{key} · odvody ze mzdy za rok {money(year['celkem'])} · {kinds}"
    if year["zbyvaBonus"]:
        yield f"{key} · bonus nezapočtený do konce roku {money(year['zbyvaBonus'])}"
    for p in report["platby"]:
        name = REMITTANCE[p["druh"]] + (f" {INSURER[p['pojistovna']]}" if "pojistovna" in p else "")
        line = f"{key} · {p['mesic']}. měsíc · {name} {money(p['castka'])}"
        if detail:
            parts = [line]
            if "zaFirmu" in p:
                parts.append(f"za firmu {money(p['zaFirmu'])}, ze mzdy {money(p['zeMzdy'])}")
            if "zamestnanci" in p:
                parts.append(", ".join(f"{who} {money(amount)}" for who, amount in p["zamestnanci"].items()))
            if p.get("bonusy") or p.get("prevedenyBonus"):
                parts.append(f"sraženo {money(p['srazeno'])}, bonusy {money(p['bonusy'])}, "
                             f"převedený bonus {money(p['prevedenyBonus'])}")
            parts.append(f"do {p['splatnost']['den']}")
            yield " · ".join(parts)
        if p.get("rozdil"):
            state = "přeplatek" if p["rozdil"] > 0 else "nedoplatek"
            yield f"{line} · uhrazeno {money(p['uhrazeno'])} · {state} {money(abs(p['rozdil']))}"


def accident(key, report, detail=False):
    """Pojisteni odpovednosti firmy za rok a na zadost jednotliva ctvrtleti se splatnosti."""
    rate = str(display(report["sazbaPromile"])).replace(".", ",")
    yield f"{key} · úrazové pojištění za rok {money(report['zaRok'])} · sazba {rate} ‰"
    for p in report["platby"] if detail else ():
        yield (f"{key} · {p['ctvrtleti']}. čtvrtletí · úrazové pojištění {money(p['castka'])} · "
               f"ze základu {money(p['zaklad'])} · do {p['splatnost']['den']}")


def employer_lines(key, firm, detail=False):
    if "mzdoveOdvody" in firm:
        yield from remittances(key, firm["mzdoveOdvody"], detail)
    if "urazovePojisteni" in firm:
        yield from accident(key, firm["urazovePojisteni"], detail)


def employer_summary(result, row):
    for key in result["vyber"]:
        if firm := row.get("firmy", {}).get(key):
            yield from employer_lines(key, firm)


def transfers(row, detail=False):
    for t in row["prevody"]:
        path = f"{t['platce']} → {t['prijemce']} · {t['id']}"
        if "den" in t:
            path += f" · {t['den']} · ze zisku {money(t['zeZisku'])}, z majetku {money(t['zMajetku'])}"
        line = (f"{path} · {MODE[t['rezim']]} · hrubého {money(t['hrube'])}, "
                f"srážka {money(t['srazka'])}, čistého {money(t['ciste'])}")
        if "statZdroje" in t:
            line += f" · zdroj {t['statZdroje']} · {t['mena']} kurzem {t['kurz']}"
        if t.get("vyplacenoDne"):
            line += " · výplata " + t["vyplacenoDne"]
        if t.get("zauctovanoDne"):
            line += " · zaúčtováno " + t["zauctovanoDne"]
        if t.get("overitDne"):
            line += " · kontrola držby " + t["overitDne"]
        if t.get("srazkaDne"):
            line += " · den srážky " + t["srazkaDne"] + " · odvod do " + t["odvodDo"]
        if t.get("zaklad38s"):
            line += f" · základ {money(t['zaklad38s'])}, daň plátce {money(t['danPlatce'])}"
        if t.get("kPosouzeni"):
            line += " · vyžaduje doložení"
        yield line
        for source, part in t.get("rozpis", {}).items():
            yield (f"{t['platce']} · {t['id']} · ze zdroje {source} {money(part['castka'])} · "
                   f"zůstatek {money(part['zustatek'])}")
    for key, firm in row["firmy"].items():
        yield from payment_notes(row, key)
        for c in firm["kontrolyDrzby"]:
            line = f"{key} → {c['prijemce']} · kontrola {c['id']} · {MODE[c['rezim']]}"
            if c["srazka"]:
                line += " · srážka " + money(c["srazka"])
            if "danPlatce" in c:
                line += " · daň plátce " + money(c["danPlatce"])
            yield line
        if detail and firm["mzdoveMesice"]:
            yield (f"{key} · mzdy včetně odvodů {money(firm['naklad'])} · "
                   f"již zaúčtováno {money(firm['zauctovaneMzdy'])} · změna {money(firm['zmenaNakladu'])}")
            for m in firm["mzdoveMesice"]:
                staff = ", ".join(f"{who} {money(amount)}" for who, amount in m["mzdy"].items())
                yield (f"{key} · {m['mesic']}. měsíc · {staff} · sociální firmy {money(m['socialniFirmy'])} · "
                       f"zdravotní firmy {money(m['zdravotniFirmy'])} · "
                       + (f"příspěvky na spoření {money(m['prispevkyNaSporeni'])} · " if "prispevkyNaSporeni" in m else "")
                       + f"náklad {money(m['naklad'])}")
        yield from employer_lines(key, firm, detail)
    for key, info in {**row["osoby"], **row["firmy"]}.items():
        if info.get("dph") is not None:
            state = "již zahrnuto" if info["dphZahrnuto"] else "přeneseno do výpočtu"
            yield f"{key} · tok evidence DPH {money(info['tokDph'])} · {state}"
            yield from (f"{key} · {line}" for line in status_lines(info["dph"])
                       if line.startswith(("Identifikovaná", "Souhrnné")))
    for key, info in row["hypoteky"].items():
        shares = ", ".join(f"{k} {money(v)}" for k, v in info["podily"].items())
        yield f"{key} · po limitu {money(info['poLimitu'])} · {shares} · neuplatněno {money(info['neuplatneno'])}"
    for who, info in row["osoby"].items():
        for k, i in info.get("platci", {}).items():
            yield f"{who} · plátce {i} = {k}"
    if group := row.get("skupinaFirem"):
        yield (f"Skupina firem · vnitřní převody hrubého {money(group['vnitrniHrube'])} · "
               f"zvenčí čistého {money(group['prijatoCiste'])} · ven čistého {money(group['vyplacenoCiste'])} · "
               f"srážky {money(group['srazkyZnamychPrijemcu'])} · ostatním hrubého {money(group['ostatnimHrube'])}")


def best(result):
    if goal := result.get("rozhodnuti"):
        yield from decision_lines(goal)
        return
    if survey := active_survey(result):
        goal = "Nejnižší daň po bonusu" if survey["cil"] == "nejnizsiDan" else "Kde zbude nejvíc"
        yield f"{goal} · {survey['subjekt']}"
    for g in result.get("skupiny", []):
        selected = choices(result, g["podle"])
        key = ", ".join(f"{k} = {choice(v)}" for k, v in selected.items()) or "Všechny možnosti"
        outcome = g.get("duvod") or f"{money(g['hodnota'])} · " + ", ".join(g["nejlepsi"])
        yield f"{key} · {outcome} · přípustných {g['platne']}, vyřazených {g['nepripustne']}"


def views(result, row, detail, all_subjects=False):
    purpose = result["kontrola"]["ucel"]
    survey = active_survey(result)
    keys = list(result["vyber"])
    if all_subjects:
        keys.extend(k for k in result["subjekty"] if k not in keys)
    for k in keys:
        meta = result["subjekty"][k]
        kind = meta["druh"]
        record = subject(result, row, k)
        if not record or kind == "hypoteka":
            continue
        focus = [PURPOSES[purpose][0]] if purpose in PURPOSES and k in result["vyber"] else []
        if not focus and survey and k == survey["subjekt"]:
            focus = ["danPoBonusu" if survey["cil"] == "nejnizsiDan" else "tokPoOdvodech"]
        fields = focus if focus and not detail else list(dict.fromkeys(
            focus + list(HEADLINES[kind]) + (list(LABEL) if detail else [])))
        current = {f: record[f] for f in fields if f in record and
                   (f in focus or f in HEADLINES[kind] or record[f] is not None)}
        delta = row.get("rozdily", {}).get(GROUPS[kind], {}).get(k, {})
        yield k, meta["nazev"] + " [" + k + "]", current, delta


def compact(term, result, command, outcome=None):
    """Vypiseme zvoleny ucel pro kazdy subjekt. Rozdily pochazeji z Leanu."""
    control, items = result["kontrola"], checked(result)
    blocks = [term.line(f"Propojený plán {result['rok']}  ·  v Kč", "bold")]
    if outcome:
        blocks.append(term.pair("Průzkum", outcome.matrix.name))
    elif result["pruzkumy"]:
        blocks.append(term.pair("Průzkumy (--pruzkum)", ", ".join(p["nazev"] for p in result["pruzkumy"])))
    valid = [v for v in result["varianty"] if "chyba" not in v]
    variants = [v for v in valid if command != "diff" or "zaklad" in v or v["nazev"] in result["oddeleno"]]
    if not variants:
        blocks.append("Žádná odvozená varianta.")
    numbers = {v["nazev"]: str(i) for i, v in enumerate(result["varianty"], 1)}
    # Radky od modelu maji jen cisla, popisou je az hodnoty poli. Jejich zaklad je spolecny a mezi variantami neni.
    matrix = outcome.matrix if outcome and outcome.matrix.modelled else None
    settings = {cell.section.name: list(map(matrix.answer, matrix.axes, cell.picks)) for cell in matrix.cells} if matrix else {}
    if matrix:
        blocks.append(term.pair("Základ", matrix.base.name))
    keys = result["vyber"]
    questions = {i["subjekt"]: PURPOSES[i["ucel"]] for i in control["polozky"]}
    for key in keys:
        blocks.append(term.pair(key, f"{result['subjekty'][key]['nazev']} · {questions[key][1]}"))
    rows = []
    for v in variants:
        name = v["nazev"]
        base = v.get("zaklad", result["oddeleno"].get(name))
        row = [numbers[name], *settings.get(name, [name])]
        if command == "diff" and not matrix:
            row.append(numbers.get(base, "—"))
        for key in keys:
            item = items[name, key]
            if command == "run":
                row.append(numeric(item["hodnota"]) if item["uplne"] else "—")
                continue
            row.append(signed(comparable_delta(result, v, key, items)))
        rows.append(row)
    if command == "diff":
        shown = {row[0] for row in rows}
        blocks.extend(term.pair(f"Základ {number}", v["nazev"]) for v in valid if (number := numbers[v["nazev"]]) not in shown)
        blocks.extend(term.line(f"{name} · základ {base} není ve výběru, rozdíl nelze určit.", "warn")
                      for name, base in result["oddeleno"].items())
    headers = ["Č.", *(map(matrix.path_text, matrix.axes) if matrix else ["Varianta"])]
    first = len(headers)
    headers += (["Proti"] if command == "diff" and not matrix else []) + [("Δ " if command == "diff" else "") + k for k in keys]

    def numbered():
        """Bez hodnot poli zustane aspon cislo, pod kterym kombinaci uvadi i JSON a podrobny vypis."""
        short = term.table(["Č.", *headers[first:]], [[row[0], *row[first:]] for row in rows], right=range(1, len(headers)))
        return short + "\n\n" + term.line("Hodnoty polí se na šířku terminálu nevejdou, vypíše je --detail.", "dim")
    blocks.append(term.table(headers, rows, right=range(first, len(headers)), folded=bool(matrix), narrow=numbered if matrix else None))
    if outcome:
        blocks.append("\n".join(refusals(term, outcome)))
    blocks.extend("\n".join(term.line(line) for line in (f"{v['nazev']} · {text}" for text in employer_summary(result, v)))
                  for v in valid)
    blocks.extend([notices(term, *((outcome.notices(control), outcome.groups.owners) if outcome else [control])),
                   term.line("Další částky, změny a převody zobrazí --detail.", "dim")])
    return "\n\n".join(filter(None, blocks))


def compact_years(term, result):
    """Radky spojujeme podle ID. Zmena nazvu ani chybejici rok nesmi posunout castky."""
    periods = [r["rok"] for r in result["roky"]]
    blocks = [term.line(f"Propojený plán {year_list(periods)} · v Kč", "bold")]
    variants, pending, notes = [], [], []
    names, amounts = {}, {}
    for record in result["roky"]:
        year, outcome = record["rok"], record["vysledek"]
        row, = outcome["varianty"]
        variants.append(term.pair(str(year), row["nazev"]))
        for key, label, values, _ in views(outcome, row, False):
            if key in row["firmy"]:
                notes.extend(term.pair(str(year), note, "warn") for note in payment_notes(row, key))
            labels = names.setdefault(key, [])
            if not labels or labels[-1] != label:
                labels.append(label)
            fields = amounts.setdefault(key, {})
            for field, value in values.items():
                fields.setdefault(field, {})[year] = value
        for item in record["prenosy"]:
            if item["stav"] == "kPotvrzeni" and item["subjekt"] in outcome["vyber"]:
                value = item["hodnota"]
                shown = "viz --detail" if isinstance(value, (list, dict)) else display(value)
                pending.append([f"{item['puvod']} → {year}", item["pole"], item["zdroj"], shown])
        notes.extend(term.pair(str(year), note, "warn") for note in record["poznamky"])

    blocks.append("\n".join(variants))
    for key, fields in amounts.items():
        rows = [[LABEL[field], *(numeric(by_year.get(y)) for y in periods)] for field, by_year in fields.items()]
        table = term.table(["Položka", *map(str, periods)], rows, right=range(1, len(periods) + 1))
        blocks.append(term.line(" → ".join(names[key]), "accent") + "\n" + table)
    if pending:
        blocks.append(term.line("Přenosy k potvrzení", "warn") + "\n" +
                      term.table(["Roky přenosu", "Pole", "Důvod", "Hodnota"], pending, right=(3,)))
    # Upozorneni k prenosum uz jsou v tabulce i s hodnotou a duvodem.
    control = result["kontrola"]
    warnings = [w for w in control["upozorneni"] if w["id"] != "prenos.potvrzeni"]
    blocks.extend([notices(term, dict(control, upozorneni=warnings)), "\n".join(notes),
                   term.line("Převody, všechny přenosy a další částky zobrazí --detail.", "dim")])
    return "\n\n".join(filter(None, blocks))


def text(result, command, detail=False):
    rows = result["varianty"]
    lines = [f"Propojený plán {result['rok']} · verze 1 · počet variant {len(rows)}"]
    if result["pruzkum"]:
        lines += [f"Průzkum {result['pruzkum']}", *best(result)]
    elif result["pruzkumy"]:
        lines.append("Dostupné průzkumy (--pruzkum) · " + ", ".join(p["nazev"] for p in result["pruzkumy"]))
    for s in result["kontrola"].get("vynechane", []):
        lines.append("Vynecháno · " + s["nazev"])
    for name, base in result["oddeleno"].items():
        if command == "diff":
            lines.append(f"{name} · základ {base} není ve výběru, rozdíl nelze určit.")
    if command != "check":
        if command == "diff" and not any("zaklad" in v for v in rows) and not result["oddeleno"]:
            lines.append("Žádná odvozená varianta.")
        for row in rows:
            if "chyba" in row:
                lines += ["", row["nazev"] + " · " + row["chyba"], money_json(choices(result, row["volby"]))]
                continue
            if command == "diff" and "zaklad" not in row:
                continue
            title = row["nazev"]
            if "zaklad" in row:
                title += " proti variantě " + row["zaklad"]
            lines += ["", title]
            if detail or command == "show":
                lines.extend("  " + s for s in assumptions(result, row))
            if command == "show":
                lines.extend("  " + s for s in origins(result, row))
            elif "volby" in row:
                lines.extend(f"  {k} = {choice(v)}" for k, v in choices(result, row["volby"]).items())
            elif command == "diff" or detail:
                names = [result.get("jmenaRadku", {}).get(name, {}) for name in (row.get("zaklad"), row["nazev"])]
                for change in displayed_changes(row.get("zmeny", []), result["subjekty"], names):
                    lines.append(f"  {change['pole']}  {choice(change['pred'])} → {choice(change['po'])}")
            for _, label, values, diff in views(result, row, detail, command == "report"):
                lines.append("  " + label)
                for k, value in values.items():
                    delta = "  Δ " + money(diff[k], True) if k in diff else ""
                    lines.append(f"    {LABEL[k]}  {money(value)}{delta}")
            if command in ("show", "report") or detail or "skupinaFirem" in row:
                lines.extend("  " + line for line in transfers(row, detail or command == "report"))
            else:
                lines.extend("  " + line for line in employer_summary(result, row))
    if command == "check":
        questions = {i["subjekt"]: PURPOSES[i["ucel"]][1] for i in result["kontrola"]["polozky"]}
        lines.extend(f"{k} · {q}" for k, q in questions.items())
        lines.append("V pořádku." if result["kontrola"]["srovnatelne"] else "Omezené srovnání.")
    # Tataz veta muze patrit vic variantam a u domacnosti i jejim clenum.
    grouped = {}
    for warning in result["kontrola"]["upozorneni"]:
        field = field_path(warning["pole"], result["subjekty"], czech=True)
        text = f"{review.notice_label(warning)} · {field} · {warning['zprava']}"
        grouped.setdefault(text, {})[warning["nazev"]] = True
    lines.extend(f"{review.everyone(names, result['kontrola']['polozky']) or ', '.join(names)} · {text}"
                 for text, names in grouped.items())
    return "\n".join(safe(line) for line in lines)


def rule_lines(result):
    for name, items in result["pravidla"].items():
        for item in items:
            yield f"{name} · {item['zneni']} · {item['eli']} · {item['text']}"


def survey_parts(outcome, plans, name):
    """Prepinace, tabulka a poradi vychozi kombinace. Nepripustne kombinace dostanou vlastni polozku s duvodem."""
    import matrix_html
    places = {plan["name"]: str(i) for i, plan in enumerate(plans)}
    for cell in outcome.matrix.cells:
        if cell.issues:
            # Nepripustny radek od modelu uz polozku ma, slozena varianta se do vypoctu nedostala.
            place = int(places.setdefault(outcome.name(cell), str(len(plans))))
            plans[place:place + 1] = [{"name": outcome.name(cell), "error": outcome.reasons(cell)}]
    if outcome.matrix.modelled:
        # Radky od modelu maji jen cisla. V seznamu zakladu srovnani proto uvedeme i hodnoty, v poradi prepinacu.
        for cell in outcome.matrix.cells:
            values = map(outcome.matrix.answer, outcome.matrix.axes, cell.picks)
            plans[int(places[outcome.name(cell)])]["title"] = " · ".join([outcome.name(cell), *values])
    start = outcome.start()
    return dict(SURVEY_STYLE=asset("matrix_report.css"), SURVEY_SCRIPT=asset("matrix_report.js"),
                SWITCHES=matrix_html.switches(outcome, lambda cell: [places[outcome.name(cell)]]),
                SURVEY=matrix_html.results(outcome, lambda cell: "", name),
                EFFECTS=matrix_html.effects(outcome)), start and places[outcome.name(start)]


def render(result, html, outcome=None):
    if not html:
        report = text(result, "report", True)
        block = "`" * max(3, max((len(t) + 1 for t in re.findall("`+", report)), default=0))
        data = ["# Soukromá zpráva o propojeném plánu", "", *(line for part in (markdown(outcome) if outcome else ()) for line in (part, "")),
                block + "text", report, block, "", "## Podklady a pravidla", ""]
        for row in result["varianty"]:
            if "chyba" not in row:
                data.extend("    " + safe(s) for s in [row["nazev"], *origins(result, row)])
        data.extend("    " + safe(s) for s in rule_lines(result))
        data.extend(["", "## " + proofs.TITLE, ""])
        data.extend("    " + line for line in proofs.lines(result))
        return "\n".join(data)
    plans = []
    baseline = result.get("zakladPruzkumu")
    for row in ([baseline] if baseline else []) + result["varianty"]:
        item = {"name": row["nazev"], "base": row.get("zaklad")}
        plans.append(item)
        if "chyba" in row:
            continue
        item["lines"] = list(transfers(row, detail="volby" not in row))
        item["assumptions"] = list(assumptions(result, row))
        item["source"] = list(origins(result, row))
        item["subjects"] = []
        for key, name, values, _ in views(result, row, True, True):
            who = subject(result, row, key)
            amounts = {f: str(n) if n is not None else None for f, n in values.items()}
            item["subjects"].append(dict(key=key, name=name, values=amounts, doc=who.get("doklad"),
                                         members=who.get("clenstvi", who.get("clenove"))))
    warnings = {}
    for entry in result["kontrola"]["upozorneni"]:
        field = field_path(entry["pole"], result["subjekty"], czech=True)
        line = " · ".join([review.notice_label(entry), field, entry["zprava"]])
        warnings.setdefault(entry["nazev"], []).append(line)
    parts, start = survey_parts(outcome, plans, result["subjekty"][outcome.subject]["nazev"]) if outcome else ({}, None)
    data = dict(plans=plans, count=len(outcome.matrix.cells) if outcome else None, start=start, focus=result["vyber"], year=result["rok"],
                survey=result["pruzkum"], best=[] if outcome else list(best(result)), goal=result.get("rozhodnuti"), labels=LABEL,
                warnings=warnings, docs=result["doklady"],
                rules=list(rule_lines(result)), notes=[v["text"] for v in result["vyklady"].values()],
                proofs=list(proofs.lines(result)), proofTitle=proofs.TITLE)
    template = themed(Path(__file__).with_suffix(".html").read_text(encoding="utf-8"))
    parts["DATA"] = unbroken(money_json(data)).replace("<", "\\u003c")
    # Vsechny nahrady najednou, aby se nic nenahradilo uvnitr nazvu a jinych uzivatelskych dat.
    return re.sub(r"__(DATA|SWITCHES|EFFECTS|SURVEY(?:_STYLE|_SCRIPT)?)__", lambda match: parts.get(match[1], ""), template)
