#!/usr/bin/env python3
"""Prepocet podanych priznani nad hodnotami z EPO a nad syntetickymi priznanimi."""

from concurrent.futures import ThreadPoolExecutor
import copy
from decimal import Decimal
import io
import json
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from fixtures import ROOT
from fixtures.console import TerminalCase
from fixtures.epo import archived_row, confirm, sign
from fixtures.markdown import blocks

from cli_diagnostics import failure
from epo_fields import project
from epo_inputs import Inputs
from epo_recalculation import anonymize, execute, recalculate
from epo_transfer import element, export
from epo_xml import FORMS_BY_YEAR, new, read
from model_cli import run_model
from private_files import OutsideError
from progress import silent

# Prilohy 3 a 4 mapa radku nezna. Hodnoty z EPO zapiseme podle popisu struktury.
ANNEXES = {"L": {"321": "kc_prijzap", "322": "kc_vydzap", "323": "da_zahr", "326": "da_uznzap"},
           "W": {"328": "uhrn_uzndan", "330": "da_zazahr"},
           "Z": {"401": "kc_prij48", "401a": "kc_prij48", "406": "kc_zd48", "409": "kc_uhrndzd", "411": "kc_uh415",
                 "412": "kc_zahr415", "414": "da_samzakl4",
                 "410 (2021)": "kc_uh415", "411 (2021)": "kc_zahr415", "413 (2021)": "da_samzakl4"}}
SAVINGS = ("kc_op15_12", "kc_op15_13", "kc_op15_inpr", "kc_op15_pece")
FULL_YEAR = {
    "zamestnani": 1734567, "kapital": {"ostatni": 45678}, "najem": {"prijmy": 123456, "vydaje": "pausal"},
    "osvc": {"vydaje": "pausal", "zivnost": 234567, "jine": 34567}, "ostatni": {"cpBezTestu": 56789},
    "odpocty": {"dary": 12345, "urokyStare": 45678, "urokyStareMesicu": 7},
    "osobni": {"deti": [{"poradi": 1}, {"poradi": 2, "mesice": [4, 5, 6]}, {"poradi": 3}, {"poradi": 4, "ztpp": True}],
               "invalidita": "3", "mesiceInvalidity": [1, 2, 3, 4], "ztpp": True},
    "platbyDane": {"srazeneZalohy": 98765, "ostatniDanoveZalohy": 4321}}


def solved(year, variant):
    data = run_model({"rok": year, "varianty": [variant]}, "--epo", parse_float=Decimal)
    result, = data["vysledky"]
    return data["vstup"]["varianty"][0], result


def filed(year, form=None, **variant):
    """Vyplnene priznani. Prepocet dostane jen XML, ne zadani, ze ktereho radky vznikly."""
    data, result = solved(year, {"platbyDane": {"srazeneZalohy": 0}, **variant})
    xml, _ = export(project(form, year, data, result, {}), None, "451", ["62010"] * len(result["cinnosti"]))
    return ET.fromstring(xml.split("?>", 1)[1])[0]


def fill(form, **sentences):
    """Zmeni pole podle kodu vety. None pole odstrani."""
    for code, values in sentences.items():
        item = form.find("Veta" + code)
        item = ET.SubElement(form, "Veta" + code) if item is None else item
        for attr, value in values.items():
            item.set(attr, str(value))
            if value is None:
                del item.attrib[attr]
    return form


def recorded(form, case):
    """Priznani jen z hodnot, ktere pro priklad ukazalo EPO. Z modelu bereme pouze mapu radku."""
    year, values = case["obdobi"], case["hodnoty"]
    data, result = solved(year, case["varianta"])
    root = new(form, year)
    for field in project(form, year, data, result, {}).fields:
        # Starsi zaznamy nemaji samostatny udaj pro volbu vydaju procentem.
        default = field.expected if isinstance(field.expected, str) else None
        shown = values.get(archived_row(field), default)
        if shown is not None and (shown or field.active):
            element(root, field, create=True).set(field.attr, str(shown))
    rows = dict(ANNEXES)
    if year >= 2024:
        rows["S"] = dict(zip(("48", "49", "50", "51") if form == "DPFDP7" else ("27", "28", "29", "30"), SAVINGS))
    for code, names in rows.items():
        if known := {attr: values[row] for row, attr in names.items() if row in values}:
            fill(root, **{code: known})
    return root


class RecalculationTests(TerminalCase):
    def check(self, form, result="sedi", rows=(), limits=()):
        """Vysledek, cisla neshodnych radku a cast kazdeho omezeni."""
        data = recalculate(form)
        self.assertEqual((data["vysledek"], [row["radek"] for row in data["radky"]]), (result, list(rows)), data)
        self.assertEqual(len(data["omezeni"]), len(limits), data["omezeni"])
        for text, part in zip(data["omezeni"], limits):
            self.assertIn(part, text)

    def save(self, form, name="priznani.xml"):
        root = ET.Element("Pisemnost", nazevSW="SYNTHETIC")
        root.append(form)
        path = self.root / name
        path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True))
        return path

    def test_records(self):
        cases = [(path.stem.split("-")[0].upper(), case) for path in sorted((ROOT / "validation/formulare").glob("dpf*.json"))
                 for case in json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)["priklady"]]

        def verify(job):
            form = recorded(*job)
            result = recalculate(form, detail=True)
            self.assertEqual(recalculate(ET.fromstring(anonymize(form))[0], detail=True), result, job[1]["nazev"])
            return result

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(verify, cases))
        matches = annexes = over = 0
        for (form, case), result in zip(cases, results):
            with self.subTest(form=form, case=case["nazev"]):
                # Radky, ktere zaznam z EPO neuvadi, zustaly v priznani prazdne.
                wrong = [row["radek"] for row in result["radky"] if row["stav"] not in ("neovereno", "shoda")]
                gift = "46" if form.startswith("DPFDP") else "25"
                if case["zadano"].get(gift) in (90043, 100000):
                    # EPO prijme i dar nad zakonnym stropem. Model ho zkrati a rozdil zacne prave na jeho radku.
                    self.assertEqual(wrong[0], gift)
                    over += 1
                else:
                    self.assertEqual((wrong, result["omezeni"]), ([], []))
                matches += result["souhlasi"]
                annexes += bool({"326", "406"} & set(case["hodnoty"]))
        self.assertGreaterEqual(matches, 1300)
        self.assertGreaterEqual(annexes, 18)
        self.assertEqual(over, 5)

    def test_every_row(self):
        # Chyba o korunu v kteremkoli dopoctenem radku musi byt videt prave na nem.
        short = {key: FULL_YEAR[key] for key in ("zamestnani", "odpocty", "osobni", "platbyDane")}
        short["platbyDane"] = {"srazeneZalohy": 98765}
        for year in (2020, 2023, 2026):
            for form, variant in zip(FORMS_BY_YEAR[year], (FULL_YEAR, short)):
                with self.subTest(year=year, form=form):
                    root = filed(year, form, **variant)
                    self.check(root)
                    self.assertEqual(recalculate(ET.fromstring(anonymize(root))[0], detail=True), recalculate(root, detail=True))
                    data, result = solved(year, variant)
                    inputs = Inputs(root)
                    fields = [f for f in project(form, year, data, result, {}).fields
                              if f.expected and not {f.tag, f"{f.tag}.{f.attr}"} & (inputs.copied | inputs.skipped)]
                    self.assertGreaterEqual(len(fields), 12)

                    def change(field):
                        changed = copy.deepcopy(root)
                        element(changed, field, create=True).set(field.attr, str(Decimal(field.expected) + 1))
                        return recalculate(changed)

                    with ThreadPoolExecutor(4) as pool:
                        for field, result in zip(fields, pool.map(change, fields)):
                            self.assertEqual((result["vysledek"], [row["xml"] for row in result["radky"]]), ("nesedi", [field.xml]))

    def test_limited_inputs(self):
        # Zadany udaj sam se sebou neporovnavame. Ukazeme ho, kdyz ho vypocet podle zakona zkrati.
        for year, sentences, row in [(2025, {"S": {"kc_op15_8": 500000}}, "46"), (2023, {"S": {"kc_op15_12": 50000}}, "48"),
                                     (2023, {"D": {"kc_op15_1a": 40000}}, "64"), (2025, {"O": {"kc_ztrata2": 5000}}, "44"),
                                     (2023, {"D": {"m_vyzmanzl": 13}}, "65a")]:
            with self.subTest(row=row):
                result = recalculate(fill(filed(year, zamestnani=600000), **sentences))
                self.assertEqual((result["vysledek"], result["radky"][0]["radek"]), ("nesedi", row))

    def test_business(self):
        salary = {"zamestnani": 600000, "osobni": {"deti": [{"poradi": 1}]}}
        actual = {"vydaje": "skutecne", "zivnost": 500000, "skutecneVydaje": 320000}
        flat = {"vyd7proc": "A", "pr_sazba": 60, "pr_prij7": 500000, "kc_vyd7": 300000, "kc_hosp_rozd": 200000}
        # Rozdeleni na spolupracujici osobu, neznama sazba a snizeni zakladu pri vydajich procentem.
        for changes, reason in [({**flat, "kc_pod_so": 50000, "kc_vyd_so": 30000}, "spolupracující"),
                                ({**flat, "pr_sazba": 50}, "sazba"), ({**flat, "pr_prij7": None}, "sazba"),
                                ({**flat, "kc_uhsniz": 20000}, "ř. 106")]:
            with self.subTest(reason=reason):
                self.check(fill(filed(2025, **salary, osvc=actual), T=changes), "neuplne", limits=[reason])
        # Neshoda mezi oddilem B a ř. 101 je chyba priznani.
        root = filed(2025, **salary, osvc={"vydaje": "pausal", "zivnost": 500000})
        self.check(fill(root, T={"kc_prij7": 500001}), "nesedi", ["101"])
        for change in ({"pohledavky": 7000}, {"pohledavky": 7000, "dluhy": 9000}):
            self.check(filed(2025, **salary, osvc={**actual, "prechod": change}))
        # Ucetnictvi ma misto ř. 101 a 102 jen vysledek hospodareni. Na bonus se pri ztrate dosahne diky obratu.
        for cost in (320000, 520000):
            root = filed(2025, osvc={**actual, "skutecneVydaje": cost}, osobni=salary["osobni"])
            self.check(root)
            self.check(fill(root, T={"kc_prij7": None, "kc_vyd7": None, "kc_cisobr": 500000}))

    def test_shared_rate(self):
        # EPO zaokrouhli vydaje kazde cinnosti zvlast, model je pocita ze souctu.
        for first, second, rows in [(300000, 200000, []), (100001, 100001, ["102", "104", "113", "37", "41", "42", "45", "55"])]:
            root = filed(2025, osvc={"vydaje": "pausal", "zivnost": first + second})
            fill(root, T={"pr_prij7": first})
            ET.SubElement(root, "Vetac", prijmy7=str(second), sazba_dal="60", vydaje7="0")
            if rows:
                fill(root, T={"kc_vyd7": 120002, "kc_hosp_rozd": 80000, "kc_zd7p": 80000}, S={"kc_zdsniz": 80000},
                     O={"kc_zd7": 80000, "kc_uhrn": 80000, "kc_zakldan23": 80000, "kc_zakldan": 80000})
            self.check(root, "neuplne" if rows else "sedi", rows, ["se stejnou sazbou"] if rows else ())

    def test_salary_and_rent(self):
        # Ř. 33 snizuje prijem o dan zaplacenou v zahranici.
        self.check(fill(filed(2025, zamestnani=560000), O={"kc_prij6": 600000, "kc_dan_zah": 40000}))
        actual = {"prijmy": 200000, "vydaje": "skutecne", "skutecneVydaje": 80000}
        self.check(filed(2025, najem=actual))
        self.check(filed(2025, najem={**actual, "skutecneVydaje": 230000}))
        self.check(fill(filed(2025, najem=actual), V={"kc_prij9": None, "kc_vyd9": None}))
        self.check(fill(filed(2025, najem=actual), V={"kc_vyd9": 90000, "kc_rozdil9": 110000, "kc_zvysukon9": 10000}),
                   "neuplne", limits=["ř. 204 a 205"])

    def test_foreign_tax(self):
        capital = {"zamestnani": 600000, "kapital": {"ostatni": 200000}, "ostatni": {"cpBezTestu": 100000}}
        credits = [{"stat": "DE", "prijem": 150000, "dan": 15000, "sazbaSmlouvy": 15},
                   {"stat": "US", "prijem": 120000, "dan": 9000, "sazbaSmlouvy": 15, "prijem10": 70000, "dan10": 1000}]
        separate = {"stat": "US", "zaklad": "samostatny", "prijem": 80000, "dan": 8000, "sazbaSmlouvy": 15}
        for year in (2020, 2023, 2025):
            root = filed(year, **capital, zapocetZahranicniDane=credits)
            for income, cost, tax in [(150000, 0, 15000), (125000, 5000, 9000)]:
                ET.SubElement(root, "VetaL", kod_statu="XX", kc_prijzap=str(income), kc_vydzap=str(cost), da_zahr=str(tax))
            self.check(root)
            # Vyssi dan v priloze zmeni zapocet a s nim ř. 60.
            root.find("VetaL").set("da_zahr", "16000")
            self.assertEqual(recalculate(root)["radky"][0]["radek"], "60")
        root = filed(2025, **capital, samostatnyZaklad={"zahranicniDividendy": 80000}, zapocetZahranicniDane=[separate])
        fill(root, Z={"kc_zd48": 60000, "kc_zd410h": 15000, "kc_zd410f": 5000, "kc_uh415": 80000, "kc_zahr415": 8000})
        self.check(root)
        self.assertEqual(recalculate(fill(root, Z={"kc_zahr415": 7000}))["radky"][0]["radek"], "74a")
        # Zahranicni prijem ze zamestnani model nezapocte, i kdyz k nemu patri dan na ř. 323.
        root = fill(filed(2025, zamestnani=600000), L={"kc_prijzap": 100000, "da_zahr": 9000})
        self.check(root, "neuplne", limits=["ze zaměstnání"])

    def test_limits(self):
        root = filed(2025, zamestnani=600000)
        # Hodnoty, ktere vypocet neovlivni, vypis neuvadi. Neznama a nepodporovana pole ano.
        self.check(fill(root, D={"kc_csprij": 1, "da_slevy": 0}, O={"kc_prij6zahr": 5}, W={"kc_vynprij_6": 600000}))
        for sentences, reason in [({"D": {"kc_sleva_exe": 1500}}, "exekuci"), ({"D": {"kc_novypoplatek": 1500}}, "VetaD.kc_novypoplatek")]:
            self.check(fill(copy.deepcopy(root), **sentences), "neuplne", limits=[reason])
        # Vyneti pripomeneme, az kdyz kvuli nemu neco nesedi.
        fill(root, W={"kc_vynprij_6": 0})
        self.check(root)
        self.check(fill(root, D={"da_celod13": 0}), "neuplne", ["60"], ["Vynětí"])
        # Dan do 200 Kc se podle § 38b nepredepise, formular ji ale na ř. 91 ukaze.
        self.check(fill(filed(2025, zamestnani=206900), D={"kc_zbyvpred": 195}), "neuplne", limits=["§ 38b"])
        self.check(new("DPFDP7", 2025), "neuplne", ["64", "70"])

    def test_personal(self):
        # Ve vsech mesicich ctyri deti ve tretim a dalsim poradi, u jednoho se poradi behem roku zmenilo.
        children = [{"poradi": 1, "mesice": [1, 2, 3]}, {"poradi": 2}, *({"poradi": order} for order in (3, 4, 5, 6))]
        self.check(filed(2025, zamestnani=900000, osobni={"deti": children}))
        root = filed(2025, zamestnani=900000, osobni={"deti": [{"poradi": 1}]})
        # Stejne poradi dvakrat za tyz mesic zakon neumoznuje.
        ET.SubElement(root, "VetaA", vyzdite_pocmes="6")
        self.check(fill(root, D={"m_deti": 18}), "nesedi", ["Děti"])
        for year, form in ((2023, "DPFZC1"), (2025, "DPFZC2")):
            root = filed(year, form, zamestnani=600000, platbyDane={"srazeneZalohy": 50000})
            balance = int(root.find("VetaD").get("kc_zbyvpred"))
            # Ve zkracenem priznani snizi doplatek i srazkova dan z dohod.
            self.check(fill(root, D={"kc_sraz_6_4": 700, "kc_sraz_rezehp": 300, "kc_zbyvpred": balance - 1000}))
        family = {"manzel": True, "manzelZtpp": True, "mesiceManzela": [1, 2], "student": True, "skolkovne": [15000, 16000]}
        self.check(filed(2022, zamestnani=900000, osobni=family))
        root = filed(2025, zamestnani=900000, osobni={"invalidita": "3", "mesiceInvalidity": [1, 2]})
        self.assertIn("stupně invalidity", recalculate(fill(root, D={"m_cinvduch": 3}))["omezeni"][0])

    def test_private_values(self):
        # Dve priznani s ruznymi castkami a jmeny, ale stejnou vadou, maji bez --detail tentyz vypis.
        outputs = set()
        for salary, name in ((612345, "NOVAKOVA"), (734567, "DVORAK")):
            root = filed(2025, zamestnani=salary, platbyDane={"srazeneZalohy": salary // 10})
            header = root.find("VetaD")
            fill(root, D={"da_slevy35ba": int(header.get("da_slevy35ba")) + 5}, P={"prijmeni": name, "rod_c": "0000000000"})
            path = self.save(root, name + ".xml")
            plain, data = (self.report(path, *options) for options in ((), ("--json",)))
            outputs.add((plain, data))
            self.assertIn("do 10 Kč", plain)
            detail = self.report(path, "--detail")
            self.assertIn(f"{salary:,}".replace(",", " "), detail)
            self.assertIn("Rozdíl = přiznání − Alenka", detail)
            self.assertIn("+5", detail)
            row, = [row for row in json.loads(self.report(path, "--detail", "--json"))["priznani"][0]["radky"] if row["stav"] == "rozdil"]
            self.assertEqual((row["radek"], row["priznani"] - row["alenka"], row["rozdil"]), ("71", 5, 5))
            for output in (plain, data, detail):
                self.assertNotIn(name, output)
        self.assertEqual(len(outputs), 1)
        refused = self.save(fill(filed(2025, zamestnani=600000), O={"kc_prij6": -123456}))
        self.assertIn("Důvod ukáže --detail", self.report(refused))
        self.assertIn("nezáporné", self.report(refused, "--detail"))

    def test_anonymize(self):
        # Stejny vypocet s osobnimi udaji i bez nich musi dat po prevodu totozne XML.
        form = filed(2025, **FULL_YEAR)
        with patch("model_cli.MODEL_BIN", self.root / "neni"):
            expected = anonymize(form)
        number, secret = "0000111122", "SOUKROME"
        fill(form, P={"prijmeni": secret, "jmeno": secret, "rod_c": number, "dic": number, "zast_ic": number,
                      "email": secret, "c_telef": number, "ulice": secret, "zast_jmeno": secret},
             D={"manz_jmeno": secret, "manz_r_cislo": number, "c_ufo_cil": number},
             B={"dal_prilohy": secret}, N={"ucet": number}, S={"text_op_dal": secret}, T={"c_nace": number})
        for item in form.findall("VetaA"):
            item.attrib.update(vyzdite_jmeno=secret, vyzdite_r_cislo=number, vyzdite_d_nar="1.1.2010")
        for item in (form, *form):
            item.text = item.tail = secret
            item.set("nezname", number)
        ET.SubElement(form, "VetaG", prijmeni=secret, dic=number)
        ET.SubElement(ET.SubElement(form, "Prilohy"), "ObecnaPriloha", nazev=secret).text = secret
        document = ET.Element("Pisemnost", nazevSW=secret)
        document.append(form)
        ET.SubElement(document, "Kontrola").text = secret
        raw = ET.tostring(document, encoding="windows-1250", xml_declaration=True)
        for suffix, payload in (("xml", raw), ("p7s", sign(confirm(raw)))):
            path = self.root / f"{secret}.{suffix}"
            path.write_bytes(payload)
            output = self.cli("epo", "anonymizuj", path)
            self.assertEqual(output.encode("utf-8"), expected)
            self.assertEqual(path.read_bytes(), payload)
            self.assertNotIn(secret, output)
            self.assertNotIn(number, output)
        clean = ET.fromstring(expected)[0]
        self.assertEqual(clean.find("VetaP").attrib, {"jmeno": "Josef", "prijmeni": "Novák"})
        self.assertEqual(anonymize(clean), expected)
        self.assertEqual(recalculate(clean, detail=True), recalculate(form, detail=True))

    def test_anonymize_errors(self):
        source = self.root / "SOUKROME.xml"
        for raw in ('<SOUKROME', '<!DOCTYPE Pisemnost><Pisemnost/>',
                    '<Pisemnost><DPFDP7><VetaD rok="2025" kc_zbyvpred="SOUKROME"/></DPFDP7></Pisemnost>',
                    '<Pisemnost><DPFDP7><VetaD rok="2025" kc_SOUKROME="1"/></DPFDP7></Pisemnost>',
                    '<Pisemnost><DPFDP5><VetaD rok="2025"/></DPFDP5></Pisemnost>'):
            source.write_text(raw, encoding="utf-8")
            message = self.cli("epo", "anonymizuj", source, error=True)
            self.assertNotIn("SOUKROME", message)

    def test_recalculation_stdin(self):
        form = filed(2025, zamestnani=600000)
        source = self.save(form)
        data = self.cli("epo", "prepocitej", source, "--json", "--detail")
        for payload in (source.read_bytes(), sign(confirm(source.read_bytes())), anonymize(form)):
            result = subprocess.run([ROOT / "alenka", "epo", "prepocitej", "--ptam-se-pro-kamarada", "--json", "--detail"],
                                    input=payload, capture_output=True)
            self.assertEqual((result.returncode, result.stderr, result.stdout.decode()), (0, b"", data))
        for payload in (b"", b"SOUKROME", source.read_bytes() * 2):
            result = subprocess.run([ROOT / "alenka", "epo", "prepocitej", "--json"], input=payload, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["priznani"][0]["vysledek"], "nelze")
            self.assertNotIn(b"SOUKROME", result.stdout + result.stderr)
        with patch("epo_xml.sys.stdin", SimpleNamespace(buffer=io.BytesIO(source.read_bytes()))), patch("epo_xml.MAX_SIZE", 32):
            with self.assertRaisesRegex(ValueError, "32 MiB"):
                read(None)
        out, err = self.tty("epo", "prepocitej", answers="", status=2)
        self.assertIn("standardním vstupu", err)
        self.assertEqual(out, "")

    def check_example(self, path, output):
        # V navodech vynechavame upozorneni na soukromi a verzi nastroje na konci vypisu.
        example = output.split("\n\nVýpis neobsahuje")[0]
        examples = []
        for _, lang, body in blocks((ROOT / path).read_text(encoding="utf-8")):
            if lang == "text":
                examples.append(body)
            elif lang == "console" and body.startswith("$ "):
                examples.append(body.partition("\n")[2])
        self.assertIn(example, examples)

    def test_friend(self):
        flag = "--ptam-se-pro-kamarada"
        form = filed(2025, zamestnani=600000)
        source = self.save(form)
        self.assertNotIn("kamarádovi", self.cli("epo", "prepocitej", source))
        greeting = self.cli("epo", "prepocitej", source, flag)
        self.assertIn("Vzkažte kamarádovi", greeting)
        self.check_example("README.md", greeting)
        partial = self.save(fill(copy.deepcopy(form), D={"kc_sleva_exe": 1500}), "cast.xml")
        self.assertIn("nedokázala ověřit všechno", self.report(partial, flag))
        self.assertIn("nedokázala přepočítat", self.report(self.root / "chybi.xml", flag))
        self.assertIn("v souhrnu", self.report(flag, source, partial))
        # Chybejici radek 60 je neovereny. Vzkaz ma ukazat na skutecny rozdil na radku 91.
        wrong = self.save(fill(form, D={"da_celod13": None, "kc_zbyvpred": 12345}), "SOUKROME.xml")
        with subprocess.Popen([ROOT / "alenka", "epo", "anonymizuj", wrong], stdout=subprocess.PIPE) as first:
            result = subprocess.run([ROOT / "alenka", "epo", "prepocitej", flag], stdin=first.stdout,
                                    capture_output=True, text=True)
            self.assertEqual(first.wait(), 0)
        self.assertEqual((result.returncode, result.stderr), (1, ""))
        self.assertIn("Vzkažte kamarádovi, ať se podívá na řádek 91", result.stdout)
        self.assertEqual(result.stdout, self.report(flag, wrong))
        self.assertIn("ať se podívá na řádek 91", self.report(flag, wrong, "--detail"))

    def report(self, *args, status=1):
        """Vysledek vypiseme na vystup i pri neshode. Chybovy vystup zustane prazdny."""
        output, errors = self.tty("epo", "prepocitej", *args, "--plain", status=status)
        self.assertEqual(errors, "")
        return output

    def test_same_amounts_different_taxpayers(self):
        form = filed(2026, zamestnani=600000)
        first = self.save(fill(form, P={"prijmeni": "ALFA"}))
        second = self.save(fill(form, P={"prijmeni": "BETA"}), "druhe.xml")
        copy_path = self.root / "potvrzeni.p7s"
        copy_path.write_bytes(sign(confirm(first.read_bytes())))
        plain = self.report(first, second, copy_path, status=0)
        self.assertIn("Sedí 2 z 2 přiznání.", plain)
        data = self.report(first, second, copy_path, "--json", status=0)
        self.assertEqual([item["soubory"] for item in json.loads(data)["priznani"]], [[1, 3], [2]])
        for name in ("ALFA", "BETA"):
            self.assertNotIn(name, plain + data)

    def test_same_rows_different_forms(self):
        # Bez atributu dokument ve VetaD se druh priznani pozna jen ze znacky formulare.
        form = filed(2026, zamestnani=600000)
        valid = self.save(fill(form, D={"dokument": None}))
        form.tag = "DPFDP6"
        unsupported = self.save(form, "stare.xml")
        for paths in ((valid, unsupported), (unsupported, valid)):
            with self.subTest(paths=paths):
                data = json.loads(self.report(*paths, "--json"))
                self.assertFalse(data["ok"])
                self.assertCountEqual([(item["formular"], item["vysledek"]) for item in data["priznani"]],
                                      [("DPFDP7", "sedi"), ("DPFDP6", "nelze")])

    def test_files(self):
        salary = {"zamestnani": 600000, "platbyDane": {"srazeneZalohy": 60000}}
        source = self.save(filed(2024, **salary))
        wrong = self.save(fill(filed(2025, **salary), D={"kc_zbyvpred": 1000}), "chyba.xml")
        submitted, other, later = (self.root / name for name in ("potvrzeni.p7s", "dph.xml", "stare.xml"))
        submitted.write_bytes(sign(confirm(source.read_bytes())))
        self.check_example("doc/epo.md", self.report(source, submitted, wrong))
        other.write_text('<Pisemnost><DPHDP3><VetaD rok="2025"/></DPHDP3></Pisemnost>', encoding="utf-8")
        later.write_text('<Pisemnost><DPFDP7><VetaD rok="2023"/></DPFDP7></Pisemnost>', encoding="utf-8")
        self.assertIn("Sedí", self.report(source, submitted, status=0))
        # U vice priznani souhrn rekne, ktere soubory otevrit. Jejich nazvy ukaze az --detail.
        for path in (source, wrong):
            self.assertNotIn("Souhrn", self.report(path, status=int(path == wrong)))
        plain, detail = (self.report(source, other, wrong, *options) for options in ((), ("--detail",)))
        self.assertIn("Souhrn  Sedí 1 z 3 přiznání.\nNesedí  soubor 3\nNelze přepočítat  soubor 2\n\n", plain)
        self.assertNotIn(".xml", plain)
        self.assertIn("Nesedí  soubor 3 (chyba.xml)\nNelze přepočítat  soubor 2 (dph.xml)\n\n", detail)
        self.assertIn("\nSoubor 2 (dph.xml)\n", detail)
        data = json.loads(self.report(source, other, submitted, later, self.root / "chybi.xml", "--json"))
        self.assertFalse(data["ok"])
        self.assertEqual([(item["soubory"], item["vysledek"]) for item in data["priznani"]],
                         [([1, 3], "sedi"), ([2], "nelze"), ([4], "nelze"), ([5], "nelze")])
        self.assertIn("za rok 2023", data["priznani"][2]["duvod"])
        self.assertEqual(data["verze"], json.loads(self.cli("--version", "--json")))
        for columns in (40, 80):
            output, _ = self.tty("epo", "prepocitej", source, other, "--detail", columns=columns, status=1)
            self.fits(output, columns)
            self.assertIn("\033[1;32mSedí", output)
        # Bez sestaveneho modelu skonci cely prikaz obvyklou chybou, neoznaci za vadne priznani.
        args = SimpleNamespace(command="epo", file=[source, other], json=False, detail=False)
        with patch("model_cli.MODEL_BIN", self.root / "neni"), self.assertRaises(OutsideError) as caught:
            execute(args, None, silent)
        self.assertIn("alenka sestav", failure(args, None, caught.exception, None))


if __name__ == "__main__":
    unittest.main()
