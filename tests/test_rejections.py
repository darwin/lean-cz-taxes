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


def child(**fields):
    """Umisteni jednoho ditete. Zakladem jsou vydaje, odchylka pole pridava nebo odebere."""
    return personal(skolkovne=[edit({"vydaje": 1}, **fields)])


JOB = dict(platce=1, vztah=1, mesic=1, druh="pomer", sjednano=30000, prohlaseni=True, castka=30000)
UNSIGNED = dict(prohlaseni=False, slevy=False)
FLAT = {"pausalniRezim": {"pasmo": 1}}


def work(*jobs, extra={}, **fields):
    """Rozpis mezd, u kazdeho vztahu jen odchylky od bezneho lednoveho pomeru. `extra` patri vedle rozpisu."""
    return {"prace": {"osoba": 1, "vztahy": [edit(JOB, **job) for job in jobs or [{}]], **fields}} | extra


def job(**fields):
    return work(fields)


SALE = dict(id="p", druh="sluzba", datum="2026-03-10", cena=1000, sDani=False, sazba=21, zarazeni="služba", puvod="smlouva")
BUY = dict(id="n", datum="2026-03-10", doruceno="2026-03-10", zaklad=1000, dan=210, sazba=21, ucel="plny")
ABROAD = dict(id="n", dodavatel="registrovanyVEu", datum="2026-03-10", zaklad=1000, sazba=21, ucel="plny")
SERVICE = ABROAD | dict(plneni="sluzbaPodleOdberatele")
GOODS = ABROAD | dict(plneni="zbozi", odkud="jinyStatEU")
EXPORT = dict(id="p", druh="sluzba", odberatel="registrovanyVEu", dic="DE123456789", plneni="sluzbaPodleOdberatele",
              datum="2026-03-10", cena=1000)
SHIPPED = dict(id="p", druh="zbozi", odberatel="registrovanyVEu", dic="DE123456789", kam="jinyStatEU", prepravaDolozena=True,
               datum="2026-03-10", cena=1000)
EURO = dict(mena="EUR", kurz=25, denKurzu="2026-03-10")
DISTANT = SALE | EURO | dict(druh="zbozi", odberatel="spotrebitel", kam="jinyStatEU", stat="DE", zahranicniSazba=19)


def vat(year=2026, **fields):
    """Evidence platce, u nehoz obrat minulych let neni potreba dokladat."""
    return [("dph", edit(dict(rok=year, platceOd="2020-01-01"), **fields))]


def sold(base, *changes, **fields):
    """Pro kazdou zmenu samostatna evidence s jedinym prodejem."""
    return [job for change in changes or [{}] for job in vat(prodeje=[edit(base, **change)], **fields)]


def bought(base, *changes, **fields):
    return [job for change in changes or [{}] for job in vat(nakupy=[edit(base, **change)], **fields)]


def fix(original, day="2026-05-10", **fields):
    """Oprava dokladu, jejiz vsechny dny pripadaji na stejny den. Bez duvodu jde o storno."""
    return edit(dict(id="o", puvodni=original, duvod="storno") | dict.fromkeys(
        ("datum", "vystaveno", "usili", "zjisteno", "doruceno"), day), **fields)


def claimed(day="2026-03-31", value=210, **fields):
    """Uplatneny odpocet z nakupu."""
    return dict(uplatneni=[dict(obdobi=day, castka=value) | fields])


def dated(day):
    """Obchod, jehoz vsechny dny pripadaji na stejny den."""
    return dict(obchod=day, narok=day, den=day, vyporadani=day)


FILL = dict(kontrakt="k", role="kratka", nastroj="put", mnozstvi=1, mena="CZK", kurz=1, jednotek=1, definitivni=True,
            pravidla="Doklad trhu", bezPoplatku=True)
OPENING = FILL | dated("2026-01-05") | dict(plneni="otevreni", castka=5, smer="prijem")
CLOSING = FILL | dated("2026-01-06") | dict(plneni="uzavreni", castka=3, smer="vydaj")
CONTRACTS = dict(metodaKurzu="jednotny", uplnyPocatek=True, dalsiZbytkove=dict(prijmy=0, vydaje=0))

KINDS = {"osoba": ("ja", "ona", "dite", "teta"), "firma": ("a", "b"), "zahranicniSubjekt": ("cizi", "druhy"), "domacnost": ("dum", "chata"),
         "hypoteka": ("uver", "pujcka"), "sverenskyFond": ("fond",)}
FIRM = dict(starsiZisk=0, vyplataZisku=0)
CHILD = dict(pouzeEvidence=True)
FORECAST = dict(odhad=dict(prumernaMzda=50000, minimalniMzda=25000))


def plan(year=2026, root={}, **subjects):
    """Propojeny plan s jedinou variantou. Druh subjektu plyne z jeho ID."""
    declared = {id: dict(druh=kind, nazev=id) for kind, ids in KINDS.items() for id in ids if id in subjects}
    data = dict(druh="propojeny", rok=year, subjekty=declared, varianty=[dict(nazev="A", udaje=subjects)])
    return [("propojene", edit(data, **root))]


def linked_change(field, base, patch):
    """Propojeny plan, ve kterem odvozena varianta meni jedno pole firmy."""
    return ("zmeny", {"subjekty": {"a": {"druh": "firma"}}, "varianty": [
        {"nazev": "A", "udaje": {"a": {field: base}}}, {"nazev": "B", "zaklad": "A", "udaje": {"a": {field: patch}}}]})


class RejectionTests(unittest.TestCase):
    def test_modules(self):
        """Modul s novym hlasenim potrebuje tabulku."""
        covered = set(re.findall(r'check\(self, "(.+?)"', Path(__file__).read_text(encoding="utf-8")))
        source = ROOT / "model"
        modules = {str(path.relative_to(source)) for folder in ("CzTax", "CzViews") for path in (source / folder).rglob("*.lean")}
        # Uplnost registru vykladu overuje tests/Views.lean.
        self.assertEqual({name for name in modules - covered if messages(name)}, {"CzViews/Basic.lean"})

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
            "patří jen do roku 2023": annual(personal(manzel=True), deductions(penze=1), deductions(zivotniPojisteni=1)),
            "slevu zákon zná do roku 2023 a znovu od roku 2027": annual(
                personal(student=True), personal(mesiceStudia=[1]), personal(skolkovne=[1])),
            "uveďte jen jeden příznak nároku na manžela": annual(personal(manzel=True, manzelSDitetemDo3=True), year=2023),
            "školkovné a slevu na manžela uplatněte za rok": annual(monthly(manzel=True), monthly(skolkovne=[1]), year=2023),
            "mesiceStudia vyžadují student = ano": annual(personal(mesiceStudia=[1]), year=2023),
            "mesiceInvalidity vyžadují invalidita 1-2 nebo 3": annual(personal(mesiceInvalidity=[1])),
            "mesiceZtpp vyžadují ztpp = ano": annual(personal(mesiceZtpp=[1]), personal(ztpp=False, mesiceZtpp=[1])),
            "skolkovne musí být seznam s položkou za každé dítě": annual(personal(skolkovne=1), year=2023),
            "skolkovne[1]: očekávám nezápornou částku v celých Kč nebo objekt s polem vydaje": annual(
                *(personal(skolkovne=[1, x]) for x in (-1, "1", 1.5)), year=2027),
            "skolkovne[0].vydaje je povinné": annual(child(vydaje=...), year=2027),
            "skolkovne[0].pocetDomacnosti lze zadat od roku 2027": annual(child(pocetDomacnosti=2), year=2023),
            "skolkovne[0].dohodnuteMaximum lze zadat od roku 2027": annual(child(dohodnuteMaximum=1), year=2023),
            "uveďte jen jedno z polí pocetDomacnosti a dohodnuteMaximum": annual(
                child(pocetDomacnosti=2, dohodnuteMaximum=1), year=2027),
            "skolkovne[0].pocetDomacnosti musí být kladné celé číslo": annual(child(pocetDomacnosti=0), year=2027),
            "skolkovne[0].dohodnuteMaximum nesmí přesáhnout minimální mzdu 24 900 Kč": annual(child(dohodnuteMaximum=24901), year=2027),
            "osvc.prvniEvidenceTrzeb je dostupná od roku 2027": annual({"osvc": {"zivnost": 1, "prvniEvidenceTrzeb": True}}),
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
            "$.varianty[0].mzda: neznámý klíč": annual({"mzda": 1}),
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
            "hrubyPrijem: v obecném základu zadejte příjem před výdaji, který není nižší než prijem": annual(
                foreign(dict(hrubyPrijem=9)), dividends | foreign(dict(zaklad="samostatny", hrubyPrijem=10))),
            "prijem10 a hrubyPrijem10 musí společně vymezit část hrubyPrijem podle § 10": annual(*(foreign(x) for x in (
                dict(hrubyPrijem10=1), dict(hrubyPrijem=20, hrubyPrijem10=1), dict(hrubyPrijem=20, prijem10=5, dan10=0),
                dict(hrubyPrijem=20, prijem10=5, dan10=0, hrubyPrijem10=4),
                dict(hrubyPrijem=20, prijem10=5, dan10=0, hrubyPrijem10=16)))),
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
            "udaje: chybí vstup": [("broker", named({"nazev": "A"}) | {"druh": "propojeny"})],
            "varianty musí být seznam": [("--data", {"rok": 2026}), ("--data", {"rok": 2026, "varianty": {}})],
            "varianty musí obsahovat alespoň jednu variantu": [("--data", named())],
            "popis musí být text": annual({}, popis=1),
            "korekce musí být formulare nebo zadne": annual({}, korekce="jine") + annual({}, korekce=1),
            "nepodporované období 2019 pro roční DPFO": annual({}, year=2019),
            "nepodporované období 2028 pro roční DPFO. Pro pozdější roky doplňte odhad.prumernaMzda a odhad.minimalniMzda.":
                annual({}, year=2028),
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

    def test_inheritance(self):
        """Dedeni mezi variantami a mezi roky."""
        named = lambda *variants: {"varianty": list(variants)}
        years = lambda *rows: [("rozbal", {"roky": [dict(rok=2026 + i) | row for i, row in enumerate(rows)]})]
        check(self, "CzTax/Inheritance.lean", {
            "varianty musí být seznam": [("rozbal", {"varianty": 1}), ("rozbal", {})],
            "varianty[0].nazev musí být text": [("rozbal", named({}))],
            "nazev se opakuje, zvolte jedinečné názvy variant": [("rozbal", named({"nazev": "A"}, {"nazev": "A"}))],
            "zaklad musí být název dřívější varianty": annual({"zaklad": 1}),
            "zaklad: dřívější varianta A neexistuje": annual({"zaklad": "A"}),
            "zaklad: název A má více dřívějších variant": [
                ("--data", {"rok": 2026} | named({"nazev": "A"}, {"nazev": "A"}, {"zaklad": "A"}))],
            "roky[0]: zadejte jedno z polí varianta a zmeny, u prvního roku variantu": years({"zmeny": {}}) + years({}),
            "roky[1]: zadejte jedno z polí varianta a zmeny": years({"varianta": {}}, {"varianta": {}, "zmeny": {}}),
            # Prekladac posila jen drivejsi odvozene varianty, ostatni ohlasi sam u hlavicky.
            "$.varianty[1].slozky: A není dřívější odvozená varianta": [
                ("zmeny", named({"nazev": "A"}, {"nazev": "B", "zaklad": "A", "slozky": ["A"]}))],
        }, rejected)

    def test_changes(self):
        """Zmeny zdedenych hodnot, pro ktere v zakladu neni co menit nebo ktere poli nepatri."""
        def change(path, before, step, sign="$pricti"):
            """Zaklad s jedinym polem a odvozena varianta, ktera ho meni. Hodnota ... v zakladu pole vynecha."""
            base, patch = ({} if before is ... else before), {sign: step}
            for key in reversed(path.split(".")):
                base, patch = ({} if base == {} and before is ... else {key: base}), {key: patch}
            return ("zmeny", {"varianty": [{"nazev": "A"} | base, {"nazev": "B", "zaklad": "A"} | patch]})

        def wage(before, step):
            """Mzda od firmy, kterou odvozena varianta meni v cervenci."""
            steps = [{"kde": [{"pole": "mesic", "hodnoty": [7]}], "zapis": "[mesic = 7]"}]
            july = {"$seznam": [{"cesta": steps, "hodnota": {"$pricti": step}}]}
            return linked_change("mzda", {"jan": before}, {"jan": july})

        minus = lambda *args: change(*args, sign="$odecti")
        income, day = "osvc.zivnost", "dph.prodeje.p.datum"
        years = lambda base, patch: ("zmeny", {"roky": [{"rok": 2025, "varianta": base}, {"rok": 2026, "zmeny": patch}]})
        halves = linked_change("mzda", {"jan": [100, 200]}, {"jan": {"$pricti": 5}})
        check(self, "CzTax/Changes.lean", {
            "$.varianty[1].osvc: změnu zapište u jednotlivých polí skupiny": [change("osvc", {"zivnost": 1}, 5)],
            "osobni.deti: seznam nelze zvýšit ani snížit. Položky přidejte pomocí +: a uberte pomocí -:.": [
                change("osobni.deti", [False], 1)],
            "hodnota je v základu rozepsaná po měsících. Vyberte je, například [mesic = 7..12], všechny pomocí [].": [halves],
            "nula v základu znamená měsíc bez smlouvy. Novou mzdu zapište pomocí =.": [
                wage(0, 5), linked_change("mzda", {"jan": 0}, {"jan": {"$pricti": 5}})],
            "měsíc má v základu víc polí. Změňte jeho částku, například [mesic = 7..12].castka.": [wage({"castka": 100}, 5)],
            "hodnotu tohoto pole nelze zvýšit ani snížit. Novou zapište pomocí =.": [
                change("osvc.vydaje", "pausal", 1), change("vybranoSrazkou", True, 1),
                change("dph.prodeje.p.sazba", 12, 9), change("dph.prodeje.p.zarazeni", "Servis", 1)],
            "základ zítra není datum": [change(day, "zítra", {"dnu": 1})],
            "základ 5 není datum": [change(day, 5, {"dnu": 1})],
            "u data zapište změnu ve dnech, měsících nebo letech, například += 10 dni": [
                change(day, "2026-03-15", 10), change(day, "2026-03-15", {"procent": 5})],
            "o dny, měsíce a roky lze posunout jen datum": [change(income, 100, {"dnu": 1}), change(income, 100, {"mesicu": 1})],
            "základ sto není číslo": [change(income, "sto", 5), change(income, "sto", {"procent": 5})],
            "neznámý zápis změny": [change(income, 100, "hodně"), change(income, 100, {"krat": 2})],
            "pole je v procentech. Změnu zapište v procentních bodech bez znaku %, například += 5.": [
                change("spoluprace.podilProcent", 30, {"procent": 5})],
            "podíl v procentech patří k částkám a množství. Změnu zapište číslem.": [
                change("odpocty.urokyMesicu", 6, {"procent": 50})],
            "podíl ze záporné hodnoty -100 není jednoznačný. Změnu zapište číslem.": [
                change("broker.zustatky.k.pocatek", -100, {"procent": 5})],
            "z 100 vychází po změně -1. Nejmenší přípustná hodnota je 0.": [minus(income, 100, 101)],
            "z 25,5 vychází po změně 0. Hodnota musí být větší než 0.": [
                minus("broker.kontrakty.k.kurz", 25.5, 25.5)],
            "z 6 vychází po změně 13. Největší přípustná hodnota je 12.": [change("odpocty.urokyMesicu", 6, 7)],
            "rok 2026: $.tok.prijato: toto pole se do dalšího roku nepřenáší, hodnotu zapište pomocí =": [
                years({"tok": {"prijato": 5, "zaplaceno": 0}}, {"tok": {"prijato": {"$pricti": 5}}})],
            "v základu toto pole není, hodnotu zapište pomocí =": [
                change(income, ..., 5), years({}, {"osvc": {"zivnost": {"$pricti": 5}}}), change("osvc.remeslo", ..., 5)],
            "$.varianty[1].osobni.deti: v základu tento seznam není, zapište ho celý": [change("osobni.deti", ..., 5)],
            "$.varianty[1].osvc.zivnosti: v základu toto pole není, hodnotu zapište pomocí =. Možná jste mysleli `zivnost`": [
                ("zmeny", {"varianty": [{"nazev": "A", "osvc": {"zivnost": 1}},
                                        {"nazev": "B", "zaklad": "A", "osvc": {"zivnosti": {"$pricti": 1}}}]})],
        }, rejected)

    def test_list_changes(self):
        """Zapisy ve zdedenem seznamu, ktere neurci misto, neco pridaji podruhe nebo meni totez misto."""
        def chosen(text, **fields):
            values = lambda value: value if isinstance(value, list) else [value]
            return {"kde": [{"pole": key, "hodnoty": values(value)} for key, value in fields.items()], "zapis": f"[{text}]"}

        entries = lambda *found: {"$seznam": [{"cesta": steps, "hodnota": value} for *steps, value in found]}

        def listed(path, before, *found):
            """Zaklad s jedinym seznamem a zapisy odvozene varianty, ktere se ho tykaji."""
            base, patch = before, entries(*found)
            for key in reversed(path.split(".")):
                base, patch = {key: base}, {key: patch}
            return ("zmeny", {"varianty": [{"nazev": "A"} | base, {"nazev": "B", "zaklad": "A"} | patch]})

        rows = [{"platce": 1, "mesic": month, "castka": 100} for month in (4, 5, 6)]
        work = lambda *found, before=rows: listed("prace.vztahy", before, *found)
        months = lambda *found: listed("osobni.mesiceZtpp", [1, 2], *found)
        wage = lambda before, *found: linked_change("mzda", {"jan": before}, {"jan": entries(*found)})
        every, april = chosen(""), chosen("mesic = 4", mesic=4)
        add, drop = (lambda *values: {"$pridej": list(values)}), (lambda *values: {"$odeber": list(values)})
        # Varianty B a C presunou radek kazda do jineho mesice, slozena D ho podle nej hleda.
        disputed = ("zmeny", {"varianty": [{"nazev": "A", "prace": {"vztahy": rows}}, *(
            {"nazev": name, "zaklad": "A", **more, "prace": {"vztahy": entries((select, key, value))}} for name, select, key, value, more in (
                ("B", april, "mesic", 7, {}), ("C", april, "mesic", 8, {}),
                ("D", chosen("mesic = 7", mesic=7), "castka", 5, {"slozky": ["B", "C"]})))]})
        check(self, "CzTax/ListChanges.lean", {
            "osvc.zivnost[]: pole není seznam. Řádky ani položky v něm měnit nelze.": [listed("osvc.zivnost", 5, (every, 6))],
            "v základu nejsou dvě pololetí ani dvanáct měsíců": [wage([1, 2, 3], (chosen("mesic = 1", mesic=1), 5))],
            "řádky mají v základu jména. Pište je do cesty místo výběru, nový řádek pod vlastním jménem.": [
                listed("dph.prodeje", {"a": {"cena": 5}}, (chosen("id = a", id="a"), "cena", 6))],
            "v základu je jediný záznam. Změňte přímo jeho pole, nebo zapište celý seznam pomocí =.": [
                linked_change("ucast", {"jan": {"podilNaZisku": 50}}, {"jan": entries((every, "podilNaZisku", 60))})],
            "základ 5 není seznam": [work((every, "castka", 6), before=5)],
            "seznam je v základu prázdný": [work((every, "castka", 6), before=[])],
            "měsíce vyberte podle mesic, například [mesic = 7..12]": [wage(100, (chosen("platce = 1", platce=1), 5))],
            "položky seznamu nemají pole. Všechny vyberete pomocí [].": [months((chosen("mesic = 1", mesic=1), 5))],
            "prace.vztahy[castk = 5].platce: řádek nemá pole castk. Možná jste mysleli `castka`.": [
                work((chosen("castk = 5", castk=5), "platce", 2))],
            "podle pole hodiny vybírat nelze, nemá jednoduchou hodnotu": [work((chosen("hodiny = 5", hodiny=5), "platce", 2))],
            "výběru mesic = 7 neodpovídá žádný řádek. V základu je mesic = 4, 5, 6.": [
                work((chosen("mesic = 6..7", mesic=[6, 7]), "castka", 5))],
            "výběru platce = 1, mesic = 7 neodpovídá žádný řádek. Pro platce = 1 je v základu mesic = 4, 5, 6.": [
                work((chosen("platce = 1, mesic = 7", platce=1, mesic=7), "castka", 5))],
            "výběru vztah = 1 neodpovídá žádný řádek. Pole vztah v základu vyplněné není.": [
                work((chosen("vztah = 1", vztah=1), "castka", 5))],
            "$.varianty[3].prace.vztahy[mesic = 7].castka: podle pole mesic vybírat nelze, skládané varianty ho určují různě": [disputed],
            "V základu je castka = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 a další.": [
                work((chosen("castka = 20", castka=20), "platce", 2), before=[{"castka": i + 1} for i in range(13)])],
            "výběru platce = 1 odpovídá víc řádků, celkem 3. Doplňte do něj mesic.": [
                work((chosen("platce = 1", platce=1), "castka", 5))],
            "výběru mesic = 4 odpovídá víc řádků, celkem 2. Řádky se neliší, zapište celý seznam pomocí =.": [
                work((april, "castka", 5), before=[rows[0], rows[0]])],
            "měsíců je vždy dvanáct. Změňte je výběrem, například [mesic = 7..12].": [wage(100, (add(5),)), wage(100, (drop(5),))],
            "řádky odeberte výběrem, tedy odeber prace.vztahy[pole = hodnota]": [work((drop(5),))],
            "položka 7 v základu není": [months((drop(7),))],
            "položka 5 je v základu víckrát. Zapište celý seznam pomocí =.": [listed("osobni.skolkovne", [5, 5], (drop(5),))],
            "položku 1 odebíráte dvakrát": [months((drop(1, 1),))],
            "položka 1 už v základu je": [months((add(1),))],
            "položku 3 přidáváte dvakrát": [months((add(3, 3),))],
            "mzda.jan[mesic = 4]: měsíců je vždy dvanáct. Měsíc bez smlouvy zapište jako = 0.": [wage(100, (april, None))],
            "prace.vztahy[mesic = 4].slevy: takové pole v základu není, nelze ho odebrat": [work((april, "slevy", None))],
            "prace.vztahy[].castka: totéž místo mění i zápis prace.vztahy[mesic = 4].castka": [
                work((april, "castka", {"$pricti": 5}), (every, "castka", 6))],
            "prace.vztahy[mesic = 4].castka: totéž místo mění i zápis prace.vztahy[mesic = 4]": [
                work((april, None), (april, "castka", 6))],
            "osobni.mesiceZtpp: totéž místo mění i zápis osobni.mesiceZtpp": [months((add(3),), (add(4),))],
        }, rejected)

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
            "vydajePresne: nelze spojit s hrubyPrijem": annual(foreign(vydajePresne=1, hrubyPrijem=20)),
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

    def test_health_report(self):
        """Radky prehledu pro zdravotni pojistovnu."""
        rows = lambda year=2025, **fields: [("prehled", {"rok": year, "radky": edit({"3": 1, "4": 12, "5": 12, "6": 12}, **fields)})]
        relief = lambda **fields: [("prehled", {"rok": 2020, "radky": {"12": 1, "4": 12, "5": 4, "6": 12, **fields}})]
        check(self, "CzTax/HealthReport.lean", {
            "počítáme za roky 2020 až 2026": rows(year=2027) + rows(year=2019),
            "4: řádek chybí": rows(**{"4": ...}),
            "4: přehled potřebuje aspoň jeden měsíc činnosti": rows(**{"4": 0}),
            "5 nesmí být vyšší než řádek 4": rows(**{"4": 7, "6": 7}),
            "6 nesmí být vyšší než řádek 4": rows(**{"4": 7, "5": 7}),
            "řádky 6a a 6b mají dohromady nejvýš šest měsíců": relief(**{"6a": 5}) + relief(**{"5": 12, "6a": 4, "6b": 3}),
        }, rejected)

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
        # Prirazeni vypsaneho putu je nakup akcii, prirazeni vypsaneho callu prodej drive koupenych.
        assigned = CLOSING | dict(plneni="prirazeni", castka=100, akcie="x", pocetAkcii=100)
        call = dict(nastroj="call")
        bought = FILL | dated("2026-01-02") | call | dict(plneni="nakupAkcii", castka=80, smer="vydaj", akcie="x", pocetAkcii=100)
        sold = CLOSING | dict(plneni="prodejAkcii", castka=120, smer="prijem", akcie="x", pocetAkcii=100)
        future = dict(nastroj="future", role="dlouha")
        start = OPENING | future | dict(castka=0, smer="zadny")
        daily = CLOSING | future | dict(plneni="denni", castka=1, smer="prijem")
        settled = daily | dated("2026-01-08") | dict(plneni="konecne")
        fee = lambda date="2026-01-05": dict(
            bezPoplatku=..., nakladyKontraktu={"f": dict(den=date, mena="CZK", kurz=1, jednotek=1, castka=1)})
        choice = {"volbaVykladu": {"kontrakty": "podlePlneni"}}
        broker = lambda events, extra=choice, **fields: annual(
            {"nazev": "A", "broker": edit(CONTRACTS | {"kontrakty": events}, **fields)} | extra)
        events = lambda *rows, **fields: broker(dict(zip("abcde", rows)), **fields)
        close = lambda **fields: events(OPENING, edit(CLOSING, **fields))
        price = lambda *rows, **fields: events(*rows, extra={"volbaVykladu": {"kontrakty": "premieUAkcii"}}, **fields)
        assign = lambda *more, **fields: price(OPENING, edit(assigned, **fields), *more)
        written = lambda purchase={}, **fields: price(
            OPENING | call, assigned | call | dict(castka=90, smer="prijem") | fields, bought | purchase)
        futures = lambda *rows: events(start, *rows)
        overview = lambda **fields: [
            ("kontrakty", {"rok": 2026, "broker": CONTRACTS | {"kontrakty": {"a": OPENING, "b": CLOSING}} | fields})]
        check(self, "CzTax/Broker/Contracts.lean", {
            "kontrakty: očekávám události podle ID": broker(1),
            "kontrakty: chybí události": broker({}),
            "udalosti: očekávám objekt": overview(udalosti=1),
            "kontrakty.a: ID události se opakuje ve výpisu": broker({"a": OPENING}, udalosti={"a": DIVIDEND}, zaklad="obecny"),
            "role: očekávám dlouha, kratka": close(role="jina"),
            "nakladyKontraktu: očekávám poplatky podle ID": close(nakladyKontraktu=1),
            "nakladyKontraktu.f: opakovaný poplatek": events(edit(OPENING, **fee()), edit(CLOSING, **fee())),
            "konecnePozice: očekávám doklady podle ID kontraktu": events(OPENING, CLOSING, konecnePozice=1),
            "konecnePozice.x: chybí podklady kontraktu": events(
                OPENING, CLOSING, konecnePozice={"x": dict(mnozstvi=1, doklad="D")}),
            "akcie: opakovaná dávka x": events(
                OPENING, assigned, OPENING | dict(kontrakt="l"), assigned | dict(kontrakt="l")),
            "Dílčí přehled a vynechaná ID zobrazí příkaz kontrakty.": events(OPENING),
            "ostatni.derivaty: nelze spojit s $.varianty[0].broker.kontrakty": events(
                OPENING, CLOSING, extra=other(derivaty=dict(prijmy=0, vydaje=0))),
            "volbaVykladu.seskupeni: pole patří k ostatni.skupinyDerivatu, u výpisu použijte volbaVykladu.kontrakty": events(
                OPENING, CLOSING, extra={"volbaVykladu": {"seskupeni": "x"}}),
            "volbaVykladu.kontrakty: neznámý výklad, zadejte podlePlneni": events(
                OPENING, CLOSING, extra={"volbaVykladu": {"kontrakty": "x"}}),
            "volbaVykladu.kontrakty: zvolte podlePlneni, spolecnyDruh, nebo použijte příkaz vyklady": events(
                OPENING, CLOSING, extra={}),
            "dalsiZbytkove: doložte další příjmy a výdaje celého zbytkového druhu, i když jsou nulové": events(
                OPENING, CLOSING, dalsiZbytkove=...),
        }, rejected, unreachable={
            # Porovnani s kontrakty se vzdy tyka jejich vlastnich vykladu a vypis cte jen rocni vypocet.
            "…: nelze spojit různé otázky v jednom porovnání", "…: vyžaduje roční výpočet",
        })
        check(self, "CzViews/Zdp/Dpfo/Events.lean", {
            "a: ověřte částku a směr platby, očekávám prijem": events(OPENING | dict(smer="vydaj"))
                + events(OPENING | dict(castka=0)),
            "b: ověřte roli při vypořádání akciemi": assign(plneni="uplatneni"),
            "b: chybí ID a počet akcií": assign(akcie=...) + assign(pocetAkcii=0),
            "b: posouzení budoucího převodu patří k převodu dříve držených akcií": assign(budouciPrevod=False)
                + close(budouciPrevod=False),
            "c: nesouhlasí ID nebo počet akcií": assign(sold | dict(akcie="y")) + assign(sold | dict(pocetAkcii=99)),
            "c.mnozstvi: pohyb akcií patří k celé pozici, očekávám počet kontraktů 1": assign(sold | dict(mnozstvi=2)),
            "c: chybí opačný pohyb akcií": assign(sold | dict(plneni="nakupAkcii", smer="vydaj")),
            "c: převod akcií předchází jejich nabytí": assign(sold | dated("2026-01-05")) + written(dated("2026-01-07")),
            "b: chybí původní nákup již držených akcií": price(OPENING | call, assigned | call | dict(smer="prijem")),
            "b: strategii posuďte společně s dalšími částmi": close(strategie="spread"),
            "b: nesouhlasí identita kontraktu, instrument nebo role": close(role="dlouha") + close(nastroj="call"),
            "b: očekávám kladné množství": close(mnozstvi=0),
            "b: nárok, platba ani vypořádání nesmějí předcházet obchodu": sum(
                (close(**{key: "2026-01-04"}) for key in ("narok", "den", "vyporadani")), []),
            "b: celkový výsledek pozice nelze přičíst k jednotlivým vypořádáním": close(plneni="souhrn"),
            "b: jistina nebo marže vyžaduje samostatný doklad o blokaci a vrácení": close(plneni="zajisteni"),
            "b: doložte definitivní vypořádání, přecenění nebo blokace nestačí": close(definitivni=False),
            "b: původní zdanění a rozdělení uveďte u otevření": close(puvodniZdaneni="zdaneno") + close(rozdeleni="pomerne"),
            "b: událost předchází otevření pozice": close(**dated("2026-01-04")),
            "b: doložte vazbu na konkrétní uplatnění nebo přiřazení": close(akcie="x") + close(pocetAkcii=1),
            "b: u futures očekávám denní nebo konečné vypořádání": futures(daily | dict(plneni="uzavreni")),
            "b: ověřte směr vypořádání": futures(daily | dict(smer="zadny")),
            "b: při odkupu vypsané opce ověřte zánik závazku": close(plneni="prevod"),
            "b: neznámý mechanismus plnění opce": close(plneni="jine"),
            "Duplicitní denní vypořádání téhož kontraktu": futures(daily, daily, settled),
            "b: obchod nebo platba po konci výpisu 2026-01-05": overview(vypisDo="2026-01-05"),
            "Doložte právě jedno otevření a úplnou počáteční pozici": events(CLOSING) + events(OPENING, OPENING, CLOSING),
            "K podkladu přiřaďte jediný nákup nebo prodej celé dávky akcií": assign(sold, sold),
            "Chybí přiřazení nebo uplatnění opce s vazbou na akcie": events(OPENING, CLOSING, sold),
            "c: dvojí uzavření nebo pohyb po uzavření pozice": events(OPENING, CLOSING, CLOSING),
            "b: denní pohyb musí pokrýt celé zbývající množství": futures(daily | dict(mnozstvi=2), settled),
            "b: uzavírané množství převyšuje zůstatek 1": close(mnozstvi=2),
            "b: vypořádání akciemi vyžaduje celou pozici": price(OPENING | dict(mnozstvi=2, rozdeleni="pomerne"), assigned),
            "a.rozdeleni: pro dílčí uzavření doložte stejné kusy a potvrďte pomerne": events(OPENING | dict(mnozstvi=2), CLOSING),
            "konecnePozice.k.mnozstvi: nesouhlasí s obchody, k 31. 12. 2026 zbývá 0": events(
                OPENING, CLOSING, konecnePozice={"k": dict(mnozstvi=1, doklad="D")}),
            "konecnePozice.k: pozice není uzavřená. Doplňte uzavření, nebo k 31. 12. 2026 uveďte mnozstvi a doklad": events(OPENING),
            "k: výpis se netýká roku 2026": events(OPENING | dated("2025-01-05"), CLOSING | dated("2025-01-06")),
        }, rejected)
        check(self, "CzViews/Zdp/Dpfo/Stock.lean", {
            "b.castka: prémie převyšuje cenu akcií, zápornou pořizovací cenu posuďte samostatně": assign(castka=4),
            "c.den: platbu a převod akcií v různých letech posuďte zvlášť": assign(sold | dict(vyporadani="2027-01-04")),
            "a.nakladyKontraktu: poplatek po roce prodeje akcií posuďte samostatně": price(
                edit(OPENING, **fee("2027-01-04")), assigned, sold),
            "b.budouciPrevod: příjem z budoucího převodu posuďte samostatně": written(budouciPrevod=True),
            "b.budouciPrevod: doložte, zda se neuplatní výluka pro příjem z budoucího převodu": written(dated("2022-01-03")),
        }, rejected, unreachable={
            # Parovani udalosti uz drive overi vyporadani, akcie i jejich nakup.
            "…: chybí vypořádání akciemi", "…: chybí vazba na akcie", "…: chybí původní pořízení akcií",
        })
        check(self, "CzViews/Zdp/Dpfo/Contracts.lean", {
            "b.den: platba mimo podporované roky 2020–2027": close(den="2028-01-03"),
            "a.nakladyKontraktu.f.den: poplatek mimo podporované roky 2020–2027": events(
                edit(OPENING, **fee("2028-01-03")), CLOSING),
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

    def test_vat_register(self):
        """Registrace, zdanovaci obdobi, vyporadani s uradem a zruseni registrace."""
        bare = lambda year=2026, **fields: vat(year, platceOd=..., **fields)
        month = dict(mesic=2, obrat=1)
        paid = dict(obdobi="2026-01-31", datum="2026-02-25", odvod=1)
        check(self, "CzTax/Vat/Returns.lean", {
            "obrat2022: obrat zadejte jen za rok před začátkem evidence v letech 2020 až 2024": bare(obrat2022=[]),
            "obrat2023: doložte obrat od února do prosince 2023, nulový potvrďte seznamem []": bare(2024),
            "mesic: očekávám měsíc 2 až 12 právě jednou": bare(2024, obrat2023=[dict(month, mesic=1)])
                + bare(2024, obrat2023=[dict(month, mesic=13)]) + bare(2024, obrat2023=[month, month]),
            "obrat: uveďte jen měsíce s kladným obratem": bare(2024, obrat2023=[dict(month, obrat=0)]),
            "obrat2023: limit překročen už před rokem 2024, doložte platceOd": bare(2024, obrat2023=[dict(month, obrat=2000001)]),
            "zadejte jen platceOd nebo rozhodnuti": vat(rozhodnuti="2026-01-02"),
            "volbu dřívějšího plátcovství podle § 6 lze použít až od roku 2025": bare(volba="2024-12-31"),
            "zruseniBezSnizeni: pole doplňuje platceDo": vat(zruseniBezSnizeni=True),
            "platceDo: evidence končí rokem zrušení registrace, zadejte den z roku 2026": vat(platceDo="2025-06-30"),
            "platceDo: v tento den ještě nejde o plátce": bare(platceDo="2026-06-30"),
            "ctvrtletne: ověřte rok registrace, obrat, skupinu, spolehlivost a včasné oznámení": vat(
                ctvrtletne=True, minulyObrat=15000001),
            "vyporadani[0]: uveďte právě jeden kladný odvod či vratku": vat(vyporadani=[dict(paid, vratka=1)])
                + vat(vyporadani=[dict(paid, odvod=0)]),
            "vyporadani[0].obdobi: k 2026-01-31 žádné přiznání nepatří. Uveďte den uvnitř období": bare(vyporadani=[paid]),
            "zalohovyKoeficient: chybí. Zadejte vypořádací koeficient z minulého roku": bought(BUY, claimed() | dict(ucel="kraceny")),
        }, rejected)

    def test_vat_documents(self):
        """Doklady v evidenci DPH a sluzby pres hranice."""
        paid = lambda day="2026-02-10", **fields: dict(platby=[dict(datum=day, castka=1) | fields])
        yearly = lambda *rows, since="2024-02-01": dict(zahajeni=since, rocniCasti=[dict(zaklad=1) | row for row in rows])
        abroad = SERVICE | dict(plneni="nemovitost", misto="jinyStatEU", sazba=...)
        check(self, "CzTax/Vat/Input.lean", {
            "prodeje[0].cena je povinné": sold(SALE, dict(cena=...)),
            "nakupy[0].celniHodnota je povinné": bought(GOODS, dict(dodavatel="ostatniNeusazeny", odkud="tretiZeme")),
            "prodeje[0].sazba: očekávám 21 nebo 12 podle data 2026-03-10": sold(SALE, dict(sazba=15)),
            "odberatel: očekávám tuzemsky, registrovanyVEu": sold(SALE, dict(odberatel="zahranicni")),
            "dodavatel: očekávám tuzemsky, registrovanyVEu": bought(SERVICE, dict(dodavatel="irsky")),
            "sleva převyšuje cenu včetně vedlejších výdajů": sold(SALE, dict(vedlejsi=1, sleva=1002)),
            "prodeje[0]: osvobozené plnění je bez sazby": sold(SALE, dict(rezim="osvobozenoOstatni")),
            "doklad.polozky: prázdný doklad": [("dph", {"rok": 2026, "doklad": {"polozky": []}})],
            "cisloDokladu: uveďte nejvýš 60 znaků": sold(SALE, dict(cisloDokladu="1" * 61)),
            "dic: u dokladu s českou daní uveďte české DIČ": sold(
                SALE, *(dict(dic=x) for x in ("DE123456789", "CZ1234567", "CZ12345678901", "CZ1234567x"))),
        }, rejected)
        check(self, "CzTax/Vat/CrossBorder.lean", {
            "nakupy[0].plneni: chybí text": bought(SERVICE, dict(plneni=...)),
            "nakupy[0].misto: chybí text": bought(SERVICE, dict(plneni="nemovitost")),
            "nakupy[0].urcite je povinné": bought(SERVICE, dict(zaplaceno="2026-03-09")),
            "prodeje[0].dic: chybí text": sold(EXPORT, dict(dic=...)),
            "prodeje[0].misto: místo plnění zde plyne ze sídla zákazníka": sold(EXPORT, dict(misto="tuzemsko")),
            "dic: DIČ Severního Irska (XI) patří jen ke zboží": sold(EXPORT, dict(dic="XI123456789")),
            "dic: začněte kódem jiného členského státu": sold(EXPORT, dict(dic="CZ12345678"), dict(dic="GR123456789")),
            "dic: číslo DIČ pro DE má 9 znaků bez mezer": sold(EXPORT, dict(dic="DE12345678"), dict(dic="DE12345678a")),
            "kurz: pole patří jen k dokladu s polem mena": sold(EXPORT, dict(kurz=25)),
            "denKurzu: doplňte i kurz": sold(EXPORT, dict(mena="EUR", denKurzu="2026-03-10")),
            "jednotek: pole patří jen k dokladu s polem mena": sold(EXPORT, dict(jednotek=100)),
            "mena: uveďte třípísmenný kód cizí měny": sold(EXPORT, *(EURO | dict(mena=x) for x in ("CZK", "euro", "eur"))),
            "nakupy[0].sazba: plnění bez české daně sazbu nemá": bought(abroad, dict(sazba=21)),
            "nakupy[0].sazba je povinné": bought(SERVICE, dict(sazba=...)),
            "kurz: doplňte kurz ke dni povinnosti přiznat daň": bought(SERVICE, dict(mena="EUR", zaplaceno="2026-04-01")),
            "platby[0].castka: uveďte kladnou částku": bought(SERVICE, paid(castka=0)),
            "platby[0].castkaKc: u dokladu v Kč stačí castka": bought(SERVICE, paid(urcite=True, castkaKc=1)),
            "platby[0].kurz: doplňte kurz ke dni úplaty předem": bought(SERVICE, EURO | paid(urcite=True)),
            "platby[0].sazba: sazba je jen pro určitou zálohu": bought(SERVICE, paid(urcite=False, sazba=21)),
            "platby[0].castkaKc: uveďte platbu v Kč nebo její kurz": bought(SERVICE, EURO | paid("2026-04-01")),
            "platby převyšují cenu. Uveďte původně sjednanou cenu": bought(SERVICE, paid("2026-04-01", castka=1001)),
            "zahajeni: služba začíná až po dokončení": bought(SERVICE, dict(zahajeni="2026-03-11")),
            "rocniCasti[1].rok: rok uveďte jen jednou": bought(SERVICE, yearly(dict(rok=2025), dict(rok=2025))),
            "rocniCasti[0].kurz: doplňte kurz ke konci roku": bought(SERVICE, EURO | yearly(dict(rok=2025))),
            "zahajeni: u ročních částí doplňte den zahájení služby": bought(SERVICE, yearly(dict(rok=2025), since=...)),
            "rocniCasti: služba delší než 12 měsíců potřebuje část základu k 2024-12-31": bought(SERVICE, yearly()),
            "rocniCasti: k 2025-12-31 se služba za částečně uskutečněnou nepovažuje": bought(
                SERVICE, yearly(dict(rok=2025), since="2025-02-01")),
            "zálohy a roční části převyšují cenu": bought(SERVICE, yearly(dict(rok=2024, zaklad=1001), dict(rok=2025))),
            "nakupy[0].sazba: očekávám 21 nebo 12 podle data 2026-03-10": bought(SERVICE, dict(sazba=15)),
            "nakupy[0].kurz: doplňte kurz ke dni 2026-03-10": bought(SERVICE, dict(mena="EUR")),
            "denKurzu: pro 2026-03-10 použijte poslední kurz vyhlášený do tohoto dne": bought(
                SERVICE, EURO | dict(denKurzu="2026-03-11")),
            "rocniCasti: plnění s českou daní delší než 12 měsíců rozepište na samostatné doklady": bought(
                SERVICE, dict(plneni="nemovitost", misto="tuzemsko", rocniCasti=[])),
            "zahajeni: plnění s českou daní delší než 12 měsíců rozepište na samostatné doklady": sold(SALE, dict(zahajeni="2025-01-01")),
            "identifikovanaOd: v tento den už jde o plátce": vat(identifikovanaOd="2026-01-01"),
            "identifikovanaOd: podle přeshraničních plnění jde o identifikovanou osobu už od 2026-03-10": bought(
                SERVICE, platceOd=..., identifikovanaOd="2026-04-01"),
        }, rejected, unreachable={
            # Prodej i nakup zbozi maji vlastni cteni a misto podle vyjimek pro sluzby neurcuji.
            "….plneni: zboží nemá místo podle sídla zákazníka ani podle výjimek pro služby",
        })
        reverse = dict(preneseni="stavebniPrace", odberatelPlatce=True, ekonomickaCinnost=True)
        check(self, "CzTax/Vat/Reverse.lean", {
            "preneseni: očekávám zlato, zprostredkovaniZlata": sold(SALE, dict(preneseni="nabytek")),
            "odberatelPlatce je povinné": sold(SALE, reverse | dict(odberatelPlatce=...)),
            "ekonomickaCinnost je povinné": sold(SALE, reverse | dict(ekonomickaCinnost=...)),
            "odberatelPlatce: pole patří jen k dokladu s polem preneseni": sold(SALE, dict(odberatelPlatce=True)),
            "zdanenyZaklad: hranice 100 000 Kč se týká jen vybraného zboží": sold(SALE, reverse | dict(zdanenyZaklad=1)),
            "dohodaPreneseni: hranice 100 000 Kč se týká jen vybraného zboží": sold(SALE, reverse | dict(dohodaPreneseni=True)),
        }, rejected, unreachable={"….preneseni: neznámý druh plnění"})

    def test_vat_goods(self):
        """Zbozi pres hranice a prodeje spotrebitelum do jinych statu EU."""
        paid = lambda day="2026-02-10", **fields: dict(platby=[dict(datum=day, castka=1) | fields])
        imported = GOODS | dict(dodavatel="ostatniNeusazeny", odkud="tretiZeme", celniHodnota=1)
        here = GOODS | dict(odkud="tuzemsko")
        limit = dict(zdaneniVEuOd="2025-01-01")
        joined = limit | dict(ossOd="2025-01-01")
        rate = dict(obdobi="2026-01-01", kurz=25, denKurzu="2026-03-31")
        check(self, "CzTax/Vat/Goods.lean", {
            "misto: pole patří jen ke službě": bought(GOODS, dict(misto="tuzemsko")),
            "urcite: ze zálohy na toto zboží se daň ani plnění nepřiznává": bought(GOODS, dict(urcite=True), paid(urcite=False)),
            "prepravaDolozena je povinné": sold(SHIPPED, dict(prepravaDolozena=...)),
            "prodeje[0].kurz: doplňte kurz ke dni 2026-04-15": sold(SHIPPED, dict(mena="EUR")),
            "plneni: u zboží rozhoduje, kam putovalo, zadejte kam": sold(SHIPPED, dict(plneni="nemovitost")),
            "kam: uveďte, kam zboží putovalo": sold(SHIPPED, dict(kam=...)),
            "prepravaDolozena: pole patří jen k dodání odběrateli registrovanému v jiném státě EU": sold(SHIPPED, dict(kam="tretiZeme")),
            "vyvezeno: den výstupu z EU patří jen ke zboží do třetí země": sold(SHIPPED, dict(vyvezeno="2026-03-12")),
            "nakupy[0].kurz: doplňte kurz ke dni pořízení": bought(GOODS, dict(mena="EUR")),
            "porizeniZboziOd: překročený limit i vlastní volba platí do konce dalšího roku": vat(porizeniZboziOd="2024-12-31"),
            "platby: zadejte jen zaplaceno, nebo seznam plateb": bought(GOODS, dict(zaplaceno="2026-04-01") | paid("2026-04-01")),
            "dan: plátce přiznává daň z dovozu sám a spočítáme ji z celní hodnoty": bought(imported, dict(dan=1)),
            "odkud: uveďte, kde zboží bylo, když jeho přeprava začala": bought(GOODS, dict(odkud=...)),
            "clo: pole patří jen k dovozu ze třetí země": bought(GOODS, dict(clo=1)),
            "dan: daň z tohoto zboží přiznává příjemce": bought(GOODS, dict(dan=1)),
            "odkud: ze zboží, které už v Česku bylo, přiznává daň jen plátce": bought(here, platceOd=...),
        }, rejected)
        check(self, "CzTax/Vat/Distance.lean", {
            "prodeje[0].kurz: doplňte kurz ke dni plnění": sold(DISTANT, dict(kurz=..., denKurzu=...)),
            "sazba: u ceny s daní doplňte sazbu, která je v ní obsažená": sold(
                DISTANT, dict(sDani=True, sazba=..., zahranicniSazba=...)),
            "zdaneniVEuOd: zadejte den od 2021-10-01 do konce roku 2026": vat(zdaneniVEuOd="2021-09-30")
                + vat(zdaneniVEuOd="2027-01-01"),
            "platby[0].kurz: doplňte kurz ke dni úplaty předem": sold(DISTANT, paid(urcite=True)),
            "platby[0].castkaKc: u určité zálohy rozhoduje kurz": sold(
                DISTANT, paid(urcite=True, kurz=25, denKurzu="2026-02-10", castkaKc=25)),
            "platby[0].denKurzu: pro 2026-02-10 použijte poslední kurz": sold(
                DISTANT, paid(urcite=True, kurz=25, denKurzu="2026-02-11")),
            "platby[0].castkaKc: uveďte platbu v Kč nebo její kurz": sold(DISTANT, paid("2026-04-01")),
            "datum: digitální služby do jiného státu EU evidence počítá až od 2021-10-01": sold(
                DISTANT, dict(druh="sluzba", plneni="digitalniSluzba", misto="jinyStatEU", kam=..., datum="2021-09-30",
                              denKurzu="2021-09-30"), year=2021),
            "stat: pole patří jen k prodeji spotřebiteli do jiného státu EU": sold(EXPORT, dict(stat="DE")),
            "stat: doplňte. Prodeje do EU přesáhly 10 000 EUR za rok nebo platí vlastní volba": sold(DISTANT, dict(stat=...), **limit),
            "zahranicniSazba: doplňte. Prodeje do EU přesáhly 10 000 EUR": sold(DISTANT, dict(zahranicniSazba=...), **limit),
            "zahranicniSazba: doplňte. Pole stat a zahranicniSazba patří k sobě": sold(
                DISTANT, dict(druh="sluzba", plneni="nemovitost", misto="jinyStatEU", kam=..., sazba=..., zahranicniSazba=...)),
            "stat: uveďte kód jiného členského státu": sold(DISTANT, dict(stat="CZ"), **limit),
        }, rejected, unreachable={"….kurz: doplňte kurz ke dni povinnosti přiznat daň"})
        check(self, "CzTax/Vat/OneStop.lean", {
            "kurzyOss[0].mena: uveďte třípísmenný kód měny": [
                job for x in ("EUR", "zlote", "pln") for job in vat(kurzyOss=[rate | dict(mena=x)], **joined)],
            "kurzyOss[0].denKurzu: použijte kurz Evropské centrální banky z 2026-03-31": vat(
                kurzyOss=[rate | dict(denKurzu="2026-03-30")], **joined),
            "kurzyOss[1]: kurz pro toto čtvrtletí a měnu uveďte jen jednou": vat(kurzyOss=[rate, rate], **joined),
            "ossPrihlaska: zadejte jen ossPrihlaska, nebo ossOd": vat(ossPrihlaska="2025-01-01", **joined),
            "ossOd: režim OSS evidence počítá od 2021-10-01": vat(ossOd="2021-07-01"),
            "identifikovanaOd: do OSS může vstoupit jen plátce nebo identifikovaná osoba": vat(platceOd=..., **joined),
            "vyporadaniOss[0].obdobi: k 2026-01-01 žádné přiznání OSS nepatří": vat(
                vyporadaniOss=[dict(obdobi="2026-01-01", datum="2026-04-30", odvod=1)]),
            "kurzyOss: kurzy patří jen k registraci v OSS": vat(kurzyOss=[rate]),
            "opravy: prodej z 2022-11-10 už nejde v OSS opravit": sold(
                DISTANT, dict(datum="2022-11-10", denKurzu="2022-11-10"), zdaneniVEuOd="2022-01-01", ossOd="2022-01-01",
                opravy=[fix("p", "2026-02-01", puvodneCtvrtletne=False)]),
        }, rejected)

    def test_vat_sales(self):
        """Prodeje v evidenci DPH a jejich opravy."""
        paid = lambda day="2026-02-10", **fields: dict(platby=[dict(datum=day, castka=1) | fields])
        exempt = dict(rezim="osvobozenoObrat", sazba=...)
        abroad = EXPORT | dict(plneni="nemovitost", misto="jinyStatEU", dic=...)
        reverse = dict(preneseni="stavebniPrace", odberatelPlatce=True, ekonomickaCinnost=True, dic="CZ12345678")
        check(self, "CzTax/Vat/Sales.lean", {
            "prodeje[0].rezim: neznámé zařazení do obratu": sold(SALE, dict(rezim="jine")),
            "prodeje[0].sleva převyšuje cenu včetně vedlejších výdajů": sold(EXPORT, dict(sleva=1001)),
            "druh: mimo tuzemsko výpočet posuzuje jen služby, zadejte sluzba": sold(EXPORT, dict(druh="dilo")),
            "bezDic: pole patří jen k prodeji s českou daní": sold(EXPORT, dict(bezDic=True)),
            "preneseni: přenesení daňové povinnosti se týká jen plnění v tuzemsku": sold(EXPORT, dict(preneseni="stavebniPrace"))
                + sold(SHIPPED, dict(preneseni="mobilniTelefony")),
            "sazba: u plnění s místem mimo tuzemsko se česká daň neurčuje": sold(EXPORT, dict(sazba=21)),
            "rezim: služba je podle pole plneni osvobozená": sold(
                EXPORT, dict(plneni="osvobozenaSluzba", dic=..., rezim="zdanitelne")),
            "dic: DIČ patří jen ke službě v souhrnném hlášení": sold(EXPORT, dict(odberatel="mimoEu")),
            "sazba: vývoz a dodání zboží do jiného státu EU jsou bez české daně": sold(SHIPPED, dict(sazba=21)),
            "splatnost: pole patří jen k prodeji s českou daní": sold(SHIPPED, dict(splatnost="2026-04-10")),
            "dic: u vývozu DIČ odběratele nepotřebujeme": sold(
                SHIPPED, dict(odberatel="mimoEu", kam="tretiZeme", prepravaDolozena=..., vyvezeno="2026-03-12")),
            "kam: pole patří jen ke zboží, které putuje přes hranice": sold(SALE, dict(kam="tuzemsko")),
            "stat: pole patří jen k prodeji spotřebiteli do jiného státu EU": sold(SHIPPED, dict(stat="DE")) + sold(SALE, dict(stat="DE")),
            "plneni: prodej zboží zapište jako druh = zbozi": sold(EXPORT, dict(plneni="zbozi")),
            "plneni: osvobození v tuzemsku zapište do pole rezim": sold(SALE, dict(plneni="osvobozenaSluzba")),
            "splatnost: nezaplacený doklad v cizí měně evidence nepočítá": sold(DISTANT, dict(splatnost="2026-04-10")),
            "mena: pole patří jen k plnění bez české daně. Doklad s českou daní zadejte v Kč": sold(SALE, dict(mena="EUR")),
            "bezDic: pole patří jen k tuzemskému odběrateli, u kterého dic neznáte": sold(
                SALE, dict(bezDic=True, dic="CZ12345678"), dict(bezDic=True, odberatel="spotrebitel")),
            "druh: čekám sluzba, zbozi, dilci nebo dilo": sold(SALE, dict(druh="jine")),
            "smluvniDen je pro dílčí část díla": sold(SALE, dict(smluvniDen="2026-03-01")),
            "prodeje[0]: nepodporované období plnění": sold(SALE, dict(datum="2019-12-31"), dict(datum="2028-01-01"))
                + sold(EXPORT, dict(datum="2019-12-31"), dict(datum="2028-01-01"))
                + sold(SHIPPED, dict(datum="2019-11-30"), dict(datum="2027-12-31")),
            "denKurzu: pro 2026-03-10 použijte poslední kurz vyhlášený do tohoto dne": sold(DISTANT, dict(denKurzu="2026-03-11")),
            "preneseni: přenesení se týká jen zdanitelného plnění": sold(SALE, reverse | exempt),
            "platby[0].ocekavanoPreneseni: pole patří jen k prodeji s polem preneseni": sold(SALE, paid(ocekavanoPreneseni=True)),
            "platby[0].sazba: osvobozené plnění je bez sazby": sold(SALE, exempt | paid(urcite=True, sazba=21)),
            "platby[0]: sazba je jen pro určitou zálohu": sold(SALE, paid(urcite=False, sazba=21)),
            "platby[0].sazba: doložte sazbu platnou ke dni zálohy od roku 2020": sold(
                SALE, paid("2019-12-30", urcite=True)) + sold(SALE, dict(sazba=12) | paid("2023-12-30", urcite=True)),
            "dic: osvobození vyžaduje DIČ odběratele z jiného státu EU": sold(SHIPPED, dict(dic=...)),
            "zálohu přijatou před zrušením registrace a plnění po něm evidence neumí vyúčtovat": sold(
                SALE, paid("2026-02-10", urcite=True), platceDo="2026-02-28"),
            "sDani: dodavatel daň neúčtuje, zadejte cenu bez daně": sold(SALE, reverse | dict(sDani=True)),
            "bezDic: odběratel, který přiznává daň, je plátce": sold(SALE, reverse | dict(dic=..., bezDic=True)),
            "rezim: u osvobozené služby plátce zadejte osvobozenoSNarokem": sold(EXPORT, dict(plneni="osvobozenaSluzba", dic=...)),
        }, rejected)
        change = lambda base, *fixes, **fields: sold(base, fields, opravy=list(fixes))
        cost = lambda base, *fixes, **fields: bought(base, fields, opravy=list(fixes))
        less = dict(duvod="sleva", zaklad=1)
        service = SERVICE | claimed()
        shared = dict(ucel="kraceny")
        euro = SERVICE | EURO | dict(platby=[dict(datum="2026-02-10", castka=1, urcite=True, kurz=24, denKurzu="2026-02-10")])
        check(self, "CzTax/Vat/Corrections.lean", {
            "opravy[0].puvodni: odpočet z nákupu n se krátil už v roce 2025": bought(
                BUY, shared | claimed("2025-03-31", ctvrtletne=False) | dict(datum="2025-03-10", doruceno="2025-03-10"),
                zalohovyKoeficient=100,
                opravy=[fix("n")]),
            "opravy[1]: opravy seřaďte podle dne, chybu opravte samostatně": change(
                SALE, fix("p", **less), fix("p", "2026-04-10", id="o2", **less))
                + change(SALE, fix("p", **less), fix("p", id="o2", duvod="chyba", spravnaSazba=12))
                + change(SALE, fix("p", duvod="chyba", spravnaSazba=12), fix("p", id="o2", **less)),
            "datum: 2026-03-09 předchází dni plnění 2026-03-10": change(SALE, fix("p", "2026-03-09"))
                + change(EXPORT, fix("p", "2026-03-09")),
            "opravy[0]: nesouhlasí pořadí dnů. Po datum následuje vystaveno": [
                job for base in (SALE, EXPORT) for bad in (
                    dict(vystaveno="2026-05-09"), dict(usili="2026-05-09"), dict(zjisteno="2026-05-09"), dict(doruceno="2026-05-09"))
                for job in change(base, fix("p", **bad))] + change(SALE, fix("p", "2028-01-10")) + change(EXPORT, fix("p", "2028-01-10")),
            "opravy[1]: doklad už byl zcela stornován": change(SALE, fix("p"), fix("p", id="o2"))
                + change(EXPORT, fix("p"), fix("p", id="o2")),
            "opravy[0]: oprava se týká celého zbývajícího základu": change(SALE, fix("p", zaklad=1)) + change(EXPORT, fix("p", zaklad=1)),
            "opravy[0]: neplatná výše opravy": [job for base in (SALE, EXPORT) for value in (0, 1001)
                for job in change(base, fix("p", duvod="sleva", zaklad=value))],
            "zaklad: zvýšením přesáhne vybrané zboží 100 000 Kč bez daně": change(
                SALE, fix("p", duvod="zvyseni", zaklad=1), druh="zbozi", cena=100000, **reverse | dict(preneseni="mobilniTelefony")),
            "opravy[0]: zachovejte původní sazbu": change(SALE, fix("p", spravnaSazba=12)),
            "opravy[0]: správná sazba se neliší": change(SALE, fix("p", duvod="chyba", spravnaSazba=21)),
            "puvodneCtvrtletne: ověřte původní režim prodeje": change(SALE, fix("p", puvodneCtvrtletne=True)),
            "datum: skutečnost nastala po lhůtě pro opravu základu daně": change(
                SALE, fix("p", puvodneCtvrtletne=False), datum="2022-05-10")
                + change(EXPORT, fix("p", puvodneCtvrtletne=False), datum="2022-05-10"),
            "opravy[0]: doklad doručen po lhůtě pro snížení daně": change(
                SALE, fix("p", duvod="chyba", spravnaSazba=15, puvodneCtvrtletne=False), datum="2022-05-10"),
            "opravy[0]: doklad doručen po lhůtě pro odpočet z původního nákupu (2025-02-03)": cost(
                BUY | claimed("2022-01-31", 150, ctvrtletne=False) | dict(datum="2022-01-15", doruceno="2022-01-15", dan=150, sazba=15, puvodneCtvrtletne=False),
                fix("n", duvod="chyba", spravnaSazba=21, protistranaCtvrtletne=False)),
            "duvod: chybu opravte přímo u původního dokladu p": change(EXPORT, fix("p", duvod="chyba")),
            "spravnaSazba: pole nepatří k opravě plnění přes hranice": change(EXPORT, fix("p", spravnaSazba=12)),
            "puvodni: základ daně při dovozu mění celní úřad": cost(
                GOODS, fix("n"), dodavatel="ostatniNeusazeny", odkud="tretiZeme", celniHodnota=1),
            "datum: do dne povinnosti přiznat plnění 2026-04-15 zapište změnu ceny přímo": change(SHIPPED, fix("p", "2026-04-14")),
            "puvodni: před opravou doplňte u nákupu n celý uplatněný odpočet": cost(SERVICE, fix("n")),
            "puvodni: u nákupu n náležel odpočet jen z části daně": bought(
                SERVICE, dict(platby=[dict(datum="2026-02-10", castka=1, urcite=True)]) | claimed(value=209.79),
                platceOd="2026-03-01", opravy=[fix("n")]),
            "puvodni: části dokladu n mají různé sazby nebo kurzy": cost(euro, fix("n", **less), ucel="bezNaroku"),
            "puvodneCtvrtletne: ověřte původní režim přiznání": change(EXPORT, fix("p", puvodneCtvrtletne=True)),
            "puvodni: doklad x mezi prodeji ani nákupy není": change(SALE, fix("x")),
            "puvodni: prodej p nebyl zdaněný. Změnu ceny zapište přímo do něj": change(SALE, fix("p"), **exempt),
            "puvodni: část ceny dokladu p byla zdaněná už zálohou": change(
                SALE, fix("p"), **reverse | paid(urcite=True, ocekavanoPreneseni=False)),
            "puvodni: u dokladu p má záloha jinou sazbu než zbytek ceny": change(
                SALE, fix("p"), datum="2024-01-10", sazba=12, **paid("2023-12-10", urcite=True, sazba=15)),
            "puvodni: opravu odpočtu uplatněného při registraci z nákupu n evidence neumí": bought(
                BUY, dict(zbyvaKRegistraci=1000), platceOd="2026-04-01", opravy=[fix("n")]),
            "puvodni: opravu ceny nákupu n, u kterého se odpočet vyrovnal podle vyuziti, evidence neumí": cost(
                BUY, fix("n"), vyuziti=[dict(od="2026-04-01", ucel="bezNaroku")], **claimed()),
            "puvodni: opravu poměrného odpočtu z nákupu n evidence neumí": cost(BUY, fix("n"), pomer=50, **claimed(value=105)),
            "puvodni: u nákupu n nejdřív uplatněte celý odpočet v jediném období": cost(BUY, fix("n")),
        }, rejected)

    def test_vat_purchases(self):
        """Nakupy v evidenci DPH: placeni, odpocet, pomerne pouziti, majetek, registrace a jeji zruseni."""
        paid = lambda day="2026-04-01", **fields: dict(platby=[dict(datum=day, castka=1) | fields])
        usage = lambda *rows: dict(vyuziti=[dict(od="2026-04-01", ucel="bezNaroku") | row for row in rows])
        told = lambda *rows: dict(nedobytnost=[dict(datum="2026-04-20") | row for row in rows])
        last = lambda day="2025-03-10": dict(datum=day, doruceno=day)
        before = claimed("2025-03-31", ctvrtletne=False)
        asset = dict(majetek=True) | claimed()
        shared = dict(ucel="kraceny")
        repair = dict(hodnotaOpravy=300000)
        gone = dict(vyrazeno="2026-06-10", duvodVyrazeni="prodejBezNaroku")
        abroad = SERVICE | dict(plneni="nemovitost", misto="jinyStatEU", sazba=...)
        reverse = dict(preneseni="stavebniPrace", dodavatelPlatce=True, ekonomickaCinnost=True)
        ending = dict(platceDo="2026-08-31")
        rest = dict(zbyvaKeZruseni=1)
        check(self, "CzTax/Vat/Purchases.lean", {
            "dodavatelPlatce: přenesení daňové povinnosti se týká jen tuzemského dodavatele": bought(SERVICE, dict(dodavatelPlatce=True)),
            "platby: zadejte jen zaplaceno, nebo seznam plateb": [
                job for base in (BUY, SERVICE) for job in bought(base, dict(zaplaceno="2026-04-01") | paid())],
            "platby[0].castka: uveďte kladnou částku": bought(BUY, paid(castka=0)),
            "splatky[0].castka: uveďte kladnou částku": bought(BUY, dict(splatky=paid(castka=0)["platby"])),
            "platby: platby převyšují cenu": bought(BUY, paid(castka=1211)),
            "splatky: zadejte jen splatnost, nebo seznam splátek": bought(BUY, dict(splatnost="2026-04-10", splatky=paid()["platby"])),
            "splatky: součet splátek se liší od ceny včetně daně": bought(BUY, dict(splatky=paid(castka=1209)["platby"])),
            "dan: daň přiznává odběratel a dodavatel ji účtovat neměl": bought(BUY, reverse),
            "misto: pole patří jen k dodavateli neusazenému v tuzemsku": bought(BUY, dict(misto="tuzemsko")),
            "plneni: pole patří jen k dodavateli neusazenému v tuzemsku": bought(BUY, dict(plneni="sluzbaPodleOdberatele")),
            "urcite: pole patří jen k dodavateli neusazenému v tuzemsku": bought(BUY, dict(dodavatel="tuzemsky", urcite=True)),
            "odkud: pole patří jen k dodavateli neusazenému v tuzemsku": bought(BUY, dict(odkud="tuzemsko")),
            "plneni: výjimka platí jen pro službu spotřebiteli": bought(SERVICE, dict(plneni="digitalniSluzba")),
            "dic: pole patří jen k dodavateli registrovanému v tuzemsku nebo v jiném státě EU": [
                job for base in (SERVICE, GOODS) for job in bought(base, dict(dodavatel="ostatniNeusazeny", dic="DE123456789"))],
            "odkud: pole patří jen ke zboží, doplňte plneni = zbozi": bought(SERVICE, dict(odkud="tuzemsko")),
            "dan: daň z této služby přiznává příjemce": bought(SERVICE, dict(dan=1)),
            "dan: cizí daň zahrňte do základu, česká daň z tohoto nákupu není": bought(abroad, dict(dan=1)),
            "uplatneni[0]: čtvrtletí neodpovídá původnímu režimu": bought(
                BUY, last("2024-03-10") | dict(puvodneCtvrtletne=False) | claimed("2024-03-31", ctvrtletne=True)),
            "uplatneni[0]: nesouhlasí délka zdaňovacího období": bought(BUY, claimed(ctvrtletne=True)),
            "uplatneni[0]: čerpání musí patřit do historie nebo zvoleného roku": bought(
                BUY, claimed("2025-12-31", ctvrtletne=False), claimed("2027-01-31", ctvrtletne=False)),
            "uplatneni[0]: odpočet uplatněte nejpozději v přiznání, do kterého patří 2026-08-31": bought(
                BUY, claimed("2026-09-30"), **ending),
            "uplatneni[1]: dvojí uplatnění v témže období": bought(
                BUY, dict(uplatneni=[dict(obdobi=day, castka=1) for day in ("2026-03-15", "2026-03-31")])),
            "uplatneni[0]: odpočet převyšuje zbývající nárok nebo je nulový": [
                job for base in (BUY, SERVICE) for job in bought(base, claimed(value=211), claimed(value=0))],
            "ucel: smíšené použití zapište podle důvodu": bought(BUY, dict(ucel="smiseny")),
            "pomer: pole patří jen k nákupu s nárokem na odpočet": bought(BUY, dict(ucel="bezNaroku", pomer=50)),
            "koeficientUplatneni: pole patří jen k účelu kraceny": bought(BUY, dict(majetek=True, koeficientUplatneni=50, rokPouziti=2025)),
            "koeficientUplatneni: pole patří jen k dlouhodobému majetku": bought(
                BUY, shared | dict(koeficientUplatneni=50, rokPouziti=2025)),
            "rokPouziti: pole doplňuje skutecnyPomer nebo koeficientUplatneni": bought(BUY, dict(rokPouziti=2026)),
            "rokPouziti: chybí rok, ve kterém jste majetek pořídili": bought(BUY, shared | dict(majetek=True, koeficientUplatneni=50)),
            "pomer: nákup bez použití pro podnikání zapište s účelem bezNaroku": bought(BUY, dict(pomer=0)),
            "pomer: očekávám 0 až 100 %": bought(BUY, dict(pomer=101)),
            "rokPouziti: očekávám rok 2020 až 2027": bought(BUY, *(dict(skutecnyPomer=50, rokPouziti=y) for y in (2019, 2028))),
            "uplatneni[0]: částečný odpočet lze uplatnit nejpozději za poslední období roku 2025": bought(
                BUY, last() | shared | claimed("2026-01-31")),
            "rokPouziti: rok nesmí předcházet uplatnění odpočtu": bought(BUY, claimed() | dict(skutecnyPomer=50, rokPouziti=2025)),
            "koeficientUplatneni: chybí vypořádací koeficient roku 2025, kterým jste odpočet krátili": bought(
                BUY, last() | shared | before | dict(majetek=True, skutecnyPomer=80, rokPouziti=2026)),
            "koeficientUplatneni: pole patří jen k odpočtu uplatněnému v některém z minulých let": bought(
                BUY, shared | asset | dict(koeficientUplatneni=50, rokPouziti=2026)),
            "uplatneni: opravu podle skutečného použití spočítáme až z celého uplatněného odpočtu": bought(
                BUY, claimed(value=1) | dict(skutecnyPomer=50)),
            "uvedenoDoUzivani: den předchází nákupu": bought(BUY, dict(majetek=True, uvedenoDoUzivani="2026-03-09")),
            "vyuziti: vyrovnání u zboží s odpočtem při registraci nepočítáme": bought(BUY, usage({}) | dict(zbyvaKRegistraci=1)),
            "uplatneni: odpočet při registraci patří celý do prvního přiznání": bought(BUY, claimed() | dict(zbyvaKRegistraci=1)),
            "skutecnyPomer: odpočet při registraci patří celý do prvního přiznání": bought(BUY, dict(zbyvaKRegistraci=1, skutecnyPomer=50)),
            "zbyvaKRegistraci: zbytek převyšuje základ dokladu": bought(BUY, dict(zbyvaKRegistraci=1001)),
            "zbyvaKRegistraci: nákup následuje po registraci 2020-01-01": bought(BUY, dict(zbyvaKRegistraci=1)),
            "vyuziti[0].od: změna použití musí následovat po nákupu": bought(
                BUY, claimed() | usage(dict(od="2026-03-09")), asset | usage(dict(od="2026-03-10"))),
            "vyuziti[0].pomer: pole patří jen k použití s nárokem na odpočet": bought(BUY, asset | usage(dict(pomer=50))),
            "vyuziti[0].zaklad: majetek mění použití jako celek": bought(BUY, asset | usage(dict(zaklad=1))),
            "vyuziti[0].pomer: pole patří jen k dlouhodobému majetku. U zboží uveďte zaklad": bought(
                BUY, claimed() | usage(dict(ucel="kraceny", pomer=50))),
            "vyuziti: změny seřaďte podle dne": bought(BUY, claimed() | usage(dict(od="2026-05-01"), {})),
            "vyuziti: změny seřaďte podle dne a každý den uveďte jen jednou": bought(BUY, asset | usage({}, {})),
            "vyuziti: vyrovnání spočítáme až z celého uplatněného odpočtu": bought(BUY, usage({}), claimed(value=1) | usage({})),
            "vyuziti: součet základů částí převyšuje základ dokladu": bought(
                BUY, claimed() | usage(dict(zaklad=600), dict(zaklad=401)), claimed() | usage(dict(zaklad=0))),
            "vyuziti: účel od 2026-04-01 je stejný jako při nákupu": bought(BUY, claimed() | usage(dict(ucel="plny"))),
            "vyuziti: změnu po zrušení registrace nezapisujte": bought(BUY, claimed() | usage(dict(od="2026-09-01")), **ending),
            "vyuziti: odpočet uplatněný až po změně použití zapište rovnou podle skutečného účelu": bought(
                BUY, last() | claimed("2026-01-31") | usage(dict(od="2025-06-01"))),
            "koeficientUplatneni: zadejte vypořádací koeficient roku 2025, kterým jste odpočet krátili": bought(
                BUY, last() | shared | before | usage({})),
            "koeficientUplatneni: zadejte vypořádací koeficient roku 2024, se kterým porovnáme letošní": bought(
                BUY, last("2024-03-10") | shared | claimed("2024-03-31", ctvrtletne=False) | dict(majetek=True, puvodneCtvrtletne=False)),
            "zbyvaKeZruseni: pole patří jen ke zrušení registrace, doplňte platceDo": bought(BUY, rest),
            "zbyvaKeZruseni: nákup následuje po zrušení registrace 2026-02-28": bought(BUY, rest, platceDo="2026-02-28"),
            "zbyvaKeZruseni: u dlouhodobého majetku spočítáme zbývající roky sami": bought(BUY, asset | rest, **ending),
            "vUzivani: pole doplňuje zbyvaKeZruseni": bought(BUY, dict(vUzivani=True), **ending),
            "zbyvaKeZruseni: zbytek je nulový nebo převyšuje základ": bought(
                BUY, *(claimed() | dict(zbyvaKeZruseni=x) for x in (0, 1001)), **ending),
            "dluhKeZruseni: dluh spočítáme ze splatnosti a plateb": bought(BUY, dict(splatnost="2026-04-10", dluhKeZruseni=1), **ending),
            "dluhKeZruseni: neuhrazený nákup počítáme jen tam, kde daň účtoval dodavatel": bought(SERVICE, dict(dluhKeZruseni=1), **ending),
            "dluhKeZruseni: dluh je nulový nebo převyšuje cenu včetně daně": bought(
                BUY, *(dict(dluhKeZruseni=x) for x in (0, 1211)), **ending),
            "hodnotaOpravy: oprava není dlouhodobý majetek, vynechte majetek": bought(BUY, asset | repair),
            "vyrazeno: pole patří jen k dlouhodobému majetku, doplňte majetek = ano": bought(BUY, claimed() | gone),
            "nemovitost: oprava nemovité věci se upravuje jen při jejím prodeji": bought(BUY, claimed() | repair | dict(nemovitost=True)),
            "duvodVyrazeni: doplňte také den vyrazeno": bought(BUY, asset | dict(duvodVyrazeni="prodejBezNaroku")),
            "duvodVyrazeni: chybí text": bought(BUY, asset | dict(vyrazeno="2026-06-10")),
            "vyrazeno: den předchází nákupu": bought(BUY, asset | gone | dict(vyrazeno="2026-03-09")),
            "duvodVyrazeni: oprava se upravuje jen při prodeji nemovité věci": bought(
                BUY, claimed() | repair | gone | dict(duvodVyrazeni="nedolozenaZtrata")),
            "vyuziti: změna použití musí předcházet dni vyrazeno": bought(BUY, asset | gone | usage(dict(od="2026-06-10"))),
            "nakupy[0]: změnu použití ani vyřazení po zrušení registrace nezapisujte": bought(
                BUY, asset | usage(dict(od="2026-09-01")), asset | gone | dict(vyrazeno="2026-09-01"), **ending),
            "nakupy[0]: změnu použití i prodej počítáme jen u majetku pořízeného plátcem": bought(
                BUY, dict(majetek=True) | gone, platceOd="2026-04-01"),
            "uplatneni: změnu použití i prodej spočítáme až z uplatněného odpočtu": bought(BUY, dict(majetek=True) | gone),
            "nedobytnost[0].doruceno: s polem bezDokladu opravný doklad nevzniká": bought(
                BUY, told(dict(doruceno="2026-04-20", bezDokladu=True))),
            "nedobytnost[0].bezDokladu: opravu bez dokladu dovoluje zákon až u odpočtu, na který vznikl nárok od roku 2025": bought(
                BUY, last("2024-12-10") | told(dict(bezDokladu=True))),
            "nedobytnost[0]: nesouhlasí pořadí dnů. Po dni nákupu následuje datum": bought(BUY, *(told(row) for row in (
                dict(datum="2026-03-09"), dict(zjisteno="2026-04-19"), dict(doruceno="2026-04-19"), dict(datum="2028-01-10")))),
            "nedobytnost: řádky seřaďte podle dne": bought(BUY, told({}, dict(datum="2026-04-19"))),
            "dluhKeZruseni: dluh u nákupu s polem nedobytnost spočítáme": bought(BUY, told({}) | dict(dluhKeZruseni=1), **ending),
            "dan: daň měl účtovat dodavatel. Vybrané zboží nepřesahuje 100 000 Kč": bought(
                BUY, reverse | dict(preneseni="mobilniTelefony", dan=0)),
            "dodavatelPlatce: neplátce daň účtovat nemůže": bought(BUY, reverse | dict(dodavatelPlatce=False)),
            "ucel: odpočet vyžaduje použití pro ekonomickou činnost": bought(BUY, reverse | dict(ekonomickaCinnost=False)),
            "nakupy[0].datum: podporujeme nároky od roku 2020 do 2027": [
                job for base in (BUY, SERVICE) for day in ("2019-12-31", "2028-01-01") for job in bought(base, last(day))],
            "nakupy[0]: doklad doručen před vystavením": [
                job for base in (BUY, SERVICE) for job in bought(base, dict(vystaveno="2026-03-12", doruceno="2026-03-11"))],
            "vybranyAutomobil: limit platí jen pro dlouhodobý majetek": bought(BUY, dict(vybranyAutomobil=True)),
            "drivejsiDanAutomobilu: pole doplňuje vybranyAutomobil": bought(BUY, dict(majetek=True, drivejsiDanAutomobilu=1)),
            "puvodneCtvrtletne: nesouhlasí s režimem evidence": [
                job for base in (BUY, SERVICE) for job in bought(base, dict(puvodneCtvrtletne=True))],
            "uplatneni[0]: chybí doklad nebo období či podání leží mimo lhůtu": bought(
                BUY, claimed() | dict(doruceno=...), claimed() | dict(doruceno="2026-04-01"), claimed(podano="2026-03-30")),
            "zbyvaKRegistraci: odpočet při registraci počítáme jen z nákupu": bought(SERVICE, dict(zbyvaKRegistraci=1)),
            "vyuziti: vyrovnání u zboží počítáme jen z nákupu": bought(SERVICE, usage({})),
            "vybranyAutomobil: limit u automobilu počítáme jen z nákupu": bought(SERVICE, dict(majetek=True, vybranyAutomobil=True)),
            "nedobytnost: daň z tohoto nákupu přiznáváte sami": bought(SERVICE, told({})),
            "uplatneni: z nákupu bez české daně není co odečíst": bought(abroad, claimed(value=1)),
            "uplatneni: daň přiznává identifikovaná osoba, a ta nárok na odpočet nemá": bought(SERVICE, claimed(), platceOd=...),
            "uplatneni[0]: období končí před vznikem daně nebo podání předchází konci období": bought(
                SERVICE, claimed("2026-02-28"), claimed(podano="2026-03-30")),
        }, rejected)
        debt = BUY | claimed() | dict(splatnost="2026-03-31")
        check(self, "CzTax/Vat/Overdue.lean", {
            "nedobytnost[0]: slevu nebo vrácené zboží po opravě daně u dodavatele evidence nepočítá": bought(
                debt, told({}), opravy=[fix("n", duvod="sleva", zaklad=1)]),
            "neobdrzeno: nezaplacený zbytek ceny je 1 210 Kč": bought(debt, told(dict(neobdrzeno=1211))),
            "nedobytnost[0]: částka, kterou dodavatel nedostane, se nemění": bought(debt, told(dict(neobdrzeno=0))),
            "nedobytnost[0].postoupeno: pole patří jen k opravě, kterou dodavatel daň zase zvýšil": bought(
                debt, told(dict(postoupeno=True))),
            "nedobytnost[1].doruceno: chybí den, kdy vám přišel opravný doklad": bought(
                debt, told({}, dict(datum="2026-05-20", neobdrzeno=1))),
            "nedobytnost[1].doruceno: odpočet šlo zvýšit do": bought(
                debt, last("2023-03-10") | claimed("2023-03-31", ctvrtletne=False) | dict(splatnost="2023-03-31", puvodneCtvrtletne=False)
                | told(dict(datum="2023-06-10"), dict(datum="2023-07-10", doruceno="2026-11-10", neobdrzeno=1))),
            "nedobytnost[1]: předchozí oprava patří k pozdějšímu dni 2026-06-01": bought(
                debt, told(dict(zjisteno="2026-06-01"), dict(datum="2026-05-01", doruceno="2026-05-03", neobdrzeno=1))),
        }, rejected)

    def test_vat_bad_debts(self):
        """Dan z nezaplaceneho prodeje a pravidla, ktera plati pro celou evidenci DPH."""
        owing = SALE | dict(datum="2025-06-10", splatnost="2025-06-24", dic="CZ12345678")
        old = dict(datum="2024-06-10", splatnost="2024-06-24", puvodneCtvrtletne=False)
        step = lambda reason, day="2027-02-10", **fields: edit(dict(duvod=reason, datum=day, doruceno=day), **fields)
        owed = lambda *steps, year=2027, root={}, **fields: sold(owing, dict(nedobytnost=list(steps)) | fields, year=year, **root)
        order = dict(exekucniPrikaz="2025-09-01")
        lost = step("insolvence")
        check(self, "CzTax/Vat/BadDebt.lean", {
            "$.prodeje.p: opravu daně z nezaplaceného prodeje po zrušení registrace evidence neumí": owed(
                lost, root=dict(platceDo="2027-01-31")),
            "nedobytnost[0].doruceno: s polem bezDokladu opravný doklad nevzniká": owed(step("insolvence", bezDokladu=True)),
            "nedobytnost[0].bezDokladu: opravu bez dokladu dovoluje zákon až u plnění od roku 2025": owed(
                step("insolvence", doruceno=..., bezDokladu=True), **old),
            "nedobytnost[0]: nesouhlasí pořadí dnů. Po dni plnění následuje datum": owed(step("insolvence", "2025-06-09"))
                + owed(step("insolvence", doruceno="2027-02-09")) + owed(step("insolvence", "2028-01-10")),
            "nedobytnost[1].datum: řádky nedobytnosti seřaďte podle dne": owed(lost, step("zastavenaExekuce", "2027-02-09")),
            "nedobytnost[0].exekucniPrikaz: pole patří k důvodům exekuce a jinaExekuce": owed(step("insolvence", **order)),
            "nedobytnost[0].konecExekuce: pole patří k důvodu zastavenaJinaExekuce": owed(step("insolvence", konecExekuce="2026-01-01")),
            "nedobytnost[0].duvod: dodatecna navazuje na předchozí opravu": owed(step("dodatecna", neobdrzeno=1)),
            "nedobytnost[1].duvod: předchozí oprava nevznikla kvůli insolvenci": owed(
                step("zastavenaExekuce"), step("zruseniKonkursu", "2027-03-10")),
            "nedobytnost[1].neobdrzeno: zrušený konkurs vrací celou opravu": owed(
                lost, step("zruseniKonkursu", "2027-03-10", neobdrzeno=1)),
            "nedobytnost[0].neobdrzeno: nezaplacený zbytek ceny je 1 210 Kč": owed(step("insolvence", neobdrzeno=1211)),
            "nedobytnost[0].neobdrzeno: chybí kvalifikovaný odhad částky": owed(step("odhad")) + owed(step("neprihlaseno")),
            "nedobytnost[1].neobdrzeno: dodatečná oprava zvyšuje neobdrženou částku": owed(
                lost, step("dodatecna", "2027-03-10", neobdrzeno=1)),
            "nedobytnost[0].doruceno: chybí den, kdy odběratel dostal opravný doklad": owed(step("insolvence", doruceno=...)),
            "nedobytnost[0].duvod: vyzvy lze použít až u plnění od roku 2025": owed(step("vyzvy"), **old),
            "nedobytnost[0]: u plnění do konce roku 2024 musel být odběratel plátce": owed(lost, dic=..., bezDic=True, **old),
            "prodeje[0].splatnost: chybí den splatnosti, od kterého běží čekací doba": owed(step("vyzvy"), splatnost=...),
            "nedobytnost[0].exekucniPrikaz: chybí den vydání prvního exekučního příkazu": owed(step("exekuce"))
                + owed(step("jinaExekuce")),
            "puvodneCtvrtletne: délku období letošního prodeje určuje pole ctvrtletne": owed(
                step("insolvence", "2025-09-10"), year=2025, puvodneCtvrtletne=False),
            "nedobytnost[0].datum: z tohoto důvodu lze daň opravit nejdřív 2025-10-01": owed(
                step("zastavenaJinaExekuce", "2025-09-30", konecExekuce="2025-01-02"), year=2025),
            "nedobytnost[0].konecExekuce: exekuce musela skončit do dne opravy": [
                job for day in ("2027-02-11", "2023-12-31") for job in owed(step("zastavenaJinaExekuce", konecExekuce=day))],
            "nedobytnost[0]: lhůta pro opravu skončila 2025-07-01": owed(
                step("insolvence", "2025-07-10"), year=2025, **old | dict(datum="2022-06-10", splatnost="2022-06-24")),
            "nedobytnost[0].duvod: po dvou výzvách lze opravit pohledávku nejvýš 20 000 Kč": owed(step("vyzvy"), cena=20000),
            "nedobytnost[0].duvod: po dvou výzvách lze opravit pohledávku nejvýš 10 000 Kč": owed(
                step("vyzvy", "2026-12-10"), year=2026, cena=10000),
            "nedobytnost[0].doruceno: do konce roku 2026 patří oprava po dvou výzvách do posledního období roku": owed(
                step("vyzvy", "2026-02-10", doruceno="2026-11-30"), year=2026),
            "nahrady[0].castka: uveďte kladnou částku": owed(lost, nahrady=[dict(datum="2027-03-10", castka=0)]),
            "rizeni[0].do: řízení skončilo dřív, než začalo": owed(lost, rizeni=[{"od": "2026-02-01", "do": "2026-01-31"}]),
            "dluznik: odběratele určuje dic, pole vynechte": owed(lost, dluznik="Odběratel"),
            "splatnost: uveďte den od roku 2020": owed(lost, splatnost="2019-12-31"),
            "dluznik: pole doplňuje nedobytnost": owed(dic=..., dluznik="Odběratel"),
            "rizeni: pole doplňuje nedobytnost": owed(rizeni=[{"od": "2026-01-01"}]),
            "nedobytnost: opravit lze jen prodej, ze kterého jste přiznali daň v jediné sazbě": owed(
                lost, rezim="osvobozenoObrat", sazba=...),
            "nedobytnost: opravu daně z nezaplaceného prodeje s opravou chyby nebo zvýšením ceny nepočítáme": owed(
                lost, root=dict(opravy=[fix("p", "2026-02-10", duvod="zvyseni", zaklad=1)])),
            "dluznik: doplňte dic nebo označení odběratele": owed(step("vyzvy"), dic=...),
            "nedobytnost: opravené pohledávky za jedním odběratelem dávají za rok 2027 101 640 Kč": vat(2027, prodeje=[
                edit(owing, id=f"p{i}", cena=14000, nedobytnost=[step("vyzvy")]) for i in range(6)]),
        }, rejected)
        debt = BUY | claimed() | dict(splatnost="2026-03-31")
        asset = BUY | claimed() | dict(majetek=True)
        half = claimed(value=100)
        gone = dict(vyrazeno="2026-06-10", duvodVyrazeni="prodejBezNaroku")
        ending = dict(platceDo="2026-08-31")
        check(self, "CzTax/Vat.lean", {
            "nepodporované období 2019 pro DPH": vat(2019),
            "nepodporované období 2028 pro DPH": vat(2028),
            "$.keDni: očekávám datum ze zvoleného roku": vat(keDni="2025-12-31"),
            "$.volba: volbu lze použít až od roku 2025": vat(2024, volba="2024-12-31"),
            "platceDo: obrat roku přesáhl limit a po zrušení registrace přibyla další plnění": vat(
                prodeje=[SALE | dict(cena=2000000), SALE | dict(id="p2", datum="2026-09-10")], **ending),
            "$.opravy.o: opravu po zrušení registrace 2026-04-30 evidence neumí": sold(SALE, opravy=[fix("p")], platceDo="2026-04-30"),
            "$.prodeje.p: přeshraniční plnění po zrušení registrace 2026-02-28 evidence neumí": sold(EXPORT, platceDo="2026-02-28"),
            "$.nakupy.n: přeshraniční plnění po zrušení registrace 2026-02-28 evidence neumí": bought(SERVICE, platceDo="2026-02-28"),
            "$.nakupy.n: opravu odpočtu z neuhrazeného nákupu s opravou chyby nebo zvýšením ceny nepočítáme": bought(
                debt, opravy=[fix("n", duvod="zvyseni", zaklad=1)]),
            "$.nakupy.n: opravu odpočtu z neuhrazeného nákupu spolu se změnou jeho použití nepočítáme": bought(
                debt, dict(vyuziti=[dict(od="2026-04-01", ucel="bezNaroku")])),
            "$.nakupy.n.uplatneni: úpravu odpočtu spočítáme až z celého uplatněného odpočtu": bought(asset, half | gone),
            "$.nakupy.n: úpravu odpočtu z majetku s opravou ceny nepočítáme": bought(
                asset, gone, opravy=[fix("n", duvod="sleva", zaklad=1)]),
            "$.nakupy.n.uplatneni: snížení odpočtu při zrušení registrace spočítáme až z celého uplatněného odpočtu": bought(
                asset, half | dict(zaklad=100000, dan=21000), **ending),
            "$.nakupy.n: snížení odpočtu při zrušení registrace u nákupu s opravou ceny nepočítáme": bought(
                asset, dict(zaklad=100000, dan=21000) | claimed(value=21000), opravy=[fix("n", duvod="sleva", zaklad=1)], **ending),
            "$.opravy: oprava ceny mění den, od kterého jde o plátce": vat(platceOd=..., opravy=[
                fix("p", "2026-04-20", duvod="sleva", zaklad=1000000)], prodeje=[
                SHIPPED | dict(cena=1500000), SHIPPED | dict(id="p2", datum="2026-05-10", cena=1000000)]),
            "prodeje[0].stat: s registrací v OSS doplňte stat a zahranicniSazba": sold(
                EXPORT, dict(odberatel="spotrebitel", dic=..., plneni="nemovitost", misto="jinyStatEU"), ossOd="2025-01-01"),
        }, rejected, unreachable={
            # Prodeje spotrebitelum do jineho statu ma neplatce az do vzniku platcovstvi v plne cene, druhy pruchod ho nezmeni.
            "Evidence neodpovídá doloženému vzniku plátcovství",
            # Oprava sazby nemeni zaklad, ze ktereho se koeficient pocita.
            "….opravy: oprava chyby mění koeficient roku, ve kterém registrace skončila, a takové přiznání nepočítáme",
        })
        check(self, "CzTax/Vat/Statement.lean", {
            "$.prodeje: doklad číslo F1 má u různých položek jiné dic": vat(prodeje=[
                SALE | dict(id=dic, cisloDokladu="F1", dic=dic) for dic in ("CZ12345678", "CZ87654321")]),
        }, rejected)

    def test_linked_registry(self):
        """Deklarace subjektu, odkazy mezi nimi a clenove domacnosti."""
        home = dict(clenove=["ja", "ona"], manzele=["ja", "ona"])
        family = lambda dum={}, ja={}, **others: plan(**dict(ja=ja, ona={}, dite=CHILD, dum=edit(home, **dum)) | others)
        kid = lambda **fields: family(dict(clenove=["ja", "ona", "dite"], deti=dict(
            dite=dict(rodice=["ja", "ona"], poradi=1, uplatnuje="ja") | fields)))
        loan = dict(domacnost="dum", dluznici=["ja", "ona"], uplatnuje="ja", uroky=1)
        lent = lambda **fields: family(uver=edit(loan, **fields))
        check(self, "CzTax/Linked/Inputs.lean", {
            "kapital musí být objekt": plan(2020, ja=dict(kapital=5, zahranicniDividenda=dict(
                stat="DE", prijem=1, dan=0, sazbaSmlouvy=15, zahrnout=True))),
            "a.ucast musí být objekt podle ID": plan(ja={}, a=FIRM | dict(ucast=5)),
            "a.ucast: ID musí mít tvar názvu pole": plan(ja={}, a=FIRM | dict(ucast={"1a": {}})),
            "$.subjekty.rok: vyhrazené ID": plan(root=dict(subjekty=dict(rok=dict(druh="osoba", nazev="Rok")))),
            "$.subjekty.ja.druh: neznámý druh subjektu": plan(root=dict(subjekty=dict(ja=dict(druh="spolek", nazev="Já")))),
            "$.subjekty: chybí deklarace": plan(),
            "dum.clenove musí být seznam ID": family(dict(clenove="ja")),
            "dum.clenove musí obsahovat ID": family(dict(clenove=[1])),
            "dum.clenove: neznámý odkaz nebo nesprávný druh subjektu": family(dict(clenove=["a"]), a=FIRM),
            "nepodporovaný rok úroků": [("uroky", dict(rok=2019, uroky=1))],
            "dum.manzele: duplicitní položka ja": family(dict(manzele=["ja", "ja"])),
            "udaje.soused: neznámý klíč": family(soused={}),
            "ja.spoluprace: neznámý klíč": family(ja=dict(spoluprace={})),
            "dite.zamestnani: neznámý klíč": family(dite=CHILD | dict(zamestnani=1)),
        }, rejected, unreachable={
            # Na subjekt se plan pta jen podle ID z deklarace.
            "….…: neznámé ID",
        })
        partly = lambda first, second, **others: plan(**dict(ja={}, ona={}, teta={}, dum=first, chata=second) | others)
        half = lambda *names, months: dict(clenove=[*names], clenstvi={name: months for name in names})
        early, late = list(range(1, 7)), list(range(7, 13))
        joined = dict(podnikatel="ja", podilProcent=20, mesicu=6)
        check(self, "CzTax/Linked/Households.lean", {
            "uver.domacnost: neznámá domácnost": lent(domacnost="a"),
            "uver.dluznici: chybí účastník smlouvy": lent(dluznici=[]),
            "uver.uplatnuje: vyberte dlužníka nebo rovnymDilem": lent(uplatnuje="dite"),
            "uver: budoucí obstarání bytové potřeby": lent(obstaranoDne="2027-01-01"),
            "uver.poradi: určete jednoznačné pořadí čerpání limitu": family(uver=loan, pujcka=loan),
            "uver: měsíce zadávejte jen jednou": lent(mesice=[1], urokyMesicu=1),
            "uver.mesice: chybí měsíce platby": lent(mesice=[]),
            "uver: u více úvěrů zadejte obstaranoDne, poradi a při části roku mesice": family(uver=loan, pujcka=loan | dict(poradi=1)),
            "dum.clenove: chybí osoba s vlastním výpočtem": family(dict(clenove=["dite"], manzele=...)),
            "dum.clenstvi: člena bez měsíců vynechte": family(dict(clenstvi=dict(ja=[]))),
            "dum.manzele: uveďte oba manžele": family(dict(manzele=["ja"])),
            "dum.spoluprace: přiřaďte spolupráci dvěma různým manželům": family(dict(spoluprace=joined | dict(manzel="ja"))),
            "dum.deti.dite: dítě musí být členem domácnosti": family(dict(deti=dict(dite={}))),
            "dum.deti.dite.poradi musí být kladné": kid(poradi=0),
            "dum.deti.dite.uplatnuje: vyberte oprávněného rodiče": kid(uplatnuje="dite"),
            "dum.deti.dite.uplatnuje: překryv rodičů v měsíci 1": kid(uplatnuje=dict(ja=[1], ona=[1])),
            "dum.deti.dite.uplatnuje: chybí nárok nebo členství v měsíci 2": kid(mesice=[1], uplatnuje=dict(ja=[1, 2])),
            "dum.deti.teta.poradi: stejné pořadí už má jiné dítě v měsíci 1": plan(
                ja={}, dite=CHILD, teta=CHILD, dum=dict(clenove=["ja", "dite", "teta"], deti={
                    id: dict(rodice=["ja"], poradi=1, uplatnuje="ja") for id in ("dite", "teta")})),
            "dum.deti.dite.uplatnuje: nepřiřazené měsíce nároku": kid(uplatnuje=dict(ja=[1])),
            "udaje: hypotéka vyžaduje domácnost": plan(ja={}, uver=loan),
            "udaje.ja: souběžné členství ve dvou domácnostech": partly(dict(clenove=["ja"]), dict(clenove=["ja"])),
            "udaje.ja: ověřte společný limit úvěrů při stěhování": partly(
                half("ja", months=early), half("ja", months=late), uver=loan | dict(dluznici=["ja"]),
                pujcka=loan | dict(dluznici=["ja"], domacnost="chata")),
            "udaje.ja: souběh spoluprací": partly(*(
                half("ja", who, months=months) | dict(manzele=["ja", who], spoluprace=joined | dict(manzel=who))
                for who, months in (("ona", early), ("teta", late)))),
            "ja.osobni.deti: děti už zadává domácnost": family(dict(deti={}), dict(osobni=dict(deti=[]))),
            "ja.osobni: ověřte vazbu manželů": family(dict(manzele=...), dict(osobni=dict(manzelSDitetemDo3=True))),
            "ja.osobni.mesiceManzela: chybí společné členství": family(
                dict(clenstvi=dict(ona=[1])), dict(osobni=dict(manzelSDitetemDo3=True, prijemManzela=0, mesiceManzela=[2]))),
            "ja.odpocty.uroky: úroky už zadává domácnost": family(ja=dict(odpocty=dict(uroky=1)), uver=loan),
        }, rejected, unreachable={
            # Domacnost ma bud oba manzele, nebo zadneho.
            "…: chybí manžel",
        })

    def test_linked_wages(self):
        """Mzdy od firem v planu, dalsi prijmy a tok osoby, odvody a urazove pojisteni firmy."""
        wage = dict(mzda=dict(ja=30000))
        paid = lambda company={}, year=2026, **me: plan(year, ja=edit(dict(prohlaseniU="a"), **me), a=FIRM | wage | company)
        both = lambda **me: plan(ja=me, a=FIRM | wage, b=FIRM | wage)
        alone = lambda **me: plan(ja=me)
        abroad = dict(stat="DE", prijem=100, dan=15, sazbaSmlouvy=15, zahrnout=True)
        couple = dict(clenove=["ja", "ona"], manzele=["ja", "ona"], spoluprace=dict(
            podnikatel="ja", manzel="ona", podilProcent=20, mesicu=12))
        married = lambda **me: plan(ja=me, ona={}, dum=couple)
        groups = {id: dict(vymezeni=id, prijmy=1, vydaje=0) for id in ("a", "b")}
        dividend = STATEMENT | {"udalosti": {"a": DIVIDEND}}
        deposit = dict(metodaKurzu="jednotny", zustatky=dict(z=dict(mena="CZK", pocatek=0, konec=1)), pohyby=dict(
            m=dict(den="2026-02-01", mena="CZK", castka=1, smer="prijem", druh="vklad", doklad="D")))
        check(self, "CzTax/Linked/People.lean", {
            "a.mzda.dite: očekávám osobu s vlastním výpočtem": plan(dite=CHILD, a=FIRM | dict(mzda=dict(dite=1))),
            "a.mzda.ja: uveďte dvě pololetí nebo dvanáct měsíců": paid(dict(mzda=dict(ja=[1, 2, 3]))),
            "a.mzda.ja[0]: od a do mají být dny 1 až 31 v tomto pořadí": paid(
                dict(mzda=dict(ja=[dict(od=20, do=10, castka=1)] + [1] * 11))),
            "ja.prohlaseniU: uveďte plátce nebo seznamy měsíců podle ID": paid(prohlaseniU=...) + paid(prohlaseniU=["a"]),
            "ja.prohlaseniU: souběžné prohlášení v měsíci 1": both(prohlaseniU=dict(a=[1], b=[1])),
            "ja.prohlaseniU: u plátce b chybí vztah v měsíci 1": paid(prohlaseniU="b"),
            "ja.zamestnani: mzdy již zadávají firmy": paid(zamestnani=1),
            "ja.prace: mzdy již zadávají firmy": paid(prace={}),
            "ja.slevyPojistneho[0].platce: firma b osobě nevyplácí mzdu": paid(slevyPojistneho=[dict(platce="b")]),
            "ja.pojistovna: očekávám vzp, vozp, cpzp, ozp, zpskoda, zpmv nebo rbp": paid(pojistovna="pojišťovna"),
            "ja.pojistovna: dvě pojišťovny v měsíci 1": paid(pojistovna=dict(vzp=[1], ozp=[1])),
            "ja.pojistovna: uveďte pojišťovnu nebo seznamy měsíců podle pojišťoven": paid(pojistovna=1),
            "a: k zaúčtovaným mzdám doložte výsledek": paid(dict(zauctovaneMzdy=1)),
            "ja.zahranicniDividenda: zahraniční příjem zadejte jen jednou": alone(zahranicniDividenda=abroad, samostatnyZaklad={}),
            "ja.zahranicniDividenda.dan přesahuje příjem": alone(zahranicniDividenda=abroad | dict(dan=101)),
            "ja.prohlaseniU: firma nevyplácí mzdu": alone(prohlaseniU="a"),
            "ja.zahranicniDividenda: dividendy už vyplývají z výpisu": alone(zahranicniDividenda=abroad, broker=dividend),
            "ja.zapocetZahranicniDane: výklady zatím nelze spojit se spoluprací manželů": [
                ("--views", dict(vstup=data)) for _, data in married(broker=dividend)],
            "ja.ostatni.skupinyDerivatu: výklady zatím nelze spojit se spoluprací manželů": married(ostatni=dict(skupinyDerivatu=groups)),
            "ja.broker: výpis zatím nelze spojit se spoluprací manželů": married(broker=STATEMENT),
            "ja.dalsiTok.zaplaceno: chybí skutečná částka": paid(dalsiTok=dict(prijato=1)),
            "ja.tokBrokera: chybí výpis brokera": alone(tokBrokera="podleVypisu"),
            "ja.tokBrokera: s dalšími pohyby zadejte skutečné částky prijato a zaplaceno": alone(
                tokBrokera="podleVypisu", broker=deposit),
            "ja.tokBrokera: potvrďte podleVypisu nebo zadejte prijato a zaplaceno": alone(tokBrokera=1, broker=STATEMENT),
            "ja.tok: další platby patří do dalsiTok": paid(tok=dict(prijato=1, zaplaceno=1)),
            "ja.dalsiTok: bez automatických příjmů použijte tok": alone(dalsiTok=dict(prijato=1, zaplaceno=1)),
        }, rejected, unreachable={
            # Manzele jsou clenove domacnosti s vlastnim vypoctem a spolecny vypocet ma vzdy dva sloupce.
            "…: chybí podnikatel", "…: chybí manžel", "…: chybí poplatník",
        })
        remitted = lambda *rows, year=2026, **me: paid(dict(rozpisOdvodu=True, uhrazeneOdvody=[
            dict(druh="socialni", mesic=1, castka=1) | row for row in rows]), year, **me)
        check(self, "CzTax/Linked/Remittances.lean", {
            "a.uhrazeneOdvody: k porovnání zadejte rozpisOdvodu = ano": paid(dict(uhrazeneOdvody=[])),
            "a.uhrazeneOdvody[0].druh: očekávám socialni, zdravotni, zalohy, srazky nebo sporeni": remitted(dict(druh="silnicni")),
            "a.uhrazeneOdvody[0].druh: povinný příspěvek na spoření platí až od roku 2026": remitted(dict(druh="sporeni"), year=2025),
            "a.uhrazeneOdvody[0].druh: od roku 2027 patří daň podle § 6 odst. 4 do záloh": remitted(dict(druh="srazky"), year=2027),
            "a.uhrazeneOdvody[0].mesic musí být měsíc 1 až 12, za který se mzda zúčtovala": remitted(dict(mesic=0))
                + remitted(dict(mesic=13)),
            "a.uhrazeneOdvody[0].pojistovna patří jen ke zdravotnímu pojistnému": remitted(dict(pojistovna="vzp")),
            "ja.pojistovna: pro rozpis odvodů $.varianty[0].udaje.a chybí zdravotní pojišťovna v měsíci 1": remitted()
                + remitted(pojistovna=dict(vzp=[2])),
        }, rejected)
        insured = lambda company={}, **fields: paid(company | dict(urazovePojisteni=fields))
        check(self, "CzTax/Linked/Accident.lean", {
            "a.urazovePojisteni.okec: očekávám kód OKEČ v uvozovkách": insured(okec="5") + insured(okec="55x") + insured(okec=".55")
                + insured(okec="1234567"),
            "a.urazovePojisteni.okec: sazby se uvnitř 74 liší, zadejte podrobnější kód": insured(okec="74"),
            "a.urazovePojisteni.sazbaPromile: vyhláška zná jen 2,8; 4,2; 5,6; 7; 8,4; 9,8; 10,5 a 50,4": insured(sazbaPromile=3),
            "a.urazovePojisteni: zadejte buď okec, nebo sazbaPromile": insured() + insured(okec="55", sazbaPromile=2.8),
            "dalsiZamestnanci[0].mesice je povinné": insured(sazbaPromile=2.8, dalsiZamestnanci=[dict(zaklad=1)]),
            "dalsiZamestnanci[0].mesice: uveďte aspoň jeden měsíc": insured(sazbaPromile=2.8, dalsiZamestnanci=[dict(mesice=[], zaklad=1)]),
            "a.urazovePojisteni: nový zaměstnavatel nemá zakladMinulehoCtvrtleti": insured(
                sazbaPromile=2.8, novyZamestnavatel=True, zakladMinulehoCtvrtleti=0),
            "a.urazovePojisteni.zakladMinulehoCtvrtleti: doplňte součet základů za říjen až prosinec 2025": insured(sazbaPromile=2.8),
        }, rejected)

    def test_linked_payments(self):
        """Rozhodnuti o podilech na zisku, ucasti, kontrola drzby a platby pres hranice."""
        rich = dict(starsiZisk=1000)
        voted = dict(rozhodnutoDne="2026-06-01", vyplacenoDne="2026-07-01")
        decision = dict(zaverkaDne="2026-05-01", rozhodnutoDne="2026-06-01", platby=dict(leto=dict(den="2026-07-01", castka=100)))
        owned = lambda who, stake, **firm: plan(ja={}, b=FIRM, a=rich | dict(ucast={who: dict(podilNaZisku=100) | stake}) | firm)
        simple = lambda stake={}, **firm: owned("ja", stake, **dict(vyplataZisku=100) | firm)
        parent = lambda stake={}, **firm: owned("b", stake, **dict(vyplataZisku=100) | firm)
        decided = lambda change={}, stake={}, **firm: owned("ja", stake, **dict(rozhodnuti=dict(rok=decision | change)) | firm)
        shares = lambda **stakes: plan(ja={}, ona={}, b=FIRM, a=rich | dict(vyplataZisku=100, ucast=stakes))
        checked = lambda **fields: plan(ja={}, b=FIRM, a=FIRM | dict(kontrolyDrzby=dict(leto=dict(b=dict(
            drzbaOd="2025-01-01", rozhodnyDen="2025-06-01", podilNaKapitalu=10, hrube=100) | fields))))
        foreign = dict(protistrana="b", skutecnyPrijemce="b", statZdroje="DE", mena="CZK", kurz=1, castka=100, srazka=0, den="2026-03-20",
                       smlouva="DE", sazbaSmlouvy=10, osvobozeno=False)
        partner = lambda *payments, **fields: dict(rezidence="DE", forma="GmbH", role="dcera", platby={
            f"p{i}": edit(foreign, **p) for i, p in enumerate(payments or [{}])}) | fields
        daughter = lambda *payments, firm={}, **fields: plan(ja={}, dite=CHILD, b=FIRM | firm, cizi=partner(*payments, **fields))
        fund = dict(zakladatel="ona", spravci=["ona"], obmysleni=["ja"], ziskKPlneni=0)
        check(self, "CzTax/Linked/Payments.lean", {
            "a.rozhodnutoDne musí patřit do roku plánu": simple(rozhodnutoDne="2025-06-01", vyplacenoDne="2026-07-01"),
            "a.ucast.ja.drzbaOd: účast vznikla až po rozhodném dni": simple(dict(drzbaOd="2026-06-02"), **voted),
            "a.ucast.b.drzbaOd: účast vznikla až po rozhodném dni": parent(dict(drzbaOd="2026-06-02"), **voted),
            "a.ucast.b.drzbaSplnena patří pouze k předčasnému uplatnění osvobození": parent(dict(drzbaSplnena=True)),
            "a.ucast.b.dodatecneSrazeno patří jen k porušení podmínky držby": parent(dict(dodatecneSrazeno=True)),
            "udaje.a.ucast: cyklus účastí a → b → a": plan(ja={}, a=FIRM | dict(ucast=dict(b=dict(podilNaZisku=1))),
                                                        b=FIRM | dict(ucast=dict(a=dict(podilNaZisku=1)))),
            "a.rozhodnutoDne: zadejte rozhodnutí a výplatu společně": simple(rozhodnutoDne="2026-06-01") + simple(zaverkaDne="2026-06-01"),
            "a: rozhodnutí nahrazují jednoduchou výplatu": decided(vyplataZisku=1),
            "a.rozhodnuti.rok: očekávám dolu": decided(dict(zaokrouhleni="nahoru")),
            "a.rozhodnuti.rok: chybí platby": decided(dict(platby={})),
            "a.rozhodnuti.znovu.platby.leto: ID platby se opakuje": decided(rozhodnuti=dict(rok=decision, znovu=decision)),
            "a.rozhodnuti.rok.platby.leto: ověřte roky a datum zaúčtování": decided(dict(rozhodnutoDne="2027-01-01"))
                + decided(dict(platby=dict(leto=dict(den="2025-12-31", castka=1)))) + decided(dict(zauctovanoDne="2026-05-31"))
                + decided(dict(zauctovanoDne="2026-07-02")),
            "a.ucast.ja: chybí rozhodný den": simple(dict(platnostOd="2026-01-01")),
            "a.ucast.ja: překryv nebo chybné pořadí platnosti podílů": simple(
                dict(platnostOd="2026-02-01", platnostDo="2026-01-01"), **voted) + simple(**voted | dict(ucast=dict(
                    ja=[dict(podilNaZisku=1, platnostDo="2026-02-01"), dict(podilNaZisku=1, platnostOd="2026-02-01")]))),
            "a.ucast.ja.podilNaZisku: nulový jmenovatel": simple(dict(podilNaZisku=dict(citatel=1, jmenovatel=0))),
            "a.ucast.ja.podilNaZisku: očekávám kladný podíl nejvýše 100 %": simple(dict(podilNaZisku=0))
                + simple(dict(podilNaZisku=dict(citatel=2, jmenovatel=1))),
            "a.kontrolyDrzby.leto.b: očekávám dřívější podmíněně osvobozenou platbu": checked(rozhodnyDen="2026-06-01")
                + checked(hrube=0) + checked(podilNaKapitalu=9),
            "a.rozhodnutoDne: ověřte pořadí závěrky, rozhodnutí a výplaty": simple(**voted | dict(vyplacenoDne="2026-05-31"))
                + simple(zaverkaDne="2026-06-02", **voted) + simple(rozhodnyDen="2026-06-02", **voted),
            "a.ucast.dite: příjemce musí být osoba s výpočtem, firma nebo fond": plan(
                ja={}, dite=CHILD, a=rich | dict(vyplataZisku=100, ucast=dict(dite=dict(podilNaZisku=1)))),
            "a.ucast.ona.podilNaZisku: součet přesahuje 100 %": shares(ja=dict(podilNaZisku=60), ona=dict(podilNaZisku=41)),
            "a.ucast.ja.podilNaKapitalu: součet přesahuje 100 %": shares(
                b=dict(podilNaZisku=1, podilNaKapitalu=60), ja=dict(podilNaZisku=1, podilNaKapitalu=41)),
            "a.vyplataZisku: podíl pro ja nevychází v celých Kč. Výplatu zadejte v rozhodnuti se zaokrouhleni = dolu": simple(
                dict(podilNaZisku=33), vyplataZisku=10),
            "a.rozhodnuti.rok.zaokrouhleni: podíl pro ja nevychází v celých Kč, uveďte dolu": decided(stake=dict(podilNaZisku=33.33)),
            "a.ucast.ja.podilNaZisku vyžaduje přesnost nejvýše na setiny procenta": simple(dict(podilNaZisku=33.333)),
            "a.vyplataZisku přesahuje starsiZisk": simple(vyplataZisku=1001),
            "a.rozhodnuti.rok.platby.leto.castka: výplaty celkem přesahují starsiZisk": decided(starsiZisk=99),
            "DE: různé smluvní sazby pro stejný základ": daughter({}, dict(sazbaSmlouvy=5), firm=dict(
                vysledekPredMzdou=1, vynosyZahrnuty=False, primeNaklady=0)),
            "fond: ověřte český fond podle § 17": plan(ja={}, ona={}, fond=fund | dict(ceskyFond=False, vynosy=1, naklady=0)),
            "nepodporované období DPPO 2028": plan(2028, FORECAST, ja={}, a=FIRM | dict(vysledekPredMzdou=1)),
        }, rejected)
        check(self, "CzTax/Linked/International.lean", {
            "cizi.platby.p0.castka: chybí částka": daughter(dict(castka=...)),
            "cizi.platby.p0.castkaKc: potvrďte přepočet na celé Kč": daughter(dict(mena="EUR", kurz=24.555)),
            "cizi.rezidence: očekávám zahraniční stát": daughter(rezidence="CZ"),
            "cizi.role: očekávám matka, dcera nebo fond": daughter(role="sestra"),
            "cizi.platby.p0: očekávám českou firmu nebo příjemce s vlastním výpočtem": daughter(dict(protistrana="dite"))
                + daughter(dict(protistrana="ja"), role="matka"),
            "cizi.platby.p0.den: chybí datum platby": daughter(dict(den=...)),
            "cizi.platby.p0: ověřte stát zdroje a směr platby": daughter(dict(statZdroje="CZ")) + daughter(role="matka"),
            "cizi.platby.p0: srážka převyšuje příjem": daughter(dict(srazka=101)),
            "ja: zahraniční podíly uveďte pouze v převodech": plan(
                ja=dict(samostatnyZaklad={}), cizi=partner(dict(protistrana="ja", skutecnyPrijemce="ja"))),
        }, rejected)

    def test_linked_surveys(self):
        """Pruzkum hodnot, volba vyplaty mezi kandidaty a varianty planu."""
        people = dict(ja=dict(zamestnani=1, tok=dict(prijato=1, zaplaceno=0)), ona={}, dite=CHILD, a=FIRM, dum=dict(clenove=["ja", "ona"]))
        choice = dict(pole="ja.zamestnani", hodnoty=[1, 2])
        survey = dict(nazev="P", zaklad="A", subjekt="ja", cil="nejnizsiDan", volby=[choice])
        asked = lambda *surveys, **root: plan(root=dict(pruzkumy=[edit(survey, **x) for x in surveys]) | root, **people)
        option = lambda *changes: asked(dict(volby=[edit(choice, **x) for x in changes]))
        payout = dict(cil="nejnizsiVyplata", volby=..., minimalniPrirustek=1, kandidati=["B"], firmy=["a"])
        rows = lambda *others: dict(varianty=[dict(nazev="A", udaje=people), *others])
        second = dict(nazev="B", zaklad="A")
        chosen = lambda b={}, **fields: asked(payout | fields, **rows(second | b))
        check(self, "CzTax/Linked/Survey.lean", {
            "$.pruzkumy.volby: 1025 = 1025 překračuje 1 024 kombinací. Zužte výběr.": option(dict(hodnoty=list(range(1025)))),
            "$.pruzkumy musí být seznam": plan(root=dict(pruzkumy=1), **people),
            "$.pruzkumy[1].nazev: opakovaný průzkum": asked({}, {}),
            "$.pruzkumy[0].zaklad: neznámá varianta": asked(dict(zaklad="B")),
            "$.pruzkumy[0].subjekt: vyberte osobu nebo domácnost": asked(dict(subjekt="a")) + asked(dict(subjekt="on")),
            "$.pruzkumy[0].cil: vyberte nejnizsiDan, nejvyssiCistyPrijem nebo nejnizsiVyplata": asked(dict(cil="nejvyssiDan")),
            "$.pruzkumy[0].subjekt: vyberte osobu": chosen(subjekt="dum"),
            "$.pruzkumy[0]: k cíli nejnizsiVyplata zadejte jen pojmenované kandidáty bez dalších voleb": chosen(volby=[choice])
                + chosen(seskupitPodle=[]),
            "$.pruzkumy[0].minimalniPrirustek: zadejte hranici cíle": chosen(minimalniPrirustek=...),
            "$.pruzkumy[0].kandidati: vyjmenujte kandidáty": chosen(kandidati=[]),
            "$.pruzkumy[0].firmy: vyjmenujte firmy": chosen(firmy=[]),
            "$.pruzkumy[0].kandidati: B mění soukromé investice, tok nebo výklad": chosen(dict(udaje=dict(ja=dict(tok=dict(prijato=2))))),
            "$.pruzkumy[0]: výčet kandidátů, firem a minimální přírůstek patří k cíli nejnizsiVyplata": [
                job for key in ("kandidati", "firmy", "minimalniPrirustek") for job in asked({key: payout[key]})],
            "$.pruzkumy[0].volby: očekávám seznam": asked(dict(volby=...)),
            "$.pruzkumy[0].volby nesmí být prázdné": asked(dict(volby=[])),
            "volby[0].pole: neplatné nebo překrývající se cesty": option(dict(pole="zamestnani")) + option(dict(pole="ja.1")),
            "volby[1].pole: neplatné nebo překrývající se cesty": option({}, {}) + option({}, dict(pole="ja.zamestnani.hruba"))
                + option(dict(pole="ja.tok.prijato"), dict(pole="ja.tok")),
            "volby[0].pole: ja.volbaVykladu.seskupeni nelze měnit v průzkumu": option(dict(pole="ja.volbaVykladu.seskupeni")),
            "volby[0].pole: ja.ostatni nelze měnit v průzkumu": option(dict(pole="ja.ostatni")),
            "volby[0].pole: pole ja.kapital.ostatni v základu chybí": option(dict(pole="ja.kapital.ostatni")),
            "volby[0].hodnoty: očekávám seznam": option(dict(hodnoty=1)),
            "volby[0].hodnoty: ověřte typ voleb pro ja.zamestnani": option(dict(hodnoty=[])) + option(dict(hodnoty=[1, "2"])),
            "volby[0].hodnoty: opakovaná volba": option(dict(hodnoty=[1, 1])),
        }, rejected, unreachable={
            # Kandidaty cteni predem porovna s nazvy variant.
            "….kandidati: chybí …",
        })
        groups = {id: dict(vymezeni=id, prijmy=1, vydaje=0) for id in ("a", "b")}
        investor = dict(ostatni=dict(skupinyDerivatu=groups))
        credit = dict(zapocetZahranicniDane=[dict(stat="A", prijem=1000, danPresne=5.5, sazbaSmlouvy=15)])
        compared = lambda *jobs: [("--views", dict(vstup=data)) for _, data in jobs]
        view = lambda *others, root={}, year=2026, **subjects: compared(*(
            (name, data | dict(varianty=data["varianty"] + [*others]) | root) for name, data in plan(year, **subjects)))
        foreign = dict(cizi=dict(rezidence="DE", forma="GmbH", role="matka", platby=dict(p=dict(
            protistrana="a", skutecnyPrijemce="cizi", statZdroje="CZ", mena="CZK", kurz=1, castka=1, srazka=0, den="2026-03-20"))))
        check(self, "CzTax/Linked.lean", {
            "udaje.a: zahraniční výplata přesahuje zbývající starší zisk": plan(ja={}, a=FIRM, **foreign),
            "$.druh: očekávám propojeny": plan(root=dict(druh="plan"), ja={}),
            "$.varianty: očekávám seznam": plan(root=dict(varianty={}), ja={}),
            "$.varianty: chybí zadání": plan(root=dict(varianty=[]), ja={}),
            "$.varianty[1].nazev: opakovaný název": plan(root=rows(dict(nazev="A", udaje={})), **people),
            "$.varianty[0].udaje: chybí vstup": plan(root=dict(varianty=[dict(nazev="A")]), ja={}),
            "$.varianty: výklady v plánu podporují jednoho investora": plan(ja=investor, ona=investor),
            "$.pruzkum: neznámý průzkum": asked({}, pruzkum="Q"),
            "$.varianty: porovnání vyžaduje u jedné osoby dvě skupiny ostatni.skupinyDerivatu": view(ja={}),
            "$.pruzkum: zvolte jako subjekt investora s výkladem": view(ja=investor | dict(zamestnani=1), ona={}, root=dict(
                pruzkumy=[survey | dict(subjekt="ona")], pruzkum="P")),
            "$.varianty: a musí být osoba": view(ja={}, a=FIRM | credit),
            "$.varianty[1].udaje.ja: chybí investor": view(dict(nazev="B", udaje={}), ja=investor),
            "$.varianty[1].udaje.ja.ostatni.skupinyDerivatu: k porovnání potřebujete dvě skupiny": view(
                dict(nazev="B", udaje=dict(ja={})), ja=investor),
            "$.pruzkum: cílový subjekt nemá výpočet": asked(dict(subjekt="dite"), pruzkum="P"),
        }, rejected, unreachable={
            # ID plateb jsou v ramci firmy ruzna a zahranicni prijemce v domacich prevodech nevystupuje.
            "…: opakovaný převod",
            # Zaklad, kandidaty i firmy pruzkum overi pri cteni a kazda osoba s vypoctem ma doklad.
            "$.pruzkum: chybí základ", "$.pruzkum: chybí …", "$.pruzkum: chybí výplata firmy …", "$.pruzkum: chybí výsledek základu",
            "Chybí doklady osob",
        })
        alone = lambda year=2026, root={}, **me: [("--views", dict(vstup=dict(rok=year, varianty=[me]) | root))]
        check(self, "CzTax/Views.lean", {
            "$.varianty musí obsahovat alespoň jednu variantu": alone(2028, FORECAST | dict(varianty=[])),
            "$.varianty: pro porovnání derivátů potvrďte celé Kč u zápočtu. Různé otázky nelze porovnávat současně": alone(
                **investor, **credit),
            "$.varianty: výklady v plánu podporují jednoho investora": view(ja=credit, ona=credit),
            "Zápočet pro rok 2028 zatím nepodporujeme.": alone(2028, FORECAST, **credit),
            "Kontrakty pro rok 2028 zatím nepodporujeme.": alone(2028, FORECAST, broker=CONTRACTS | dict(kontrakty=dict(
                a=OPENING | dated("2028-01-05"), b=CLOSING | dated("2028-01-06")))),
            "Dílčí přehled zobrazí příkaz kontrakty.": alone(broker=CONTRACTS | dict(kontrakty=dict(a=OPENING))),
        }, rejected, unreachable={
            # Vyklad uvadi stejne roky, jake jeho kontrola pocita. Investora vyzaduje uz priprava planu.
            "Nepodporovaný rok.", "Chybí investor se skupinami.",
        })

    def test_linked_funds_and_vat(self):
        """Plneni sverenskych fondu a doklady DPH mezi subjekty planu."""
        asset = dict(vyclenil="ona", zustatek=1000)
        grant = dict(den="2026-05-01", prijemce="ja", castka=100)
        fund = dict(zakladatel="ona", spravci=["ona", "teta"], jednajiSpolecne=True, obmysleni=["ja"], ziskKPlneni=0)
        trust = lambda *grants, assets=dict(v=asset), **fields: plan(ja={}, ona={}, teta={}, fond=edit(fund | dict(
            majetek=assets, plneni={f"p{i}": edit(grant, **x) for i, x in enumerate(grants)}), **fields))
        held = lambda **fields: trust(assets=dict(v=edit(asset, **fields)))
        dated_asset = lambda day, **fields: asset | dict(zpusob="zaZivota", nabytoDne=day) | fields
        check(self, "CzTax/Linked/Trusts.lean", {
            "fond.majetek.v.vyclenil: neznámá osoba": held(vyclenil="soused"),
            "fond.majetek.v.zpusob: neznámé nabytí": held(zpusob="darem"),
            "fond.majetek.v: doložte zpusob a nabytoDne": held(zpusob="proPripadSmrti") + trust(assets=dict(v=asset, w=asset)),
            "fond.majetek.v: majetek z budoucího roku": held(nabytoDne="2027-01-01"),
            "fond.majetek.v.vztah: obmyšlený a doložený vztah podle § 10 odst. 3 písm. c)": held(vztah=dict(ona="pribuzny"))
                + held(vztah=dict(ja="soused")),
            "fond.platnost.obmysleni.ja: neplatné období role": trust({}, platnost=dict(
                obmysleni=dict(ja={"od": "2026-02-01", "do": "2026-01-01"}))),
            "fond.plneni.p0.cerpani.v: nestačí zůstatek fondu": trust(dict(castka=1001)),
            "fond.plneni.p0: zdroj dosud nebyl nabyt": trust({}, assets=dict(v=dated_asset("2026-06-01"))),
            "fond.plneni.p0.cerpani: rozpis zdrojů musí pokrýt 100 Kč po vyčerpání zisku": trust(dict(cerpani=dict(v=99))),
            "fond.zakladatel: neznámá osoba": trust(zakladatel="soused"),
            "fond.plneni.p0.den je povinný": trust(dict(den=...)),
            "fond.spravci: ověřte nezávislého správce a společné jednání podle § 1454": trust(jednajiSpolecne=False) + trust(spravci=[])
                + trust({}, platnost=dict(spravci=dict(ona={"do": "2026-01-01"}, teta={"do": "2026-01-01"}))),
            "fond.plneni.p1.poradi: pořadí více plnění v jeden den není určeno": trust({}, {}) + trust(dict(poradi=1), dict(poradi=1)),
            "fond.plneni.p0.prijemce: příjemce není obmyšlený k datu plnění": trust(dict(prijemce="teta")),
        }, rejected)
        sale = SALE | dict(id="x", platby=[dict(datum="2026-03-10", castka=1210)])
        buy = BUY | dict(id="x", zaplaceno="2026-03-10")
        ledger = lambda **fields: dict(dph=edit(dict(platceOd="2020-01-01", zahrnuto=True), **fields))
        firm = lambda **fields: plan(ja={}, a=FIRM | ledger(**fields))
        traded = lambda sold={}, bought={}, seller={}, buyer={}: plan(
            ja={}, a=FIRM | ledger(**dict(vazby=dict(x="b"), prodeje=[edit(sale, **sold)]) | seller),
            b=FIRM | ledger(**dict(vazby=dict(x="a"), nakupy=[edit(buy, **bought)]) | buyer))
        transferred = dict(preneseni="stavebniPrace", odberatelPlatce=True, ekonomickaCinnost=True,
                           platby=[dict(datum="2026-03-10", castka=1000)])
        lost = dict(platby=..., splatnost="2026-03-20", nedobytnost=[dict(duvod="insolvence", datum="2026-12-10", doruceno="2026-12-10")])
        check(self, "CzTax/Linked/Vat.lean", {
            "a.dph.vazby.x: chybí evidence protistrany b": firm(prodeje=[sale], vazby=dict(x="b")),
            "a.dph.vazby.x: chybí vzájemný odkaz stejného dokladu": traded(buyer=dict(vazby=...)) + firm(prodeje=[sale], vazby=dict(x="a")),
            "b.dph.vazby.x: chybí prodej nebo nákup": traded(dict(id="y")) + traded(bought=dict(id="y")),
            "b.dph.vazby.x: chybí nákup protistrany": traded(buyer=dict(prodeje=[sale], nakupy=...)),
            "a.dph.vazby.x: službu od dodavatele neusazeného v tuzemsku nelze propojit s tuzemským prodejem": traded(
                buyer=dict(nakupy=[SERVICE | dict(id="x")])),
            "a.dph.vazby.x: prodej zahraničnímu odběrateli nelze propojit s tuzemským nákupem": traded(
                seller=dict(prodeje=[EXPORT | dict(id="x")])),
            "a.dph.vazby.x: druh plnění a podklady o režimu přenesení musí vést u obou stran ke stejnému výsledku": traded(transferred),
            "a.dph.vazby.x: datum plnění, sazba, základ a daň musí souhlasit": [job for changed in (
                dict(datum="2026-03-09"), dict(sazba=12, dan=120), dict(zaklad=1001), dict(dan=209)) for job in traded(bought=changed)],
            "a.dph.vazby.x: číslo dokladu musí u obou stran souhlasit": traded(dict(cisloDokladu="F1"), dict(cisloDokladu="F2")),
            "a.dph.vazby.x: doložte stejnou jedinou plnou úhradu na obou stranách": traded(dict(platby=...))
                + traded(bought=dict(zaplaceno="2026-03-11")) + traded(dict(platby=[dict(datum="2026-03-10", castka=605)] * 2)),
            "a.dph.vazby.x: opravu daně z nezaplaceného prodeje mezi propojenými doklady nepočítáme": traded(
                lost | dict(dic="CZ12345678"), dict(zaplaceno=...)),
            "a.dph: potvrzená nula nemůže obsahovat doklady nebo platby": firm(potvrzenaNula=True, prodeje=[]),
            "a.dph: doložte evidenci DPH nebo potvrzenaNula": firm(),
            "a.dph.vazby.x: uveďte ID protistrany": firm(prodeje=[], vazby=dict(x=1)),
            "ja.dph: pro přenos doložte osvc.zivnost": plan(ja=ledger(prodeje=[sale], zahrnuto=False)),
        }, rejected)


if __name__ == "__main__":
    unittest.main()
