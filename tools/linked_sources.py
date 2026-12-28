"""Cesty k podkladum odvozenych poli a pouzitych vykladu v propojenem planu."""

from model_cli import view_fields, view_sources
from scenario_fields import ancestors, leaves


def attach_view_sources(result, notes):
    """Sdileny doklad muze mit v kazde variante jiny puvod vstupu."""
    for i, row in enumerate(result["varianty"]):
        origin = notes[0 if "volby" in row else i]
        for member, person in row.get("osoby", {}).items():
            doc = person["doklad"]
            if doc is not None and (views := result["doklady"][doc].get("pouziteVyklady")):
                person["puvodVykladu"] = view_sources(views, origin, member + ".")


def broker_sources(row, who, audit, prefix, link):
    base = f"{who}.broker."
    method = base + "metodaKurzu"
    for index, key in enumerate(audit["prodeje"]):
        link(prefix + f"ostatni.akcie[{index}]", method, base + "vsechnyProdeje", base + "udalosti." + key)
    for index, total in enumerate(audit["soucty"]):
        paths = [method, base + "zaklad", base + "potvrzeni." + total["stat"]]
        paths.extend(base + "udalosti." + key for key in total["udalosti"])
        link(prefix + f"zapocetZahranicniDane[{index}]", *paths)
        target = "kapital.ostatni" if "kapital" in audit["vstup"] else "samostatnyZaklad.zahranicniDividendy"
        link(prefix + target, *paths)
    if row["osoby"][who]["tokBrokera"] is not None:
        paths = [f"{who}.tokBrokera"]
        if row["udaje"][who]["tokBrokera"] == "podleVypisu":
            paths.extend([method, base + "udalosti"])
        link(f"osoby.{who}.tokBrokera", *paths)


def wage_sources(row, who, employers, prefix, link):
    wages = [f"{firm}.mzda.{who}" for firm in employers]
    link(prefix + "prace", f"{who}.prohlaseniU", *wages)
    for firm in employers:
        link(f"firmy.{firm}.naklad", *wages, f"{who}.prispevekNaSporeni")
        if "mzdoveOdvody" in row["firmy"][firm]:
            link(f"firmy.{firm}.mzdoveOdvody", f"{firm}.mzda.{who}", f"{firm}.uhrazeneOdvody",
                 *(f"{who}.{field}" for field in ("prohlaseniU", "pojistovna", "detiUPlatce", "slevyPojistneho", "prispevekNaSporeni")))
        if "urazovePojisteni" in row["firmy"][firm]:
            link(f"firmy.{firm}.urazovePojisteni", f"{firm}.mzda.{who}")


def household_sources(row, who, prefix, link):
    data = row["udaje"]
    for home in row["domacnosti"]:
        children = [f"{home}.deti.{child}" for child, claim in data[home].get("deti", {}).items()
                    if claim["uplatnuje"] == who or isinstance(claim["uplatnuje"], dict) and who in claim["uplatnuje"]]
        if children:
            link(prefix + "osobni.deti", f"{home}.clenove", *children)
    for loan, split in row["hypoteky"].items():
        if who in split["podily"]:
            link(prefix + "odpocty.urokyPodilPoLimitu", loan)


def transfer_sources(row, fields, link):
    # U fondu muze plneni zaviset i na tom, kolik drive vycerpali ostatni.
    payments = {}
    for i, t in enumerate(row["prevody"]):
        payer, recipient = t["platce"], t["prijemce"]
        if "statZdroje" in t:
            link(f"prevody[{i}]", f"{t['zahranicniSubjekt']}.platby.{t['id']}",
                 f"{t['zahranicniSubjekt']}.klasifikace")
        elif payer in row["fondy"]:
            previous = payments.setdefault(payer, [])
            previous.append(f"{payer}.plneni.{t['id']}")
            asset = f"{payer}.majetek" + ("." + t["zdroj"] if t.get("zdroj") else "")
            owner = fields.get(asset + ".vyclenil")
            link(f"prevody[{i}]", *previous, asset, f"{payer}.ziskKPlneni", f"{payer}.obmysleni",
                 f"{recipient}.rodice", *([f"{owner}.rodice"] if owner else []))
        else:
            common = [f"{payer}.{k}" for k in ("vyplataZisku", "starsiZisk", "rozhodnyDen", "rozhodnutoDne",
                                               "vyplacenoDne", "zaverkaDne")]
            link(f"prevody[{i}]", f"{payer}.ucast.{recipient}", f"{payer}.rozhodnuti.{t.get('rozhodnuti')}", *common)


def derived_sources(row, docs):
    """Podklady podle cest vyhledame jednim pruchodem. Cesty kazdeho cile seradime az po spojeni vsech zdroju."""
    data = row["udaje"]
    fields = dict(leaves(data))
    by_path = {}
    for key in fields:
        for path in (key, *ancestors(key)):
            by_path.setdefault(path, []).append(key)
    sources = {}

    def link(target, *paths):
        keys = sources.setdefault(target, set())
        for path in paths:
            keys.update(by_path.get(path, ()))

    for who, person in row["osoby"].items():
        index = person["doklad"]
        if index is None:
            continue
        prefix = f"doklady[{index}].vstup."
        if views := docs[index].get("pouziteVyklady"):
            link(f"doklady[{index}].pouziteVyklady", *view_fields(views, who + "."))
        if audit := docs[index].get("broker"):
            broker_sources(row, who, audit, prefix, link)
        if employers := person.get("platci"):
            wage_sources(row, who, employers, prefix, link)
        if data.get(who, {}).get("zahranicniDividenda", {}).get("zahrnout"):
            link(prefix + "samostatnyZaklad", f"{who}.zahranicniDividenda")
            link(prefix + "zapocetZahranicniDane", f"{who}.zahranicniDividenda")
        household_sources(row, who, prefix, link)
    for firm, info in row["firmy"].items():
        if "urazovePojisteni" in info:
            for target in ("naklad", "urazovePojisteni"):
                link(f"firmy.{firm}.{target}", f"{firm}.urazovePojisteni")
    transfer_sources(row, fields, link)
    return {target: sorted(keys) for target, keys in sources.items()}
