#!/usr/bin/env python3
"""Kazde odmitnuti vstupu ma priklad, ktery ho vyvola, a hlasi svuj duvod, ne jiny."""

import json
from pathlib import Path
import re
import subprocess
import unittest

from fixtures import ROOT
from fixtures.names import DIVIDEND, STATEMENT
from fixtures.rejections import check, messages

from model_cli import MODEL_BIN


def rejected(job):
    """Text chyby. Prikaz bez dat ma vsechny argumenty na radce."""
    *command, data = job
    args = command if data is None else [*command, "-"]
    result = subprocess.run([MODEL_BIN, *args], input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
    # Tyto prikazy dopocitaji zbytek a duvod uvedou u vynechane pozice nebo varianty.
    if command[0] in ("kontrakty", "broker"):
        return result.stderr + result.stdout
    return result.stderr if result.returncode == 1 else f"návratový kód {result.returncode}"


def annual(*variants, year=2026, **root):
    return [("--data", {"rok": year, "varianty": [v], **root}) for v in variants]


def edit(base, **fields):
    """Kopie s upravenymi poli. Hodnota ... pole odebere."""
    return {k: v for k, v in (base | fields).items() if v is not ...}


def other(**fields):
    return {"ostatni": fields}


def deductions(**fields):
    return {"odpocty": fields}


def personal(**fields):
    return {"osobni": fields}


JOB = dict(platce=1, vztah=1, mesic=1, druh="pomer", sjednano=30000, prohlaseni=True, castka=30000)
UNSIGNED = dict(prohlaseni=False, slevy=False)
FLAT = {"pausalniRezim": {"pasmo": 1}}


def work(*jobs, extra={}, **fields):
    """Rozpis mezd, u kazdeho vztahu jen odchylky od bezneho lednoveho pomeru. `extra` patri vedle rozpisu."""
    return {"prace": {"osoba": 1, "vztahy": [edit(JOB, **job) for job in jobs or [{}]], **fields}} | extra


def job(**fields):
    return work(fields)


class RejectionTests(unittest.TestCase):
    def test_modules(self):
        """Modul s novym hlasenim potrebuje tabulku. Seznam vyjmenovava ty, ktere na ni jeste cekaji."""
        covered = set(re.findall(r'check\(self, "(.+?)"', Path(__file__).read_text(encoding="utf-8")))
        source = ROOT / "model"
        modules = {str(path.relative_to(source)) for folder in ("CzTax", "CzViews") for path in (source / folder).rglob("*.lean")}
        waiting = {"CzTax/Views.lean", "CzTax/Linked.lean", "CzTax/Vat.lean"} | {
            f"CzTax/Linked/{name}.lean" for name in (
                "Accident", "Households", "Inputs", "International", "Payments", "People", "Remittances", "Survey", "Trusts", "Vat")} | {
            f"CzTax/Vat/{name}.lean" for name in (
                "BadDebt", "Corrections", "CrossBorder", "Distance", "Goods", "Input", "OneStop", "Overdue", "Purchases", "Returns",
                "Reverse", "Sales", "Statement")}
        # Uplnost registru vykladu overuje tests/Views.lean.
        waiting.add("CzViews/Basic.lean")
        self.assertEqual({name for name in modules - covered if messages(name)}, waiting)

    def test_amounts_and_income(self):
        """Castky, data, prodeje majetku, odpocty, osobni udaje a odhad roku."""
        house = dict(nabyti="2020-01-01", prodej="2026-02-01", cena=2, nabyvaciCena=1)
        share = dict(nabyti="2020-01-01", prevod="2026-02-01", trzba=2, porizovaciCena=1)
        interest = dict(nabyti="2015-01-01", prevod="2026-02-01", cena=2, nabyvaciCena=1)
        loss = dict(rok=2024, zustatek=2, uplatnit=1)
        wages = dict(prumernaMzda=50000, minimalniMzda=25000)
        estate = lambda **fields: other(nemovitosti=[edit(house, **fields)])
        shares = lambda **fields: other(akcie=[edit(share, **fields)])
        interests = lambda **fields: other(podily=[edit(interest, **fields)])
        coins = lambda **fields: other(kryptoPrevody=[edit(dict(prevod="2026-02-01", prijmy=2), **fields)])
        losses = lambda *entries: {"drivejsiZtraty": [loss | e for e in entries]}
        estimate = lambda year=2028, **fields: annual({}, year=year, odhad=fields)
        event = lambda **fields: annual({"nazev": "A", "broker": STATEMENT | {"udalosti": {"a": edit(DIVIDEND, **fields)}}})
        monthly = lambda **fields: {"mzdyPoMesicich": [dict(mesic=1, hrubaMzda=1, osobni=fields)]}
        firm = dict(druh="sro", rezident=True, od="2026-01-01", do="2026-12-31", vysledek=0)
        gift = dict(id="dar", duvod="osvobozeno", castka=1)
        groups = {"a": dict(vymezeni=" a", prijmy=1, vydaje=0), "b": dict(vymezeni="b", prijmy=1, vydaje=0)}
        check(self, "CzTax/Input.lean", {
            "osvc musí být objekt": annual({"osvc": 5}),
            "osvc.zivnosti: neznámý klíč": annual({"osvc": {"zivnosti": 1}}),
            "zamestnani musí být nezáporné celé číslo": annual(*({"zamestnani": x} for x in (-1, 1.5, "1"))),
            "vybranoSrazkou musí být true/false": annual({"vybranoSrazkou": 1}),
            "vydaje musí být pausal nebo skutecne": annual({"osvc": {"vydaje": "jine"}}, {"najem": {"vydaje": 1}}),
            "skutecneVydaje je povinné při volbě skutecne": annual({"osvc": {"vydaje": "skutecne"}}, {"najem": {"vydaje": "skutecne"}}),
            "uroky je povinné": annual({"kapital": {"zapujcky": [{"zaplaceneUroky": 1}]}}),
            "zapujcky musí být seznam": annual({"kapital": {"zapujcky": 1}}),
            "cpPrijmy musí být částka v Kč": annual(other(cpPrijmy="1")),
            "cpPrijmy vyžaduje přesnost nejvýše na haléře": annual(other(cpPrijmy=1.005)),
            "cpPrijmy musí být nezáporné": annual(other(cpPrijmy=-1)),
            "tydne: chybí počet hodin": annual(job(hodiny={"odpracovano": 1})),
            "sazbaSmlouvy: očekávám 0 až 100 %": annual(
                {"zapocetZahranicniDane": [dict(stat="SK", prijem=1, dan=0, sazbaSmlouvy=101)]}),
            "castka: chybí číslo": event(castka=...),
            "sazbaSmlouvy: počet desetinných míst nesmí překročit 2": event(sazbaSmlouvy=1.005),
            "castka: očekávám nezápornou částku": event(castka=-1),
            "jednotek: očekávám kladný počet jednotek": event(jednotek=0),
            "kurz: neplatný kurz": event(kurz=0) + event(mena="CZK"),
            "castkaKc: částka neodpovídá kurzu": event(castkaKc=1),
            "nabyti: chybí datum RRRR-MM-DD": annual(estate(nabyti=...)),
            "nabyti musí být datum RRRR-MM-DD": annual(estate(nabyti=2020)),
            "nabyti: neplatné datum": annual(*(estate(nabyti=x) for x in ("2020-02-30", "2020-1-1", "20200-01-01"))),
            "nabyti: očekávám rok od 1900": annual(*(estate(nabyti=x) for x in ("1899-12-31", "0202-01-01", "-2020-01-01"))),
            "nemovitosti musí být seznam": annual(other(nemovitosti={})),
            "neplatné období prodeje": annual(estate(prodej="2027-01-01"), estate(prodej="2025-12-31"), estate(nabyti="2026-02-02")),
            "nabyvaciCena je povinné": annual(estate(nabyvaciCena=...), interests(nabyvaciCena=...)),
            "bydlisteOd nesmí být po dni prodeje": annual(estate(bydlisteOd="2026-02-02")),
            "akcie musí být seznam": annual(other(akcie=1)),
            "nelze kombinovat se seznamem akcie": annual(*(other(akcie=[], **{key: 1}) for key in (
                "cpPrijmy", "cpNaklady", "cpUhrn", "cpBezTestu", "cpNakladyBezTestu", "cpNakladyCasovyTest"))),
            "akcie[0]: neplatné období převodu": annual(
                shares(prevod="2027-01-01"), shares(prevod="2025-12-31"), shares(nabyti="2026-02-02")),
            "porizovaciCena je povinné": annual(shares(porizovaciCena=...)),
            "trzniHodnota2024 vyžaduje dlouhodobý převod v roce 2025": annual(shares(trzniHodnota2024=1))
                + annual(shares(trzniHodnota2024=1, nabyti="2024-01-01", prevod="2025-02-01"), year=2025),
            "podily musí být seznam": annual(other(podily=1)),
            "podily[0]: neplatné období převodu": annual(interests(prevod="2027-01-01"), interests(nabyti="2026-02-02")),
            "prijato musí být kladné a nejvýše cena": annual(interests(prijato=0), interests(prijato=3)),
            "splátky vyžadují dlouhodobý podíl": annual(interests(nabyti="2024-01-01", prijato=1)),
            "ocenění neodpovídá datu převodu, době držby nebo roku příjmu": annual(
                interests(trzniHodnota2024=1), interests(trzniHodnotaPriPrevodu=1)) + annual(
                interests(prevod="2025-02-01", trzniHodnotaPriPrevodu=1), interests(prevod="2024-12-30", trzniHodnota2024=1),
                interests(prevod="2025-02-01", nabyti="2024-01-01", trzniHodnota2024=1), year=2025),
            "kryptoCasovyTest musí být seznam": annual(other(kryptoCasovyTest=1)),
            "kryptoCasovyTest[0].naklady je povinné": annual(other(kryptoCasovyTest=[{"prijmy": 1}])),
            "kryptoUhrn je menší než úhrn zadaných převodů": annual(
                other(kryptoPrijmy=1, kryptoUhrn=2, kryptoCasovyTest=[dict(prijmy=2, naklady=0)])),
            "kryptoCasovyTest musí zachytit dlouhodobé převody": annual(other(kryptoUhrn=40000001))
                + annual(other(kryptoUhrn=1), year=2025),
            "kryptoPrevody musí být seznam": annual(other(kryptoPrevody=1)),
            "nelze kombinovat s kryptoPrevody": annual(*(other(kryptoPrevody=[], **{key: 1}) for key in (
                "kryptoPrijmy", "kryptoNaklady", "kryptoUhrn", "kryptoCasovyTest"))),
            "prevod patří do jiného roku": annual(coins(prevod="2025-12-31")),
            "kryptoPrevody[0].prijmy je povinné": annual(coins(prijmy=...)),
            "derivaty.vydaje je povinné": annual(other(derivaty={"prijmy": 1})),
            "cpUhrn je menší než cpPrijmy": annual(other(cpPrijmy=2, cpUhrn=1)),
            "kryptoUhrn je menší než kryptoPrijmy": annual(other(kryptoPrijmy=2, kryptoUhrn=1)),
            "cpNakladyCasovyTest vyžaduje dlouhodobé převody za rok 2025": annual(other(cpNakladyCasovyTest=1, cpUhrn=5))
                + annual(other(cpNakladyCasovyTest=1), year=2025),
            "urokyMesicu musí být počet měsíců 0 až 12": annual(*(deductions(uroky=1, urokyMesicu=x) for x in (13, "1"))),
            "musí být při kladných úrocích aspoň 1": annual(
                deductions(uroky=1, urokyMesicu=0), deductions(urokyStare=1, urokyStareMesicu=0)),
            "urokyDomacnostMesicu je menší než počet měsíců jednoho z režimů": annual(
                deductions(uroky=1, urokyMesicu=5, urokyDomacnostMesicu=4)),
            "urokyDomacnostMesicu je větší než součet měsíců obou režimů": annual(
                deductions(uroky=1, urokyMesicu=5, urokyDomacnostMesicu=6)),
            "urokyDomacnostMesicu je povinné při souběhu": annual(
                deductions(uroky=1, urokyMesicu=5, urokyStare=1, urokyStareMesicu=5)),
            "za rok 2020 zadejte úroky společně do uroky": annual(deductions(uroky=1, urokyStare=1), year=2020),
            "mesiceManzela patří pouze do ročního přehledu nároku": annual(monthly(mesiceManzela=[1])),
            "mesiceManzela musí být seznam měsíců": annual(personal(mesiceManzela=5)),
            "mesiceManzela musí obsahovat měsíce 1 až 12": annual(*(personal(mesiceManzela=[x]) for x in (0, 13, "1"))),
            "mesiceManzela: měsíc se opakuje": annual(personal(mesiceManzela=[1, 1])),
            "patří jen do roku 2023": annual(*(personal(**{key: True}) for key in ("manzel", "student", "mesiceStudia", "skolkovne")),
                                             deductions(penze=1), deductions(zivotniPojisteni=1)),
            "uveďte jen jeden příznak nároku na manžela": annual(personal(manzel=True, manzelSDitetemDo3=True), year=2023),
            "školkovné a slevu na manžela uplatněte za rok": annual(monthly(manzel=True), monthly(skolkovne=[1]), year=2023),
            "mesiceStudia vyžadují student = ano": annual(personal(mesiceStudia=[1]), year=2023),
            "skolkovne musí být seznam částek za děti": annual(personal(skolkovne=1), year=2023),
            "skolkovne: očekávám nezápornou částku v celých Kč za každé dítě": annual(personal(skolkovne=[-1]), year=2023),
            "invalidita musí být zadna, 1-2 nebo 3": annual(personal(invalidita="4"), personal(invalidita=3)),
            "deti musí být seznam": annual(personal(deti=1)),
            "poradi musí být kladné celé číslo": annual(personal(deti=[{"poradi": 0}])),
            "pořadí 1 je použito dvakrát v měsíci 1": annual(personal(deti=[False, {"poradi": 1}])),
            "drivejsiZtraty musí být seznam": annual({"drivejsiZtraty": 1}),
            "rok musí být jedinečný dřívější rok": annual(losses(dict(rok=2026)), losses(dict(rok=0)), losses({}, {})),
            "prijateDary musí být seznam": annual(other(prijateDary=1)),
            "osvobozeni musí být zadne, pribuzny nebo domacnost": annual(
                other(prijateDary=[dict(darce=1, castka=5, osvobozeni="soused")])),
            "sporeni: do roku 2023 zadejte zvlášť penze a zivotniPojisteni": annual(deductions(sporeni=1), year=2023),
            "při výdajích procentem z příjmu se základ upravuje jen o pohledávky": annual(
                *({"osvc": {"zivnost": 1, "prechod": {key: 1}}} for key in ("dluhy", "zasoby"))),
            "pravidlaRoku: nepodporované období 2019": estimate(pravidlaRoku=2019, **wages),
            "musí následovat nejvýše deset let po roce pravidel": estimate(2038, **wages) + estimate(2027, **wages),
            "vyžaduje právě jedno z polí prumernaMzda a rustPrumerneMzdy": estimate(minimalniMzda=1)
                + estimate(rustPrumerneMzdy=1, **wages),
            "prumernaMzda musí být kladné": estimate(prumernaMzda=0, minimalniMzda=1),
            "rustPrumerneMzdy musí být roční růst v procentech": estimate(rustPrumerneMzdy="1", minimalniMzda=1),
            "rustPrumerneMzdy vyžaduje přesnost nejvýše na setiny procenta": estimate(rustPrumerneMzdy=1.005, minimalniMzda=1),
            "rustPrumerneMzdy musí být 0 až 100": estimate(rustPrumerneMzdy=101, minimalniMzda=1)
                + estimate(rustPrumerneMzdy=-1, minimalniMzda=1),
            "vztahy musí být seznam": annual({"prace": {"osoba": 1, "vztahy": 1}}),
            "druh: chybí text": annual(job(druh=...)),
            "druh nesmí být prázdné": annual(job(druh=" ")),
            "vymezeni musí být jednořádkový text bez krajních mezer": annual(other(skupinyDerivatu=groups)),
            "prohlaseni je povinné": annual(job(prohlaseni=...)),
            "vysledek musí být částka se znaménkem": [("dppo", firm | {"vysledek": "1"})],
            "vysledek musí být v celých Kč": [("dppo", firm | {"vysledek": 1.5})],
            "duplicitní položka dar": [("dppo", firm | {"polozky": [gift, gift]})],
        }, rejected, unreachable={
            # Skupiny uz drive prevezme vyber vykladu, nebo vstup odmitne.
            "….skupinyDerivatu: vyžaduje samostatný roční výpočet výkladu",
        })

    def test_variants(self):
        """Zapocet zahranicni dane, spoluprace, rocni zuctovani, dedeni variant a kontrola navaznosti."""
        credit = dict(stat="SK", prijem=10, dan=1, sazbaSmlouvy=15)
        part = "prijem10 a dan10 musí společně vymezit část obecného základu a daně"
        dividends = {"samostatnyZaklad": {"zahranicniDividendy": 100}}
        foreign = lambda *items: {"osvc": {"zivnost": 100}, "zapocetZahranicniDane": [edit(credit, **i) for i in items]}
        settle = lambda variant, **fields: variant | {"rocniZuctovani": {"zadost": True} | fields}
        share = lambda extra={}, **fields: {"spoluprace": dict(podilProcent=1, mesicu=12) | fields} | extra
        named = lambda *variants: {"rok": 2026, "varianty": list(variants)}
        views = lambda *variants: [("--views", {"vstup": named(*variants)})]
        fill = dict(kontrakt="k", role="kratka", nastroj="put", mnozstvi=1, mena="CZK", kurz=1, jednotek=1, definitivni=True,
                    pravidla="Doklad trhu", bezPoplatku=True)
        day = lambda date: dict(obchod=date, narok=date, den=date, vyporadani=date)
        contracts = dict(metodaKurzu="jednotny", uplnyPocatek=True, dalsiZbytkove=dict(prijmy=0, vydaje=0), kontrakty=dict(
            a=fill | day("2026-01-05") | dict(plneni="otevreni", castka=5, smer="prijem"),
            b=fill | day("2026-01-06") | dict(plneni="uzavreni", castka=3, smer="vydaj")))
        check(self, "CzTax/Variants.lean", {
            "zapocetZahranicniDane musí být seznam": annual({"zapocetZahranicniDane": 1}),
            "stat musí být text": annual(foreign(dict(stat=...)), foreign(dict(stat=1))),
            "stat musí být neprázdný": annual(foreign(dict(stat=" "))),
            "zaklad musí být obecny nebo samostatny": annual(foreign(dict(zaklad="jiny")), foreign(dict(zaklad=1))),
            "stát SK je v základu obecny uveden dvakrát": annual(foreign({}, {})),
            "sazbaSmlouvy: chybí procento": annual(foreign(dict(sazbaSmlouvy=...))),
            "sazbaSmlouvy musí být číslo v procentech": annual(foreign(dict(sazbaSmlouvy="15"))),
            "Přepočet potvrďte podle doc/vstup/prijmy.md#částky-po-přepočtu-měny": annual(foreign(dict(dan10=1.5, prijem10=1))),
            "Pro vyklady použijte místo prijem pole prijemPresne": annual(foreign(dict(prijem=1.5))),
            part: annual(*(foreign(x) for x in (
                dict(prijem10=1), dict(dan10=1), dict(prijem10=11, dan10=1), dict(prijem10=1, dan10=2), dict(prijem10=0, dan10=1),
                dict(prijem10=10, dan10=0))), dividends | foreign(dict(zaklad="samostatny", prijem10=1, dan10=1))),
            "nazev musí být text": annual({"nazev": 1}),
            "nazev musí být neprázdný jednořádkový text": annual(
                *({"nazev": x} for x in (" ", "a\nb", "a\x85", "a\u2028", "a\u2029"))),
            "tok.prijato je povinné": annual({"tok": {"zaplaceno": 1}}),
            "tok.zaplaceno je povinné": annual({"tok": {"prijato": 1}}),
            "platbyDane: u paušálního režimu patří platby do zaplaceneZalohy": annual(FLAT | {"platbyDane": {"srazeneZalohy": 0}}),
            "samostatnyZaklad je dostupný od roku 2021": annual({"samostatnyZaklad": {}}, year=2020),
            "zapocetZahranicniDane: samostatný základ je dostupný od roku 2021": annual(foreign(dict(zaklad="samostatny")), year=2020),
            "přesahují samostatnyZaklad.zahranicniDividendy": annual(foreign(dict(zaklad="samostatny"))),
            "povinnePojistne patří k ročnímu zaměstnání za rok 2020": annual({"zamestnani": 1, "povinnePojistne": 1})
                + annual({"povinnePojistne": 1}, {"zamestnani": 0, "povinnePojistne": 1}, year=2020),
            "zakladyZeZamestnani nesouhlasí s výpočtem 30000 Kč": annual(work(extra={"pojistne": {"zakladyZeZamestnani": 1}})),
            "v paušálním režimu se daň ze mzdy zúčtováním nevypořádá": annual(settle(FLAT)),
            "k ročnímu zamestnani doplňte platbyDane.srazeneZalohy": annual(settle({"zamestnani": 1})),
            "vracenyPreplatek dopočítá model": annual(
                settle({"zamestnani": 1, "platbyDane": dict(srazeneZalohy=1, vracenyPreplatek=1)})),
            "zahrnoutSrazkuDpp je volba pro přiznání": annual(settle({"zahrnoutSrazkuDpp": True})),
            "plátce 1 nemá měsíc bez prohlášení": annual(settle(work(), dodatecneProhlaseni=[1])),
            "ve stejném období platí prohlášení u jiného plátce": annual(
                settle(work({}, UNSIGNED | {"platce": 2}), dodatecneProhlaseni=[2])),
            "priznani: nesouhlasí s pracovními vztahy": annual(
                work(extra={"priznani": {"soubezniPlatci": True}}), work(extra={"priznani": {"prohlaseniUVsech": False}})),
            "jmenovatelPodilu musí být kladný": annual(share(jmenovatelPodilu=0)),
            "spoluprace: § 13/3: podíl mimo rozmezí 0 až 50 %": annual(share(podilProcent=51)),
            "spoluprace: § 13/4: daň rovná paušální dani": annual(
                share(FLAT | {"osvc": {"zivnost": 100}}), share({"osvc": {"zivnost": 100}}, manzel=FLAT)),
            "zaklad musí být název dřívější varianty": annual({"zaklad": 1}),
            "zaklad: dřívější varianta A neexistuje": annual({"zaklad": "A"}),
            "udaje: chybí vstup": [("broker", named({"nazev": "A"}) | {"druh": "propojeny"})],
            "zaklad: název A má více dřívějších variant": [("--data", named({"nazev": "A"}, {"nazev": "A"}, {"zaklad": "A"}))],
            "varianty[0].nazev musí být text": [("rozbal", {"varianty": [{}]})],
            "nazev se opakuje, zvolte jedinečné názvy variant": [("rozbal", {"varianty": [{"nazev": "A"}] * 2})],
            "varianty musí být seznam": [
                ("--data", {"rok": 2026}), ("--data", {"rok": 2026, "varianty": {}}), ("rozbal", {"varianty": 1})],
            "varianty musí obsahovat alespoň jednu variantu": [("--data", named())],
            "popis musí být text": annual({}, popis=1),
            "korekce musí být formulare nebo zadne": annual({}, korekce="jine") + annual({}, korekce=1),
            "nepodporované období 2019 pro roční DPFO": annual({}, year=2019),
            "přesahují zdanitelné příjmy § 7 až 10": annual(
                {"zapocetZahranicniDane": [credit]}, foreign(dict(prijem10=1, dan10=0)),
                {"ostatni": {"prilezitostne": 100000}, "zapocetZahranicniDane": [credit]}),
            "potvrzeni.A.prijem: potvrďte roční součet v celých Kč nebo použijte vyklady": annual(
                {"nazev": "A", "broker": STATEMENT | {"udalosti": {"a": DIVIDEND | {"castka": 2000.02}}}}),
            "výklady zatím nelze spojit se spoluprací manželů": views(
                share({"nazev": "A", "osvc": {"zivnost": 100}, "zapocetZahranicniDane": [
                    dict(stat="SK", prijemPresne=10.5, danPresne=1.5, sazbaSmlouvy=15)]})),
            "B: vedle kontraktů lze porovnat jen jednu osobu bez dalších derivátů": views(
                {"nazev": "A", "broker": contracts}, share({"nazev": "B"})),
        }, rejected, unreachable={
            # Porovnani vykladu uz drive overi ruzne nazvy a zvoli jedinou otazku, ke ktere jsou podklady.
            "….nazev: porovnání vyžaduje jedinečné názvy variant", "…: nelze spojit různé otázky v jednom porovnání",
            "….broker.kontrakty: chybí podklady k porovnání",
        })

    def test_employment(self):
        """Mzdy, dohody, rozpis prace, slevy na pojistnem a prispevek na sporeni."""
        wages = lambda *rows, **extra: {"mzdyPoMesicich": [dict(mesic=1, hrubaMzda=30000) | r for r in rows]} | extra
        deals = lambda *rows, extra={}: {"dpp": [dict(platce=1, mesic=1, odmeny=[10000]) | r for r in rows]} | extra
        ended = lambda **fields: work({}, dict(mesic=2, poSkonceni=1) | fields)
        parts = lambda **fields: job(castka=..., slozky=[dict(castka=1) | fields])
        hours = lambda **fields: job(hodiny=dict(tydne=40, odpracovano=160) | fields)
        special = lambda **fields: job(narocnaPrace=dict(druh="kategorie4") | fields)
        shifts = lambda **fields: job(rizikoveSmeny=[fields])
        relief = dict(druh="zaZamestnance", platce=1, vztah=1, duvod="vek55", od="2026-01-01", oznameno="2026-01-01")
        pensioner = dict(druh="starobniDuchodce", vztah=..., duvod=..., oznameno=..., zadost="2026-01-01")
        harvest = dict(druh="ovoceZelenina", duvod=..., oznameno=...)
        discounts = lambda *rows, jobs=({},): work(*jobs, slevyPojistneho=[edit(relief, **r) for r in rows])
        savings = lambda *rows, jobs=({},): work(*jobs, prispevekNaSporeni=[
            dict(platce=1, uplatneno="2026-01-05", produkt="penzijniPripojisteni") | r for r in rows])
        health = lambda *rows: work(zdravotni=[{"mesic": 1} | r for r in rows])
        receipts = lambda *rows: work(potvrzeni=[dict(platce=1, zaklad=30000) | r for r in rows])
        check(self, "CzTax/Employment.lean", {
            "mzdyPoMesicich a zamestnani zadávají stejnou mzdu": annual(wages({}, zamestnani=1)),
            "mzdyPoMesicich musí být seznam": annual({"mzdyPoMesicich": 1}),
            "mesic musí být jedinečný měsíc 1 až 12": annual(wages(dict(mesic=0)), wages(dict(mesic=13)), wages({}, {})),
            "doplatekZdravotniho musí být zadny, zamestnanec nebo zamestnavatel": annual(wages(dict(doplatekZdravotniho="stat"))),
            "dpp musí být seznam": annual({"dpp": 1}),
            "dpp[0].mesic musí být 1 až 12": annual(deals(dict(mesic=0)), deals(dict(mesic=13))),
            "všechny odměny jednoho plátce za měsíc patří do jednoho seznamu": annual(deals({}, {})),
            "prohlaseni musí odpovídat prohlášení u mzdy téhož plátce": annual(
                deals(dict(prohlaseni=False), extra=wages(dict(platce=1)))),
            "osobni: společné měsíční slevy zadejte u mzdy téhož plátce": annual(
                deals(dict(osobni={}), extra=wages(dict(platce=1)))),
            "prohlaseni je již u jiného plátce v tomto měsíci": annual(
                deals(dict(prohlaseni=True), dict(platce=2, prohlaseni=True)), deals(dict(prohlaseni=True), extra=wages(dict(platce=2)))),
            "odmeny musí být seznam": annual(deals(dict(odmeny=1))),
            "odmeny musí být v celých nezáporných Kč": annual(deals(dict(odmeny=[-1]))),
            "prace nahrazuje mzdy, dohody i roční zaměstnání": annual(
                *(work(extra=x) for x in ({"zamestnani": 1}, {"dpp": []}, {"mzdyPoMesicich": []}))),
            "vztahy nesmí být prázdné": annual({"prace": {"osoba": 1}}),
            "vztahy[0].mesic musí být 1 až 12": annual(job(mesic=0), job(mesic=13)),
            "od a do mají být dny 1 až 31 v tomto pořadí": annual(job(od=0), job(od=5, do=4), job(do=32)),
            "poSkonceni vyžaduje dřívější měsíc bez dnů trvání": annual(
                ended(poSkonceni=2), ended(poSkonceni=0), ended(od=1), ended(do=1)),
            "chybí shodný vztah v měsíci skončení": annual(job(mesic=2, poSkonceni=1), ended(sjednano=1)),
            "vztahy[0].druh musí být pomer, dpp nebo dpc": annual(job(druh="ico")),
            "sjednano se u DPP nepoužívá": annual(job(druh="dpp")),
            "sjednano vyžaduje částku nebo null při nesjednaném příjmu": annual(job(sjednano=...)),
            "zadejte částku nebo složky": annual(job(slozky=[])),
            "chybí složky nebo částka": annual(job(castka=...)),
            "druh: neznámá složka mzdy": annual(parts(druh="dar")),
            "doklad: chybí text": annual(parts(druh="nemoc", narok=1)),
            "narok je povinný právě u náhrady při nemoci": annual(parts(druh="mzda", narok=1), parts(druh="nemoc", doklad="N1")),
            "hodiny patří k trvajícímu pracovnímu poměru": annual(
                job(druh="dpc", hodiny=dict(tydne=1, odpracovano=1)), ended(hodiny=dict(tydne=1, odpracovano=1))),
            "hodiny: hodin je víc než v zadaných dnech": annual(hours(tydne=169), hours(odpracovano=745), hours(vykonPrace=745)),
            "narocnaPrace: po skončení vztahu se přebírá poslední odpracovaný měsíc": annual(
                ended(narocnaPrace={"druh": "kategorie4"})),
            "narocnaPrace.druh musí být kategorie4, zachranar nebo podnikovyHasic": annual(special(druh="hornik")),
            "narocnaPrace.hodiny přesahují odpracovano": annual(special(hodiny=2, odpracovano=1)),
            "narocnaPrace: hodin je víc než v zadaných dnech": annual(special(hodiny=2, odpracovano=745)),
            "v měsíci 1 bez odpracované hodiny rozhoduje poslední předchozí měsíc s prací": annual(
                special(hodiny=0, odpracovano=0)),
            "delka: očekávám délku směny do 24 hodin": annual(shifts(delka=0), shifts(delka=25)),
            "rizikove přesahují délku směny": annual(shifts(delka=8, rizikove=9)),
            "rizikoveSmeny patří k trvajícímu vztahu": annual(ended(rizikoveSmeny=[{"delka": 8}])),
            "rizikoveSmeny: hodin je víc než v zadaných dnech": annual(shifts(delka=24, pocet=32)),
            "slevy vyžadují prohlášení, osobní údaje patří ke slevám": annual(job(prohlaseni=False, slevy=True), job(osobni={})),
            "opakovaný vztah v měsíci nebo změna druhu": annual(work({}, {}), work({}, dict(mesic=2, druh="dpc"))),
            "rozporné prohlášení nebo dvojí měsíční sleva": annual(
                work({}, dict(platce=2)), work({}, dict(vztah=2, prohlaseni=False)), work(dict(slevy=True), dict(vztah=2, slevy=True))),
            "slevyPojistneho[0].druh musí být zaZamestnance, starobniDuchodce nebo ovoceZelenina": annual(discounts(dict(druh="jina"))),
            "duvod: neznámý důvod slevy zaměstnavatele": annual(discounts(dict(duvod="jiny"))),
            "k tomuto druhu slevy nepatří": annual(
                discounts(dict(zadost="2026-01-01")), discounts(pensioner | dict(vztah=1)), discounts(pensioner | dict(duvod="vek55")),
                discounts(harvest | dict(oznameno="2026-01-01"))),
            "druh: sleva platí až od 1. 2. 2023": annual(discounts(dict(od="2022-01-01", oznameno="2022-01-01")), year=2022),
            "vztah: uveďte vztah, kterého se sleva týká": annual(discounts(dict(vztah=...))),
            "slevyPojistneho[0]: v rozpisu chybí vztah u tohoto plátce": annual(discounts(dict(platce=2))),
            "tato sleva patří jen k pracovnímu poměru": annual(discounts({}, jobs=[dict(druh="dpc")])),
            "tato sleva patří jen k dohodě o provedení práce": annual(discounts(harvest)),
            "slevyPojistneho[0]: do předchází od": annual(discounts(dict(do="2025-12-31"))),
            "období téže slevy se překrývají": annual(discounts(pensioner, pensioner)),
            "v měsíci 1 doplňte hodiny u všech pracovních poměrů tohoto plátce": annual(discounts({})),
            "přeplatek nad ročním maximem při slevě zaměstnance model neurčuje": annual(discounts(pensioner, jobs=[
                dict(castka=2000000), dict(platce=2, castka=2000000, prohlaseni=False)])),
            "platce: příspěvek u téhož plátce zadejte jednou": annual(savings({}, {})),
            "prispevekNaSporeni[0]: v rozpisu chybí vztah u tohoto plátce": annual(savings(dict(platce=2))),
            "produkt musí být penzijniPripojisteni nebo doplnkovePenzijniSporeni": annual(savings(dict(produkt="dip"))),
            "uplatneno: právo na povinný příspěvek lze uplatnit od 1. 1. 2026": annual(savings(dict(uplatneno="2025-12-31"))),
            "za prosinec 2025 povinnost podle data uplatneno nevznikla": annual(savings(dict(zaProsinec=1))),
            "zaProsinec: doplňte lednový vztah u tohoto plátce": annual(savings(dict(zaProsinec=1), jobs=[dict(mesic=2)]), year=2027),
            "příspěvek zaplacený v měsíci 4 přesáhl limit osvobození až po posledním zadaném měsíci vztahu 1": annual(
                savings({}, jobs=[dict(mesic=3, castka=2000000, rizikoveSmeny=[dict(delka=8, pocet=3)])])),
            "zdravotni[1]: měsíc zadán dvakrát": annual(health({}, {})),
            "duvod: neznámý důvod": annual(health(dict(doby=[{"duvod": "dovolena"}]))),
            "potvrzení nesouhlasí s plátcem a ročním základem nebo je duplicitní": annual(
                receipts(dict(platce=2)), receipts(dict(zaklad=1)), receipts({}, {})),
            "vraceno přesahuje přeplatek": annual(work(vraceno=1)),
        }, rejected)

    def test_premiums_and_flat_regime(self):
        """Pojistne OSVC a jeho zalohy, pausalni rezim, OBZP a zadost o rocni zuctovani."""
        premiums = lambda **fields: {"osvc": {"zivnost": 100000}, "pojistne": fields}
        health = lambda **fields: premiums(zdravotniZalohy=fields)
        pension = lambda **fields: premiums(duchodoveHlavniMesicu=12, duchodoveZalohy=fields)
        flat = lambda **fields: {"pausalniRezim": {"pasmo": 1} | fields}
        start = lambda **fields: premiums(zahajeniOsvc=fields)
        uninsured = lambda **fields: {"obzp": edit(dict(trvalyPobyt=True, zamestnani=[], osvc=[], stat=[]), **fields)}
        settle = lambda **fields: {"rocniZuctovani": {"zadost": True} | fields}
        report = dict(mesic=5, vymerovaciZaklad=1, mesicuVykonu=12)
        previous = dict(mesic=5, danovyZaklad=1, mesicuVykonu=12)
        outside = [{"mesic": 0}, {"mesic": 13}, {"mesicuVykonu": 0}, {"mesicuVykonu": 13}]
        check(self, "CzTax/Profile.lean", {
            "duchodoveHlavniVykonMesicu vyžaduje duchodoveHlavniMesicu": annual(premiums(duchodoveHlavniVykonMesicu=1)),
            "duchodoveRozhodneMesicu vyžaduje duchodoveVedlejsiMesicu": annual(premiums(duchodoveRozhodneMesicu=1)),
            "počet měsíců výkonu musí pokrýt měsíce pro § 5b i § 10": annual(
                premiums(duchodoveHlavniMesicu=5, duchodoveHlavniVykonMesicu=4),
                premiums(duchodoveHlavniMesicu=5, duchodoveHlavniRozhodneMesicu=6, duchodoveHlavniVykonMesicu=5)),
            "prehled: neplatné měsíce": annual(
                *(health(prehled=report | x) for x in outside), *(pension(prehled=previous | x) for x in outside)),
            "při zahájení není předchozí přehled": annual(
                health(zahajeni=True, prehled=report), health(zahajeni=True, dosavadniZaloha=1)),
            "dosavadniZaloha je povinná před použitím přehledu": annual(health(), health(prehled=report)),
            "duchodoveZalohy vyžaduje jeden druh činnosti s počtem měsíců": annual(
                premiums(duchodoveZalohy={}), premiums(duchodoveZalohy={}, duchodoveHlavniMesicu=6, duchodoveVedlejsiMesicu=6)),
            "součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12": annual(
                premiums(duchodoveHlavniMesicu=7, duchodoveVedlejsiMesicu=6)),
            "u obou druhů činnosti chybí měsíce výkonu": annual(premiums(duchodoveHlavniMesicu=0, duchodoveVedlejsiMesicu=0)),
            "zahajeniOsvc: neplatné pořadí roku činnosti": annual(
                start(rok=0), start(rok=2027), start(rok=2026, posledniPredchoziRok=2026), start(rok=2026, posledniPredchoziRok=0)),
            "zdravotniMinimumMesicu nesouhlasí s přehledem měsíců": annual(
                premiums(zdravotniMinimumMesicu=1, zdravotniZalohy={"zahajeni": True})),
            "duchodovaPrihlaska a duchodovyUrcenyZaklad vyžadují jeden druh činnosti s počtem měsíců": annual(
                premiums(duchodovaPrihlaska=True), premiums(duchodovyUrcenyZaklad=1)),
            "ulevaHlavniMesicu vyžaduje příslušnou činnost v roce 2020":
                annual(premiums(duchodoveHlavniMesicu=12, ulevaHlavniMesicu=6)) + annual(premiums(ulevaHlavniMesicu=6), year=2020),
            "ulevaHlavniMesicu: zadejte počet měsíců od března do srpna 2020": annual(premiums(duchodoveHlavniMesicu=7), year=2020),
            "počet měsíců od března do srpna neodpovídá ročnímu počtu": annual(
                *(premiums(duchodoveHlavniMesicu=n, ulevaHlavniMesicu=k) for n, k in ((5, 6), (8, 1), (12, 7))), year=2020),
            "měsíce hlavní a vedlejší činnosti se překrývají": annual(*(premiums(
                duchodoveHlavniMesicu=6, ulevaHlavniMesicu=k, duchodoveVedlejsiMesicu=6, ulevaVedlejsiMesicu=k)
                for k in (2, 4)), year=2020),
            "ulevaZdravotniMesicu nahrazuje rozpis zdravotniZalohy": annual(
                premiums(ulevaZdravotniMesicu=6, zdravotniZalohy={"zahajeni": True}), year=2020),
            "vracenyPreplatek přesahuje sražené zálohy": annual(
                {"platbyDane": dict(srazeneZalohy=1, vracenyPreplatek=2)},
                flat(zaplaceneZalohy=dict(dan=0, duchodove=0, zdravotni=0, vracenyPreplatek=1))),
            "pausalniRezim je dostupný od roku 2021": annual(FLAT, year=2020),
            "pasmo musí být 1, 2 nebo 3": annual(flat(pasmo=4), {"pausalniRezim": {}}),
            "oznamenePasmo musí být 1, 2 nebo 3": annual(flat(oznamenePasmo=0)),
            "do roku 2022 zadejte pasmo 1 bez oznamenePasmo": annual(flat(pasmo=2), flat(oznamenePasmo=1), year=2022),
            "mesicu musí být počet měsíců 1 až 12": annual(flat(mesicu=0), flat(mesicu=13)),
            "prirazka je dostupná od roku 2027": annual(flat(prirazka=True)),
            "prirazka vyžaduje první pásmo": annual(flat(prirazka=True, pasmo=2), year=2027),
            "trvalyPobyt je povinné": annual(uninsured(trvalyPobyt=...)),
            "je povinné i pro prázdný seznam": annual(*(uninsured(**{key: ...}) for key in ("zamestnani", "osvc", "stat"))),
            "dodatecneProhlaseni musí být seznam plátců": annual(settle(dodatecneProhlaseni=1)),
            "dodatecneProhlaseni: plátce je nezáporné celé číslo": annual(settle(dodatecneProhlaseni=["a"])),
            "dodatecneProhlaseni: plátce je uveden dvakrát": annual(settle(dodatecneProhlaseni=[1, 1])),
            "priznani musí být zadne, misto nebo pozdeji": annual(settle(priznani="ne")),
        }, rejected)

    def test_views(self):
        """Skupiny derivatu pro porovnani vykladu a presne uhrny zahranicni dane."""
        a, b = (dict(vymezeni=x, prijmy=1, vydaje=0) for x in "ab")
        pair = {"a": a, "b": b}
        groups = lambda value, **fields: other(skupinyDerivatu=value) | fields
        cooperation = lambda **fields: {"spoluprace": dict(podilProcent=1, mesicu=1) | fields}
        check(self, "CzTax/ViewInput.lean", {
            "neplatné ID skupiny": annual(groups({"1a": a, "b": b})),
            "volbaVykladu.kontrakty: chybí investicniVypis.kontrakty": annual({"volbaVykladu": {"kontrakty": "x"}}),
            "volbaVykladu: chybí ostatni.skupinyDerivatu": annual({"volbaVykladu": {"seskupeni": "x"}}),
            "k porovnání potřebujete dvě skupiny": [("--views", {"vstup": {"rok": 2026, "varianty": [{"nazev": "A"}]}})],
            "výklady vyžadují roční výpočet jedné osoby": annual(cooperation(manzel=groups(pair))),
            "výklady zatím nelze spojit se spoluprací manželů": annual(groups(pair) | cooperation()),
            "nelze spojit s ostatni.derivaty": annual(other(skupinyDerivatu=pair, derivaty=dict(prijmy=1, vydaje=0))),
            "očekávám objekt podle ID": annual(groups([])),
            "zadejte právě dvě skupiny s různými ID": annual(groups({"a": a}), groups({})),
            "seskupeni: neznámý výklad x": annual(groups(pair, volbaVykladu={"seskupeni": "x"})),
            "volbaVykladu.seskupeni: zvolte výklad nebo použijte příkaz vyklady": annual(groups(pair)),
        }, rejected, unreachable={
            # Klice objektu JSON se neopakuji. Podminka jen dava Leanu dukaz, ze se skupiny lisi.
            "…: opakované ID",
        })
        exact = dict(stat="SK", prijemPresne=10.5, danPresne=1.5, sazbaSmlouvy=15)
        foreign = lambda **fields: {"nazev": "A", "osvc": {"zivnost": 100}, "zapocetZahranicniDane": [edit(exact, **fields)]}
        check(self, "CzTax/CreditInput.lean", {
            "prijemPresne: nelze spojit s prijem": annual(foreign(prijem=1)),
            "vydajePresne: vyžaduje prijemPresne v obecném základu": annual(
                foreign(prijemPresne=..., prijem=1, vydajePresne=1), foreign(zaklad="samostatny", vydajePresne=1)),
            "vydajePresne: výdaje převyšují příjem": annual(foreign(vydajePresne=11)),
            "přesné úhrny porovnejte příkazem vyklady nebo potvrďte celé Kč v prijem a dan": annual(foreign()),
        }, rejected, unreachable={
            # Presne uhrny uz predtim nasel jen v seznamu objektu.
            "….… musí být seznam", "….…[…] musí být objekt",
        })

    def test_commands(self):
        """Pausalni zaloha, terminy, zjednoduseny obrat pro DPH a mzda nebo podil ve firme."""
        dates = lambda **fields: [("terminy", {"rok": 2026} | fields)]
        turnover = lambda **fields: [("dph", dict(rok=2026, plneni=[]) | fields)]
        firm = lambda **fields: [("sro", dict(rok=2026, zisk=1000000) | fields)]
        advance = lambda *args: [("pausalni-zaloha", *args, None)]
        check(self, "CzTax/Commands.lean", {
            "nepodporované období 2019 pro paušální zálohu": advance("2019", "1"),
            "pásmo musí být 1, 2 nebo 3": advance("2026", "4"),
            "příjmy předchozího roku musí být nezáporné celé Kč": advance("2020", "1", "--eet-off", "-1"),
            "volba: --eet-off <rozhodne-prijmy-predchoziho-roku>": advance("2020", "1", "--jina"),
            "nepodporované období 2019 pro lhůty": dates(rok=2019),
            "lhutaPriznani musí být 3, 4 nebo 6 měsíců": dates(lhutaPriznani=5) + dates(lhutaPriznani=0),
            "dalsiLhutaPriznani musí být 3, 4 nebo 6 měsíců": dates(dalsiLhutaPriznani=5),
            "nesplneniPausalu je dostupné od roku 2021": dates(rok=2020, nesplneniPausalu=True),
            "nesplneniPausalu vyžaduje přiznání": dates(nesplneniPausalu=True, bezPriznani=True),
            "podaniPrehleduDuchodove musí být den roku 2027 nejpozději v poslední den lhůty":
                dates(podaniPrehleduDuchodove="2026-12-31") + dates(podaniPrehleduDuchodove="2027-12-31"),
            "podaniPrehleduZdravotni musí být den roku 2027 nejpozději v poslední den lhůty":
                dates(podaniPrehleduZdravotni="2026-12-31"),
            "nepodporované období 2019 pro obrat DPH": turnover(rok=2019),
            "plneni musí být seznam": turnover(plneni=1),
            "datum patří do jiného roku": turnover(plneni=[{"datum": "2025-12-31", "uplata": 1}]),
            "uplata je povinná": turnover(plneni=[{"datum": "2026-12-31"}]),
            "nepodporovaný rok s.r.o.": firm(rok=2019),
            "mesicu musí být 1 až 12": firm(mesicu=0),
            "mesicniMzda: minimální mzda za plný měsíc činí 22400 Kč": firm(mesicniMzda=22399),
            "zisk nestačí na minimální mzdu za plný měsíc": firm(zisk=1),
            "mzda a odvody firmy převyšují zisk": firm(mesicniMzda=1000000),
            "krokMzdy musí být kladný": firm(hledatMzdu=True, krokMzdy=0),
            "krokMzdy: průchod by přesáhl 500 000 mezd": firm(zisk=100000000, hledatMzdu=True, krokMzdy=1),
        }, rejected)

    def test_company(self):
        """Vstup firmy: majetek a odpisy, upravy vysledku, ztraty a vyporadani dane."""
        term = lambda year: dict(od=f"{year}-01-01", do=f"{year}-12-31")
        firm = lambda year=2026, **fields: [("dppo", dict(druh="sro", rezident=True, **term(year), vysledek=-1000) | fields)]
        card = dict(id="server", druh="vec", zarazeno="2025-01-01", skupina=1, zatrideni="CZ-CPA 26.20", nadRok=True,
                    metoda="rovnomerna", cena=120000, ucetniOdpis=0, odepsano=24000, let=1)
        new = dict(card, zarazeno="2026-03-01", odepsano=0, let=0)
        car = dict(new, id="auto", druh="m1", skupina=2, zatrideni="CZ-CPA 29.10.2", cena=3000000)
        special = dict(car, metoda="mimoradna", prvniOdpisovatel=True, bezemisni=True)
        earlier = dict(new, zarazeno="2023-03-01", metoda="mimoradna", prvniOdpisovatel=True)
        gift = dict(id="dar", duvod="osvobozeno", castka=5000)
        insurance = dict(id="prosinec", duvod="pojistneFirmy", castka=5000, zaplaceno="2026-02-01")
        loss = dict(term(2025), poradi=1, stanovena=5000, pozadovano=4500)
        back = dict(term(2025), poradi=1, zaklad=1000, pozadovano=1000)
        assets = lambda *cards, year=2026: sum((firm(year, majetek=[x]) for x in cards), [])
        items = lambda *entries: sum((firm(polozky=[x]) for x in entries), [])
        losses = lambda **fields: firm(ztraty=[loss | fields])
        check(self, "CzTax/Company.lean", {
            "určen pro běžnou českou rezidentní": firm(druh="fond") + firm(rezident=False),
            "nepodporované období DPPO": firm(2019) + firm(2028),
            "očekávám souvislé období": firm(do="2026-10-25") + firm(od="2026-01-02") + firm(do="2027-01-31") + firm(do="2025-12-31"),
            "nesouhlasí datum zařazení nebo vyřazení": assets(
                dict(new, zarazeno="2027-01-01"), dict(new, vyrazeni="2026-02-28"),
                dict(card, vyrazeni="2025-06-30"), dict(card, vyrazeni="2027-01-01")),
            "čekám vec, stavba nebo m1": assets(dict(card, druh="auto")),
            "majetek[0].zatrideni nesmí být prázdné": assets(dict(card, zatrideni="")),
            "skupina musí být 1 až 6": assets(dict(card, skupina=7)),
            "skupina neodpovídá druhu": assets(dict(card, skupina=0), dict(car, skupina=1)),
            "neznámý způsob odpisování": assets(dict(card, metoda="degresivni")),
            "nulový jmenovatel": assets(dict(card, uznano=dict(citatel=1, jmenovatel=0))),
            "uznano je povinné": assets(dict(car, zarazeno="2025-03-01", odepsano=330000, let=1)),
            "neplatný počáteční stav odpisů": assets(
                dict(new, odepsano=1), dict(new, let=1), dict(new, zvysenaCena=True), dict(card, odepsano=120001),
                dict(card, uznano=24001), dict(car, prerusit=True),
                dict(car, zarazeno="2024-03-01", odepsano=2500000, uznano=2000001, let=2)),
            "vyžaduje prvního odpisovatele bez přerušení": assets(
                dict(special, prvniOdpisovatel=False), dict(special, zhodnoceni=90000), dict(earlier, druh="stavba"),
                dict(earlier, prerusit=True, odepsano=0, let=0), dict(earlier, zvysenaCena=True, odepsano=0, let=0)),
            "jen skupinu 1 nebo 2": assets(dict(earlier, skupina=3), dict(earlier, zarazeno="2019-12-31"), year=2023),
            "vyžaduje mimořádný odpis bezemisní vozidlo": assets(dict(special, bezemisni=False)),
            "cenaVozidla: samostatná karta": assets(
                dict(new, cenaVozidla=3000000), dict(car, cenaVozidla=0), dict(car, cenaVozidla=3000000, zhodnoceni=90000),
                dict(special, cenaVozidla=3000000)),
            "zhodnoceni: věc do 80 000 Kč": assets(dict(new, cena=50000, zhodnoceni=30001)),
            "ucetniZustatek vyžaduje vyřazení": assets(dict(card, ucetniZustatek=1)),
            "neznámá úprava": items(dict(gift, duvod="sponzoring")),
            "kontrolujte období dočasné úpravy": items(
                dict(gift, zaplaceno="2026-02-01"), dict(gift, puvodniKonec="2025-12-31"),
                dict(insurance, puvodniKonec="2026-06-30"), dict(insurance, puvodniKonec="2025-12-30")),
            "chybí datum platby nebo potvrzení neuhrazeno": items(edit(insurance, zaplaceno=...)),
            "rozporné neuhrazeno": items(dict(insurance, neuhrazeno=True), dict(gift, neuhrazeno=True)),
            "k nákladu doprava chybí nezahrnutý výnos dar": sum((
                firm(polozky=[*others, dict(id="doprava", duvod="souvisejici", vynos="dar", castka=500)])
                for others in ([], [dict(gift, duvod="vynos")])), []),
            "požaduji dřívější období a pořadí od jedné": losses(poradi=0) + losses(**term(2026)),
            "poradi: nesouhlasí s počtem celých let": losses(poradi=2) + losses(**term(2024)),
            "použitá ztráta převyšuje stanovenou": losses(pouzito=5001),
            "podani: čekám radne, elektronicky, poradce nebo audit": firm(podani="postou"),
            "dalsiPodani: čekám radne": firm(dalsiPodani="postou"),
            "podano musí být po konci období": firm(podano="2026-12-31"),
            "mesicuPrijmu: očekávám 1 až 12": firm(mesicuPrijmu=0) + firm(mesicuPrijmu=13),
            "stanovenaZtrata přesahuje vzniklou": firm(stanovenaZtrata=1001),
            "vyžaduje celý rok od roku 2020": firm(2021, zpet=[dict(back, **term(2019), poradi=2)])
                + firm(zpet=[dict(back, od="2025-02-01")]),
            "soucasne vyžaduje zpětné uplatnění": firm(soucasne=True),
            "zpet vyžaduje stanovenou ztrátu": firm(zpet=[back]),
        }, rejected, unreachable={
            # Dalsi podminky zaruci, ze zpetne obdobi lezi mezi rokem 2020 a pocitanym rokem, ktery uz je podporovany.
            "….zpet: nepodporované období pro přepočet daně",
        })

    def test_property(self):
        """Pozemky, stavby a jednotky, jejich osvobozeni a zmeny proti minulemu roku."""
        town = dict(id="obec", koeficientObce=1.6, cenaPudy=8.37)
        property = lambda areas=(town,), year=2026, **tables: [("nemovitosti", dict(rok=year, uzemi=list(areas)) | tables)]
        item = lambda table, base: lambda areas=(town,), **fields: property(areas, **{table: [edit(base, **fields)]})
        land = item("pozemky", dict(id="pole", uzemi="obec", druh="ornaPuda", vymera=1000))
        building = item("stavby", dict(id="dum", uzemi="obec", druh="obytnyDum", zastavenaPlocha=120))
        unit = item("jednotky", dict(id="byt", uzemi="obec", druh="byt", podlahovaPlocha=80, podilNaPozemku=True))
        relief = lambda letter, **fields: dict(osvobozeni=dict(pismeno=letter) | fields)
        half = dict(podlahovaPlocha=1, celkovaPodlahovaPlocha=2)
        check(self, "CzTax/Property.lean", {
            "nepodporované období 2024 pro daň z nemovitých věcí": property(year=2024),
            "zadejte alespoň jeden pozemek, stavbu nebo jednotku": property(),
            "u území druha doplňte kraj": property([town | dict(kraj="Praha"), town | dict(id="druha")]),
            "koeficientObce: očekávám 1": property([town | dict(koeficientObce=1.5)]),
            "mistniKoeficient: očekávám 0,5 až 5": property([town | dict(mistniKoeficient=5.1)]) + building(mistniKoeficient=0.4),
            "mistniKoeficient: očekávám 0,5 až 1,5": land(mistniKoeficient=1.6),
            "cenaPudy musí být větší než nula": property([town | dict(cenaPudy=0)]),
            "uzemi: území jinde v evidenci chybí": land(uzemi="jinde") + property(prodane=[dict(id="pole", uzemi="jinde")]),
            "doplňte koeficientObce u území obec": building([edit(town, koeficientObce=...)]),
            "koeficientObce se u tohoto druhu nepoužije": land(koeficientObce=1.6) + building(druh="garaz", koeficientObce=1.6),
            "doplňte cenaPudy u území obec": land([edit(town, cenaPudy=...)]),
            "podil: očekávám kladný podíl nejvýše 1": sum((
                land(podil=dict(citatel=a, jmenovatel=b)) for a, b in ((0, 1), (2, 1), (1, 0))), []),
            "vymera musí být větší než nula": land(vymera=0),
            "podlahovaPlocha musí být větší než nula": unit(podlahovaPlocha=0) + unit(**relief("k", podlahovaPlocha=0)),
            "vyuziti patří jen k druhu ostatniPlocha": land(vyuziti="zelen"),
            "podnikani patří jen k ploše nebo stavbě pro podnikání": land(podnikani="prumysl") + building(podnikani="prumysl")
                + unit(podnikani="prumysl"),
            "zastaveno: u tohoto druhu zadejte rovnou zdaňovanou výměru": land(druh="stavebniPozemek", zastaveno=1),
            "zastaveno převyšuje výměru pozemku": land(zastaveno=1001),
            "chraneneUzemi patří jen k rekreační budově": building(chraneneUzemi=True),
            "podnikaniPlocha patří jen k obytnému domu, bytu, garáži a ostatní jednotce":
                building(druh="rekreace", podnikaniPlocha=1) + unit(druh="podnikani", podnikani="ostatni", podnikaniPlocha=1),
            "podnikaniPlocha převyšuje podlahovou plochu jednotky": unit(podnikaniPlocha=81),
            "podlahovaPlocha patří ke stavbě nebo jednotce": land(**relief("k", podlahovaPlocha=1)),
            "pismeno: důvod s se tohoto druhu pozemku netýká": land(**relief("s")),
            "vymera převyšuje zdaňovanou výměru 900 m²": land(zastaveno=100, **relief("k", vymera=901)),
            "vymera patří k pozemku": building(**relief("k", vymera=1)),
            "podlahovaPlocha převyšuje celkovou podlahovou plochu": building(
                **relief("k", podlahovaPlocha=3, celkovaPodlahovaPlocha=2)),
            "pismeno: důvod d se tohoto druhu netýká": unit(**relief("d")),
            "podle písmene i je osvobozená celá stavba": building(**relief("i", **half)),
            "částečné osvobození podle písmene n) u spoluvlastníka nepočítáme": building(
                podil=dict(citatel=1, jmenovatel=2), **relief("n", **half)),
            "podnikaniPlocha: u celé osvobozené nemovitosti plochu pro podnikání neuvádějte": building(
                podnikaniPlocha=1, **relief("k")),
            "rokUdalosti patří jen k časově omezenému osvobození": building(**relief("k", rokUdalosti=2020)),
            "rokUdalosti: očekávám rok nejpozději 2026": building(**relief("r", rokUdalosti=2027))
                + building(**relief("r", rokUdalosti=1899)),
            "zapsano patří jen k nemovitosti se zmena nabyti": land(zapsano="2026-01-02") + land(zmena="uprava", zapsano="2026-01-02"),
            "zapsano: očekávám den v roce 2026": land(zmena="nabyti", zapsano="2025-12-31"),
        }, rejected)

    def test_broker_payments(self):
        """Dividendy, prodeje akcii, kurzy, poplatky a volba zakladu ve vypisu od brokera."""
        paid = dict(den="2026-03-02", mena="CZK", kurz=1, jednotek=1)
        trade = paid | dict(druh="prodejAkcie", castka=10, srazka=0, prodanaCast="Jedna akcie", primeNabyti=True, prirazeno=True,
                            bezPoplatku=True, nakup=paid | dict(den="2026-01-02", castka=5))
        broker = lambda events, extra={}, year=2026, **fields: annual(
            {"nazev": "A", "broker": edit(STATEMENT | {"udalosti": events}, **fields)} | extra, year=year)
        dividend = lambda **fields: broker({"a": edit(DIVIDEND, **fields)})
        sale = lambda extra={}, **fields: broker({"a": edit(trade, **fields)}, extra, zaklad=..., vsechnyProdeje=True)
        fee = lambda **fields: sale(bezPoplatku=..., poplatky={"f": edit(paid, castka=1, **fields)})
        both = lambda extra, **fields: broker({"a": DIVIDEND}, extra, **fields)
        check(self, "CzTax/Broker/Money.lean", {
            "broker.metodaKurzu: zvolte denni nebo jednotny": both({}, metodaKurzu="jiny"),
            "udalosti.1: neplatné ID": broker({"1": DIVIDEND}),
            "castkaKc: potvrďte částku na haléře": dividend(kurz=25.001, castka=1),
            "poplatky: přiřaďte všechny poplatky, nebo potvrďte bezPoplatku = ano": sale(bezPoplatku=...),
            "bezPoplatku: poplatky už jsou uvedené, pole vynechte nebo zadejte ne": sale(poplatky={"f": paid}),
            "mena: očekávám třípísmenný kód měny": dividend(mena="eur") + dividend(mena="EU"),
            "metodaKurzu: různé metody pro stejný rok": sale(nakup=trade["nakup"] | dict(metodaKurzu="denni")),
            "kurz: různý kurz téže měny pro stejné období": broker({"a": DIVIDEND, "b": DIVIDEND | dict(kurz=24)}),
        }, rejected)
        rounded = DIVIDEND | dict(castka=2000.02, srazka=300)
        credit = dict(stat="SK", prijem=1, dan=0, sazbaSmlouvy=15)
        confirmed = lambda **fields: broker({"a": rounded}, potvrzeni={"A": fields})
        check(self, "CzTax/Broker.lean", {
            "udalosti: zadejte pojmenované události": broker(1),
            "udalosti: chybí události": broker({}),
            "udalosti.a.druh: očekávám dividenda nebo prodejAkcie": dividend(druh="urok") + dividend(druh=...),
            "udalosti.a.den: datum mimo zadaný rok": dividend(den="2025-12-31"),
            "statZdroje: zadejte zahraniční stát velkými písmeny": dividend(statZdroje="CZ") + dividend(statZdroje="us"),
            "prostyZapocet: vyžaduji potvrzený prostý zápočet": dividend(prostyZapocet=False),
            "castka: chybí kladná hrubá dividenda": dividend(castka=0, srazka=0),
            "srazka: srážka převyšuje příjem": dividend(srazka=2001),
            "sazbaSmlouvy: zadejte 0 až 100 na dvě místa": dividend(sazbaSmlouvy=100.01),
            "sazbaSmlouvy: různé sazby pro stejný stát": broker({"a": DIVIDEND, "b": DIVIDEND | dict(sazbaSmlouvy=10)}),
            "potvrzeni.A.prijem: potvrďte 50000 nebo 50001 Kč": confirmed(prijem=50002),
            "potvrzeni.A.dan: chybí potvrzená částka": confirmed(prijem=50001, dan="?"),
            "potvrzeni.A.dan: potvrzená daň převyšuje příjem": broker(
                {"a": DIVIDEND | dict(castka=0.02, srazka=0.02)}, potvrzeni={"A": dict(prijem=0, dan=1)}),
            "zaklad: údaj patří k dividendám": broker({"a": trade}, vsechnyProdeje=True),
            "potvrzeni: údaj patří k dividendám": broker({"a": trade}, zaklad=..., potvrzeni={}, vsechnyProdeje=True),
            "zaklad: zvolte obecny nebo samostatny": both({}, zaklad="jiny"),
            "zaklad: samostatný základ je dostupný od roku 2021": broker(
                {"a": DIVIDEND | dict(den="2020-04-15")}, year=2020, zaklad="samostatny"),
            "kapital musí být objekt": both({"kapital": 1}),
            "kapital.ostatni: nelze spojit s dividendami od brokera": both({"kapital": {"ostatni": 1}}),
            "samostatnyZaklad.zahranicniDividendy: nelze spojit s dividendami od brokera": both(
                {"samostatnyZaklad": {"zahranicniDividendy": 1}}, zaklad="samostatny"),
            "kapital.zahranicniPlneni: ověřte společnou volbu základu podle § 8 odst. 8": both(
                {"kapital": {"zahranicniPlneni": [1]}}, zaklad="samostatny"),
            "zapocetZahranicniDane: zápočty už vyplývají z dividend od brokera": both({"zapocetZahranicniDane": [credit]}),
            "primeNabyti: očekávám přímo nabyté soukromé akcie bez přeměn a opcí": sale(primeNabyti=False),
            "prirazeno: přiřaďte prodanou část k nákupu a všem souvisejícím výdajům": sale(prirazeno=False),
            "srazka: prodej se zahraniční srážkou nelze použít": sale(srazka=1),
            "srazkaKc: očekávám nulovou srážku": sale(srazkaKc=1),
            "nakup.den: nákup následuje až po prodeji": sale(nakup=trade["nakup"] | dict(den="2026-03-03")),
            "poplatky: očekávám poplatky podle ID": sale(poplatky=1),
            "poplatky.f.den: poplatek z pozdějšího roku": fee(den="2027-01-02"),
            "očekávám roční výpočet jedné osoby za rok 2020 až 2027": both({"spoluprace": dict(podilProcent=1, mesicu=1)})
                + annual({"nazev": "A", "broker": STATEMENT}, year=2028, odhad=dict(prumernaMzda=50000, minimalniMzda=25000)),
            "kontrakty: chybí plnění": both({}, uplnyPocatek=True),
            "vsechnyProdeje: zahrňte všechny prodeje včetně ostatních brokerů": broker(
                {"a": trade}, zaklad=..., vsechnyProdeje=False),
            "vsechnyProdeje: chybí spárované prodeje": both({}, vsechnyProdeje=True),
            "ostatni musí být objekt": sale({"ostatni": 1}),
            "ostatni.akcie: prodeje už vyplývají z výpisu": sale(other(akcie=[])),
            "potvrzeni.A.prijem: chybí částka, pro porovnání pole vynechte": [
                ("--views", {"vstup": data}) for _, data in confirmed(prijem="?")],
        }, rejected, unreachable={
            # Den prevodu akcii z opce ma jen davka, ke ktere je dolozeny prodej.
            "…: chybí doklad o prodeji akcií",
        })

    def test_broker_cash(self):
        """Zustatky, pohyby mimo obchody, jejich posouzeni a mezisoucty podle druhu."""
        state = dict(mena="CZK", pocatek=0, konec=0)
        move = dict(den="2026-02-01", mena="CZK", castka=5, smer="prijem", druh="vklad", doklad="D1")
        broker = lambda **fields: annual({"nazev": "A", "broker": edit(
            STATEMENT | {"zustatky": {"z": state}, "udalosti": {}}, zaklad=...) | fields})
        moves = lambda *entries, **fields: broker(pohyby={f"m{i}": edit(move, **x) for i, x in enumerate(entries)}, **fields)
        sums = lambda *entries: broker(mezisoucty={f"s{i}": dict(mena="CZK", castka=0) | x for i, x in enumerate(entries)})
        swap = dict(druh="smena", par="p")
        interim = lambda **fields: [("kontrakty", {"rok": 2026, "broker": dict(
            metodaKurzu="jednotny", vypisDo="2026-01-31", zustatky={"z": state}, **fields)})]
        check(self, "CzTax/Broker/Cash.lean", {
            "vypisDo: datum mimo zadaný rok": broker(vypisDo="2025-12-31"),
            "vypisDo: průběžný výpis do 2026-06-30. Pro roční výpočet doložte výpis k 31. 12. 2026. Dílčí přehled":
                broker(vypisDo="2026-06-30"),
            "pohyby.m.castka: platba 2026-02-01 je po konci výpisu 2026-01-31": interim(pohyby={"m": move}),
            "zustatky: očekávám objekt podle ID": broker(zustatky=1),
            "zustatky.z: očekávám objekt": broker(zustatky={"z": 1}),
            "zustatky: doložte počáteční a konečné zůstatky za účet a měnu": broker(zustatky={}),
            "zustatky.y: opakovaný zůstatek hlavni CZK": broker(zustatky={"x": state, "y": state}),
            "posouzeni: chybí další pohyby": broker(posouzeni={"urok": "Doklad"}),
            "smer: očekávám prijem nebo vydaj": moves(dict(smer="tam")),
            "posouzeni.urok: chybí posouzení": moves({}, posouzeni={"urok": "?"}),
            "pohyby.a: ID se opakuje u události nebo poplatku": broker(udalosti={"a": DIVIDEND}, pohyby={"a": move}),
            "druh: neznámý druh pohybu dar": moves(dict(druh="dar")),
            "den: datum mimo zadaný rok": moves(dict(den="2025-12-31")),
            "castka: očekávám nenulový pohyb": moves(dict(castka=0)),
            "par: patří ke směně nebo jejímu poplatku": moves(dict(par="p")),
            "posouzeni: tento druh posouzení nepřebírá": moves(dict(posouzeni="Doklad")),
            "smer: nesouhlasí s druhem pohybu": moves(dict(smer="vydaj")) + moves(dict(druh="vyber")),
            "pohyby: u směny p doložte oba pohyby": moves(swap),
            "pohyby: směna p vyžaduje dvě různé měny a opačné směry": moves(swap, swap | dict(smer="vydaj"))
                + moves(swap, swap | dict(mena="EUR")),
            "par: chybí směna p": moves(dict(druh="poplatekSmeny", par="p", smer="vydaj")),
            "castka: chybí směr platby": broker(kontrakty={"a": move | dict(smer="zadny")}),
            "druh: neznámá událost urok": broker(udalosti={"a": DIVIDEND | dict(druh="urok")}),
            "zadejte právě jedno z polí druh a druhy": sums({}) + sums(dict(druh="urok", druhy=["urok"])),
            "druhy: očekávám seznam druhů": sums(dict(druhy="urok")),
            "druhy: očekávám neprázdný seznam druhů": sums(dict(druhy=[])),
            "druhy[0]: očekávám název druhu": sums(dict(druhy=[1])),
            "mezisoucty.s0: chybí zůstatek pro hlavni EUR": sums(dict(druh="urok", mena="EUR")),
            "druh: neznámý druh mezisoučtu": sums(dict(druh="dar")),
            "druhy[1]: opakovaný mezisoučet hlavni CZK urok": sums(dict(druhy=["urok", "urok"])),
            # Tyto duvody model sbira a vypise je najednou.
            "pohyby.m0.posouzeni: doložte daňové posouzení pohybu mimo výpočet": moves(dict(druh="ostatni")),
            "posouzeni.urok: doložte posouzení společně nebo u pohybů m0, m1": moves(dict(druh="urok"), dict(druh="urok")),
            "zustatky.z.konec: hlavni CZK, vypočteno 5, výpis 0, rozdíl 5": moves({}),
            "pohyby.m0.castka: chybí zůstatek pro hlavni EUR": moves(dict(mena="EUR")),
        }, rejected)

    def test_contracts(self):
        """Opce a futures: doklady, parovani udalosti, vyporadani akciemi a volba vykladu."""
        day = lambda date: dict(obchod=date, narok=date, den=date, vyporadani=date)
        fill = dict(kontrakt="k", role="kratka", nastroj="put", mnozstvi=1, mena="CZK", kurz=1, jednotek=1, definitivni=True,
                    pravidla="Doklad trhu", bezPoplatku=True)
        opening = fill | day("2026-01-05") | dict(plneni="otevreni", castka=5, smer="prijem")
        closing = fill | day("2026-01-06") | dict(plneni="uzavreni", castka=3, smer="vydaj")
        # Prirazeni vypsaneho putu je nakup akcii, prirazeni vypsaneho callu prodej drive koupenych.
        assigned = closing | dict(plneni="prirazeni", castka=100, akcie="x", pocetAkcii=100)
        call = dict(nastroj="call")
        bought = fill | day("2026-01-02") | call | dict(plneni="nakupAkcii", castka=80, smer="vydaj", akcie="x", pocetAkcii=100)
        sold = closing | dict(plneni="prodejAkcii", castka=120, smer="prijem", akcie="x", pocetAkcii=100)
        future = dict(nastroj="future", role="dlouha")
        start = opening | future | dict(castka=0, smer="zadny")
        daily = closing | future | dict(plneni="denni", castka=1, smer="prijem")
        settled = daily | day("2026-01-08") | dict(plneni="konecne")
        fee = lambda date="2026-01-05": dict(
            bezPoplatku=..., nakladyKontraktu={"f": dict(den=date, mena="CZK", kurz=1, jednotek=1, castka=1)})
        base = dict(metodaKurzu="jednotny", uplnyPocatek=True, dalsiZbytkove=dict(prijmy=0, vydaje=0))
        choice = {"volbaVykladu": {"kontrakty": "podlePlneni"}}
        broker = lambda events, extra=choice, **fields: annual(
            {"nazev": "A", "broker": edit(base | {"kontrakty": events}, **fields)} | extra)
        events = lambda *rows, **fields: broker(dict(zip("abcde", rows)), **fields)
        close = lambda **fields: events(opening, edit(closing, **fields))
        price = lambda *rows, **fields: events(*rows, extra={"volbaVykladu": {"kontrakty": "premieUAkcii"}}, **fields)
        assign = lambda *more, **fields: price(opening, edit(assigned, **fields), *more)
        written = lambda purchase={}, **fields: price(
            opening | call, assigned | call | dict(castka=90, smer="prijem") | fields, bought | purchase)
        futures = lambda *rows: events(start, *rows)
        overview = lambda **fields: [
            ("kontrakty", {"rok": 2026, "broker": base | {"kontrakty": {"a": opening, "b": closing}} | fields})]
        check(self, "CzTax/Broker/Contracts.lean", {
            "kontrakty: očekávám události podle ID": broker(1),
            "kontrakty: chybí události": broker({}),
            "udalosti: očekávám objekt": overview(udalosti=1),
            "kontrakty.a: ID události se opakuje ve výpisu": broker({"a": opening}, udalosti={"a": DIVIDEND}, zaklad="obecny"),
            "role: očekávám dlouha, kratka": close(role="jina"),
            "nakladyKontraktu: očekávám poplatky podle ID": close(nakladyKontraktu=1),
            "nakladyKontraktu.f: opakovaný poplatek": events(edit(opening, **fee()), edit(closing, **fee())),
            "konecnePozice: očekávám doklady podle ID kontraktu": events(opening, closing, konecnePozice=1),
            "konecnePozice.x: chybí podklady kontraktu": events(
                opening, closing, konecnePozice={"x": dict(mnozstvi=1, doklad="D")}),
            "akcie: opakovaná dávka x": events(
                opening, assigned, opening | dict(kontrakt="l"), assigned | dict(kontrakt="l")),
            "Dílčí přehled a vynechaná ID zobrazí příkaz kontrakty.": events(opening),
            "ostatni.derivaty: nelze spojit s $.varianty[0].broker.kontrakty": events(
                opening, closing, extra=other(derivaty=dict(prijmy=0, vydaje=0))),
            "volbaVykladu.seskupeni: pole patří k ostatni.skupinyDerivatu, u výpisu použijte volbaVykladu.kontrakty": events(
                opening, closing, extra={"volbaVykladu": {"seskupeni": "x"}}),
            "volbaVykladu.kontrakty: neznámý výklad, zadejte podlePlneni": events(
                opening, closing, extra={"volbaVykladu": {"kontrakty": "x"}}),
            "volbaVykladu.kontrakty: zvolte podlePlneni, spolecnyDruh, nebo použijte příkaz vyklady": events(
                opening, closing, extra={}),
            "dalsiZbytkove: doložte další příjmy a výdaje celého zbytkového druhu, i když jsou nulové": events(
                opening, closing, dalsiZbytkove=...),
        }, rejected, unreachable={
            # Porovnani s kontrakty se vzdy tyka jejich vlastnich vykladu a vypis cte jen rocni vypocet.
            "…: nelze spojit různé otázky v jednom porovnání", "…: vyžaduje roční výpočet",
        })
        check(self, "CzViews/Zdp/Dpfo/Events.lean", {
            "a: ověřte částku a směr platby, očekávám prijem": events(opening | dict(smer="vydaj"))
                + events(opening | dict(castka=0)),
            "b: ověřte roli při vypořádání akciemi": assign(plneni="uplatneni"),
            "b: chybí ID a počet akcií": assign(akcie=...) + assign(pocetAkcii=0),
            "b: posouzení budoucího převodu patří k převodu dříve držených akcií": assign(budouciPrevod=False)
                + close(budouciPrevod=False),
            "c: nesouhlasí ID nebo počet akcií": assign(sold | dict(akcie="y")) + assign(sold | dict(pocetAkcii=99)),
            "c.mnozstvi: pohyb akcií patří k celé pozici, očekávám počet kontraktů 1": assign(sold | dict(mnozstvi=2)),
            "c: chybí opačný pohyb akcií": assign(sold | dict(plneni="nakupAkcii", smer="vydaj")),
            "c: převod akcií předchází jejich nabytí": assign(sold | day("2026-01-05")) + written(day("2026-01-07")),
            "b: chybí původní nákup již držených akcií": price(opening | call, assigned | call | dict(smer="prijem")),
            "b: strategii posuďte společně s dalšími částmi": close(strategie="spread"),
            "b: nesouhlasí identita kontraktu, instrument nebo role": close(role="dlouha") + close(nastroj="call"),
            "b: očekávám kladné množství": close(mnozstvi=0),
            "b: nárok, platba ani vypořádání nesmějí předcházet obchodu": sum(
                (close(**{key: "2026-01-04"}) for key in ("narok", "den", "vyporadani")), []),
            "b: celkový výsledek pozice nelze přičíst k jednotlivým vypořádáním": close(plneni="souhrn"),
            "b: jistina nebo marže vyžaduje samostatný doklad o blokaci a vrácení": close(plneni="zajisteni"),
            "b: doložte definitivní vypořádání, přecenění nebo blokace nestačí": close(definitivni=False),
            "b: původní zdanění a rozdělení uveďte u otevření": close(puvodniZdaneni="zdaneno") + close(rozdeleni="pomerne"),
            "b: událost předchází otevření pozice": close(**day("2026-01-04")),
            "b: doložte vazbu na konkrétní uplatnění nebo přiřazení": close(akcie="x") + close(pocetAkcii=1),
            "b: u futures očekávám denní nebo konečné vypořádání": futures(daily | dict(plneni="uzavreni")),
            "b: ověřte směr vypořádání": futures(daily | dict(smer="zadny")),
            "b: při odkupu vypsané opce ověřte zánik závazku": close(plneni="prevod"),
            "b: neznámý mechanismus plnění opce": close(plneni="jine"),
            "Duplicitní denní vypořádání téhož kontraktu": futures(daily, daily, settled),
            "b: obchod nebo platba po konci výpisu 2026-01-05": overview(vypisDo="2026-01-05"),
            "Doložte právě jedno otevření a úplnou počáteční pozici": events(closing) + events(opening, opening, closing),
            "K podkladu přiřaďte jediný nákup nebo prodej celé dávky akcií": assign(sold, sold),
            "Chybí přiřazení nebo uplatnění opce s vazbou na akcie": events(opening, closing, sold),
            "c: dvojí uzavření nebo pohyb po uzavření pozice": events(opening, closing, closing),
            "b: denní pohyb musí pokrýt celé zbývající množství": futures(daily | dict(mnozstvi=2), settled),
            "b: uzavírané množství převyšuje zůstatek 1": close(mnozstvi=2),
            "b: vypořádání akciemi vyžaduje celou pozici": price(opening | dict(mnozstvi=2, rozdeleni="pomerne"), assigned),
            "a.rozdeleni: pro dílčí uzavření doložte stejné kusy a potvrďte pomerne": events(opening | dict(mnozstvi=2), closing),
            "konecnePozice.k.mnozstvi: nesouhlasí s obchody, k 31. 12. 2026 zbývá 0": events(
                opening, closing, konecnePozice={"k": dict(mnozstvi=1, doklad="D")}),
            "konecnePozice.k: pozice není uzavřená. Doplňte uzavření, nebo k 31. 12. 2026 uveďte mnozstvi a doklad": events(opening),
            "k: výpis se netýká roku 2026": events(opening | day("2025-01-05"), closing | day("2025-01-06")),
        }, rejected)
        check(self, "CzViews/Zdp/Dpfo/Stock.lean", {
            "b.castka: prémie převyšuje cenu akcií, zápornou pořizovací cenu posuďte samostatně": assign(castka=4),
            "c.den: platbu a převod akcií v různých letech posuďte zvlášť": assign(sold | dict(vyporadani="2027-01-04")),
            "a.nakladyKontraktu: poplatek po roce prodeje akcií posuďte samostatně": price(
                edit(opening, **fee("2027-01-04")), assigned, sold),
            "b.budouciPrevod: příjem z budoucího převodu posuďte samostatně": written(budouciPrevod=True),
            "b.budouciPrevod: doložte, zda se neuplatní výluka pro příjem z budoucího převodu": written(day("2022-01-03")),
        }, rejected, unreachable={
            # Parovani udalosti uz drive overi vyporadani, akcie i jejich nakup.
            "…: chybí vypořádání akciemi", "…: chybí vazba na akcie", "…: chybí původní pořízení akcií",
        })
        check(self, "CzViews/Zdp/Dpfo/Contracts.lean", {
            "b.den: platba mimo podporované roky 2020–2027": close(den="2028-01-03"),
            "a.nakladyKontraktu.f.den: poplatek mimo podporované roky 2020–2027": events(
                edit(opening, **fee("2028-01-03")), closing),
        }, rejected)

    def test_assessment(self):
        """Hlaseni, ktera zavisi na spocitanem vysledku, dvoji nazvy poli a porovnani vykladu."""
        premiums = lambda **fields: {"osvc": {"zivnost": 100000}, "pojistne": fields}
        settle = lambda paid={}, **fields: {
            "zamestnani": 1, "platbyDane": dict(srazeneZalohy=0) | paid, "rocniZuctovani": {"zadost": True}, "priznani": fields}
        retired = dict(duchodoveHlavniMesicu=6, starobniDuchodMesicu=7)
        check(self, "CzTax/Assessment.lean", {
            "rocniZuctovani: doplňte priznani.soubezniPlatci": annual(settle()),
            "rocniZuctovani: doplňte priznani.prohlaseniUVsech": annual(settle(soubezniPlatci=False)),
            "platbyDane.ostatniDanoveZalohy vypořádá jen přiznání, doplňte rocniZuctovani.priznani misto nebo pozdeji": annual(
                settle(dict(ostatniDanoveZalohy=1), soubezniPlatci=False, prohlaseniUVsech=True)),
            "pojistne.starobniDuchodMesicu: sleva na pojistném platí až od roku 2025": annual(premiums(**retired), year=2024),
            "pojistne.starobniDuchodMesicu přesahuje počet měsíců výkonu": annual(premiums(**retired)),
            "pojistne.starobniDuchodMesicu vyžaduje měsíce důchodového pojištění": annual(premiums(starobniDuchodMesicu=1)),
            "pojistne.duchodovyUrcenyZaklad vyžaduje účast na pojištění a částku od povinného základu do ročního maxima":
                annual(premiums(duchodoveHlavniMesicu=12, duchodovyUrcenyZaklad=1)),
            "pojistne: nenulový dílčí základ § 7 nelze rozdělit bez započteného měsíce pro § 10 nebo § 5b": annual(
                premiums(duchodoveHlavniMesicu=0, duchodoveHlavniVykonMesicu=6, duchodoveVedlejsiMesicu=0,
                         duchodoveVedlejsiVykonMesicu=6)),
            "zapocetZahranicniDane je určen pro běžný režim": annual(
                FLAT | {"osvc": {"zivnost": 100}, "zapocetZahranicniDane": [dict(stat="SK", prijem=1, dan=0, sazbaSmlouvy=15)]}),
            "pojistne.zdravotniZalohy jsou určeny pro běžný režim po celý rok": annual(
                FLAT | premiums(zdravotniZalohy=dict(zahajeni=True))),
            "pojistne.duchodoveZalohy jsou určeny pro běžný režim po celý rok": annual(
                FLAT | premiums(duchodoveHlavniMesicu=12, duchodoveZalohy={})),
            "pojistne: důchodové volby jsou určeny pro běžný režim": annual(
                FLAT | premiums(duchodoveHlavniMesicu=12, duchodovaPrihlaska=True)),
            "osvc.prechod patří do roku před změnou, ne do roku s daní rovnou paušální dani": annual(
                FLAT | {"osvc": {"zivnost": 100, "prechod": {"pohledavky": 1}}}),
        }, rejected)
        named = {"nazev": "A", "broker": STATEMENT}
        check(self, "CzTax/InputNames.lean", {
            "investicniVypis: pole investicniVypis a broker označují totéž. Použijte jen jeden název.": annual(
                named | {"investicniVypis": STATEMENT}),
            'investicniVypis: základ používá broker. Pro odebrání zadejte "broker": null, pro zachování údaj vynechte.': [
                ("--data", {"rok": 2026, "varianty": [named, {"nazev": "B", "zaklad": "A", "investicniVypis": None}]})],
        }, rejected)


if __name__ == "__main__":
    unittest.main()
