#!/usr/bin/env python3
"""Regrese porovnani, navodu a pracovniho XML nad syntetickymi scenari."""

from decimal import Decimal
import hashlib
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

from fixtures import ROOT
from fixtures.console import PLAN, TerminalCase
from fixtures.web import HASHES, SCHEMAS

from epo_fields import FULL, SHORT, from_scenario, project
from epo_form import Form
from epo_transfer import compare, export, guide
from epo_xml import FORMS_BY_YEAR, read
from model_cli import run_model

SALARY = ROOT / "doc/vystup.md"
KNOWN = ("--varianta", "Znám sražené zálohy")
ACTUAL = ("--varianta", "Skutečnost")
XSD = "--xsd" in sys.argv


def archived_row(field):
    if field.tag == "VetaA":
        return "děti: " + field.label + ", měsíců"
    if field.row.startswith("B."):
        activity = "hlavní" if field.row == "B.1" else field.row[2:] + "."
        part = "sazba" if field.unit == "%" else "příjmy" if field.label.startswith("Příjem") else "výdaje"
        return f"{part} {activity} činnosti"
    return field.row + (" měsíců" if field.unit == "měs." else "")


def element(tag, *parts):
    """Prvek DER s urcitou delkou."""
    body = b"".join(parts)
    size = len(body)
    extra = size.to_bytes((size.bit_length() + 7) // 8, "big") if size > 127 else b""
    return bytes([tag, 0x80 + len(extra) if extra else size]) + extra + body


def streamed(tag, *parts):
    """Prvek BER s neurcitou delkou, jak ho zapisuje prubezne podepisovani."""
    return bytes([tag, 0x80]) + b"".join(parts) + b"\0\0"


def sign(content, wrap=element):
    """Synteticka obalka PKCS#7. Podpis v ni chybi, protoze ho ctecka neoveruje. Bez obsahu jde o oddeleny podpis."""
    inside = [plain := bytes.fromhex("06092a864886f70d010701")]
    if content is not None and wrap is streamed:
        parts = (element(0x04, content[i:i + 300]) for i in range(0, len(content), 300))
        inside.append(streamed(0xA0, streamed(0x24, *parts)))
    elif content is not None:
        inside.append(element(0xA0, element(0x04, content)))
    certificates = element(0xA0, element(0x30, plain))
    return wrap(0x30, bytes.fromhex("06092a864886f70d010702"), wrap(0xA0, wrap(
        0x30, element(0x02, b"\1"), element(0x31), wrap(0x30, *inside), certificates, element(0x31))))


def confirm(raw):
    """Potvrzeni podatelny podle popisu rozhrani EPO. Odeslany soubor nese cely v sestnactkovem zapisu."""
    return (f'<?xml version="1.0" encoding="UTF-8"?><Pisemnost><Data>{raw.hex().upper()}</Data><Kontrola/>'
            '<Podani Heslo="SYNTHETIC" Email="SYNTHETIC"/></Pisemnost>').encode("utf-8")


class EpoTests(TerminalCase):
    def validate(self, plan, path):
        # Site pouzije jen samostatny recept. Do site neodchazi obsah XML.
        schema = self.root / (plan.form + ".xsd")
        if not schema.exists():
            url = SCHEMAS[plan.form]
            raw = subprocess.check_output(["curl", "-q", "--fail", "--silent", "--show-error", "--max-time", "40", url])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), HASHES[url], "Zkontrolujte novou verzi XSD.")
            schema.write_bytes(raw)
        x = "{http://www.w3.org/2001/XMLSchema}"
        root = ET.parse(schema).getroot()
        for field in plan.fields:
            node = root.find(f".//{x}element[@name='{field.tag}']/{x}complexType/{x}attribute[@name='{field.attr}']")
            self.assertIsNotNone(node, field.xml)
        result = subprocess.run(["xmllint", "--noout", "--nonet", "--schema", schema, path],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def check_fields(self, data):
        # I u vice cinnosti, deti nebo dvou policek se stejnym cislem radku
        # musi mit kazda polozka prehledu prave jednu bunku v nahledu.
        _, markup = Form(data).render()
        fields = re.findall(r'data-field="(\d+)" data-xml="([^"]+)"', markup)
        self.assertCountEqual([(int(i), xml) for i, xml in fields],
                              [(i, row["xml"]) for i, row in enumerate(data["radky"])])

    def test_records(self):
        # Porovname hodnoty zobrazenych radku nezavisle na zpetnem cteni vlastniho XML.
        count = matches = 0
        covered = set()
        for path in sorted((ROOT / "validation/formulare").glob("dpf*.json")):
            form = path.stem.split("-")[0].upper()
            records = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
            for case in records["priklady"]:
                count += 1
                with self.subTest(case=case["nazev"]):
                    year, variant = case["obdobi"], case["varianta"]
                    data = run_model({"rok": year, "varianty": [variant]}, "--epo", parse_float=Decimal)
                    result, = data["vysledky"]
                    plan = project(form, year, variant, result, {})
                    self.check_fields(guide(plan))
                    self.assertEqual(len(plan.fields), len({f.key for f in plan.fields}))
                    amounts = {**case["zadano"], **case["hodnoty"]}
                    expected = case.get("odchylky", {}).get("model", {})
                    gift_rounding = bool(set(expected) & {"31", "54"})
                    seen = 0
                    for field in plan.fields:
                        row = archived_row(field)
                        if row not in amounts or field.expected is None:
                            continue
                        # U daru ma EPO jiny odpocet i navazujici soucty. Doklad uvadi
                        # model jen u nekterych radku. Ostatni odvozene radky nehadame.
                        if gift_rounding and row not in expected and row in {"25", "33", "46", "55", "57", "58", "60", "74", "77"}:
                            continue
                        self.assertEqual(field.expected, expected.get(row, amounts[row]), row)
                        seen += 1
                    self.assertGreater(seen, 3)
                    matches += seen
                    if gift_rounding:
                        with self.assertRaisesRegex(ValueError, "zaokrouhlení"):
                            export(plan, None, "451", [])
                        continue
                    codes = ["12345"] * len(result["cinnosti"])
                    xml, _ = export(plan, None, "451", codes)
                    out = self.root / "export.xml"
                    out.write_text(xml, encoding="utf-8")
                    # Nazev v podani se s nastrojem neprejmenovava.
                    self.assertIn('nazevSW="lean-cz-taxes"', xml)
                    if XSD:
                        self.validate(plan, out)
                    covered.add((year, plan.form))
                    checked = compare(plan, read(out))
                    self.check_fields(checked)
                    self.assertEqual(checked["omezeni"], plan.gaps)
                    self.assertEqual(checked["ok"], not plan.gaps)
                    self.assertFalse(checked["pocty"]["rozdil"])
        self.assertGreaterEqual(count, 59)
        self.assertGreaterEqual(matches, 1200)
        self.assertEqual(covered, {(year, form) for year, forms in FORMS_BY_YEAR.items() for form in forms})

    def mismatch(self, scenario, xml, *params):
        proc = subprocess.run([ROOT / "alenka", "epo", "over", scenario, xml, *params, "--json"],
                              cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual((proc.returncode, proc.stderr), (1, ""))
        result = json.loads(proc.stdout)
        self.assertFalse(result["ok"])
        return result

    def test_2020_roundtrip(self):
        scenario = self.write("""rok 2020
varianta Mzda
zamestnani = 2100000
povinnePojistne = 603676
platbyDane.srazeneZalohy = 250000""")
        for form, version, options in [("DPFDP5", "06.03.02", ()), ("DPFZC1", "03.02.03", ("--formular", "DPFZC1"))]:
            path = self.root / (form + ".xml")
            self.cli("epo", "export", scenario, *options, "--vystup", path)
            xml = read(path)
            self.assertEqual((xml.tag, xml.get("verzePis")), (form, version))
            self.assertEqual(xml.find("VetaO").get("kc_poj6"), "603676")
            self.assertEqual(Decimal(xml.find("VetaD").get("kc_solidzvys")), Decimal("29954.40"))
            self.assertEqual(xml.find("VetaD").get("da_celod13"), "435495")
            self.assertTrue(json.loads(self.cli("epo", "over", scenario, path, "--json"))["ok"])

    def test_2023_roundtrip(self):
        scenario = self.write("""rok 2023
varianta Studium
zamestnani = 2100000
odpocty.penze = 25000
odpocty.zivotniPojisteni = 15000
osobni.student = ano
osobni.mesiceStudia = [1, 2, 3, 4, 5, 6]
osobni.skolkovne = [18000]
platbyDane.srazeneZalohy = 250000""")
        for form, version, options in [("DPFDP6", "03.01.01", ()), ("DPFZC1", "03.02.03", ("--formular", "DPFZC1"))]:
            path = self.root / (form + ".xml")
            self.cli("epo", "export", scenario, *options, "--vystup", path)
            xml = read(path)
            self.assertEqual((xml.tag, xml.get("verzePis")), (form, version))
            self.assertEqual(xml.find("VetaD").get("kc_stud"), "2010")
            self.assertEqual(xml.find("VetaD").get("kc_dite_ms"), "17300")
            self.assertEqual(xml.find("VetaS").get("kc_op15_12"), "24000")
            self.assertTrue(json.loads(self.cli("epo", "over", scenario, path, "--json"))["ok"])
        self.assertIn("DPFDP6", self.cli("epo", "navod", scenario, "--formular", FULL, error=True))

    def test_2024_roundtrip(self):
        scenario = self.write("rok 2024\nvarianta Mzda\nzamestnani = 1800000\nodpocty.dary = 20000\nplatbyDane.srazeneZalohy = 250000")
        for form in (FULL, SHORT):
            with self.subTest(form=form):
                path = self.root / (form + ".xml")
                self.cli("epo", "export", scenario, "--formular", form, "--vystup", path)
                header = ET.parse(path).find(form + "/VetaD")
                self.assertEqual((header.get("rok"), header.get("kc_zbyvpred")), ("2024", "1936"))
                checked = json.loads(self.cli("epo", "over", scenario, path, "--json"))
                self.assertTrue(checked["ok"])

    def test_roundtrip(self):
        for form, row, end in [(FULL, "84", "91"), (SHORT, "52", "55")]:
            with self.subTest(form=form):
                path = self.root / (form + ".xml")
                result = self.cli("epo", "export", SALARY, *KNOWN, "--formular", form, "--vystup", path, "--json")
                self.assertIn("--fu", result)
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                ok = json.loads(self.cli("epo", "over", SALARY, path, *KNOWN, "--json"))
                self.assertTrue(ok["ok"])
                self.assertEqual(ok["formular"], form)
                tree = ET.parse(path)
                header = tree.find(form + "/VetaD")
                self.assertEqual(header.get("kc_zbyvpred"), "-840")
                header.set("kc_zalzavc", "59000")
                header.set("kc_zbyvpred", "160")
                tree.write(path, encoding="utf-8")
                result = self.mismatch(SALARY, path, *KNOWN)
                terminal, _ = self.tty("epo", "over", SALARY, path, *KNOWN, status=1)
                self.assertIn("\033[1;31mRozdíl", terminal)
                self.fits(terminal, 80)
                issues = [r for r in result["radky"] if r["stav"] == "rozdil"]
                self.assertEqual([(r["radek"], r["rozdil"]) for r in issues], [(row, -1000), (end, 1000)])
                self.assertIn("vystup.md:", issues[0]["puvod"])
                self.assertIn("ř. " + row, issues[1]["duvod"])
                unknown = self.mismatch(SALARY, path, "--varianta", "Jen mzda")
                self.assertGreaterEqual(unknown["pocty"]["neovereno"], 2)
                del header.attrib["kc_zbyvpred"]
                tree.write(path, encoding="utf-8")
                missing = self.mismatch(SALARY, path, *KNOWN)
                self.assertEqual(missing["pocty"]["neovereno"], 1)

    def test_base(self):
        base, out = self.root / "start.xml", self.root / "end.xml"
        self.cli("epo", "export", PLAN, *ACTUAL, "--fu", "451", "--nace", "12345", "--vystup", base)
        tree = ET.parse(base)
        form = tree.find(FULL)
        form.find("VetaD").set("kc_zbyvpred", "1")
        form.find("VetaA").set("vyzdite_jmeno", "SYNTHETIC")
        ET.SubElement(form, "VetaP", prijmeni="SYNTHETIC")
        ET.SubElement(form, "VetaN", zvp_pbu="SYNTHETIC")
        ET.SubElement(ET.SubElement(form, "Prilohy"), "ObecnaPriloha", cislo="1").text = "U1lOVEhFVElD"
        ET.SubElement(tree.getroot(), "Kontrola", kod="X")
        tree.write(base, encoding="utf-8")
        original = base.read_bytes()
        args = ("epo", "export", PLAN, *ACTUAL, "--zaklad", base, "--json")
        self.assertIn("existuje", self.cli(*args, "--vystup", base, error=True))
        self.assertIn("liší", self.cli(*args, "--fu", "452", "--vystup", out, error=True))
        self.assertFalse(out.exists())
        exported = self.cli(*args, "--vystup", out)
        self.assertNotIn("SYNTHETIC", exported)
        self.assertEqual(json.loads(exported)["zapsano"], 1)
        self.assertEqual(original, base.read_bytes())
        self.assertIsNone(ET.parse(out).find("Kontrola"))
        corrected = read(out)
        self.assertEqual(corrected.find("VetaD").get("kc_zbyvpred"), "5583")
        self.assertEqual(corrected.find("VetaD").get("c_ufo_cil"), "451")
        self.assertEqual(corrected.find("VetaA").get("vyzdite_jmeno"), "SYNTHETIC")
        self.assertEqual(corrected.find("VetaP").get("prijmeni"), "SYNTHETIC")
        self.assertEqual(corrected.find("VetaN").get("zvp_pbu"), "SYNTHETIC")
        self.assertEqual(corrected.findtext("Prilohy/ObecnaPriloha"), "U1lOVEhFVElD")
        for flag in ["--html", "--json", "--plain"]:
            checked = self.cli("epo", "over", PLAN, out, *ACTUAL, flag)
            self.assertNotIn("SYNTHETIC", checked)
            self.assertNotIn("U1lOVEhFVElD", checked)

    def test_decimal_and_encoding(self):
        plan = self.write('rok 2026\nvarianta "Mzda"\nzamestnani = 2500000\nplatbyDane.srazeneZalohy = 300000')
        path = self.root / "mzda.xml"
        for form, row, rounded in [(FULL, "57", "60"), (SHORT, "33", "34")]:
            original = self.root / (form + ".xml")
            self.cli("epo", "export", plan, "--formular", form, "--vystup", original)
            xml = original.read_text(encoding="utf-8").replace("<VetaO", '<VetaP prijmeni="TEST čř"/><VetaO')
            for encoding in ("utf-8", "windows-1250", "iso-8859-2"):
                path.write_bytes(xml.replace("utf-8", encoding).encode(encoding))
                self.assertEqual(read(path).find("VetaP").get("prijmeni"), "TEST čř")
                checked = self.cli("epo", "over", plan, path, "--json")
                self.assertNotIn("TEST", checked)
                values = {r["radek"]: r["epo"] for r in json.loads(checked, parse_float=Decimal)["radky"]}
                self.assertEqual(values[row], Decimal("433975.04"))
                self.assertEqual(values[rounded], 433976)
            # Popis rozhrani predepisuje tecku, podana priznani ale maji i desetinnou carku.
            commas = xml.replace("433975.04", "433975,04").replace("<VetaS", '<VetaS kc_op34_4="0,00"')
            path.write_text(commas, encoding="utf-8")
            self.assertEqual(self.cli("epo", "over", plan, path, "--json"), checked)
            filled = self.cli("epo", "export", plan, "--formular", form, "--zaklad", path, "--json",
                              "--vystup", self.root / (form + "-kopie.xml"))
            self.assertEqual(json.loads(filled)["zapsano"], 0)

    def test_bad_input(self):
        path = self.root / "bad.xml"
        for xml, reason in [
                ("<Pisemnost>", "Nelze načíst"),
                ('<!DOCTYPE Pisemnost [<!ENTITY x "SYNTHETIC">]><Pisemnost>&x;</Pisemnost>', "DTD"),
                ("<Pisemnost><DPPD10/></Pisemnost>", "DPFDP7"),
                ('<Pisemnost><DPFDP7 verzePis="00"><VetaD rok="2026"/></DPFDP7></Pisemnost>', "verze"),
                ('<Pisemnost><DPFDP7><VetaD rok="2025"/></DPFDP7></Pisemnost>', "Nesouhlasí rok"),
                ('<Pisemnost><DPFDP7><VetaD rok="2026"/><VetaD rok="2026"/></DPFDP7></Pisemnost>', "opakuje"),
                ('<Pisemnost><DPFDP7><VetaD rok="2026" dap_typ="D"/></DPFDP7></Pisemnost>', "řádné"),
                ('<Pisemnost><DPFDP7><VetaD rok="2026" zdobd_od="1.2.2026"/></DPFDP7></Pisemnost>', "Období"),
                ('<Pisemnost><DPFDP7><VetaD rok="2026" kc_zbyvpred="SYNTHETIC"/></DPFDP7></Pisemnost>', "kc_zbyvpred")]:
            with self.subTest(reason=reason):
                path.write_text(xml, encoding="utf-8")
                error = self.cli("epo", "over", SALARY, path, *KNOWN, "--json", error=True)
                self.assertIn(reason, json.loads(error)["chyby"][0]["zprava"])
                self.assertNotIn("SYNTHETIC", error)
        path.write_text('<Pisemnost><DPFDP7><VetaD rok="2026" kc_sleva_exe="1"/></DPFDP7></Pisemnost>')
        self.assertIn("VetaD", str(self.mismatch(SALARY, path, *KNOWN)["omezeni"]))
        out = self.root / "new.xml"
        error = self.cli("epo", "export", SALARY, *KNOWN, "--zaklad", path, "--vystup", out, error=True)
        self.assertIn("nemapované", error)
        self.assertFalse(out.exists())

    def test_submitted(self):
        # Po podani zbyva podepsany soubor nebo potvrzeni. To muze nest i soubor, ktery uz podepsal poplatnik.
        source, path = self.root / "priznani.xml", self.root / "priznani.p7s"
        self.cli("epo", "export", PLAN, *ACTUAL, "--vystup", source)
        xml = source.read_text(encoding="utf-8").replace("<VetaO", '<VetaP prijmeni="SYNTHETIC čř"/><VetaO')
        raw = xml.replace("utf-8", "windows-1250").encode("windows-1250")
        source.write_bytes(raw)
        expected = ET.tostring(read(source))
        for content in [sign(raw), sign(raw, streamed), sign(confirm(raw)), sign(confirm(sign(raw, streamed)), streamed)]:
            path.write_bytes(content)
            self.assertEqual(ET.tostring(read(path)), expected)
        checked = self.cli("epo", "over", PLAN, path, *ACTUAL, "--json")
        self.assertTrue(json.loads(checked)["ok"])
        self.assertEqual(checked, self.cli("epo", "over", PLAN, source, *ACTUAL, "--json"))
        self.assertNotIn("SYNTHETIC", checked)
        for content, reason in [
                (sign(raw)[:-len(raw) // 2], "Podepsaný soubor"),
                (sign(None), "Podepsaný soubor"),
                (sign(confirm(raw).replace(b"<Data>", b"<Data>SYNTHETIC")), "Potvrzení"),
                (sign(confirm(b"SYNTHETIC")), "Nelze načíst")]:
            with self.subTest(reason=reason):
                path.write_bytes(content)
                error = self.cli("epo", "over", PLAN, path, *ACTUAL, "--json", error=True)
                self.assertIn(reason, json.loads(error)["chyby"][0]["zprava"])
                self.assertNotIn("SYNTHETIC", error)

    def test_versions(self):
        # Podana priznani uvadeji nizsi cislo struktury, prazdne nebo zadne. Porovname je i doplnime a cislo nezmenime.
        source, path, out = (self.root / name for name in ("nove.xml", "starsi.xml", "doplnene.xml"))
        self.cli("epo", "export", PLAN, *ACTUAL, "--vystup", source)
        xml = source.read_text(encoding="utf-8")
        self.assertIn('verzePis="01.01.02"', xml)
        checked = self.cli("epo", "over", PLAN, source, *ACTUAL, "--json")
        self.assertTrue(json.loads(checked)["ok"])
        for stated in (' verzePis="01.01"', ' verzePis="01.01.01"', ' verzePis=""', ""):
            older = xml.replace(' verzePis="01.01.02"', stated)
            path.write_text(older, encoding="utf-8")
            self.assertEqual(self.cli("epo", "over", PLAN, path, *ACTUAL, "--json"), checked)
            self.cli("epo", "export", PLAN, *ACTUAL, "--zaklad", path, "--vystup", out)
            self.assertEqual(out.read_text(encoding="utf-8"), older)
            out.unlink()
        for version in ("01.01.03", "01.02", "02.01.01", "01.01.02.01", "1", "SYNTHETIC"):
            path.write_text(xml.replace("01.01.02", version), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Nepodporovaná verze XML. Čteme strukturu 01.01.02 a starší."):
                read(path)

    def test_selection(self):
        self.assertIn("varianta", self.cli("epo", "navod", SALARY, error=True))
        self.assertIn("DPFDP7", self.cli("epo", "navod", PLAN, *ACTUAL, "--formular", SHORT, error=True))
        self.assertIn("odhady", self.cli("epo", "export", PLAN, "--varianta", "Leden",
                                         "--vystup", self.root / "x.xml", error=True))
        self.assertIn("odhadované", self.cli("epo", "navod", PLAN, "--varianta", "Leden"))
        json_file = self.root / "vstup.json"
        json_file.write_text(self.cli("preloz", SALARY), encoding="utf-8")
        guide = json.loads(self.cli("epo", "navod", json_file, *KNOWN, "--json"))
        self.assertEqual(guide["radky"][-1]["scenar"], -840)
        md = json.loads(self.cli("epo", "navod", SALARY, *KNOWN, "--json"))
        self.assertIn("vystup.md:", md["radky"][0]["puvod"])
        self.assertEqual([r["scenar"] for r in md["radky"]], [r["scenar"] for r in guide["radky"]])
        data = json.loads(json_file.read_text())
        for change, message in [({"rok": 2027}, "2020–2026"), ({"rok": []}, "2020–2026"),
                                ({"korekce": "zadne"}, "formulare")]:
            json_file.write_text(json.dumps({**data, **change}))
            self.assertIn(message, self.cli("epo", "navod", json_file, *KNOWN, error=True))

    def test_linked_selection(self):
        path = ROOT / "examples/scenare/dite.md"
        for parent in ("Jan", "Eva"):
            variant = "Klárku uplatňuje " + parent
            choice = ("--varianta", variant)
            for person, salary, advances in [("jan", 600000, 59160), ("eva", 120000, 0)]:
                claims = person == parent.lower()
                args = (*choice, "--subjekt", person)
                ordinary = dict(nazev=person, zamestnani=salary, platbyDane=dict(srazeneZalohy=advances))
                if claims:
                    ordinary["osobni"] = dict(deti=[dict(poradi=1)])
                single = self.root / "single.json"
                single.write_text(json.dumps(dict(rok=2026, varianty=[ordinary])))
                plan = from_scenario(path, None, variant, FULL, subject=person)
                reference = from_scenario(single, None, None, FULL)
                self.assertEqual(export(plan, None, "1", [])[0], export(reference, None, "1", [])[0])
                xml = self.root / (person + parent + ".xml")
                self.cli("epo", "export", path, *args, "--vystup", xml, "--fu", "1")
                self.assertEqual(len(read(xml).findall("VetaA")), int(claims))
                self.assertNotIn(str(720000 - salary), xml.read_bytes().decode("latin-1"))
                self.assertTrue(json.loads(self.cli("epo", "over", path, xml, *args, "--json"))["ok"])
                if XSD:
                    self.validate(plan, xml)
        for args in [choice, ("--subjekt", "jan"), (*choice, "--subjekt", "klara"),
                     (*choice, "--subjekt", "rodina"), (*choice, "--subjekt", "jan", "--subjekt", "eva")]:
            self.assertIn("EPO", self.cli("epo", "navod", path, *args, error=True))

    def test_income_sources(self):
        guide = json.loads(self.cli("epo", "navod", ROOT / "examples/scenare/prace.md",
                                    "--varianta", "Stejný plátce", "--json"))
        row, = [r for r in guide["radky"] if r["radek"] == "31"]
        self.assertIn("prace.vztahy · prace.md:", row["puvod"])
        path = self.write('''rok 2026
varianta "Zálohy"
zamestnani = 300000
pausalniRezim.pasmo = 1
pausalniRezim.zaplaceneZalohy.dan = 1200
pausalniRezim.zaplaceneZalohy.zdravotni = 39672
pausalniRezim.zaplaceneZalohy.duchodove = 69072
pausalniRezim.zaplaceneZalohy.srazeneZalohy = 15000
pausalniRezim.zaplaceneZalohy.vracenyPreplatek = 500''')
        guide = json.loads(self.cli("epo", "navod", path, "--json"))
        row, = [r for r in guide["radky"] if r["radek"] == "84"]
        self.assertEqual(row["scenar"], 14500)
        for field in ("srazeneZalohy", "vracenyPreplatek"):
            self.assertIn("pausalniRezim.zaplaceneZalohy." + field, row["puvod"])

    def test_gift(self):
        path = self.write('rok 2025\nvarianta "Dar"\nzamestnani = 300142\nodpocty.dary = 100000')
        base = self.root / "dar.xml"
        base.write_text('<Pisemnost><DPFDP7><VetaD rok="2025"/><VetaS kc_op15_8="90043"/></DPFDP7></Pisemnost>')
        result = self.mismatch(path, base)
        gift, = [r for r in result["radky"] if r["radek"] == "46"]
        self.assertEqual((gift["stav"], gift["scenar"], gift["rozdil"]), ("odchylka", 90042.6, 0.4))
        self.assertIn("zaokrouhlení", self.cli("epo", "export", path, "--vystup", self.root / "b.xml", error=True))

    def test_guide(self):
        html = self.root / "navod.html"
        scenario = self.root / "data.json"
        content = {"rok": 2025, "varianty": [{"nazev": "</title><script>test()</script>", "zamestnani": 600000}]}
        scenario.write_text(json.dumps(content))
        self.cli("epo", "navod", scenario, "--html", "--vystup", html)
        self.assertEqual(html.stat().st_mode & 0o777, 0o600)
        page = html.read_text(encoding="utf-8")
        self.assertIn("Soukromá zpráva", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>test()", page)
        self.assertIn("default-src 'none'", page)
        self.assertIn('data-copy="600000"', page)
        self.assertNotIn("localStorage", page)
        self.assertIn("existuje", self.cli("epo", "navod", scenario, "--html", "--vystup", html, error=True))
        tty, _ = self.tty("epo", "navod", PLAN, *ACTUAL, columns=43, NO_COLOR="1")
        self.assertNotIn("\033", tty)
        self.fits(tty, 43)
        self.assertIn("5 583", tty)


if __name__ == "__main__":
    if XSD:
        sys.argv.remove("--xsd")
    unittest.main()
