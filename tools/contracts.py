"""Udalosti derivatu po dedeni. Prubeh pozice, prepocty a vyrazeni urcuje Lean."""

from decimal import Decimal

from model_cli import money_json, run_model


def inspect(document, args):
    if document.series:
        raise ValueError("Pro samostatnou kontrolu kontraktů vyberte roční plán.")
    values = run_model(dict(varianty=document.data["varianty"]), "rozbal", parse_float=Decimal)
    result = []
    for row, notes in zip(values, document.notes()):
        people = row["udaje"] if document.linked else {"poplatnik": row}
        for key, who in people.items():
            broker = who.get("broker", {})
            if "kontrakty" not in broker or (args.subjekt and key not in args.subjekt):
                continue
            prefix = (key + "." if document.linked else "") + "broker."
            origin = {path: site for path, site in notes.items() if path.startswith(prefix)}
            audit = run_model(dict(rok=document.data["rok"], broker=broker), "kontrakty", parse_float=Decimal)
            result.append(dict(nazev=row["nazev"], subjekt=key, puvod=origin, **audit))
    if not result:
        raise ValueError("Chybí broker.kontrakty u vybrané osoby.")
    errors = [f"{v['kontrakt']} · {v['duvod']}" for row in result for v in row["vynechane"]]
    if args.strict and errors:
        raise ValueError("\n".join(errors))
    if args.json:
        return money_json(dict(rok=document.data["rok"], varianty=result))
    lines = []
    for row in result:
        lines.append(f"{row['nazev']} · {row['subjekt']} · pohyby kontraktů podle výpisu v Kč")
        for p in row["pozice"]:
            lines.append(f"  {p['kontrakt']} · {p['otevreni']} → {p['uzavreni']} · tok {p['tok']}")
        for skipped in row["vynechane"]:
            lines.append(f"  Vynecháno {skipped['kontrakt']} ({', '.join(skipped['udalosti'])}) · {skipped['duvod']}")
        lines.append(f"  Dílčí tok {row['dilciTok']} · celkem neurčeno" if row["celkem"] is None
                     else f"  Celkem {row['celkem']}")
    return "\n".join(lines)
