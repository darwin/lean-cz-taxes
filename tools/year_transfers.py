"""Prenosy jedne osoby do nasledujiciho roku pro osobni i propojeny plan."""

from fractions import Fraction

from model_cli import EMPLOYMENT_INPUTS, run_model


def amount(cell):
    """Castka z radku tabulky. Pomlcka znamena, ze radek pro variantu neplati."""
    if cell in (None, "-"):
        return None
    if isinstance(cell, dict):
        return Fraction(cell["citatel"], cell["jmenovatel"])
    return Fraction(cell.replace(" ", "").replace(",", ".") if isinstance(cell, str) else cell)


def prior_losses(rows):
    """Skutecne vyuziti i zustatek cteme z vysledku, nikoli z pozadavku uplatnit."""
    for label, value in rows.items():
        if label.startswith("ztrata ") and label.endswith(": pro dalsi rok"):
            year = int(label.split()[1].rstrip(":"))
            yield year, label, value, rows[f"ztrata {year}: uplatneno"]


def savings_claims(parent):
    # Chybny typ ponechame rocni kontrole.
    claims = parent.get("prispevekNaSporeni") if isinstance(parent, dict) else None
    return [claim for claim in claims if isinstance(claim, dict)] if isinstance(claims, list) else []


def december_savings(previous, claims, payers=None):
    """§ 3 odst. 3 zakona c. 324/2025 Sb.: prispevek za prosinec se plati v lednu a cerpa az letosni limit osvobozeni."""
    for slip in (previous.get("prace") or {}).get("vyplaty", []):
        value = slip.get("prispevekNaSporeni", {}).get("castka")
        if slip["mesic"] != 12 or not value:
            continue
        payer = slip["platce"] if payers is None else payers[slip["platce"]]
        yield value, payer, next((claim for claim in claims if claim.get("platce") == payer), None)


def due_advances(previous, year, pending, term):
    # Stejne obdobi jako v platebnim kalendari. Pozdejsi splatnosti pockaji na dalsi rok.
    source = previous["rok"]
    payments = previous["vysledek"]["platby"]
    advances, later = list(pending), []
    amounts = {a["mesic"]: a["castka"] for a in payments.get("zalohyDalsiObdobi") or []}
    if amounts:
        query = {"rok": source, "lhutaPriznani": previous["lhutaPriznani"], "dalsiLhutaPriznani": term}
        if previous["vysledek"].get("odhad"):
            query["odhad"] = previous["vysledek"]["odhad"]
        for due in run_model(query, "terminy")["zalohyDane"]:
            m = due["mesic"]
            if m in amounts:
                target = advances if int(due["den"][:4]) == year else later
                target.append((source, amounts[m], m))
    return advances, later


class PersonalTransfers:
    """Pracovni kopie vstupu a zaznamy o tom, ktera pole jsme doplnili nebo ponechali."""

    def __init__(self, previous, variant, year):
        self.previous = previous
        self.source = previous["rok"]
        self.variant = variant
        self.year = year
        self.carried = []
        self.notes = []

    def record(self, field, value, origin, row):
        self.carried.append({"pole": field, "hodnota": value, "puvod": origin, "zdroj": row})

    def group(self, parent, key, prefix=""):
        # Pri prenosu cteme tyto objekty jeste pred kontrolou rocniho vstupu.
        value = parent.get(key, {})
        if not isinstance(value, dict):
            raise ValueError(f"rok {self.year}: $.varianty[0].{prefix}{key} musí být objekt")
        return value

    def losses(self):
        # § 34 odst. 1: zustatky drivejsich ztrat a letosni ztrata, v poradi od nejstarsi.
        rows = self.previous["vysledek"]["radky"]
        losses = [(year, value, label) for year, label, cell, _ in prior_losses(rows) if (value := amount(cell))]
        current = "nevyuzita letosni ztrata"
        if value := amount(rows.get(current)):
            losses.append((self.source, value, current))
        if not losses:
            return
        if "drivejsiZtraty" in self.variant:
            self.notes.append("drivejsiZtraty jsou zadány ručně, ztráty z předchozích let se nepřenášejí")
            return
        self.variant["drivejsiZtraty"] = []
        for i, (origin, value, label) in enumerate(sorted(losses)):
            # Ztrata se v priznani uvadi v celych Kc, zlomek koruny proto nepreneseme.
            whole = int(value)
            self.variant["drivejsiZtraty"].append({"rok": origin, "zustatek": whole, "uplatnit": whole})
            self.record(f"drivejsiZtraty[{i}].zustatek", whole, origin, label)

    def tax_advances(self, advances, employer):
        if not advances:
            return
        variant, year = self.variant, self.year
        employed = employer or any(key in variant for key in EMPLOYMENT_INPUTS)
        paid = self.group(variant, "platbyDane") if "platbyDane" in variant else None
        if "pausalniRezim" in variant:
            self.notes.append(f"Zálohy podle § 38a za {year} se do paušálního režimu nepřenášejí. "
                              "Při nesplnění § 7a zadejte skutečné úhrady v pausalniRezim.zaplaceneZalohy.")
        elif paid is not None and "ostatniDanoveZalohy" in paid:
            self.notes.append("platbyDane.ostatniDanoveZalohy jsou zadány ručně, zálohy podle § 38a se nepřenášejí")
        elif paid is None and employed:
            self.notes.append("zálohy podle § 38a nepřeneseny: u zaměstnání chybí platbyDane.srazeneZalohy")
        else:
            total = sum(value for _, value, _ in advances)
            # Bez zamestnani zadne srazene zalohy nejsou, objekt plateb proto zalozime se znamou nulou.
            variant.setdefault("platbyDane", {"srazeneZalohy": 0})["ostatniDanoveZalohy"] = total
            for origin, value, due in advances:
                self.record("platbyDane.ostatniDanoveZalohy", value, origin, f"zaloha § 38a splatna v mesici {due}")

    def regime_entry(self):
        """§ 23 odst. 8: vstup do pausalniho rezimu upravuje zaklad predchoziho roku. Bez zadanych stavu se nepocita."""
        business = self.previous["vstup"].get("osvc")
        flat = self.previous["vysledek"]["radky"].get("pausalni: dan rovna pausalni § 7a/1") == "ano"
        if "pausalniRezim" in self.variant and business and not flat and "prechod" not in business:
            self.notes.append(f"Vstup do paušálního režimu zvyšuje základ roku {self.source} o nezaplacené pohledávky "
                              f"(§ 23 odst. 8). Zadejte je v osvc.prechod roku {self.source}, i když jsou nulové.")

    def savings(self, payers):
        variant, year, source = self.variant, self.year, self.source
        # V propojenem planu patri uplatneni prava primo osobe a platce je ID firmy.
        linked = payers is not None
        prefix = "" if linked else "prace."
        claims = savings_claims(variant if linked else variant.get("prace"))
        for value, payer, claim in december_savings(self.previous["vysledek"], claims, payers):
            if claim is None:
                self.notes.append(f"povinný příspěvek na spoření za prosinec {source} ({value} Kč) nepřenesen: "
                                  f"{prefix}prispevekNaSporeni nemá v roce {year} plátce {payer}")
            elif "zaProsinec" in claim:
                self.notes.append(f"{prefix}prispevekNaSporeni.zaProsinec plátce {payer} je zadán ručně, příspěvek z roku {source} se nepřenáší")
            else:
                claim["zaProsinec"] = value
                self.record(f"{prefix}prispevekNaSporeni.zaProsinec", value, source, "příspěvek na spoření za prosinec")

    def insurance(self, month):
        variant, year, source = self.variant, self.year, self.source
        rows = self.previous["vysledek"]["radky"]
        payments = self.previous["vysledek"]["platby"]
        # Prehledy za predchozi rok urcuji zalohy obou pojistnych od mesice po podani.
        business = "osvc" in variant and "pausalniRezim" not in variant
        insurance = self.group(variant, "pojistne")
        worked = payments["duchodoveMesicuVykonu"]
        active = self.previous["vstup"].get("pojistne", {}).get("zdravotniZalohy", {}).get("cinnost")
        # Obe pojistna deli zaklad mesici, v nichz cinnost aspon zcasti trvala.
        # Rozpis zdravotnich zaloh je vyjmenuje, jinak je zna duchodove pojistne.
        months = len(active) if active is not None else worked
        schedules = (
            ("duchodoveZalohy", "danovyZaklad", "dilci zaklad § 7", worked),
            ("zdravotniZalohy", "vymerovaciZaklad", "zdravotni: vymerovaci zaklad § 3a",
             12 if months is None else months))
        for key, base_key, row, months in schedules:
            base = amount(rows.get(row))
            if not business or base is None or not months:
                continue
            if "prehled" in self.group(insurance, key, "pojistne."):
                self.notes.append(f"pojistne.{key}.prehled je zadán ručně, základ z roku {source} se nepřenáší")
                continue
            if month is None:
                self.notes.append(f"pojistne.{key} nepřeneseny: chybí mesicPrehledu roku {year}")
                continue
            schedule = variant.setdefault("pojistne", {}).setdefault(key, {})
            # Prehled uvadi zaklad v celych Kc, zaporny zaklad se do prehledu nepise.
            whole = max(int(base), 0)
            schedule["prehled"] = {"mesic": month, base_key: whole, "mesicuVykonu": int(months)}
            self.record(f"pojistne.{key}.prehled.{base_key}", whole, source, row)
            if key == "zdravotniZalohy" and active is None and worked is None:
                self.notes.append(f"pojistne.{key}.prehled předpokládá činnost po celý rok {source}")
            last = (payments.get(key) or [None])[-1]
            if "dosavadniZaloha" not in schedule and last is not None:
                schedule["dosavadniZaloha"] = last
                self.record(f"pojistne.{key}.dosavadniZaloha", last, source, f"{key}: zaloha za prosinec")
