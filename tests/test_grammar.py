#!/usr/bin/env python3
"""Gramatika, katalog a shoda publikovanych prikladu se skutecnym ctenarem."""

from contextlib import nullcontext
from datetime import date
from decimal import Decimal
import json
import re
import subprocess
import unittest

from fixtures import ROOT
from fixtures.markdown import blocks, scenario_documents
from fixtures.names import VALUES, preferred_inputs
from fixtures.scenario import ScenarioCase

import legal_form
from model_cli import MODEL, run_lake
from scenario_catalog import DIRECTORY, VERSION, fields, load_catalog, lookup, references, variants
from scenario_names import field_path
from scenario_reader import ASSIGN, GROUP, REMOVE, SEVERAL, SUPPORTED_VERSIONS, VERSION as VERSION_COMMAND, versioned_commands
from scenario_values import CHANGES, DURATION, FIELD, FLAGS, ITEMS, KEY, PERCENT_FIELDS
from scenario_csv import COLUMNS, CSV, PARENTS, YEAR_TABLES
from scenarios import DECLARE, IMPORT, SUBJECT_KINDS, SURVEY, SURVEY_OPTIONS, VARIANT, YEAR, compile_document
from years import YEAR_KEYS


def quoted(text):
    return set(re.findall(r'"([^"]*)"', text))


def lean_keys(module, marker):
    """Prvni doslovny seznam retezcu za jednoznacnym mistem, nezavisle na zalomeni."""
    text = (MODEL / "CzTax" / (module + ".lean")).read_text(encoding="utf-8")
    if text.count(marker) != 1:
        raise AssertionError(f"{module}: ověřte deklaraci {marker}")
    match = re.search(r'\[\s*"[A-Za-z0-9_]+"(?:\s*,\s*"[A-Za-z0-9_]+")*\s*\]', text[text.index(marker):])
    if not match:
        raise AssertionError(f"{module}: za {marker} chybí seznam polí")
    return quoted(match[0])


def productions(text):
    """Overime vyrazy EBNF, vcetne nedosazitelnych nebo nedefinovanych pravidel."""
    source = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    tokens = iter(re.findall(r'"[^"\n]*"|\?[^?\n]*\?|[a-zA-Z]+|\S', source))
    pairs = {"[": "]", "{": "}", "(": ")"}
    rules = {}

    def expression(end):
        while True:
            token = next(tokens)
            if token in pairs:
                yield from expression(pairs[token])
            elif token.isalpha() or token.startswith(('"', '?')) and len(token) > 2:
                yield token
            else:
                raise ValueError(f"Očekávám výraz EBNF u {token}")
            op = next(tokens)
            if op == end:
                return
            if op not in (",", "|"):
                raise ValueError(f"Chybí operátor před {op}")

    for name in tokens:
        if not name.isalpha() or name in rules or next(tokens) != "=":
            raise ValueError(f"Neplatná nebo opakovaná definice {name}")
        rules[name] = list(expression(";"))
    used = set()

    def visit(name):
        if name not in used:
            used.add(name)
            for atom in rules[name]:
                if atom.isalpha():
                    visit(atom)

    visit("dokument")
    if used != set(rules):
        raise ValueError(f"Nedosažitelná pravidla {set(rules) - used}")
    return rules


class GrammarTests(ScenarioCase):
    def test_ebnf(self):
        for version in SUPPORTED_VERSIONS:
            rules = productions((DIRECTORY / f"v{version}.ebnf").read_text(encoding="utf-8"))
            self.assertIn(f'"{version}"', rules["verze"])
            self.assertTrue((DIRECTORY / f"v{version}.md").is_file())
            if version == VERSION:
                subjects = quoted(" ".join(rules["subjekt"]))
                self.assertEqual(subjects, set(SUBJECT_KINDS))
                self.assertEqual(set(rules["priznak"]), {'"ano"', '"ne"', "jsonPriznak"})
                self.assertEqual(set(rules["jsonPriznak"]), {'"true"', '"false"'})
                self.assertEqual(quoted(" ".join(rules["priznak"] + rules["jsonPriznak"])), set(FLAGS))
                self.assertEqual(quoted(" ".join(rules["tabulkaVypisu"])),
                                 YEAR_TABLES | {"investicniVypis", "broker", ".", "=", "csv"})

    def test_rule_names(self):
        """Prevodni tabulka pro puvodni gramatiku se nesmi rozchazet se skutecnymi jmeny."""
        doc = (DIRECTORY / "v1.md").read_text(encoding="utf-8").split("## Převod názvů pravidel EBNF")[1]
        table, later = doc.split("Později přidaná pravidla")
        pairs = re.findall(r"`([a-zA-Z]+)` → `([a-zA-Z]+)`", table)
        rules = productions((DIRECTORY / "v1.ebnf").read_text(encoding="utf-8"))
        self.assertEqual(len(pairs), 73)
        self.assertEqual(len(dict(pairs)), len(pairs))
        renamed = {name for _, name in pairs}
        self.assertEqual(set(re.findall(r"`([a-zA-Z]+)`", later)), rules.keys() - renamed)
        self.assertLessEqual(renamed, set(rules))
        self.assertEqual({name for name in rules if name.startswith("json")},
                         {"jsonObjekt", "jsonPole", "jsonHodnota", "jsonPriznak", "jsonCislo"})

    def test_commands(self):
        """Doslovne casti prikazu z gramatiky musi rozpoznat i prekladac."""
        rules = productions((DIRECTORY / f"v{VERSION}.ebnf").read_text(encoding="utf-8"))
        examples = {"rok": "2026", "nazev": "Plan", "popisek": "Nazev", "cesta": "plan.md", "klic": "id",
                    "pole": "osvc.zivnost", "vycetPoli": "osvc.zivnost", "subjekt": SUBJECT_KINDS[0]}
        for rule, pattern in [("verze", VERSION_COMMAND), ("deklarace", DECLARE), ("prevzeti", IMPORT),
                              ("pruzkum", SURVEY), ("odebrani", REMOVE), ("csv", CSV), ("rocniScenar", YEAR),
                              ("varianta", VARIANT), ("skupina", GROUP), ("jednaHodnota", ASSIGN)]:
            with self.subTest(rule=rule):
                atoms = rules[rule]
                if "konecRadku" in atoms:
                    atoms = atoms[:atoms.index("konecRadku")]
                if rule == "jednaHodnota":
                    atoms = ["pole", atoms[0], '"100"']
                if rule == "csv":
                    atoms = atoms[2:]
                command = " ".join(examples.get(t, t.strip('"')) for t in atoms)
                self.assertIsNotNone(pattern.fullmatch(command), command)

    def test_changes(self):
        """Znamenka, jednotky, vycet poli a vyber radku v gramatice jsou prave ty, ktere cte prekladac."""
        rules = productions((DIRECTORY / f"v{VERSION}.ebnf").read_text(encoding="utf-8"))
        self.assertEqual(quoted(" ".join(rules["zmena"])) - {"~"}, set(CHANGES))
        self.assertEqual(quoted(" ".join(rules["seznamNaRadku"])) - {"~"}, {":", *ITEMS})
        self.assertEqual(quoted(" ".join(rules["seznamZaznamu"])), {":", "+:"})
        for path in ("vztahy[]", "vztahy[mesic = 7..12].castka", 'a.b[nazev = "X, [1]", den = 1. 7. 2026].c[].d'):
            self.assertTrue(re.fullmatch(FIELD, path), path)
        for path in ("vztahy[", "[mesic = 1]", "vztahy[[1]]", "vztahy[1][2]", "vztahy.[1]", "vztahy []"):
            self.assertFalse(re.fullmatch(FIELD, path), path)
        for sign in (*CHANGES, *ITEMS):
            self.assertEqual(ASSIGN.fullmatch(f"osvc.zivnost {sign} 100").groups(), ("osvc.zivnost", sign, "100"))
        for unit in quoted(" ".join(rules["jednotkaDoby"])):
            self.assertTrue(DURATION.fullmatch("2 " + unit), unit)
        for line in ("osvc.zivnost, tok.prijato += 100", "osvc.zivnost , tok.prijato = 100", "odeber osvc, tok",
                     "vztahy[platce = 1, mesic = 1].castka, tok.prijato +: 5", "odeber vztahy[platce = 1, mesic = 1], osvc"):
            self.assertTrue(SEVERAL.match(line), line)
        for line in ("osvc.zivnost = 100", "odeber osvc", "clenove: jan, eva", "vztahy[platce = 1, mesic = 1].castka = 5"):
            self.assertFalse(SEVERAL.match(line), line)

    def test_examples(self):
        """Spravne bloky spousti test_docs. Zde musi kazdy chybny blok selhat ze spravneho duvodu."""
        text = (DIRECTORY / "priklady.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        checked = set()
        for line, kind, body in blocks(text):
            if kind != "alenka":
                continue
            marker = lines[line - 2]
            if marker == "<!-- overit -->":
                checked.add("ok")
                continue
            with self.subTest(line=line):
                self.assertRegex(marker, r"^<!-- chyba: (zapis|model|chybi|verze) .+ -->$")
                expected, message = marker[12:-4].split(" ", 1)
                error = json.loads(self.cli("over", self.write(body), "--json", error=True))
                first = error["chyby"][0]
                self.assertEqual(first["druh"], expected)
                self.assertIn(message, first["zprava"])
                checked.add(expected)
        self.assertEqual(checked, {"ok", "zapis", "model", "chybi", "verze"})


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()

    def keys(self, name):
        return set(fields(self.catalog, name))

    def test_embedded_catalog(self):
        # Porovname hodnotu importovanou ze sestaveneho modulu, ne nove include_str.
        check = """import CzTax.InputNames
#eval IO.println ((CzTax.InputNames.catalog.toOption.getD Lean.Json.null).compress)
"""
        result = run_lake("env", "lean", "--stdin", input=check, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.catalog)

    def test_references(self):
        c = self.catalog
        self.assertEqual(c["verzeScenare"], VERSION)
        groups = c["skupiny"]
        self.assertFalse(groups.keys() & c["typy"].keys())
        seen = set()

        def walk(name):
            if name in seen or name in c["typy"]:
                return
            self.assertIn(name, groups)
            seen.add(name)
            definition = groups[name]
            self.assertTrue((ROOT / definition["zdroj"]).is_file(), name)
            if base := definition.get("rozsiruje"):
                self.assertFalse(self.keys(base) & definition["pole"].keys())
                walk(base)
            for key, spec in definition["pole"].items():
                with self.subTest(group=name, key=key):
                    self.assertRegex(key, "^" + KEY + "$")
                    self.assertEqual(len({"povinne", "vychozi", "priVynechani"} & spec.keys()), 1)
                    for ref in references(spec["typ"]):
                        walk(ref)
                    for relation in ("vyzaduje", "vylucuje", "povinneKdyz"):
                        for other in spec.get(relation, []):
                            self.assertIn(other, self.keys(name) - {key})
                    for other, values in spec.get("povinneKdyz", {}).items():
                        for value in variants(values):
                            self.assertTrue(self.accepts(fields(c, name)[other], value), (other, value))
                    if "vychozi" in spec:
                        self.assertTrue(self.accepts(spec, spec["vychozi"]), spec)
                    for value in spec.get("hodnoty", []):
                        self.assertTrue(self.accepts(spec, value))
        for context in c["kontexty"]:
            walk(context)
        self.assertEqual(seen, set(groups))

    def test_choices(self):
        self.assertEqual(fields(self.catalog, "formy")["cinnost"]["hodnoty"], list(legal_form.ACTIVITIES))
        for group, key, module, marker in [
                ("pruzkum", "cil", "Linked/Survey", "let goal ←"),
                ("zdrojFondu", "zpusob", "Linked/Trusts", "let method ←"),
                ("zahranicniSubjekt", "role", "Linked/International", "let role ←"),
                ("oprava", "duvod", "Vat/Corrections", 'code x "duvod"'),
                ("nakup", "ucel", "Vat/Purchases", 'code a "ucel"'),
                ("nakup", "dodavatel", "Vat/CrossBorder", 'code a "dodavatel"'),
                ("nakup", "plneni", "Vat/CrossBorder", 'code a "plneni"'),
                ("nakup", "misto", "Vat/CrossBorder", 'code a "misto"'),
                ("prodej", "odberatel", "Vat/CrossBorder", 'code a "odberatel"'),
                ("prodej", "plneni", "Vat/CrossBorder", 'code a "plneni"'),
                ("prodej", "misto", "Vat/CrossBorder", 'code a "misto"')]:
            with self.subTest(group=group, key=key):
                allowed = lean_keys(module, marker)
                # Tyto volby jsou rozpoznane jen kvuli navodu, co zapsat misto nich.
                allowed -= {"ucel": {"smiseny"}}.get(key, set())
                if (group, key) == ("prodej", "plneni"):
                    allowed -= {"zbozi"}
                elif key == "plneni":
                    allowed -= {"zprostredkovani", "prepravaZbozi", "praceNaMoviteVeci", "poradenstvi", "digitalniSluzba"}
                self.assertEqual(set(fields(self.catalog, group)[key]["hodnoty"]), allowed)

    def test_change_kinds(self):
        """Typ urcuje, jak lze zdedenou hodnotu zmenit. Text, volba ani pole s nabidkou se neposouvaji."""
        for name, spec in self.catalog["typy"].items():
            expected = {"integer": {"cislo"}, "number": {"cislo"}}.get(spec["json"], {"doba"} if "format" in spec else set())
            self.assertEqual(set(spec.get("zmena", [])) - {"podil"}, expected, name)
        value = "Zděděnou hodnotu lze změnit pomocí += a -= o {}.".format
        rows = "Řádek zděděného seznamu vyberete podmínkou [pole = hodnota], všechny pomocí []. Nový přidáte pomocí +:."
        items = "Položky zděděného seznamu přidáte pomocí +: a uberete pomocí -:."
        months = "Měsíce zděděné hodnoty vyberete v hranatých závorkách, například [mesic = 7..12]."
        amount = value("číslo nebo podíl v %")
        for context, path, expected in (
                ("varianta", "osvc.zivnost", [amount]), ("varianta", "odpocty.urokyMesicu", [value("číslo")]),
                ("evidence", "dph.prodeje.a.datum", [value("dny, měsíce a roky")]), ("varianta", "osvc.vydaje", []),
                ("evidence", "dph.prodeje.a.sazba", []), ("varianta", "osobni.ztpp", []), ("varianta", "osobni", []),
                ("varianta", "prace.vztahy", [rows]), ("varianta", "prace.vztahy[platce = 1, mesic = 7..12].castka", [amount]),
                ("varianta", "dpp[0].odmeny", [items]), ("varianta", "osobni.mesiceZtpp", [items]), ("firma", "ucast.jan", [rows]),
                ("firma", "mzda", []), ("firma", "mzda.jan", [amount, months]), ("firma", "mzda.jan[mesic = 7]", [amount])):
            shown = subprocess.run([ROOT / "alenka", "katalog", context, path], capture_output=True, text=True, check=True).stdout
            with self.subTest(path=path):
                self.assertEqual([line for line in shown.splitlines() if re.match("(Zděděnou|Řádek zděd|Položky zděd|Měsíce zděd)", line)],
                                 expected)
                self.assertIn(path.partition("[platce")[0].partition("[mesic")[0], shown.splitlines()[0])

    def test_vocabulary(self):
        names = self.catalog["nazvoslovi"]
        kinds = self.catalog["skupiny"].keys() | self.catalog["typy"].keys()
        labels = []
        for section in ("skupiny", "typy"):
            self.assertLessEqual(names[section].keys(), self.catalog[section].keys())
            labels.extend(names[section].values())
        self.assertEqual(len(labels), len(set(labels)))
        self.assertFalse(kinds.intersection(labels))
        self.assertEqual(names["skupiny"]["broker"], names["pole"]["broker"]["nazev"])
        self.assertEqual({key: spec["nazvy"] for key, spec in names["hodnoty"].items()}, VALUES)
        expected = {"varianta": {"broker": "investicniVypis"},
                    "osoba": {"broker": "investicniVypis", "tokBrokera": "tokZVypisu"}}
        for section in ("pole", "hodnoty"):
            for spec in names[section].values():
                self.assertTrue(spec["kontexty"])
                self.assertLessEqual(set(spec["kontexty"]), self.catalog["kontexty"].keys())
        for context in self.catalog["kontexty"]:
            keys = self.keys(context)
            renamed = {k: v["nazev"] for k, v in names["pole"].items() if context in v["kontexty"]}
            self.assertEqual(renamed, expected.get(context, {}))
            self.assertLessEqual(renamed.keys(), keys)
            self.assertFalse(keys.intersection(renamed.values()))
            self.assertEqual(len(renamed), len(set(renamed.values())))
            for path, spec in names["hodnoty"].items():
                self.assertEqual(context in spec["kontexty"], context in expected)
                if context not in spec["kontexty"]:
                    continue
                with self.subTest(context=context, path=path):
                    field = lookup(self.catalog, context, path.replace("*", "idZaznamu"))["definice"]
                    choices = spec["nazvy"]
                    self.assertEqual(set(field["hodnoty"]), choices.keys())
                    self.assertEqual(len(choices), len(set(choices.values())))
                    self.assertTrue(choices.keys().isdisjoint(choices.values()))
                    for word in choices.values():
                        self.assertRegex(word, r"^[a-z][A-Za-z0-9]*$")

    def test_published_names(self):
        names = self.catalog["nazvoslovi"]
        doc = (DIRECTORY / "v1.md").read_text(encoding="utf-8").split("## Názvy polí a voleb")[1].split("\n## ")[0]
        for key, spec in names["pole"].items():
            self.assertIn(f'| `{spec["nazev"]}` | `{key}` |', doc)
        for path, spec in names["hodnoty"].items():
            prefix = f'| `{path.split(".")[1]}` ' if path.startswith("volbaVykladu.") else ""
            for old, new in spec["nazvy"].items():
                self.assertIn(f'{prefix}| `{new}` | `{old}` |', doc)

    def test_requirements(self):
        jobs = lookup(self.catalog, "varianta", "prace.vztahy")["definice"]
        self.assertTrue(jobs["povinne"])
        for context in ("firma", "osoba"):
            vat = lookup(self.catalog, context, "dph")["pole"]
            self.assertFalse(vat["potvrzenaNula"]["vychozi"])
            self.assertEqual(vat["zahrnuto"]["povinneKdyz"], {"potvrzenaNula": False})

    def test_root_fields(self):
        dpfo = lean_keys("Variants", "def variantKeys")
        self.assertEqual(self.keys("dpfo"), dpfo - {"nazev"})
        self.assertEqual(self.keys("partner"), dpfo)
        self.assertEqual(self.keys("varianta"), dpfo - {"nazev"} | {"spoluprace", "broker", "volbaVykladu"})
        for subject in SUBJECT_KINDS:
            expected = lean_keys("Linked/Inputs", f'| "{subject}" =>')
            if subject == "osoba":
                expected |= self.keys("dpfo")
            self.assertEqual(self.keys(subject), expected, subject)
        self.assertEqual(self.keys("dph"), lean_keys("Vat", "def keys :=") - {"rok"})
        self.assertEqual(self.keys("dphPlanu"), self.keys("dph") | lean_keys("Linked/Vat", "(supported ++"))
        self.assertEqual(self.keys("formy"), legal_form.KEYS - {"prijmy", "vydaje", "korekce", "rok"})
        self.assertEqual(self.keys("rokRady"), YEAR_KEYS - {"rok", "varianta", "zmeny"})
        self.assertEqual(self.keys("pruzkum"), SURVEY_OPTIONS)
        for path in self.catalog["neprenasiSe"]:
            self.assertTrue(lookup(self.catalog, "varianta", path)["definice"], path)
        self.assertEqual(set(self.catalog["znakProcenta"]), PERCENT_FIELDS)
        self.assertEqual(self.catalog["csv"].keys(), COLUMNS.keys())
        for table, columns in COLUMNS.items():
            entry = self.catalog["csv"][table]
            self.assertEqual(entry["sloupce"], columns.split())
            links = PARENTS.get(table, {})
            keys, parents = list(links), list(links.values())
            self.assertEqual(entry.get("rodic"), parents if len(parents) > 1 else next(iter(parents), None))
            self.assertEqual(entry["povinne"], ["id", *keys] if len(keys) == 1 else ["id"])
            self.assertEqual(entry.get("praveJeden", []), keys if len(keys) > 1 else [])

    def test_grouped_income(self):
        manual = lookup(self.catalog, "varianta", "ostatni.derivaty.prijmy")
        grouped = lookup(self.catalog, "varianta", "ostatni.skupinyDerivatu.a.prijmy")
        self.assertEqual(manual["definice"], grouped["definice"])
        self.assertIn("derivaty", manual["pravidla"])
        self.assertNotIn("derivaty", grouped["pravidla"])
        self.assertIn("skupinaDerivatu", grouped["pravidla"])

    def test_broker_fields(self):
        def keys(group):
            return lean_keys("Broker/Money" if group == "payment" else "Broker", "def " + group + "Keys")
        for table, group in (("pohyby", "pohybUctu"), ("zustatky", "zustatekUctu"), ("mezisoucty", "mezisoucetUctu")):
            self.assertEqual(self.keys(group), set(COLUMNS[table].split()))
        reviewed = lean_keys("Broker/Cash", "def reviewKinds")
        self.assertEqual(self.keys("posouzeniPohybu"), reviewed)
        movements = reviewed | lean_keys("Broker/Cash", "def movementKinds")
        self.assertEqual(set(fields(self.catalog, "pohybUctu")["druh"]["hodnoty"]), movements)
        subtotal = fields(self.catalog, "mezisoucetUctu")
        allowed = movements | lean_keys("Broker/Cash", "def subtotalKinds")
        self.assertEqual(set(subtotal["druh"]["hodnoty"]), allowed)
        self.assertEqual(set(subtotal["druhy"]["hodnotyPolozek"]), allowed)
        self.assertEqual(subtotal["druhy"]["typ"], {"seznam": "text"})
        self.assertTrue(subtotal["druhy"]["jedinecne"])
        for key, other in [("druh", "druhy"), ("druhy", "druh")]:
            self.assertEqual(subtotal[key]["vylucuje"], [other])
        self.assertEqual(self.keys("plneniKontraktu"), self.keys("nakladBrokera") | lean_keys("Broker/Contracts", "def contractKeys"))
        self.assertEqual(self.keys("udalostBrokera"), keys("payment") | keys("event") | keys("dividend") | keys("sale"))
        self.assertEqual(self.keys("nakladBrokera"), keys("payment") | {"metodaKurzu"})
        for context in ("varianta", "osoba"):
            self.assertEqual(lookup(self.catalog, context, "broker.poplatky")["csv"]["povinne"], ["id", "prodej"])
        self.assertEqual(self.keys("pohyby"), lean_keys("Linked/People", "o.object field"))
        for key in ("tokBrokera", "dalsiTok"):
            self.assertEqual(lookup(self.catalog, "osoba", key + ".prijato")["definice"]["typ"], "halere")

    def test_statement_precision(self):
        for path, places in (("pohyby.a.castka", 20), ("zustatky.a.pocatek", 20), ("zustatky.a.prijmy", 20),
                             ("udalosti.a.srazka", 20), ("udalosti.a.nakup.castka", 20),
                             ("kontrakty.a.kurz", 6), ("kontrakty.a.castkaKc", 2)):
            with self.subTest(path=path):
                spec = lookup(self.catalog, "varianta", "broker." + path)["definice"]
                self.assertTrue(self.accepts(spec, Decimal("999999999." + "0" * (places - 1) + "10")))
                self.assertFalse(self.accepts(spec, Decimal("999999999." + "0" * places + "1")))

    def test_group_fields(self):
        for module, names in [
                ("Broker", "broker"),
                ("Input", "osvc prechod najem kapital osobni ostatni derivaty odpocty"),
                ("Profile", "pojistne zahajeniOsvc zdravotniZalohy duchodoveZalohy pausalniRezim zaplaceneZalohy obzp rocniZuctovani"),
                ("Variants", "priznani samostatnyZaklad platbyDane tok"), ("ViewInput", "volbaVykladu"),
                ("Employment", "prace vztahy slozky zdravotni doby potvrzeni"),
                ("Company", "zmena polozky zalohy"),
                ("Linked/Payments", "dppo"), ("Linked/Trusts", "platnost"),
                ("Vat/Purchases", "uplatneni"), ("Vat/Purchases", "vyuziti"), ("Vat/Purchases", "splatky"), ("Vat/OneStop", "kurzyOss")]:
            aliases = dict(zahajeniOsvc="zahajeni", zaplaceneZalohy="pausalniPlatby", vztahy="vztah",
                           slozky="slozka", zdravotni="kryti", doby="doba", zmena="zmenaFirmy", polozky="polozkaFirmy",
                           zalohy="zalohaFirmy", platnost="platnostRoli", vyuziti="vyuzitiMajetku", splatky="splatkaDph", kurzyOss="kurzOss")
            for key in names.split():
                with self.subTest(module=module, field=key):
                    self.assertEqual(self.keys(aliases.get(key, key)), lean_keys(module, f'"{key}" ['))
        for group, module, marker in [
                ("skupinaDerivatu", "ViewInput", 'inputObj (path ++ "." ++ id) data'),
                ("vyporadani", "Vat/Returns", "a.entries table"),
                ("odhad", "Input", 'inputObj "$.odhad"'), ("dite", "Input", "inputObj path v"),
                ("umisteniDitete", "Input", "inputObj path placement"),
                ("ztrataOsoby", "Input", '.drivejsiZtraty[{i}]" value'),
                ("dar", "Input", '.prijateDary[{i}]" value'), ("akcie", "Input", '.akcie[{i}]" value'),
                ("prodejPodilu", "Input", '.podily[{i}]" value'), ("nemovitost", "Input", '.nemovitosti[{i}]" value'),
                ("drzeneKrypto", "Input", '.kryptoCasovyTest[{i}]" value'),
                ("prevodKrypta", "Input", '.kryptoPrevody[{i}]" value'),
                ("potvrzeniBrokera", "Broker", "confirmations.object state"),
                ("spoluprace", "Variants", '".spoluprace") data'),
                ("mesicniMzda", "Employment", '.mzdyPoMesicich[{i}]" value'),
                ("dohoda", "Employment", '.dpp[{i}]" value'), ("majetekFirmy", "Company", "def assetKeys"),
                ("ucast", "Linked/Payments", "def participationKeys"),
                ("mesicMzdy", "Linked/People", 'inputObj s!"{path}[{m-1}]"'),
                ("diteRodiny", "Linked/Households", '".deti." ++ child) data'),
                ("platnost", "Linked/Trusts", 'roles.object who'), ("zdrojFondu", "Linked/Trusts", '".majetek." ++ key) data'),
                ("plneniFondu", "Linked/Trusts", '".plneni." ++ event) data'),
                ("zahranicniPlatba", "Linked/International", '".platby." ++ key) data'),
                ("vyplata", "Linked/Payments", '".platby." ++ key) value'),
                ("oprava", "Vat/Corrections", "def correctionKeys"), ("nedobytnost", "Vat/BadDebt", "def writeOffKeys"),
                ("opravaDodavatele", "Vat/Purchases", "def noticeKeys"),
                ("nahrada", "Vat/BadDebt", 'a.entries "nahrady"'), ("rizeniPohledavky", "Vat/BadDebt", 'a.entries "rizeni"')]:
            with self.subTest(group=group):
                self.assertEqual(self.keys(group), lean_keys(module, marker))
        self.assertEqual(self.keys("zapocet"), lean_keys("Variants", '.zapocetZahranicniDane[{i}]" value') |
                         lean_keys("CreditInput", "def exactKeys"))
        quoted_keys = lean_keys("Vat/CrossBorder", "def quoteKeys")
        cross = lean_keys("Vat/CrossBorder", "def crossKeys") | quoted_keys
        shared = cross | lean_keys("Vat/Reverse", "def limitKeys") | lean_keys("Vat/Reverse", "def reverseKeys")
        self.assertEqual(self.keys("prodej"), lean_keys("Vat/Sales", "def saleKeys") | lean_keys("Vat/Input", "def itemKeys") |
                         lean_keys("Vat/Goods", "def dispatchKeys") | lean_keys("Vat/Sales", "def badDebtKeys") | lean_keys("Vat/Distance", "def remoteKeys") | shared)
        self.assertEqual(self.keys("nakup"), lean_keys("Vat/Purchases", "def purchaseKeys") |
                         lean_keys("Vat/Purchases", "def useKeys") | lean_keys("Vat/Purchases", "def openingKeys") | lean_keys("Vat/Purchases", "def closingKeys") | lean_keys("Vat/Purchases", "def dueKeys") |
                         lean_keys("Vat/Purchases", "def carKeys") | lean_keys("Vat/Purchases", "def assetKeys") |
                         lean_keys("Vat/Goods", "def arrivalKeys") | lean_keys("Vat/Goods", "def importKeys") | shared)
        self.assertEqual(self.keys("rocniCast"), lean_keys("Vat/CrossBorder", '"rocniCasti" ([') | quoted_keys)
        self.assertEqual(self.keys("platbaDph"), lean_keys("Vat/CrossBorder", "def paymentKeys") | quoted_keys |
                         lean_keys("Vat/Sales", 'a.entries "platby"'))
        self.assertEqual(self.keys("nemovitosti"), lean_keys("Property", "def keys :=") - {"rok"})
        self.assertEqual(self.keys("uzemiNemovitosti"), lean_keys("Property", "def areaKeys"))
        common = lean_keys("Property", "def commonKeys")
        for group, name in (("pozemek", "ground"), ("stavba", "building"), ("jednotka", "unit")):
            self.assertEqual(self.keys(group), common | lean_keys("Property", f"def {name}Keys"))
            choices = fields(self.catalog, group)
            self.assertEqual(set(choices["druh"]["hodnoty"]), lean_keys("Property", f"def {name}Kinds"))
            self.assertEqual(set(choices["podnikani"]["hodnoty"]), lean_keys("Property", "def businessKinds"))
        self.assertEqual(set(fields(self.catalog, "pozemek")["vyuziti"]["hodnoty"]), lean_keys("Property", "def groundUses"))
        self.assertEqual(self.keys("osvobozeniNemovitosti"), lean_keys("Property", "def reliefKeys"))
        self.assertEqual(self.keys("ztrataFirmy"), lean_keys("Company", "def lossKeys") | lean_keys("Company", "(lossKeys ++ [\"stanovena\""))
        self.assertEqual(self.keys("rozhodnuti"), lean_keys("Linked/Payments", "let dates :=") |
                         lean_keys("Linked/Payments", "(dates ++"))

    def accepts(self, spec, value):
        # Scenar nese presna desetinna cisla, volby z katalogu cte json jako float.
        exact = lambda x: Decimal(str(x)) if isinstance(x, float) else x
        value = exact(value)
        if "hodnoty" in spec and value not in map(exact, spec["hodnoty"]):
            return False
        for kind in variants(spec["typ"]):
            if isinstance(kind, dict):
                if ("mapa" in kind and isinstance(value, dict)) or ("seznam" in kind and isinstance(value, list)):
                    return True
            elif kind in self.catalog["skupiny"]:
                if isinstance(value, dict):
                    return True
            else:
                definition = self.catalog["typy"][kind]
                types = {"boolean": (bool,), "string": (str,), "integer": (int, Decimal), "number": (int, Decimal)}
                if type(value) not in types[definition["json"]]:
                    continue
                if definition["json"] == "integer" and value != int(value):
                    continue
                if "vzor" in definition and not re.fullmatch(definition["vzor"], value):
                    continue
                if definition.get("format") == "YYYY-MM-DD":
                    try:
                        if date.fromisoformat(value).isoformat() != value:
                            continue
                    except ValueError:
                        continue
                if "desetinnychMist" in definition and isinstance(value, Decimal):
                    # Decimal.normalize() by nejdriv zaokrouhlilo na presnost kontextu.
                    decimals = format(value, "f").partition(".")[2].rstrip("0")
                    if len(decimals) > definition["desetinnychMist"]:
                        continue
                if "minimum" in definition and value < definition["minimum"]:
                    continue
                if "maximum" in definition and value > definition["maximum"]:
                    continue
                if "vetsiNez" in definition and value <= definition["vetsiNez"]:
                    continue
                return True
        return False

    def check_fields(self, context, data, path=""):
        """Zkoumame jen zadana pole. Odvozena varianta nemusi opakovat povinne udaje ze zakladu."""
        result = lookup(self.catalog, context, path)
        if data is None or data == "?":
            return
        self.assertTrue(self.accepts(result["definice"], data), (context, path, data))
        if isinstance(data, dict):
            for name, child in data.items():
                self.check_fields(context, child, f"{path}.{name}" if path else name)
        elif isinstance(data, list):
            for row in data:
                self.check_fields(context, row, path + "[]")

    def test_examples(self):
        checked = set()
        for root, path in scenario_documents():
            text = path.read_text(encoding="utf-8")
            if not any(lang == "alenka" for _, lang, _ in blocks(text)):
                continue
            with self.subTest(file=path):
                _, commands = versioned_commands(text, path.name, None, None)
                if next(commands).line.split()[0] not in ("rok", "roky"):
                    continue
                with preferred_inputs(self) if root == ROOT / "examples" else nullcontext():
                    doc = compile_document(path, root, pending=True)
                if root == ROOT / "examples":
                    # I v proze prikladu odkazujeme na zadana pole pod doporucenymi nazvy.
                    paths = {key for part in doc.sections for key in doc.sites(part)}
                    for number, lang, line in blocks(text):
                        if lang is None:
                            for key in paths.intersection(re.findall(r"`([^`]+)`", line)):
                                self.assertEqual(key, field_path(key, doc.data.get("subjekty"), czech=True), number)
                self.check_fields("hlavicka", doc.options.as_object())
                for part in doc.sections:
                    values = part.inputs.as_object()
                    if doc.series:
                        self.check_fields("rokRady", part.options.as_object())
                    if doc.linked:
                        subjects = part.subjects or doc.data["subjekty"]
                        for who, obj in values.items():
                            context = subjects[who]["druh"]
                            checked.add(context)
                            self.check_fields(context, obj)
                    else:
                        context = "varianta"
                        if "dph" in values:
                            context = "formy" if values.keys() - {"dph"} else "evidence"
                        elif "nemovitosti" in values:
                            context = "evidenceNemovitosti"
                        checked.add(context)
                        self.check_fields(context, values)
                for survey in doc.surveys.values():
                    self.check_fields("pruzkum", survey.options.as_object())
                    for key, (choices, _) in survey.inputs.entries.items():
                        who, field = key.split(".", 1)
                        for value in choices:
                            self.check_fields(doc.data["subjekty"][who]["druh"], value, field)
        self.assertTrue({"evidence", "varianta", "domacnost", "osoba", "firma", "sverenskyFond"} <= checked)

    def test_catalog_cli(self):
        def query(*args, expected=0):
            p = subprocess.run([ROOT / "alenka", "katalog", *args, "--json"], cwd=DIRECTORY,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, expected, p.stderr)
            self.assertFalse(p.stdout if expected else p.stderr)
            return json.loads(p.stderr if expected else p.stdout)
        self.assertEqual(query(), self.catalog)
        self.assertEqual(query("osoba", "osvc.vydaje")["definice"]["vychozi"], "pausal")
        rate = query("firma", "dph.prodeje.servis.sazba")
        self.assertEqual(rate["definice"]["hodnoty"], [10, 12, 15, 21])
        self.assertTrue(rate["znakProcenta"])
        self.assertIn("dph", rate["pravidla"])
        self.assertEqual(rate["zdroje"]["prodej"], "model/CzTax/Vat/Sales.lean")
        relation = query("sverenskyFond", "majetek.zdroj.vztah.jan")
        self.assertEqual(relation["definice"]["hodnoty"], ["pribuzny", "domacnost"])
        self.assertEqual(query("firma", "dph.platby")["csv"]["praveJeden"], ["prodej", "nakup"])
        self.assertNotIn("id", query("evidence", "dph.prodeje.servis")["pole"])
        self.assertIn("id", query("evidence", "dph.prodeje[]")["pole"])
        self.assertIn("castka", query("firma", "mzda.jan[3]")["pole"])
        for args in [("firma", "mzda..jan"), ("varianta", "osvc.vydaj"), ("osoba", "mzda"), ("neznama",)]:
            self.assertEqual(query(*args, expected=2)["chyby"][0]["druh"], "prikaz")

    def test_preferred_paths(self):
        for context in ("varianta", "osoba"):
            for suffix in ("", ".poplatky", ".kontrakty.broker.nastroj", ".udalosti.investicniVypis.castka",
                           ".potvrzeni.tokBrokera", ".udalosti.call.nakup", ".nakladyKontraktu"):
                old = lookup(self.catalog, context, "broker" + suffix)
                new = lookup(self.catalog, context, "investicniVypis" + suffix)
                self.assertEqual(old["cesta"], "broker" + suffix)
                self.assertEqual(old["doporucenaCesta"], "investicniVypis" + suffix)
                self.assertEqual(dict(old, cesta=new["cesta"]), new)
            for pattern, pairs in VALUES.items():
                path = pattern.replace("*", "broker")
                field = lookup(self.catalog, context, path)
                self.assertEqual(field["definice"]["hodnoty"], list(pairs))
                choices = field["nazvoslovi"]["hodnoty"]
                self.assertEqual(list(choices), [pattern])
                self.assertEqual(choices[pattern]["nazvy"], pairs)
        amount = lookup(self.catalog, "osoba", "investicniVypis.udalosti.put.castka")
        self.assertEqual(amount["nazvoslovi"]["typy"], {"castkaBrokera": "castkaZVypisu"})
        self.assertEqual(amount["nazvoslovi"]["skupiny"]["udalostBrokera"], "udalostVypisu")
        self.assertEqual(amount["nazvoslovi"]["hodnoty"], {})
        self.assertEqual(amount["typy"]["castkaBrokera"]["desetinnychMist"], 20)
        flow = lookup(self.catalog, "osoba", "tokZVypisu")
        self.assertEqual(flow["definice"]["vyzaduje"], ["broker"])
        self.assertEqual(set(flow["nazvoslovi"]["pole"]), {"broker", "tokBrokera"})
        self.assertEqual(lookup(self.catalog, "firma", "mzda.broker")["doporucenaCesta"], "mzda.broker")
        for context, path in (("firma", "investicniVypis"), ("varianta", "tokZVypisu"), ("osoba", "udalostVypisu")):
            with self.assertRaises(ValueError):
                lookup(self.catalog, context, path)
        for typo in ("brokr", "investicnVypis"):
            with self.assertRaisesRegex(ValueError, "`investicniVypis`"):
                lookup(self.catalog, "osoba", typo)


if __name__ == "__main__":
    unittest.main()
