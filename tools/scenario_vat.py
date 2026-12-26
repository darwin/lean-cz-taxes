"""Vypocet a vypis samostatne evidence DPH."""

from presentation import display, numeric
import scenario_ledgers


def calculate(data, forms=False):
    """Jedno rozbaleni a kontrola evidence pro vypis, snimek i overeni zadani."""
    result, records = [], []
    for record, item, name, solve in scenario_ledgers.inputs(data, "dph"):
        if set(item["dph"]) & {"plneni", "doklad"}:
            raise ValueError(f"{name} vyžaduje evidenci v poli dph bez vlastního roku.")
        if not forms and set(item) != {"dph"}:
            raise ValueError(f"{name} obsahuje pole mimo dph. Pro porovnání právních forem použijte příkaz dph s volbou --formy.")
        vat = solve()
        variant = {"nazev": name, **vat}
        if forms:
            from legal_form import compare, read_business
            variant["srovnani"] = compare(read_business({"rok": data["rok"], **item}, vat))
        result.append(variant)
        records.append(record)
    return {"rok": data["rok"], "varianty": result, "vstup": {"rok": data["rok"], "varianty": records}}


def period_table(term, periods):
    """Vsechna obdobi vcetne nulovych priznani a jejich lhut."""
    rows = []
    for period in periods:
        dates = f"{period['od']} až {period['do']}" + (" · identifikovaná osoba" if "podava" in period else "")
        rows.append([dates, *(numeric(period[key]) for key in ("vystup", "odpocet", "vlastniDan", "nadmernyOdpocet")),
                     period["lhuta"]["den"]])
    return term.line("Přiznání k DPH · v Kč", "bold") + "\n" + term.table(
        ["Období", "Výstup", "Odpočet", "Vlastní daň", "Nadměrný odpočet", "Lhůta"], rows, right=(1, 2, 3, 4), folded=True)


def period_details(period):
    forms = {int(k): row for k, row in period["radky"].items() if isinstance(row, dict)}
    for number, row in sorted(forms.items()):
        if "doklady" not in row:
            yield f"  ř. {number}  {reduced_row(number, row)}"
        for entry in row.get("doklady", []):
            amounts = (f"hodnota {display(entry['zaklad'])} Kč" if "hodnota" in row else
                       f"základ {display(entry['zaklad'])} Kč  DPH {display(entry['dan'])} Kč" +
                       ("  krácený odpočet" if entry.get("kraceny") else ""))
            yield f"  ř. {number}  {entry['id']}  {entry['druh']}  {amounts}"


def text(result, term):
    from legal_form import text as legal_forms
    lines = []
    for vat in result["varianty"]:
        state, cash = vat["konecRoku"], vat["penize"]
        end = f" do {state['platceDo']}" if "platceDo" in state else ""
        start = f"plátcovství od {state['platceOd']}{end}" if state["platceOd"] else "plátcovství nevzniká"
        fmt = numeric if term else display
        lines.append(term.line(f"DPH {result['rok']} · {vat['nazev']}", "bold") if term else vat["nazev"])
        intro = [f"Obrat {fmt(state['obrat'])} Kč, {start}",
                 f"Fakturace {fmt(cash['fakturace'])} Kč, inkaso {fmt(cash['inkaso'])} Kč, tok {fmt(cash['tok'])} Kč",
                 *status_lines(vat)]
        lines.extend(term.block(line) if term else line for line in intro)
        if term and vat["priznani"]:
            lines.append(period_table(term, vat["priznani"]))
        for period in vat["priznani"]:
            if term:
                details = list(period_details(period))
                if details:
                    lines.append(term.line(f"Řádky za období do {period['do']}", "accent"))
                    lines.extend(term.block(line) for line in details)
            else:
                lines.append(f"{period['od']} až {period['do']}  výstup {display(period['vystup'])} Kč  "
                             f"odpočet {display(period['odpocet'])} Kč  daň {display(period['vlastniDan'])} Kč  "
                             f"nadměrný odpočet {display(period['nadmernyOdpocet'])} Kč  lhůta {period['lhuta']['den']}" +
                             ("  identifikovaná osoba" if "podava" in period else ""))
                lines.extend(period_details(period))
        if "srovnani" in vat:
            lines.append(legal_forms(vat["srovnani"], term))
        lines.append("")
    return "\n".join(lines).rstrip()


def assumed(vat):
    """Doklady, u kterych model okolnost jen predpoklada. Spolecny limit prodeje do EU staci pripomenout jednou."""
    limited = False
    for kind, table in (("Prodej", "prodeje"), ("Nákup", "nakupy")):
        for entry in vat[table]:
            if "predpoklad" in entry:
                if entry.get("predpokladPole") in ("kam", "misto"):
                    if limited:
                        continue
                    limited = True
                field = (entry.get("predpokladPole") or
                         ("dodavatel" if table == "nakupy" else "misto" if entry["rezim"] == "mimoTuzemsko" else "odberatel"))
                yield kind, f"dph.{table}.{entry['id']}.{field}", entry


def status_lines(vat):
    """Identifikovana osoba, preneseni danove povinnosti, souhrnna a kontrolni hlaseni a doklady s predpokladem."""
    lines = []
    if who := vat.get("identifikovanaOsoba"):
        lines.append(f"Identifikovaná osoba od {who['od']}" + (f" do {who['do']}" if who["do"] else "") +
                     (f", přihláška do {who['prihlaskaDo']}" if who["prihlaskaDo"] else ""))
    return lines + opening_lines(vat) + reduction_lines(vat) + adjustment_lines(vat) + overdue_lines(vat) + bad_debt_lines(vat) + closing_lines(vat) + transfer_lines(vat) + goods_lines(vat) + consumer_lines(vat) + report_lines(vat) + statement_lines(vat) + [f"{kind} {entry['id']} · {entry['predpoklad']}" for kind, _, entry in assumed(vat)]


def reduced_row(number, row):
    """Radky 33, 34, 51 az 53 a 60, ktere nevznikaji z jednotlivych dokladu."""
    if number == 51:
        return f"mimo koeficient  s nárokem {display(row['sNarokem'])} Kč  bez nároku {display(row['bezNaroku'])} Kč"
    if number == 33:
        return f"oprava daně z nezaplacených prodejů {display(row['opravaDane'])} Kč, údaj výslednou daň nemění"
    if number == 34:
        return f"oprava odpočtu z nezaplacených nákupů {display(row['opravaOdpoctu'])} Kč, údaj výslednou daň nemění"
    if number == 52:
        return f"krácený odpočet {display(row['odpocet'])} Kč z {display(row['kraceny'])} Kč, koeficient {row['koeficient']} %"
    if number == 60:
        parts = ", ".join(f"{x['id']} {display(x['castka'])} Kč" for x in row["majetek"])
        return f"úprava odpočtu z majetku {display(row['uprava'])} Kč ({parts})"
    return f"roční vypořádání {display(row['zmena'])} Kč, koeficient {row['koeficient']} %"


def reduction_lines(vat):
    """Vyporadaci koeficient, ktery platce pouzije i pristi rok, a rocni opravy pomerneho odpoctu."""
    lines = []
    if cut := vat.get("kraceni"):
        lines.append(f"Vypořádací koeficient {cut['vyporadaciKoeficient']} %  s nárokem {display(cut['sNarokem'])} Kč  "
                     f"bez nároku {display(cut['bezNaroku'])} Kč" +
                     (f"  zálohový {cut['zalohovyKoeficient']} %" if cut["zalohovyKoeficient"] is not None else ""))
    for entry in vat["nakupy"]:
        if (share := entry.get("pomer")) and share["skutecny"] is not None:
            lines.append(f"Nákup {entry['id']} · poměr {share['uplatneny']} %, skutečný {share['skutecny']} %, "
                         f"oprava odpočtu {display(share['oprava'])} Kč")
    return lines


def opening_lines(vat):
    """Odpocet z nakupu pred registraci a duvod, proc nevznikl."""
    lines = []
    for entry in vat["nakupy"]:
        if opened := entry.get("registrace"):
            years = f", zbývá {opened['zbyvaLet']} z {opened['lhutaLet']} let" if "zbyvaLet" in opened else ""
            lines.append(f"Nákup {entry['id']} · odpočet při registraci {opened['datum']} {display(opened['odpocet'])} Kč{years}" +
                         (f". {opened['duvod']}" if opened["duvod"] else ""))
    return lines


def adjustment_lines(vat):
    """Vyrovnani odpoctu u zbozi a uprava u majetku i to, ze letos zadna nevysla."""
    lines = []
    for entry in vat["nakupy"]:
        for change in entry.get("vyrovnani", []):
            cut = f", před krácením {display(change['kraceny'])} Kč" if change["kraceny"] else ""
            lines.append(f"Nákup {entry['id']} · vyrovnání odpočtu {change['datum']} {display(change['castka'])} Kč{cut}" +
                         (f". {change['duvod']}" if change["duvod"] else ""))
        if change := entry.get("uprava"):
            whole = "za všechny zbývající roky" if change["jednorazova"] else "za rok"
            lines.append(f"Nákup {entry['id']} · úprava odpočtu {whole} {display(change['castka'])} Kč, "
                         f"zbývá {change['zbyvaLet']} z {change['lhutaLet']} let")
    return lines


def overdue_lines(vat):
    """Odpocet vraceny a obnoveny podle placeni a nakupy, u kterych bez splatnosti nejde vraceni posoudit."""
    lines = []
    for entry in vat["nakupy"]:
        for change in entry.get("neuhrazeno", {}).get("zmeny", []):
            amount = f"{display(abs(change['odpocet']))} Kč" + (" před krácením" if change.get("kraceny") else "")
            supplier = "podleDodavatele" in change
            lines.append(f"Nákup {entry['id']} · {change['datum']} " + (
                f"zvýšení odpočtu {'podle opravy dodavatele' if supplier else 'po zaplacení'} {amount}, "
                f"nejpozději do {change['nejpozdeji']}" if change["odpocet"] > 0
                else f"snížení odpočtu {'podle opravy dodavatele' if supplier else 'kvůli nezaplacené ceně'} {amount}"))
        if waiting := entry.get("neuhrazeno", {}).get("cekaNaDoklad"):
            lines.append(f"Nákup {entry['id']} · až přijde opravný doklad od dodavatele, odpočet se zvýší o {display(waiting)} Kč")
    if undated := vat.get("neuhrazeneNakupy", {}).get("bezSplatnosti"):
        lines.append(f"Bez údajů zaplaceno a splatnost nepoznáme, zda se odpočet vrací: {', '.join(undated)}")
    return lines


CHANGES = {"nedobytnost": "z nezaplacené ceny", "uhrada": "po úhradě", "nahrada": "po přijaté náhradě", "zmenaCeny": "po opravě ceny"}


def bad_debt_lines(vat):
    """Opravy dane z nezaplacenych prodeju a prodeje, u kterych lze opravu po dvou vyzvach nejdriv provest."""
    lines = []
    for entry in vat["prodeje"]:
        debt = entry.get("nedobytnost", {})
        for change in debt.get("zmeny", []):
            lines.append(f"Prodej {entry['id']} · {change['datum']} {'zvýšení' if change['dan'] > 0 else 'snížení'} daně "
                         f"{CHANGES[change['druh']]} {display(abs(change['dan']))} Kč" +
                         (f", opravný doklad do {change['vystavitDo']}" if "vystavitDo" in change else ""))
        if offer := debt.get("moznaOprava"):
            lines.append(f"Prodej {entry['id']} · nezaplaceno {display(offer['neuhrazeno'])} Kč, daň lze po dvou písemných výzvách "
                         f"opravit od {offer['od']}" + (f" do {offer['do']}" if offer["do"] else ""))
    return lines + [text for _, text in unchecked(vat)]


def unchecked(vat):
    """Podminky opravy dane, ktere evidence nezna. Pro vsechny prodeje staci jednou."""
    return [(entry["id"], entry["nedobytnost"]["predpoklad"]) for entry in vat["prodeje"]
            if "predpoklad" in entry.get("nedobytnost", {})][:1]


HELD = {"zasoby": "zásoby", "vUzivani": "drobný majetek", "majetek": "dlouhodobý majetek", "dluh": "neuhrazený nákup"}


def closing_lines(vat):
    """Snizeni odpoctu pri zruseni registrace po nakupech a nakupy, u kterych se predpoklada, ze z nich nic nezbylo."""
    if not (closed := vat.get("zruseniRegistrace")):
        return []
    lines = [f"Zrušení registrace, plátce do {closed['platceDo']}  snížení odpočtu z majetku {display(closed['zMajetku'])} Kč  "
             f"z neuhrazených nákupů {display(closed['zDluhu'])} Kč"]
    for entry in vat["nakupy"]:
        if change := entry.get("zruseni"):
            rest = (f", zbývá {change['zbyvaLet']} z {change['lhutaLet']} let" if "zbyvaLet" in change else
                    f", {change['mesicu']} z 12 měsíců" if "mesicu" in change else "")
            debt = f", z dluhu {display(change['zDluhu'])} Kč" if change["zDluhu"] and change["druh"] != "dluh" else ""
            lines.append(f"Nákup {entry['id']} · {HELD[change['druh']]}, odpočet {display(change['odpocet'])} Kč, snížení "
                         f"{display(change['zDluhu'] if change['druh'] == 'dluh' else change['snizeni'])} Kč{rest}{debt}")
    if closed["neuvedeno"]:
        lines.append(f"Bez údaje zbyvaKeZruseni, bereme jako spotřebované: {', '.join(closed['neuvedeno'])}")
    return lines


def transfer_lines(vat):
    """Kdo priznava dan u dokladu, kde pripadalo v uvahu preneseni danove povinnosti."""
    return [f"{kind} {entry['id']} · {entry['preneseni']['duvod']}" for kind, table in (("Prodej", "prodeje"), ("Nákup", "nakupy"))
            for entry in vat[table] if "preneseni" in entry]


def goods_lines(vat):
    """Kdo a kdy priznava zbozi pres hranice. U dovozu se zaklad dane lisi od ceny."""
    lines = []
    for entry in vat["nakupy"]:
        if customs := entry.get("dovoz"):
            who = "přiznává plátce" if customs["vymeruje"] == "platce" else "vyměřuje celní úřad"
            lines.append(f"Nákup {entry['id']} · dovoz {entry['datum']}, základ daně {display(customs['zaklad'])} Kč, "
                         f"daň {display(entry['dan'])} Kč {who}")
        elif entry.get("odkud") == "jinyStatEU":
            days = ", ".join(event["datum"] for event in entry["udalosti"])
            lines.append(f"Nákup {entry['id']} · pořízení z EU {entry['datum']}, " +
                         (f"daň {display(entry['dan'])} Kč přiznáváte k {days}" if days else "v Česku se nedaní"))
    for entry in vat["prodeje"]:
        if entry["rezim"] in ("dodaniDoEu", "vyvoz"):
            name = "dodání do EU" if entry["rezim"] == "dodaniDoEu" else "vývoz"
            lines.append(f"Prodej {entry['id']} · {name} {entry['uskutecneni']} bez české daně" +
                         (f", přiznáváte k {entry['priznano']}" if entry["priznano"] else ""))
    return lines


KIND = {"zbozi": "zboží", "sluzba": "služba"}


def consumer_lines(vat):
    """Prodej spotrebitelum v EU: soucet pro limit, priznani OSS za ctvrtleti a dan, ktera do OSS nepatri."""
    if not (sold := vat.get("prodejDoEu")):
        return []
    lines = [f"Prodej na dálku a digitální služby do EU {row['rok']}  {display(row['hodnota'])} EUR z limitu {display(sold['limit'])} EUR" +
             (f", daň patří do státu zákazníka od {row['veStateZakaznikaOd']}" if row["veStateZakaznikaOd"] else "")
             for row in sold["roky"]]
    for report in vat.get("oss", {}).get("priznani", []):
        due = "chybí kurz" if report["chybiKurz"] else f"k úhradě {display(report['kUhrade'])} EUR" + (
            f"  k vrácení {display(report['kVraceni'])} EUR" if report["kVraceni"] else "")
        lines.append(f"Přiznání OSS {report['od']} až {report['do']}  {due}  lhůta {report['lhuta']['den']}" +
                     (f"  zaplaceno {display(report['odvedeno'])} Kč" if report["odvedeno"] else "") +
                     (f"  vráceno {display(report['vraceno'])} Kč" if report["vraceno"] else ""))
        lines += [f"  {row['stat']}  {KIND[row['druh']]} {display(row['sazba'])} %  základ {display(row['zaklad'])} EUR  "
                  f"daň {display(row['dan'])} EUR" for row in report["radky"] if row["dan"] is not None]
        lines += [f"  {row['stat']}  oprava za {row['obdobi']['od']} až {row['obdobi']['do']}  daň {display(row['dan'])} EUR"
                  for row in report["opravy"] if row["dan"] is not None]
        lines += [f"  doplňte dph.kurzyOss, {gap['mena']} za euro ve čtvrtletí od {gap['obdobi']}" for gap in report["chybiKurz"]]
    for row in sold["mimoOss"]:
        lines.append(f"Mimo OSS  {row['stat']}  {KIND[row['druh']]} {display(row['sazba'])} %  základ {display(row['zaklad'])} {row['mena']}  "
                     f"daň {display(row['dan'])} {row['mena']} patří přímo tomuto státu" +
                     (f", přihláška do OSS do {sold['prihlaskaDo']}" if sold.get("prihlaskaDo") else ""))
    return lines


def part_name(code):
    return f"{code[0]}.{code[1]}"


def statement_lines(vat):
    """Kontrolni hlaseni jednim radkem, pod nim nasledna a pole, bez kterych ho nejde vyplnit."""
    lines = []
    for report in vat.get("kontrolniHlaseni", []):
        period = f"{report['od']} až {report['do']}"
        for entry in (report, *report.get("nasledna", [])):
            label = (f"Kontrolní hlášení {period}" if entry is report else
                     f"Následné kontrolní hlášení {period}  zjištěno {entry['zjisteno']}")
            due = report["lhuta"]["den"] if entry is report else entry["podatDo"]
            parts = "  ".join(part_name(code) + (f" řádků {len(rows)}" if isinstance(rows, list) else " souhrn")
                              for code, rows in entry["casti"].items())
            lines.append(f"{label}  {parts}  lhůta {due}")
            lines += [f"  doplňte dph.{gap['pole']}" + (f", {gap['zprava']}" if "zprava" in gap else "") for gap in entry["chybi"]]
    if quarterly := next((r["predpoklad"] for r in vat.get("kontrolniHlaseni", []) if "predpoklad" in r), None):
        lines.append(quarterly)
    return lines


def report_lines(vat):
    return [f"Souhrnné hlášení {report['od']} až {report['do']}  {row['dic']}  kód {row['kod']}  "
            f"počet {row['pocet']}  hodnota {display(row['hodnota'])} Kč  lhůta {report['lhuta']['den']}"
            for report in vat.get("souhrnnaHlaseni", []) for row in report["radky"]]


def foreign_notices(vat, prefix):
    """Chybejici kurz pro priznani OSS a dan, kterou evidence do plateb nezapocita."""
    missing = {(gap["mena"], gap["obdobi"]) for report in vat.get("oss", {}).get("priznani", []) for gap in report["chybiKurz"]}
    notes = [dict(id="dph.kurzyOss", druh="predpoklad", pole=prefix + "dph.kurzyOss",
                  zprava=f"Přiznání OSS potřebuje kurz {currency} za euro pro čtvrtletí od {start}.") for currency, start in sorted(missing)]
    direct = sorted({row["stat"] for row in vat.get("prodejDoEu", {}).get("mimoOss", [])})
    if direct:
        notes.append(dict(id="dph.mimoOss", druh="predpoklad", pole=prefix + "dph.ossOd",
                          zprava=f"Daň z prodejů mimo OSS patří přímo do {', '.join(direct)}. Její zaplacení evidence nezná."))
    return notes


def assumption_notices(vat, prefix=""):
    """Predpoklady o dodavateli, miste plneni a pravni forme pro kontrolu uplnosti."""
    return [dict(id="dph." + ("zbozi" if entry.get("predpokladPole", "plneni") not in ("plneni", "misto", "stat") else "dodavatel" if field.endswith(".dodavatel")
                             else "mistoPlneni"), druh="predpoklad",
                 pole=prefix + field, zprava=entry["predpoklad"]) for _, field, entry in assumed(vat)] + [
        dict(id="dph.pravnickaOsoba", druh="predpoklad", pole=prefix + "dph.pravnickaOsoba", zprava=report["predpoklad"])
        for report in [r for r in vat.get("kontrolniHlaseni", []) if "predpoklad" in r][:1]] + [
        dict(id="dph.splatnost", druh="predpoklad", pole=f"{prefix}dph.nakupy.{name}.splatnost",
             zprava="Nákup počítáme jako včas zaplacený. Doplňte zaplaceno, nebo splatnost. Dlužník odpočet po lhůtě vrací.")
        for name in vat.get("neuhrazeneNakupy", {}).get("bezSplatnosti", [])] + [
        dict(id="dph.nedobytnost", druh="predpoklad", pole=f"{prefix}dph.prodeje.{name}.nedobytnost", zprava=text)
        for name, text in unchecked(vat)] + foreign_notices(vat, prefix)


def checked(data, purpose, notes, skipped=()):
    return scenario_ledgers.checked(data, "dph", purpose, notes, skipped, calculate,
                                    lambda vat: vat["penize"]["tok"], assumption_notices)
