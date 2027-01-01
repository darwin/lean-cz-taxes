#!/usr/bin/env python3
"""Zive zdroje vnejsich pripadu bez site: text stranky, zmeny stranek i repozitaru a posun posouzeneho stavu."""

import contextlib
from datetime import date
import gzip
import io
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from fixtures import ROOT  # noqa: F401 - zpristupni tools/

import case_sources as tool
import related_projects

IDENTITY = {"GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.com", "GIT_COMMITTER_NAME": "test",
            "GIT_COMMITTER_EMAIL": "test@example.com", "GIT_CONFIG_GLOBAL": os.devnull}
HTML = "text/html; charset=utf-8"
PAGE = "https://urad.example/limity"
REPOSITORY = "https://github.com/autor/model"


class PageTests(unittest.TestCase):
    def lines(self, content, kind=HTML):
        with patch.object(tool, "download", return_value=(content, kind)):
            return tool.page_lines(PAGE)

    def test_main_part(self):
        for page in (
            "<nav>Menu</nav><main><h1>Limity</h1><script>x()</script><p>Limit je\n <b>594</b>&nbsp;Kč</p></main>Patička",
            "<div>Menu</div><div role='main'><div><h1>Limity</h1></div>Limit je 594 Kč</div><div>Patička</div>",
            "<head><title>Úřad</title></head><header>Menu</header><h1>Limity</h1><p>Limit je 594 Kč<footer>Patička</footer>",
        ):
            with self.subTest(page=page):
                self.assertEqual(self.lines(page.encode()), ["Limity", "Limit je 594 Kč"])

    def test_encoding_and_plain_text(self):
        for content, kind, expected in (
            ("<p>Důchod</p>".encode("cp1250"), "text/html; charset=windows-1250", ["Důchod"]),
            ('<meta charset="iso-8859-2"><p>Důchod</p>'.encode("iso-8859-2"), "text/html", ["Důchod"]),
            (b"const LIMIT = 594;\n\n  if (a<b) {}\n", "text/javascript", ["const LIMIT = 594;", "if (a<b) {}"]),
        ):
            with self.subTest(content=content):
                self.assertEqual(self.lines(content, kind), expected)

    def test_pages_without_text(self):
        for content, message in ((b"%PDF-1.7", "PDF"), (b"<main><script>app()</script></main>", "žádný text")):
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, message):
                self.lines(content)

    def test_unrequested_compression(self):
        for body in (b"<p>594</p>", gzip.compress(b"<p>594</p>")):
            response = io.BytesIO(body)
            response.headers = {"Content-Type": HTML}
            with self.subTest(body=body), patch.object(tool, "urlopen", return_value=response) as request:
                self.assertEqual(tool.download(PAGE), (b"<p>594</p>", HTML))
                self.assertNotIn("alenka", str(request.call_args.args[0].headers).lower())


class SurveyTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.pages, self.records = {PAGE: "<main><p>Limit 2026</p><p>564 Kč</p></main>"}, {(PAGE, "limity.json")}
        for module, name, value in (
            (tool, "WORK", self.root / "beh"), (tool, "REGISTER", self.root / "zdroje.json"),
            (tool, "download", self.download), (tool, "addresses", lambda: self.records),
            (related_projects, "WORK", self.root / "klony"),
            (related_projects, "remote", lambda repo: str(self.root / "github" / repo)),
        ):
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def download(self, url):
        if url not in self.pages:
            raise HTTPError(url, 404, "Not Found", None, None)
        return self.pages[url].encode(), HTML

    def register(self, **sources):
        tool.save(tool.REGISTER, {key: {"duvod": "Proč ho sledujeme.", **source} for key, source in sources.items()})

    def run_tool(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), patch("sys.argv", ["case_sources.py", *args]):
            tool.main()
        return output.getvalue()

    def dossier(self, key):
        return (tool.WORK / f"{key}.md").read_text(encoding="utf-8")

    def commit(self, files, *options):
        folder = self.root / "github/autor/model"

        def git(*args):
            return subprocess.run(["git", "-C", folder, *args], env={**os.environ, **IDENTITY}, check=True,
                                  capture_output=True, text=True).stdout.strip()

        if not folder.exists():
            folder.mkdir(parents=True)
            git("init", "-q")
        for name, text in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
        git("add", ".")
        git("commit", "-q", "-m", "Přidat " + ", ".join(files), *options)
        return git("rev-parse", "HEAD")

    def test_page(self):
        self.register(limity={"url": PAGE})
        self.assertIn("limity: zatím neposouzeno", self.run_tool())
        self.assertNotIn("otisk", tool.load(tool.REGISTER)["limity"])
        self.run_tool("--posouzeno", "limity")
        self.assertEqual(tool.load(tool.REGISTER)["limity"]["posouzeno"], date.today().isoformat())
        self.assertRegex(self.run_tool(), r"^Beze změny:\n  limity\n$")

        self.pages[PAGE] = "<main><p>Limit 2027</p><p>594 Kč</p><p>Nový příklad</p></main>"
        before = tool.REGISTER.read_bytes()
        self.assertIn("limity: nových odstavců 3, zrušených 2", self.run_tool())
        self.assertEqual(tool.REGISTER.read_bytes(), before, "Běžný běh nesmí posunout posouzený stav.")
        text = self.dossier("limity")
        for row in ("-564 Kč", "+594 Kč", "+Nový příklad", "Záznamy ze stránky: limity.json.", tool.WARNING):
            self.assertIn(row, text.split("\n"))
        self.assertIn(f"{tool.ARCHIVE}{date.today():%Y%m%d}/{PAGE}", text)
        self.run_tool("--posouzeno", "limity")
        self.assertIn("Beze změny:\n  limity", self.run_tool())
        self.assertFalse((tool.WORK / "limity.md").exists(), "Starý podklad zůstal.")

    def test_page_reviewed_elsewhere(self):
        """V jine kopii projektu chybi posouzeny text. Zmenu oznami otisk a podklad ukaze celou stranku."""
        self.register(limity={"url": PAGE, "otisk": "0" * 64, "posouzeno": "2026-12-23"})
        self.assertIn("posouzený text tu není uložený", self.run_tool())
        self.assertIn("564 Kč", self.dossier("limity").split("\n"))
        self.assertIn(f"{tool.ARCHIVE}20261223/{PAGE}", self.dossier("limity"))

    def test_unavailable_page(self):
        self.register(jina={"url": PAGE + "/jina"}, limity={"url": PAGE})
        output = self.run_tool()
        self.assertRegex(output, r"Nedostupné:\n  jina: .*404")
        self.assertIn("limity: zatím neposouzeno", output)
        before = tool.REGISTER.read_bytes()
        for keys in (["jina"], ["limity", "jina"], ["neznama"]):
            with self.subTest(keys=keys), self.assertRaisesRegex(ValueError, keys[-1]):
                self.run_tool("--posouzeno", *keys)
        self.assertEqual(tool.REGISTER.read_bytes(), before)

    def test_interrupted_run(self):
        self.register(limity={"url": PAGE})
        self.run_tool()
        with patch.object(tool, "examine", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.run_tool()
        with self.assertRaisesRegex(ValueError, "Poslední běh nemá stav"):
            self.run_tool("--posouzeno", "limity")

    def test_repository(self):
        first = self.commit({"dan/README.md": "Daň 415 Kč\n", "jine.md": "a\n"})
        self.records = {(f"{REPOSITORY}/blob/{first}/{path}", name) for path, name in (("dan/README.md", "dan.json"),
                                                                                       ("jine.md", "jine.json"))}
        self.register(model={"url": REPOSITORY}, vyber={"url": REPOSITORY, "cesty": ["dan"]})
        self.assertIn("model: zatím neposouzeno, projděte celý repozitář", self.run_tool())
        self.run_tool("--posouzeno", "model", "vyber")
        self.assertEqual(tool.load(tool.REGISTER)["model"]["revize"], first)

        second = self.commit({"dph/README.md": "DPH 91 000 Kč\n"})
        output = self.run_tool()
        self.assertIn("model: commitů 1, souborů 1\n", output)
        self.assertIn("Beze změny:\n  vyber", output)
        for part in (f"{REPOSITORY}/compare/{first}...{second}", "Přidat dph/README.md", "soubor se změnil: žádné."):
            self.assertIn(part, self.dossier("model"))

        # Prepsana historie posouzenou revizi neztrati, drzi ji mistni klon.
        self.commit({"dan/README.md": "Daň 422 Kč\n"}, "--amend")
        output = self.run_tool()
        self.assertIn("model: commitů 1, souborů 2, ověřte dan.json\n", output)
        self.assertIn("vyber: commitů 1, souborů 1, ověřte dan.json\n", output)


class RegisterTests(unittest.TestCase):
    def test_register(self):
        register = tool.load(tool.REGISTER)
        self.assertEqual(list(register), sorted(register))
        self.assertEqual(len({source["url"] for source in register.values()}), len(register))
        for key, source in register.items():
            with self.subTest(source=key):
                repository = source["url"].startswith(tool.GITHUB)
                state = "revize" if repository else "otisk"
                self.assertLessEqual(set(source), {"url", "duvod", "posouzeno", state} | ({"cesty"} if repository else set()))
                self.assertRegex(key, r"^[a-z0-9-]+$")
                self.assertRegex(source["url"], r"^https://github\.com/[\w.-]+/[\w.-]+$" if repository else r"^https://[^#]+$")
                self.assertRegex(source["duvod"], r"^[A-ZÁ-Ž].+\.$")
                self.assertEqual(state in source, "posouzeno" in source, "Posouzený stav potřebuje datum.")
                if state in source:
                    self.assertRegex(source[state], r"^[0-9a-f]{%d}$" % (40 if repository else 64))
                    date.fromisoformat(source["posouzeno"])

    def test_cited_repositories(self):
        """Nezavisly model na GitHubu se vyviji dal, proto ho evidence sleduje."""
        watched = {source["url"] for source in tool.load(tool.REGISTER).values()}
        cited = {"/".join(address.split("/")[:5]) for address, _ in tool.addresses() if address.startswith(tool.GITHUB)}
        self.assertTrue(cited)
        self.assertEqual(cited - watched, set())


if __name__ == "__main__":
    unittest.main()
