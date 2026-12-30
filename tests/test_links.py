#!/usr/bin/env python3
"""Kontrola vyberu odkazu a reakci na odpovedi serveru bez pristupu k siti."""

import contextlib
import hashlib
import io
import json
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch

import check_links as web
from check_links import Reply
from fixtures import temporary_directory
from fixtures.web import HASHES, SCHEMAS, fingerprint

from case_records import VALIDATION, read_record

URL = "https://example.org/doc"
REVISION = "a" * 40
HISTORY = f"https://github.com/darwin/lean-cz-taxes/blob/{REVISION}/doc/v%C3%BDklad.md"
COMMIT = f"https://github.com/darwin/lean-cz-taxes/commit/{REVISION}"


class LinkTests(unittest.TestCase):
    def test_selection(self):
        root = temporary_directory(self)
        page = root / "README.md"
        page.write_text(f"""[první
odkaz]({URL}#a)
<{URL}#b>
[zdroj]: {URL}#c
[místní](doc.md)
[historie]({HISTORY}#L2)
[commit]({COMMIT})

~~~
[ukázka]({URL}/ukazka)
~~~
""", encoding="utf-8")
        private = root / "private.md"
        private.write_text(f"[jiný]({URL}/jiny)", encoding="utf-8")
        with patch.object(web, "ROOT", root), patch.object(web, "documents", return_value=[page, private]), \
                patch.object(web.subprocess, "check_output", return_value="README.md\0"):
            historical = {HISTORY + "#L2": ["README.md:6"], COMMIT: ["README.md:7"]}
            self.assertEqual(web.targets("history"), historical)
            self.assertEqual(web.targets("core"), historical)
            self.assertEqual(web.targets("all"), {URL: ["README.md:1", "README.md:3", "README.md:4"], **historical})

    def test_pinned_sources(self):
        names = "\0".join(path.relative_to(web.ROOT).as_posix() for path in web.documents())
        with patch.object(web.subprocess, "check_output", return_value=names):
            core = web.targets("core")
        self.assertLessEqual(set(SCHEMAS.values()), set(HASHES))
        self.assertFalse(HASHES.keys() - core.keys())
        for path in (VALIDATION / "formulare").glob("*.json"):
            self.assertIn(read_record(path)["zdroj"]["url"].partition("#")[0], core, path.name)
        for digest in HASHES.values():
            self.assertRegex(digest, r"^[a-f0-9]{64}$")

    @patch.object(web, "request", side_effect=AssertionError("Historie nepatří na web."))
    @patch.object(web.subprocess, "run")
    def test_history(self, git, request):
        git.return_value = SimpleNamespace(returncode=0, stdout="# Příjem\nDruhý řádek\n".encode())
        for fragment, state in [("", "historie"), ("#p%C5%99%C3%ADjem", "historie"), ("#L1-L2", "historie"),
                                ("#L3", "chyba"), ("#L2-L1", "chyba"), ("#chybi", "chyba")]:
            row, = web.check({HISTORY + fragment: ["README.md:1"]})
            self.assertEqual(row["stav"], state, fragment)
        git.assert_called_with(["git", "show", f"{REVISION}:doc/výklad.md"], cwd=web.ROOT, capture_output=True)
        git.return_value = SimpleNamespace(returncode=128)
        self.assertEqual(web.check({HISTORY: ["README.md:1"]})[0]["stav"], "chyba")
        # Commit mimo historii HEAD vraci 1, neznama revize 128.
        for code, state in [(0, "historie"), (1, "chyba"), (128, "chyba")]:
            git.return_value = SimpleNamespace(returncode=code)
            self.assertEqual(web.check({COMMIT: ["README.md:1"]})[0]["stav"], state, code)
        git.assert_called_with(["git", "merge-base", "--is-ancestor", REVISION, "HEAD"], cwd=web.ROOT, capture_output=True)
        request.assert_not_called()

    def test_http(self):
        for status, state in [(200, "ok"), (403, "omezeno"), (404, "chyba"), (410, "chyba"), (503, "docasne")]:
            with self.subTest(status=status), patch.object(web, "request", return_value=Reply(status)):
                self.assertEqual(web.inspect(URL)["stav"], state)
        for refusal in (Reply(405), ConnectionResetError()):
            with patch.object(web, "request", side_effect=[refusal, Reply(200)]) as request:
                self.assertEqual(web.inspect(URL)["stav"], "ok")
                self.assertEqual(request.call_args_list, [call(URL, "HEAD", False), call(URL, "GET", False)])
        with patch.object(web, "request", return_value=Reply(429)) as request:
            rows = web.check({URL: ["a"], URL + "/b": ["b"]})
            self.assertEqual([row["stav"] for row in rows], ["docasne", "docasne"])
            request.assert_called_once()

    def test_redirect(self):
        with patch.object(web, "request", side_effect=[Reply(301, "/now#b"), Reply(200)]):
            row = web.inspect(URL)
            self.assertEqual((row["stav"], row["cil"], row["presmerovani"]), ("presun", "https://example.org/now", [301]))
        with patch.object(web, "request", side_effect=[Reply(302, URL), TimeoutError()]):
            row = web.inspect(URL)
            self.assertEqual(row["stav"], "docasne")
            self.assertNotIn("http", row)
        with patch.object(web, "request", return_value=Reply(302, URL)):
            self.assertEqual(web.inspect(URL)["stav"], "chyba")

    def test_digest(self):
        url, digest = next(iter(HASHES.items()))
        with patch.object(web, "request", side_effect=[Reply(302, URL), Reply(200, digest=digest)]) as request:
            self.assertEqual(web.inspect(url)["stav"], "presun")
            self.assertEqual(request.call_args_list, [call(url, "GET", True), call(URL, "GET", True)])
        with patch.object(web, "request", return_value=Reply(200, digest="f" * 64)):
            row, = web.check({url: ["doc/epo.md:1"]})
            self.assertEqual((row["stav"], row["ocekavano"], row["sha256"]), ("zmena", digest, "f" * 64))
            self.assertEqual(HASHES[url], digest)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                web.report([row])
            self.assertIn(f"{digest} → {'f' * 64}", output.getvalue())
            self.assertIn("doc/epo.md:1", output.getvalue())
        with patch.object(web, "request", return_value=Reply(206)):
            self.assertEqual(web.inspect(url)["stav"], "chyba")

    def test_schema_fingerprint(self):
        """Na poradi kodu priloh nezalezi, jiny kod nebo jina hodnota ve schematu otisk zmeni."""
        schema = b'<xs:length value="1"/><xs:pattern value="(PP_DAR|PP_LOTO|PP_USNEXE){1}"/>'
        self.assertEqual(fingerprint(schema), fingerprint(schema.replace(b"PP_DAR|PP_LOTO", b"PP_LOTO|PP_DAR")))
        for old, new in [(b"PP_LOTO", b"PP_UVER"), (b"PP_LOTO|", b""), (b'"1"', b'"2"')]:
            self.assertNotEqual(fingerprint(schema), fingerprint(schema.replace(old, new)), new)

    @patch.object(web, "connect")
    @patch.object(web, "HTTPConnection")
    def test_download(self, connection, connect):
        response = connection.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        response.length = 0
        response.read.return_value = b"abc"
        url = "http://example.org?x=1"
        self.assertEqual(web.request(url, "GET", True).digest, hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(connection.return_value.request.call_args.args[1], "/?x=1")
        response.length = 1
        with self.assertRaises(OSError):
            web.request(url, "GET", True)
        with patch.object(web, "MAX_BYTES", 2), self.assertRaises(ValueError):
            web.request(url, "GET", True)

    @patch.object(web, "connect")
    @patch.object(web, "HTTPConnection")
    @patch.object(web.ssl, "create_default_context")
    def test_pending_oecd_data(self, tls, connection, connect):
        response = connection.return_value.getresponse.return_value.__enter__.return_value
        response.status = 404
        response.read.return_value = b"NoRecordsFound"
        backlog = "backlog/backlog_oecd_rok_2026.md:5"
        url = web.OECD + "data/test"
        self.assertEqual(web.check({url: [backlog]})[0]["stav"], "bezdat")
        self.assertEqual(web.check({url: [backlog, "README.md:1"]})[0]["stav"], "chyba")
        self.assertEqual(web.check({URL: [backlog]})[0]["stav"], "chyba")
        response.read.return_value = b"Not found"
        self.assertEqual(web.check({url: [backlog]})[0]["stav"], "chyba")

    @patch.object(web.socket, "create_connection")
    @patch.object(web.socket, "getaddrinfo", return_value=[(0, 0, 0, "", ("127.0.0.1", 80))])
    def test_local_addresses(self, dns, connect):
        for url in ("http://user@example.org", "http://example.org:8080", URL, "http://["):
            self.assertEqual(web.check({url: ["README.md:1"]})[0]["stav"], "chyba")
        dns.assert_called_once()
        connect.assert_not_called()

    def test_exit_status(self):
        for state, code in [("presun", 0), ("docasne", 0), ("zmena", 1), ("chyba", 1)]:
            output = io.StringIO()
            with patch.object(web.sys, "argv", ["check_links.py", "--json"]), patch.object(web, "targets"), \
                    patch.object(web, "check", return_value=[{"stav": state}]), contextlib.redirect_stdout(output):
                self.assertEqual(web.main(), code)
                self.assertEqual(json.loads(output.getvalue()), [{"stav": state}])


if __name__ == "__main__":
    unittest.main()
