"""Porovnani uplnych rocnich dokladu. Alternativy, jejich podminky a castky dodava Lean."""

from decimal import Decimal

import linked
import proofs
import review
from linked_sources import derived_sources
from model_cli import build_receipt, money_json, run_model
from view_branches import differences, extend_control, loss_balances, metadata, personal


def calculate(data, both, purpose, strict, notes=None, skipped=(), subjects=()):
    try:
        return complete(data, both, purpose, strict, notes, skipped, subjects)
    except ValueError as error:
        if not strict and ("Dílčí přehled" in str(error) or "Viz příkaz kontrakty" in str(error)):
            from contracts import partial
            if result := partial(data, both, purpose, notes, subjects, skipped):
                return result
        raise


def automatic_purpose(data, branches, investor):
    variants = (v for branch in branches for v in branch.get("data", {}).get("varianty", []))
    if investor:
        survey = next((s for s in data.get("pruzkumy", []) if s["nazev"] == data.get("pruzkum")), {})
        if purpose := review.GOALS.get(survey.get("cil")):
            return purpose
        has_flow = any(v["osoby"][investor]["tokPoOdvodech"] is not None for v in variants if "chyba" not in v)
        return "tok" if has_flow else "dan"
    fallback = "dan" if any(b["otazka"] == "foreignCredit.rounding" for b in branches) else "odvody"
    return "tok" if any(v["castky"]["tokPoOdvodech"] is not None for v in variants) else fallback


def annual_request(data, both, purpose, strict, skipped, subjects):
    if (not isinstance(data, dict) or data.get("druh") not in (None, "propojeny")
            or purpose in review.LINKED_PURPOSES):
        raise ValueError("Výklady vyžadují jeden rok a osobní účel porovnání.")
    if subjects and "druh" not in data:
        raise ValueError("--subjekt patří jen k propojenému plánu.")
    if skipped and strict:
        raise ValueError("Přísné porovnání vyžaduje všechny požadované varianty včetně těch s otazníky.")
    bundle = run_model(dict(vstup=data, obeKorekce=both), "--views", parse_float=Decimal)
    investor = bundle.get("subjekt")
    if subjects and list(subjects) != [investor]:
        raise ValueError(f"Pro výklady vyberte investora, --subjekt {investor}.")
    if purpose == "auto":
        purpose = automatic_purpose(data, bundle["vetve"], investor)
    return bundle, investor, purpose


def personal_receipt(computed, bundle, purpose, strict, notes):
    checked = review.annual(computed, purpose)
    review.annotate(checked, notes)
    if strict:
        review.require(checked)
    return dict(build_receipt(computed, bundle, notes), vstup=computed["vstup"], kontrola=checked)


def linked_receipt(computed, bundle, meta, purpose, strict, notes, skipped):
    linked.attach_receipts(computed, bundle)
    receipt = linked.finish(computed, purpose, [meta["subjekt"]], strict, notes, skipped)
    receipt.update(id=meta["id"], revize=meta["revize"], otazka=meta["otazka"], nazev=meta["nazev"])
    for row in receipt["varianty"]:
        if "chyba" not in row:
            row["odvozeno"] = derived_sources(row, receipt["doklady"])
    return receipt


def append_columns(receipt, index, meta, branches, control, baselines):
    year = receipt["rok"]
    investor = meta["subjekt"] if receipt.get("druh") == "propojeny" else None
    checked = receipt["kontrola"]
    choices = {}
    columns = [i for i, v in enumerate(receipt["varianty"]) if "chyba" not in v]
    for original, (i, item) in enumerate(zip(columns, checked["polozky"])):
        row = personal(receipt, i, investor)
        info = meta
        if not investor and meta["otazka"] == "derivatives.contracts" and not row.get("pouziteVyklady"):
            # Stejny rocni zaklad je ve vsech dokladech. V porovnani staci jednou pro kazdy rezim.
            base = baselines.setdefault(meta["korekce"], {})
            if item["nazev"] in base:
                continue
            base[item["nazev"]] = len(branches)
            info = dict(meta, id="bez-kontraktu", nazev="Bez kontraktů", revize=None, bezKontraktu=True)
            view = {}
        else:
            view, = row["pouziteVyklady"]
        credit = {}
        if "zapocet" in view:
            credit = dict(zapocet=view["zapocet"], shodneVyklady=[
                {k: other[k] for k in ("id", "revize", "nazev")} for other in view["shodneVyklady"]])
        choices[original] = info["id"], info["korekce"]
        losses = loss_balances(row["radky"])
        branches.append(dict(info, rok=year, varianta=item["nazev"],
                             stav="spocteno" if item["srovnatelne"] else "neuplne",
                             hodnota=item["hodnota"] if item["srovnatelne"] else None,
                             danPoBonusu=row["castky"]["danPoBonusu"], ztraty=losses,
                             ulozeno=view.get("ulozenaVolba") == info["id"], doklad=index, sloupec=i, **credit))
    extend_control(control, checked, choices)


def compare_baselines(branches, baselines):
    for branch in branches:
        base = baselines.get(branch["korekce"], {})
        if len(base) == 1 and not branch.get("bezKontraktu") and branch["stav"] == "spocteno":
            ref_index, = base.values()
            ref = branches[ref_index]
            if ref["stav"] == "spocteno":
                branch["protiZakladu"] = dict(varianta=ref["varianta"], rozdil=branch["hodnota"] - ref["hodnota"])


def complete(data, both, purpose, strict, notes, skipped, subjects):
    if isinstance(data, dict) and "roky" in data:
        from contract_years import compare
        if skipped:
            raise ValueError("Porovnání vyžaduje všechny dotčené roky.")
        return compare(data, both, purpose, strict, notes, subjects)
    bundle, investor, purpose = annual_request(data, both, purpose, strict, skipped, subjects)
    year = bundle["rok"]
    branches, receipts, baselines = [], [], {}
    control = dict(ucel=purpose, uplne=not skipped, srovnatelne=not skipped, polozky=[], upozorneni=[])
    if skipped:
        control["vynechane"] = list(skipped)
    for batch in bundle["vetve"]:
        meta = metadata(batch, investor or "poplatnik")
        if reason := batch.get("mimoRozsah"):
            if strict:
                raise ValueError(reason)
            control["uplne"] = control["srovnatelne"] = False
            for name in batch["varianty"]:
                branches.append(dict(meta, rok=year, varianta=name, stav="mimoRozsah", duvod=reason))
            continue
        if investor:
            receipt = linked_receipt(batch["data"], bundle, meta, purpose, strict, notes, skipped)
            for row in receipt["varianty"]:
                if "chyba" in row:
                    branches.append(dict(meta, rok=year, varianta=row["nazev"], stav="nepripustne", duvod=row["chyba"]))
        else:
            receipt = personal_receipt(batch["data"], bundle, purpose, strict, notes)
        append_columns(receipt, len(receipts), meta, branches, control, baselines)
        receipts.append(receipt)
    compare_baselines(branches, baselines)
    extra = {k: bundle[k] for k in ("subjekt", "kombinace", "zavery") if k in bundle}
    return dict(druh="vyklady", rok=year, obeKorekce=both, vetve=branches, doklady=receipts, **extra,
                rozdily=list(differences(branches)), kontrola=control)


def execute(args, document):
    from view_report import render
    result = calculate(document.data, args.obe_korekce, document.purpose(args.ucel), args.strict, document.notes(), document.skipped,
                       args.subjekt)
    if args.command == "report":
        return render(result, "html" if args.html else "markdown")
    if args.json:
        return money_json(result)
    return render(result, detail=args.detail) + (proofs.appendix(*result["doklady"]) if getattr(args, "vety", False) else "")
