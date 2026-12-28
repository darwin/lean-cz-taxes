"""Rozsah propojeneho vypoctu, vyber podle ID a srovnani skutecne spocitanych voleb."""

from decimal import Decimal

from linked_receipt import attach_receipts
from linked_review import GROUPS, PURPOSES, active_survey, check, selected, subject, with_survey_base
from linked_sources import attach_view_sources, derived_sources
from model_cli import money_json, run_model
import review
from scenario_fields import input_changes


def add_known(total, amount):
    """Jeden neznamy prevod znamena neznamy soucet v danem smeru."""
    return None if total is None or amount is None else total + amount


def consolidated(row, keys):
    """Pres hranici vyberu tecou jen platby s jednim koncem mimo skupinu a srazky."""
    incoming, outgoing, internal, tax = 0, 0, 0, 0
    for t in row["prevody"]:
        src, dst = t["platce"] in keys, t["prijemce"] in keys
        if src:
            tax = add_known(tax, t["srazka"])
        if src and dst:
            internal += t["hrube"]
        elif dst:
            incoming = add_known(incoming, t["ciste"])
        elif src:
            outgoing = add_known(outgoing, t["ciste"])
    others = sum(row["firmy"][k]["ostatnimHrube"] for k in keys)
    return dict(vnitrniHrube=internal, prijatoCiste=incoming, vyplacenoCiste=outgoing,
                srazkyZnamychPrijemcu=tax, ostatnimHrube=others)


def survey_candidate(result, trial, key):
    """Do poradi vstupuji jen pripustne volby s posouzenymi zahranicnimi prijmy ciloveho subjektu."""
    if "chyba" in trial:
        return None
    row = subject(result, trial, key)
    recipients = row.get("clenove", [key])
    if any(t["kPosouzeni"] and t["prijemce"] in recipients and "statZdroje" in t for t in trial["prevody"]):
        return None
    return row


def survey_groups(result):
    plan = active_survey(result)
    minimize = plan["cil"] == "nejnizsiDan"
    field = PURPOSES["dan" if minimize else "tok"][0]
    groups = {}
    for trial in result["varianty"]:
        selector = {k: trial["volby"][k] for k in plan.get("seskupitPodle", ())}
        group = groups.setdefault(money_json(selector), dict(podle=selector, platne=0, nepripustne=0, nejlepsi=[]))
        row = survey_candidate(result, trial, plan["subjekt"])
        if row is None:
            group["nepripustne"] += 1
            continue
        group["platne"] += 1
        value = row.get(field)
        members = row.get("clenstvi")
        if value is None or group.setdefault("clenstvi", members) != members:
            group["duvod"] = "Chybí srovnatelné výsledky pro všechny přípustné volby."
            continue
        if "hodnota" not in group or (value < group["hodnota"] if minimize else value > group["hodnota"]):
            group.update(hodnota=value, nejlepsi=[])
        if value == group["hodnota"]:
            group["nejlepsi"].append(trial["nazev"])
    for group in groups.values():
        if not group["platne"]:
            group["duvod"] = "Žádná přípustná volba."
        if "duvod" in group:
            group.update(nejlepsi=[], hodnota=None)
    return list(groups.values())


def calculate(data, purpose, subjects, strict, notes=None, skipped=(), *, detailed=False, matrices=(), matrix=None):
    if detailed:
        bundle = run_model(data, "--linked-bundle", parse_float=Decimal)
        result = bundle["data"]
        attach_receipts(result, bundle)
    else:
        result = run_model(data, "propojene", parse_float=Decimal)
    # Kombinace celych variant uz jsou ve vstupu rozepsane, model o jejich pruzkumu nevi.
    result["pruzkumy"].extend(item.definition() for item in matrices if not item.modelled)
    if matrix:
        result["pruzkum"] = matrix.name
    return finish(result, purpose, subjects, strict, notes, skipped)


def attach_estimate(result):
    for variant in result["varianty"]:
        for group in ("osoby", "firmy", "fondy", "domacnosti"):
            for record in variant.get(group, {}).values():
                record["odhad"] = result["odhad"]


def attach_comparisons(result):
    if "zakladPruzkumu" in result:
        result["skupiny"] = survey_groups(result)
    companies = [k for k in result["vyber"] if result["subjekty"][k]["druh"] == "firma"]
    if len(companies) > 1:
        for trial in result["varianty"]:
            if "chyba" not in trial:
                trial["skupinaFirem"] = consolidated(trial, companies)
    by_name = {v["nazev"]: v for v in with_survey_base(result) if v}
    for variant in result["varianty"]:
        if "zaklad" in variant:
            base = by_name[variant["zaklad"]]
            variant["zmeny"] = input_changes(base["udaje"], variant["udaje"])


def finish(result, purpose, subjects, strict, notes=None, skipped=()):
    """Stejne kontroly pro pevnou volbu a kazdou vetev porovnani."""
    if "odhad" in result:
        attach_estimate(result)
    if notes:
        attach_view_sources(result, notes)
    result["vyber"] = selected(result, subjects)
    result["kontrola"] = check(result, purpose, result["vyber"], notes, skipped)
    if strict:
        review.require(result["kontrola"])
    attach_comparisons(result)
    return result


def execute(args, document, notify, term=None, *, detailed):
    if document.series:
        import linked_years
        return linked_years.execute(args, document, notify, term)
    if args.command == "years":
        raise document.site.error("Pro roční plán použijte spocitej.", command="run")
    import linked_output
    notify("Počítám propojené subjekty")
    try:
        if args.command == "dph":
            if args.formy:
                raise ValueError("Pro --formy vyberte samostatnou evidenci DPH.")
            result = run_model(document.data, "propojene", parse_float=Decimal)
            return linked_output.vat(result, document.data["rok"], args, term)
        result = calculate(document.data, args.ucel, args.subjekt, args.strict, document.notes(), document.skipped,
                           detailed=detailed, matrices=document.matrices.values(), matrix=document.matrix)
    except review.Incomplete:
        raise
    except ValueError as error:
        raise document.model_error(error) from None
    return linked_output.render(args, document, result, term)
