"""Regrese struktury exportu, publikace az po dohledani cele davky a otisku prilozenych textu."""

import gzip
import json
import unittest

from fixtures import temporary_directory

from esel_extract import extract, items
from law_text import convert
from source_manifest import attachment_errors, dated_versions, file_digests, integrity_errors


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.directory = temporary_directory(self)

    def write(self, name, data):
        path = self.directory / name
        with gzip.open(path, "wt", encoding="utf-8") as f:
            f.write(data)
        return path

    def test_structure(self):
        item = {"text": "}" * 70000}
        data = {"meta": {"version": 1}, "položky": [item]}
        self.assertEqual(list(items(self.write("a.gz", json.dumps(data)))), [item])
        for bad in ['{"položky":[{', '{"položky":[]', '{"položky":[]} x', '{}', '{"položky":[{},]}']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(items(self.write("a.gz", bad)))

    def test_number_split_between_chunks(self):
        prefix = '{"meta":'
        number = "-1.25e-3"
        for split in range(1, len(number) + 1):
            space = " " * (65536 - len(prefix) - split)
            data = prefix + space + number + ',"položky":[{}]}'
            with self.subTest(split=split):
                self.assertEqual(list(items(self.write("number.gz", data))), [{}])

    def test_formula_table_and_effective_date(self):
        markup = '<table><tr><td>A</td><td><math><mfrac><mi>Y</mi><mi>W</mi></mfrac></math></td></tr></table>'
        row = dict(type="Text", eli="/eli/cz/sb/2000/1/2001-01-01/dokument/norma",
                   text=markup, effective="2001-06-01")
        name = "sb-2000-1_2001-01-01"
        (self.directory / (name + ".jsonl")).write_text(json.dumps(row), encoding="utf-8")
        convert(self.directory, self.directory, name)
        out = self.directory / "sb-2000-1"
        record = json.loads((out / "2001-01-01.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(record["text"], "A | [MathML]")
        self.assertEqual(record["markup"], markup)
        self.assertEqual(record["effective"], "2001-06-01")
        self.assertIn(markup, (out / "2001-01-01.md").read_text(encoding="utf-8"))

    def test_publish_only_complete(self):
        iri = "/eli/cz/sb/2000/1/2001-01-01/dokument"
        row = {"iri": "esel-esb:" + iri[1:], "znění-fragment-eli": iri,
               "právní-akt-fragment": {"fragment-id": 1}}
        self.write("003PravniAktZneniFragment.json.gz", json.dumps({"položky": [row]}))
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": []}))
        out = self.directory / "out"
        out.mkdir()
        (out / "old.jsonl").touch()
        with self.assertRaisesRegex(ValueError, "fragmentu"):
            extract(self.directory, out, {"sb/2000/1"}, set())
        with self.assertRaisesRegex(ValueError, "zneni"):
            extract(self.directory, out, {"sb/2000/1"}, {("sb/2000/1", "2005-01-01")})
        version = "sb/2000/1", "2001-01-01"
        with self.assertRaisesRegex(ValueError, "sb/2000/1 2001-01-01 ma 1 misto 2"):
            extract(self.directory, out, {"sb/2000/1"}, {version}, {version: 2})
        self.assertTrue((out / "old.jsonl").exists())
        fragment = {"fragment-id": 1, "fragment-text": None,
                    "cis-esb-typ-fragmentu-položka": "Virtual_Document"}
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": [fragment]}))
        extract(self.directory, out, {"sb/2000/1"}, set())
        self.assertEqual({p.name for p in out.iterdir()}, {"sb-2000-1_2001-01-01.jsonl", "versions.json"})

    def test_version_held_in_two_documents(self):
        """Zneni vedene ve dvou dokumentech se prijme jen pri shode textu a pouzije se kopie s nizsim cislem."""
        iri = "/eli/cz/sb/2000/1/2001-01-01/dokument"
        def node(document, fragment):
            return {"iri": "esel-esb:" + iri[1:], "znění-fragment-eli": iri, "znění-dokument-id": document,
                    "právní-akt-fragment": {"fragment-id": fragment}}
        def fragment(number, text):
            return {"fragment-id": number, "fragment-text": text, "cis-esb-typ-fragmentu-položka": "Text"}
        self.write("003PravniAktZneniFragment.json.gz", json.dumps({"položky": [node(9, 2), node(7, 1)]}))
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": [
            fragment(1, '<var>1.</var> podle <a href="#">§ 1</a> činí 5 Kč'), fragment(2, '<var>1.</var>podle <a class="x">§ 1</a>činí 5 Kč')]}))
        out = self.directory / "out"
        out.mkdir()
        extract(self.directory, out, {"sb/2000/1"}, set(), {("sb/2000/1", "2001-01-01"): 1})
        row = json.loads((out / "sb-2000-1_2001-01-01.jsonl").read_text(encoding="utf-8"))
        self.assertEqual((row["fragmentId"], row["text"]), (1, '<var>1.</var> podle <a href="#">§ 1</a> činí 5 Kč'))
        self.assertEqual(json.loads((out / "versions.json").read_text(encoding="utf-8")),
                         [{"act": "sb/2000/1", "version": "2001-01-01", "fragments": 1}])
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": [
            fragment(1, "činí 5 Kč"), fragment(2, "činí 6 Kč")]}))
        with self.assertRaisesRegex(ValueError, "se lisi textem"):
            extract(self.directory, out, {"sb/2000/1"}, set())
        # Kopie se stejnym textem smi vest fragment pod jinym oznacenim uzlu, plati kopie s nizsim cislem dokumentu.
        renamed = dict(node(9, 2), **{"znění-fragment-eli": iri + "/norma/frag_2"})
        kept = dict(node(7, 1), **{"znění-fragment-eli": iri + "/norma/frag_1"})
        self.write("003PravniAktZneniFragment.json.gz", json.dumps({"položky": [renamed, kept]}))
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": [fragment(1, "činí 5 Kč"), fragment(2, "činí 5 Kč")]}))
        extract(self.directory, out, {"sb/2000/1"}, set())
        row = json.loads((out / "sb-2000-1_2001-01-01.jsonl").read_text(encoding="utf-8"))
        self.assertEqual((row["fragmentId"], row["eli"]), (1, iri + "/norma/frag_1"))
        self.write("004PravniAktFragment.json.gz", json.dumps({"položky": [fragment(1, "činí 5 Kč"), fragment(2, "činí 6 Kč")]}))
        with self.assertRaisesRegex(ValueError, "se lisi textem"):
            extract(self.directory, out, {"sb/2000/1"}, set())
        # Tentyz uzel dvakrat v jednom dokumentu zustava chybou exportu.
        self.write("003PravniAktZneniFragment.json.gz", json.dumps({"položky": [node(7, 1), node(7, 1)]}))
        with self.assertRaisesRegex(ValueError, "duplicitni uzel"):
            extract(self.directory, out, {"sb/2000/1"}, set())

    def test_original_version_without_date(self):
        """Puvodni zneni bez data nesmi platit pred vyhlasenim predpisu, ale nesmi ani zakryt chybejici zneni."""
        original = "0000-00-00"
        self.assertEqual(dated_versions("sb/2022/128", {original, "2022-05-27", "2022-05-28"}, {"2022-05-28"}),
                         {"2022-05-27", "2022-05-28"})
        self.assertEqual(dated_versions("sb/2024/286", {original}, {"2024-09-30"}), {"2024-09-30"})
        self.assertEqual(dated_versions("sb/1992/586", {"2027-01-01"}, ()), {"2027-01-01"})
        with self.assertRaisesRegex(ValueError, "prvni datovane az od 2021-01-01"):
            dated_versions("sb/2020/1", {original, "2021-01-01"}, {"2020-02-01"})
        with self.assertRaisesRegex(ValueError, "neuvadeji ucinnost"):
            dated_versions("sb/2020/1", {original}, ())

    def test_attached_text_integrity(self):
        version = self.directory / "sb-2000-1" / "2001-01-01.jsonl"
        version.parent.mkdir()
        version.write_text("{}\n", encoding="utf-8")
        index = self.directory / "index.json"
        index.write_text("{}\n", encoding="utf-8")
        expected = file_digests(self.directory)
        self.assertEqual(set(expected), {"index.json", "sb-2000-1/2001-01-01.jsonl"})
        self.assertEqual(integrity_errors(self.directory, expected), [])
        version.write_text("{} \n", encoding="utf-8")
        index.unlink()
        (self.directory / "extra.md").touch()
        self.assertEqual(integrity_errors(self.directory, expected), [
            "extra.md: soubor neni v manifestu", "index.json: soubor chybi",
            "sb-2000-1/2001-01-01.jsonl: obsah neodpovida manifestu"])

    def test_hashes_cover_exactly_the_declared_versions(self):
        entry = {"eli": "/eli/cz/sb/2025/356/0000-00-00/dokument", "effective": "2025-09-24"}
        files = dict.fromkeys(["bonus-history.json", "sb-2025-356/2025-09-24.md", "sb-2025-356/2025-09-24.jsonl"])
        self.assertEqual(attachment_errors([entry], files), [])
        self.assertEqual(len(attachment_errors([], files)), 2)
        self.assertTrue(attachment_errors([entry, entry], files))
        del files["sb-2025-356/2025-09-24.jsonl"]
        self.assertTrue(attachment_errors([entry], files))


if __name__ == "__main__":
    unittest.main()
