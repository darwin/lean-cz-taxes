"""Vyber subjektu, rozsah odpovedi a srovnatelnost variant propojeneho planu."""

from cli_help import ChoiceError, closest
import omissions
from presentation import flat_notices
import review
from scenario_fields import within
from scenario_vat import assumption_notices


GROUPS = {"osoba": "osoby", "firma": "firmy", "domacnost": "domacnosti",
          "sverenskyFond": "fondy", "hypoteka": "hypoteky", "zahranicniSubjekt": "zahranici"}
PURPOSES = {**review.PURPOSES, "vyplaty": ("vyplaty", "přijato po srážkách"),
            "dppo": ("dan", "daň firmy"), "vysledek": ("poDani", "výsledek po dani")}


def subject(result, row, key):
    group = GROUPS[result["subjekty"][key]["druh"]]
    return row.get(group, {}).get(key, {})


def checked(result):
    """Kontroly vysledku podle nazvu a subjektu. Zaklad pruzkumu poli mezi variantami neni, ma proto misto nazvu None."""
    items = {(i["nazev"], i["subjekt"]): i for i in result["kontrola"]["polozky"]}
    if "zakladPruzkumu" in result:
        first = next(v for v in result["varianty"] if "chyba" not in v)
        pair = dict(result, varianty=[first, result["zakladPruzkumu"]])
        # Srovnatelny je, jen kdyz ma domacnost tytez cleny jako v kombinacich.
        for key, purpose in {i["subjekt"]: i["ucel"] for i in items.values()}.items():
            items[None, key] = check(pair, purpose, [key])["polozky"][1]
    return items


def comparable_delta(result, row, key, items):
    """I v rezimu auto je rozdil platny jen pro stejny ucel a srovnatelne subjekty."""
    item, base = items[row["nazev"], key], None if "volby" in row else row.get("zaklad")
    if not item["srovnatelne"] or not items.get((base, key), {}).get("srovnatelne"):
        return None
    return subject(result, row.get("rozdily", {}), key).get(PURPOSES[item["ucel"]][0])


def active_survey(result):
    return next((s for s in result["pruzkumy"] if s["nazev"] == result["pruzkum"]), None)


def with_survey_base(result):
    """Zaklad pruzkumu neni mezi kombinacemi, ale ma vlastni vstupy a muze byt zakladem rozdilu."""
    yield from result["varianty"]
    if base := result.get("zakladPruzkumu"):
        yield base


def selected(result, requested):
    if len(set(requested)) != len(requested):
        raise ValueError("ID v --subjekt se opakuje.")
    keys = [k for k, s in result["subjekty"].items() if s["druh"] != "hypoteka"
            and any(subject(result, v, k) for v in result["varianty"])]
    if not requested:
        if survey := active_survey(result):
            keys.sort(key=lambda k: k != survey["subjekt"])
        return keys
    valid = [v for v in result["varianty"] if "chyba" not in v]
    for key in requested:
        if key not in result["subjekty"] or result["subjekty"][key]["druh"] == "hypoteka":
            raise ChoiceError("Neznámý subjekt. Vyberte osobu, domácnost, firmu nebo fond.", closest(key, keys),
                              " Dostupná ID – " + ", ".join(keys) if keys else "")
        if valid and not any(subject(result, v, key) for v in valid):
            raise ValueError(f"{key} je pouze v evidenci, nemá vlastní výpočet.")
    return list(requested)


KINDS = {"osoba": "osobu", "domacnost": "domácnost", "firma": "firmu", "sverenskyFond": "svěřenský fond"}


def chosen_purpose(kind, rows, purpose):
    def available(field):
        return any(row.get(field) is not None for row in rows)

    if kind in ("firma", "sverenskyFond"):
        allowed = ("vyplaty", "dppo", "vysledek")
        auto = "dppo" if available("dan") else "vyplaty"
    else:
        allowed = (*review.PURPOSES, "vyplaty")
        auto = "tok" if available("tokPoOdvodech") else "dan" if available("danPoBonusu") else "vyplaty"
    if purpose == "auto":
        return auto
    if purpose not in allowed:
        raise ValueError(f"Pro {KINDS.get(kind, kind)} vyberte --ucel z možností " + ", ".join(allowed) + ".")
    return purpose


def purposes(result, valid, keys, purpose):
    """U tehoz ID musi i automaticka volba merit ve vsech variantach tutez velicinu."""
    if not valid or not keys:
        reason = result["varianty"][0].get("chyba", "Ověřte údaje a vazby.")
        # Poradi kombinace v modelu by uzivateli nic nereklo. Misto nej ukazeme na zapis pruzkumu.
        place = f"$.pruzkumy[{result['pruzkumy'].index(survey)}]: " if (survey := active_survey(result)) else ""
        raise ValueError(f"{place}Žádná přípustná kombinace s vypočitatelným subjektem. " + reason.replace("$.volby[0].udaje.", ""))
    questions = {k: chosen_purpose(result["subjekty"][k]["druh"], [subject(result, v, k) for v in valid], purpose)
                 for k in keys}
    if (goal := result.get("rozhodnuti")) and (goal["subjekt"] not in keys or purpose not in ("auto", "tok")):
        raise ValueError("Pro cíl nejnizsiVyplata vyberte osobu z průzkumu a --ucel tok nebo auto.")
    if (survey := active_survey(result)) and purpose == "auto" and survey["subjekt"] in keys:
        questions[survey["subjekt"]] = review.GOALS[survey["cil"]]
    return questions


def assumptions(result, who, key, notice):
    if "odhad" in result:
        estimate = result["odhad"]
        notice(f"Použita pravidla roku {estimate['pravidlaRoku']}. "
               f"Předpoklady v Kč – průměrná mzda {estimate['prumernaMzda']}, "
               f"minimální mzda {estimate['minimalniMzda']}, rozhodný příjem dohody "
               f"{estimate['rozhodnyPrijemDohody']}.", "pravidla.odhad", "predpoklad")
    for entry in assumption_notices(who["dph"], key + ".") if who.get("dph") else ():
        notice(entry["zprava"], entry["id"], entry["druh"], entry["pole"])
    for card in who.get("evidenceMajetku", []):
        if "predpoklad" in card:
            notice(f"Majetek {card['id']}. {card['predpoklad']}", "majetek.vyrazeni", "predpoklad", key + ".dppo.majetek")
    for control in who.get("kontrolyDrzby", []):
        if control["rezim"] in ("podminene", "poruseniDrzby"):
            notice(f"Platba {control['id']} → {control['prijemce']}. " +
                   control.get("postup", f"Ověřte držbu k {control['overitDne']}."),
                   "drzba.kontrola", "predpoklad")


def missing_amount(variant, who, members, question):
    field, description = PURPOSES[question]
    reasons = [who["duvod"]] if "duvod" in who else []
    for member in members:
        record = variant["osoby"].get(member, {})
        if record.get(field) is None:
            reasons.extend(f"{member} – {message}" for message in record.get("upozorneni", []))
    unknown = f"Nelze určit, {description}. " if question == "tok" else f"Nelze určit {description}. "
    return unknown + (" ".join(reasons) or "Ověřte podklady a režim plateb.")


def transfer_notices(transfers, notice):
    for t in transfers:
        if t["rezim"] == "podminene":
            notice(f"Plátce {t['platce']} musí ověřit držbu k {t['overitDne']}.", "drzba", "predpoklad")
        if t["kPosouzeni"]:
            message = t.get("postup", "Doložte podmínky osvobození nebo původ majetku.") + (
                f" Převod {t['platce']} → {t['prijemce']}, platba {t['id']}.")
            if "statZdroje" in t:
                notice(message, "zahranici.chybi", "nesrovnatelne")
            else:
                notice(message, "prevod", "predpoklad")


def receipt_notices(record, member, item, notice):
    personal = item["subjekt"] == member and item["hodnota"] == record["castky"]["tokPoOdvodech"]
    for code, message in flat_notices(record, item["ucel"], item["uplne"], personal=personal):
        notice(message, code, "predpoklad", member + ".pausalniRezim.pasmo")
    if record.get("broker", {}).get("hotovost", {}).get("stav") == "neovereno":
        notice("Hotovost na účtu nebyla ověřena proti zůstatkům.", "broker.hotovost", "predpoklad",
               member + ".broker.zustatky")
    for view in record.get("pouziteVyklady", []):
        notice(f"Hypotéza {view['nazev']} pro {member} ({view['id']}, revize {view['revize']}). "
               + view["predpoklad"] + " " + " ".join(view["omezeni"]), view["id"], "predpoklad",
               member + "." + view.get("pole", "volbaVykladu.seskupeni"))
    for change in record["korekce"]:
        if not change["overeno"]:
            notice(f"Korekce {change['id']} není ověřena pro tento rok.", "korekce", "predpoklad")


def effective(variant, receipts):
    """Zadani, jak ho pouzil vypocet. Neplati v nem nesplneny pausalni rezim a u uveru je i uplatneny strop uroku."""
    values = dict(variant["udaje"])
    # Osoba, o ktere scenar nic nerika, v udajich chybi.
    values.update((member, review.used(values.get(member, {}), record)) for member, record in receipts)
    values.update((key, {**values[key], **loan}) for key, loan in variant["hypoteky"].items())
    return values


def check_subject(result, variant, key, question, *, membership, section, index):
    """Clenstvi srovnavame s prvni platnou variantou. Upozorneni patri k poradi vysledku, ne varianty."""
    who = subject(result, variant, key)
    field = PURPOSES[question][0]
    amount = who.get(field)
    members = who.get("clenove", [key])
    timeline = who.get("clenstvi", members)
    same = membership.setdefault(key, timeline) == timeline
    transfers = [t for t in variant["prevody"] if t["prijemce"] in members or t["platce"] == key]
    pending = any(t["kPosouzeni"] and "statZdroje" in t for t in transfers)
    receipts = [(member, result["doklady"][doc]) for member in members
                if (doc := variant["osoby"].get(member, {}).get("doklad")) is not None]
    uncapped = [member for member, record in receipts
                if question == "duchodove" and review.over_ceiling(record["vstup"], record)]
    complete = amount is not None and not uncapped
    item = dict(rok=result["rok"], nazev=variant["nazev"], subjekt=key, ucel=question, hodnota=amount,
                oddil=section, uplne=complete, srovnatelne=complete and same and not pending)
    notices = []

    def notice(message, code, severity, path=None):
        notices.append(dict(id=code, druh=severity, rok=item["rok"], nazev=item["nazev"],
                            index=index, pole=path or f"{key}.{field}", zprava=message))

    assumptions(result, who, key, notice)
    given = omissions.of_members(result["subjekty"], effective(variant, receipts), members)
    for code, path, message in omissions.notices(given, item["rok"], question):
        notice(message, code, "predpoklad", path)
    if question == "dan" and amount is not None and who.get("danCelkem") not in (amount, None):
        notice("Část daně je mimo roční přiznání. Pro celkovou daň použijte --ucel dan-celkem.",
               "dan.mimo", "predpoklad")
    if amount is None:
        notice(missing_amount(variant, who, members, question), "subjekt.chybi", "chybi")
    for member in uncapped:
        notice(review.CEILING, "osvc.maximum", "chybi", member + ".pojistne.zakladyZeZamestnani")
    if not same:
        notice("Změnilo se složení domácnosti.", "domacnost.clenove", "nesrovnatelne")
    transfer_notices(transfers, notice)
    for member, record in receipts:
        receipt_notices(record, member, item, notice)
    return item, notices


def check(result, purpose, keys, notes=None, skipped=()):
    items, notices = [], []
    membership = {}
    valid = [v for v in result["varianty"] if "chyba" not in v]
    questions = purposes(result, valid, keys, purpose)
    for index, variant in enumerate(result["varianty"]):
        if "chyba" in variant:
            continue
        section = 0 if "volby" in variant else index
        for key in keys:
            item, messages = check_subject(result, variant, key, questions[key], membership=membership,
                                           section=section, index=len(items))
            items.append(item)
            notices.extend(messages)
    control = dict(ucel=purpose, polozky=items, upozorneni=notices, uplne=all(i["uplne"] for i in items),
                   srovnatelne=all(i["srovnatelne"] for i in items))
    if notes and "volby" in valid[0]:
        # Kazda volba nahradi puvodni pole, tedy i priznak odhadu v zakladu. Zmena proti zakladu ho prevezme.
        options = valid[0]["volby"]
        notes = [{k: v for k, v in notes[0].items() if "zmena" in v or not any(within(k, path) for path in options)}]
    review.annotate(control, notes, skipped)
    return control
