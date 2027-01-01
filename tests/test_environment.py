#!/usr/bin/env python3
"""Kontrola instalace a doplnovani v dostupnych shellech."""

from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
import os
import shutil
import subprocess
import sys
import tarfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import check_release
from fixtures import ROOT
from fixtures.scenario import ScenarioCase

import build_model
import doctor
import snapshots
from cli_parser import command_parser
from scenario_cli import main


class EnvironmentTests(ScenarioCase):
    def test_interrupt(self):
        for args, target in [(["sestav"], "build_model.build"), (["over", "plan.md", "--json"], "scenarios.compile_document")]:
            with self.subTest(args=args), patch("sys.argv", ["alenka", *args]), patch(target, side_effect=KeyboardInterrupt), \
                    redirect_stderr(StringIO()) as err, redirect_stdout(StringIO()) as out, self.assertRaises(SystemExit) as stop:
                main()
            self.assertEqual(stop.exception.code, 130)
            self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))

    def test_build(self):
        def build():
            return subprocess.run([sys.executable, ROOT / "alenka", "sestav"], cwd=self.root,
                                  env={"PATH": str(self.root)}, capture_output=True, text=True)

        missing = build()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("Nelze spustit Lake", missing.stderr)
        self.assertIn("PATH", missing.stderr)
        self.assertIn("doc/rychly-start.md", missing.stderr)
        lake = self.root / "lake"
        lake.write_text('#!/bin/sh\npwd\necho "$@"\necho chyba >&2\nexit 17\n', encoding="utf-8")
        lake.chmod(0o755)
        result = build()
        self.assertEqual(result.returncode, 17)
        self.assertEqual(result.stdout.splitlines(), [str(ROOT / "model"), "build"])
        self.assertTrue(result.stderr.startswith("chyba\n"))
        self.assertIn("./alenka diagnostika", result.stderr)

    def test_doctor(self):
        version = self.cli("--version").strip()
        self.assertRegex(version, r"^alenka [1-9][0-9]{3}\.[1-9][0-9]*(-dev)? · ")
        self.assertTrue(version.startswith(f"alenka {doctor.project_version()} · "))
        self.assertIn("alenka-model SHA-256", version)
        self.assertIn("zdroje modelu SHA-256 " + build_model.sources()[:12], version)
        result = json.loads(self.cli("diagnostika", "--json"))
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["verze"], version)
        info = json.loads(self.cli("--version", "--json"))
        self.assertEqual(info, result["identifikace"])
        self.assertEqual(info["schema"], "cz-tax.version/1")
        self.assertEqual(info["verzeAlenky"], doctor.project_version())
        self.assertEqual(info["vyvojova"], info["verzeAlenky"].endswith("-dev"))
        self.assertEqual(info["zdroje"], build_model.sources())
        self.assertEqual(info["program"], build_model.file_digest(doctor.MODEL_BIN))
        self.assertEqual(doctor.version_text(info), version)
        self.assertTrue(all(c["ok"] for c in result["kontroly"]))
        with patch("doctor.MODEL_BIN", self.root / "missing"), patch("build_model.shutil.which", return_value=None):
            failed = doctor.inspect()
        self.assertFalse(failed["ok"])
        self.assertEqual([c["stav"] for c in failed["kontroly"] if "stav" in c], ["chybi"])
        self.assertIn("./alenka sestav", failed["kontroly"][-1]["zprava"])
        self.assertIn("nedostupné", failed["verze"])
        self.assertIsNone(failed["identifikace"]["program"])

    def test_version_without_model(self):
        with patch("doctor.MODEL", self.root), patch("doctor.MODEL_BIN", self.root / "missing"), \
                patch("doctor.repository", return_value=(None, None)), patch("doctor.sources", side_effect=OSError):
            info = doctor.version_info()
            for key in ("revize", "pracovniZmeny", "zdroje", "program", "verzeAlenky", "vyvojova"):
                self.assertIsNone(info[key])
            for suffix in ("", "-dev"):
                (self.root / "lakefile.toml").write_text(f'version = "2027.10.0{suffix}"\n', encoding="utf-8")
                info = doctor.version_info()
                self.assertEqual(info["verzeAlenky"], "2027.10" + suffix)
                self.assertIs(info["vyvojova"], bool(suffix))
                self.assertIn("bez revize Git", doctor.version_text(info))

    def test_release_version(self):
        """Koncova nula patri jen Lake. Vicemistnou revizi i stav vyvoje zachovame."""
        config = self.root / "lakefile.toml"
        with patch("doctor.MODEL", self.root):
            for value in ("2027.1", "2027.2", "2027.10", "2028.1"):
                with self.subTest(version=value):
                    config.write_text(f'version = "{value}.0"\n', encoding="utf-8")
                    self.assertEqual(doctor.project_version(), value)
                    self.assertEqual(check_release.release_tag(doctor.project_version()), "v" + value)
                    config.write_text(f'version = "{value}.0-dev"\n', encoding="utf-8")
                    self.assertEqual(doctor.project_version(), value + "-dev")
                    for tag in (None, "v" + value, "v" + value + "-dev"):
                        with self.assertRaisesRegex(ValueError, "vývojová verze"):
                            check_release.check(tag)
            for value in ("27.1.0", "2027.0.0", "2027.01.0", "2027.1", "2027.1.1", "2027.1.0-rc",
                          "2027.1-dev", "2027.1.1-dev", "2027.1.0-dev.1"):
                with self.subTest(invalid=value):
                    config.write_text(f'version = "{value}"\n', encoding="utf-8")
                    self.assertEqual(doctor.project_version(), "?")
                    with self.assertRaisesRegex(ValueError, "lakefile.toml"):
                        check_release.check(None)

    def test_release_preview(self):
        """Vyvojova verze projde kontrolou zdroju, popis vydani smi vratit jen stabilni."""
        with patch("check_release.project_version", return_value="2027.10-dev") as version, \
                patch("check_release.check_documents") as documents, \
                patch("check_release.check_sources", return_value=("abcdef", 42)) as sources, \
                patch("check_release.release_notes") as notes, redirect_stderr(StringIO()) as log:
            with self.assertRaisesRegex(ValueError, "bez značky"):
                check_release.check("v2027.10", preview=True)
            self.assertIsNone(check_release.check(None, preview=True))
            documents.assert_called_once_with("2027.10-dev")
            sources.assert_called_once_with("v2027.10", preview=True, on_main=False)
            notes.assert_not_called()
            self.assertIn("2027.10-dev · zkouška zdrojů · abcdef", log.getvalue())
            with self.assertRaisesRegex(ValueError, "vývojová verze"):
                check_release.check(None, on_main=True)
            version.return_value = "2027.10"
            with self.assertRaisesRegex(ValueError, "příponou -dev"):
                check_release.check(None, preview=True)
            with self.assertRaisesRegex(ValueError, "Očekává se v2027.10"):
                check_release.check("v2027.1")
            with self.assertRaisesRegex(ValueError, "samostatně"):
                check_release.check("v2027.10", on_main=True)
            self.assertIsNone(check_release.check(None, on_main=True))
            sources.assert_called_with("v2027.10", preview=False, on_main=True)
            notes.assert_not_called()
            self.assertIs(check_release.check("v2027.10"), notes.return_value)
            sources.assert_called_with("v2027.10", preview=False, on_main=False)

    def test_release_sources(self):
        (self.root / ".git").mkdir()
        with patch("check_release.ROOT", self.root), patch("check_release.git") as git:
            git.return_value = b" M README.md"
            with self.assertRaisesRegex(ValueError, "místní změny"):
                check_release.check_sources("v2027.1", preview=True)
            git.side_effect = [b"", b"abcdef", b"v2027.1"]
            with self.assertRaisesRegex(ValueError, "v2027.1 už existuje"):
                check_release.check_sources("v2027.1", preview=True)
            git.side_effect = [b"", b"abcdef", b"v2027.1", b"123456"]
            with self.assertRaisesRegex(ValueError, "jinou revizi"):
                check_release.check_sources("v2027.1", preview=False)

    def test_main_release(self):
        """Na main musi existovat znacka presneho commitu. Pro pripravu vydani stale nemusi."""
        (self.root / ".git").mkdir()
        with patch("check_release.ROOT", self.root), patch("check_release.git") as git, \
                patch("check_release.check_archive", return_value=42), patch("check_release.ZipFile"):
            git.side_effect = [b"", b"abcdef", b""]
            with self.assertRaisesRegex(ValueError, "chybí značka vydání v2027.2"):
                check_release.check_sources("v2027.2", preview=False, on_main=True)
            git.side_effect = [b"", b"abcdef", b"v2027.2", b"123456"]
            with self.assertRaisesRegex(ValueError, "jinou revizi"):
                check_release.check_sources("v2027.2", preview=False, on_main=True)
            for on_main, tag in [(True, [b"v2027.2", b"abcdef"]), (False, [b""])]:
                git.side_effect = [b"", b"abcdef", *tag, b"alenka\0", b""]
                self.assertEqual(check_release.check_sources("v2027.2", preview=False, on_main=on_main), ("abcdef", 42))

    def test_first_release_transition(self):
        """Jednorazove smi na main pribyt pokyny a kontroly. Zdroje i puvodni znacka zustavaji stejne."""
        with patch("check_release.git") as git:
            git.side_effect = [b"123456\n", b".github/workflows/check.yml\0README.md\0"]
            self.assertTrue(check_release.first_release_transition("v2027.1", "123456", "abcdef"))
            for changes in (b"model/Main.lean\0", b"tools/doctor.py\0README.md\0", b"doc/gramatika/katalog-v1.json\0"):
                git.side_effect = [b"123456\n", changes]
                self.assertFalse(check_release.first_release_transition("v2027.1", "123456", "abcdef"))
            git.side_effect = [b"654321\n"]
            self.assertFalse(check_release.first_release_transition("v2027.1", "123456", "abcdef"))
            git.assert_called_with("merge-base", "123456", "abcdef")

    def test_snapshot_after_update(self):
        """Zmenu vydani pozname i bez Gitu. Stejny vypocet zustane shodny a snimek se neprepise."""
        plan = self.write('verze 1\nrok 2026\nvarianta Prace\n    zamestnani = 600000')
        config, saved = self.root / "lakefile.toml", self.root / "plan.json"
        data, files, _ = snapshots.read_input(plan)
        with patch("doctor.MODEL", self.root), patch("doctor.repository", return_value=(None, None)):
            config.write_text('version = "2027.1.0"\n', encoding="utf-8")
            snapshots.save(saved, snapshots.create(data, files, "dan", strict=True))
            original = saved.read_bytes()
            config.write_text('version = "2027.2.0-dev"\n', encoding="utf-8")
            result = snapshots.compare(snapshots.load(saved), summary=True)
        self.assertEqual(result["pred"]["verzeAlenky"], "2027.1")
        self.assertEqual(result["po"]["verzeAlenky"], "2027.2-dev")
        self.assertEqual(result["pred"]["kontrola"], result["po"]["kontrola"])
        self.assertTrue(result["prepocet"] and result["shodaVstupu"] and result["shodaVysledku"])
        self.assertEqual(result["poctyZmen"], {"model": 1})
        self.assertEqual(result["castkyAPlatby"], [])
        self.assertEqual(saved.read_bytes(), original)

    def test_archive_version(self):
        """Bez vlastniho Gitu neprebirame revizi z nadrazene slozky ani do snimku."""
        with patch("doctor.ROOT", self.root), patch("doctor.model_paths", return_value=[]), \
                patch("doctor.subprocess.check_output") as git:
            git.return_value = "b" * 40
            self.assertEqual(doctor.repository([]), (None, None))
            self.assertIn(" · bez revize Git · ", doctor.version_text(doctor.version_info("a" * 64, "c" * 64)))
            git.assert_not_called()
            (self.root / ".git").mkdir()
            git.side_effect = ["b" * 40, " M alenka"]
            self.assertIn(" · revize bbbbbbbbbbbb + místní změny · ", doctor.version_text(doctor.version_info("a" * 64, "c" * 64)))

    def test_release_archive(self):
        required = {"alenka", "AGENTS.md", "CLAUDE.md"}
        (self.root / "alenka").write_bytes(b"run")
        (self.root / "AGENTS.md").write_bytes(b"rules")

        def verify(executable=True, extra=None, missing=None):
            with ZipFile(BytesIO(), "w") as archive, patch.object(check_release, "REQUIRED", required):
                command = ZipInfo("alenka")
                command.external_attr = (0o100755 if executable else 0o100644) << 16
                archive.writestr(command, b"run")
                if missing != "AGENTS.md":
                    archive.writestr("AGENTS.md", b"rules")
                link = ZipInfo("CLAUDE.md")
                link.external_attr = 0o120777 << 16
                archive.writestr(link, b"AGENTS.md")
                tracked = required.copy()
                if extra:
                    archive.writestr(extra, b"")
                    tracked.add(extra)
                return check_release.check_archive(archive, tracked, self.root)

        self.assertEqual(verify(), 3)
        with self.assertRaisesRegex(ValueError, "spuštění"):
            verify(executable=False)
        with self.assertRaisesRegex(ValueError, "chybí"):
            verify(missing="AGENTS.md")
        for extra in ("report/plan.md", ".tmp/test.json", "model/.lake/build/bin/alenka-model", ".env"):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "nepatří"):
                verify(extra=extra)
        (self.root / "alenka").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "liší"):
            verify()

    def test_elan(self):
        """Bez instalace i bez spusteni lean nebo lake. Vsechny tri prikazy zastupuje tentyz soubor."""
        required = (ROOT / "model/lean-toolchain").read_text().strip()
        elan = self.root / "elan"
        elan.write_text(
            '#!/bin/sh\n'
            'echo "$PWD ${0##*/} $*" >> "$PATH/volani"\n'
            '[ "$*" = "dump-state --no-net" ] || exit 17\n'
            'echo "$STATE"\n', encoding="utf-8")
        elan.chmod(0o755)
        for name in ("lean", "lake"):
            os.link(elan, self.root / name)

        def environment(active, installed):
            tools = {"resolved_active": {"live": {"Ok": active}},
                     "installed": [{"resolved_name": name} for name in installed]}
            return {"PATH": str(self.root), "STATE": json.dumps({"toolchains": tools})}

        for env, expected in [(environment(required, []), "keStazeni"),
                              (environment(required, [required]), "pripraveno"),
                              (environment("other", [required]), "jinaVerze"),
                              ({"PATH": str(self.root), "STATE": "?"}, "neovereno")]:
            with self.subTest(state=expected), patch.dict(os.environ, env), patch("doctor.MODEL_BIN", self.root / "missing"):
                result = doctor.inspect()
                self.assertFalse(result["ok"])
                self.assertEqual([c["stav"] for c in result["kontroly"] if "stav" in c], [expected])
                self.assertIn(required, str(result))
                self.assertNotIn(str(self.root), str(result))
        conflict = subprocess.run([sys.executable, ROOT / "alenka", "sestav"], cwd=self.root,
                                  env=environment("other", [required]), capture_output=True, text=True)
        self.assertNotEqual(conflict.returncode, 0)
        self.assertIn("ELAN_TOOLCHAIN", conflict.stderr)
        self.assertEqual((self.root / "volani").read_text().splitlines(),
                         [f"{ROOT / 'model'} elan dump-state --no-net"] * 5)

    def test_missing_toolchain_file(self):
        with patch("build_model.MODEL", ROOT / "model/missing"), patch("doctor.MODEL", ROOT / "model/missing"), \
                patch("doctor.MODEL_BIN", self.root / "missing"):
            report = doctor.inspect()
        self.assertFalse(report["ok"])
        self.assertIn("model/lean-toolchain", str(report))

    def test_stale_model(self):
        with patch("build_model.sources", return_value="changed"), patch("doctor.with_quotes") as run:
            report = doctor.inspect()
            self.assertFalse(report["ok"])
            self.assertIn("./alenka sestav", str(report["kontroly"]))
            run.assert_not_called()
        with patch("build_model.STAMP", self.root / "missing"):
            self.assertFalse(doctor.inspect()["ok"])
        self.assertIn("Otisk programu", build_model.status("wrong")[1])
        with patch("build_model.shutil.which", return_value=None):
            report = doctor.inspect()
        self.assertTrue(report["ok"])
        self.assertIn("chybi", [c.get("stav") for c in report["kontroly"]])

    def test_refuse_stale_computation(self):
        source = str(ROOT / "examples/scenare/osvc.md")
        target = self.root / "plan.json"
        for args in (["spocitej", source], ["porovnej", source], ["epo", "navod", source, "--varianta", "Skutečné výdaje"],
                     ["snimek", "vytvor", source, "--vystup", str(target)]):
            with self.subTest(args=args), patch("build_model.sources", return_value="changed"), \
                    patch("sys.argv", ["alenka", *args, "--json"]), redirect_stdout(StringIO()) as out, \
                    redirect_stderr(StringIO()) as err:
                with self.assertRaises(SystemExit) as stop:
                    main()
                self.assertEqual(stop.exception.code, 1)
                self.assertEqual(out.getvalue(), "")
                issue, = json.loads(err.getvalue())["chyby"]
                self.assertEqual(issue["druh"], "sestaveni")
                self.assertIn("zdroje modelu", issue["zprava"])
                self.assertIn("./alenka sestav", issue["zprava"])
                self.assertFalse(target.exists())

    def test_build_identity(self):
        from model_cli import require_model, verified_binary
        from private_files import OutsideError
        model = self.root / "model"
        model.write_bytes(b"synthetic executable")
        model.chmod(0o755)
        stamp = self.root / "stamp.json"
        data = build_model.record(build_model.sources(), build_model.file_digest(model))
        with patch("model_cli.MODEL_BIN", model), patch("build_model.STAMP", stamp):
            for content, reason in (("{", "záznam"), (json.dumps(dict(data, system="other")), "operační systém"),
                                    (json.dumps(dict(data, architektura="other")), "architekturu")):
                stamp.write_text(content)
                with self.assertRaisesRegex(OutsideError, reason):
                    require_model()
            stamp.write_text(json.dumps(data))
            self.assertEqual(require_model(), data["program"])
            model.write_bytes(b"modified")
            with self.assertRaisesRegex(OutsideError, "Otisk programu"):
                require_model()
        verified_binary.cache_clear()

    def test_check_once_per_command(self):
        with patch("build_model.sources", wraps=build_model.sources) as sources, redirect_stdout(StringIO()):
            for command in ["spocitej", "porovnej"]:
                with patch("sys.argv", ["alenka", command, str(ROOT / "examples/scenare/osvc.md"), "--plain"]):
                    main()
            self.assertEqual(sources.call_count, 2)
            with patch("sys.argv", ["alenka", "zprava", str(ROOT / "examples/scenare/osvc.md"), "--html"]):
                main()
            self.assertEqual(sources.call_count, 3)

    def test_transfer(self):
        model = self.root / "model/.lake/build/bin/alenka-model"
        model.parent.mkdir(parents=True)
        model.write_bytes(b"synthetic executable")
        stamp = model.parent.parent / "alenka-model.build.json"
        source = self.root / "model/Main.lean"
        source.write_text("test")
        target = self.root / "test.tar.gz"
        with patch.multiple(build_model, ROOT=self.root, STAMP=stamp, MODEL_BIN=model), \
                patch("build_model.source_paths", return_value=[source]), patch("builtins.print"):
            digest = build_model.file_digest(model)
            stamp.write_text(json.dumps(build_model.record(build_model.sources(), digest)))
            build_model.package(target)
            with tarfile.open(target) as archive:
                self.assertEqual(archive.getnames(), ["model/.lake/build/bin/alenka-model",
                                                      "model/.lake/build/alenka-model.build.json"])
                info = archive.getmembers()[0]
                self.assertEqual((info.mode, info.mtime, info.uname), (0o755, 0, ""))
                self.assertEqual(archive.extractfile(info).read(), model.read_bytes())
            with self.assertRaises(FileExistsError):
                build_model.package(target)
            source.write_text("changed")
            self.assertFalse(build_model.status(digest)[0])
            with self.assertRaisesRegex(ValueError, "zdroje"):
                build_model.package(self.root / "stale.tar.gz")

    def test_repository_warning(self):
        project = self.root / "repo"
        project.mkdir()
        link = self.root / "odkaz"
        link.symlink_to(project, target_is_directory=True)
        for folder, flag in [(self.root, ""), (link, ""), (project, "--json")]:
            target = folder / ("plan-json.md" if flag else "plan.md")
            args = ["alenka", "zaloz", "--sablona", "osvc", "--rok", "2026", "--vystup", str(target)]
            with patch("private_files.PROJECT", project.resolve()), patch.object(sys, "argv", args + ([flag] if flag else [])):
                with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as result:
                    main()
                self.assertEqual(result.exception.code, 0)
                self.assertEqual("v repozitáři" in output.getvalue(), folder == link)
                if flag:
                    self.assertTrue(json.loads(output.getvalue())["ok"])
                self.assertNotIn("v repozitáři", target.read_text(encoding="utf-8"))

    def test_private_workflow(self):
        folder = self.root / "Moje plány"
        folder.mkdir()
        plan, old, new, html = [folder / p for p in ("Živnost.md", "Leden.json", "Únor.json", "Zpráva.html")]
        self.cli("zaloz", "--sablona", "osvc", "--rok", "2026", "--vystup", plan)
        original = plan.read_text(encoding="utf-8")
        questions = json.loads(self.cli("otazky", plan, "--json"))["oddily"]
        fields = {"osvc.zivnost": 1500000, "osvc.skutecneVydaje": 1000000, "pojistne.zdravotniMinimumMesicu": 12,
                  "pojistne.duchodoveHlavniMesicu": 12, "tok.prijato": 1500000, "tok.zaplaceno": 1000000}
        self.assertEqual({q["pole"] for q in questions[0]["chybi"]}, set(fields))
        for name, value in fields.items():
            original = original.replace(f"{name} = ?", f"{name} = {value} potvrzeno 2026-01-15")
        plan.write_text(original, encoding="utf-8")
        args = (plan, "--ucel", "tok", "--striktni")
        self.cli("over", *args)
        short = json.loads(self.cli("spocitej", *args, "--souhrn", "--json"))
        self.assertEqual(short["vysledky"][1]["rozdil"], 31896)
        self.cli("snimek", "vytvor", *args, "--vystup", old)
        saved = old.read_bytes()
        plan.write_text(original + '\n```alenka\nvarianta "Zakázka" z "Skutečné výdaje"\n'
                        '    osvc.zivnost = 1700000\n    tok.prijato = 1700000\n```\n', encoding="utf-8")
        self.cli("snimek", "vytvor", *args, "--vystup", new)
        self.assertFalse(json.loads(self.cli("snimek", "porovnej", old, new, "--json"))["shodaVysledku"])
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", old, "--json"))["shodaVysledku"])
        self.assertEqual(old.read_bytes(), saved)
        self.cli("zprava", *args, "--html", "--vystup", html)
        self.assertIn("Zakázka", html.read_text(encoding="utf-8"))
        self.assertEqual(set(folder.iterdir()), {plan, old, new, html})
        for path in folder.iterdir():
            self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_generated_scripts(self):
        _, commands = command_parser()
        for shell in ("fish", "zsh", "bash"):
            with self.subTest(shell=shell):
                text = self.cli("doplnovani", shell)
                for name in commands:
                    self.assertIn(name, text)
                self.assertIn("dan-celkem", text)
                if shutil.which(shell):
                    subprocess.run([shell, "-n"], input=text, text=True, check=True)

    def test_options(self):
        examples = {
            "fish": ('--no-config', 'complete -C "./alenka {args}"'),
            "bash": ('--noprofile', 'COMP_WORDS=(alenka {args}); COMP_CWORD=3; _alenka; printf "%s\\n" "${{COMPREPLY[@]}}"'),
            "zsh": ('-f', 'words=(alenka {args}); CURRENT=4; _alenka'),
        }
        for shell, (flag, command) in examples.items():
            if not shutil.which(shell):
                continue
            with self.subTest(shell=shell):
                setup = self.cli("doplnovani", shell)
                if shell == "zsh":
                    # Bez interaktivniho editoru zachytime kandidaty pred jejich filtrovanim.
                    setup = 'compdef() { :; }; compadd() { print -l -- "$@"; }\n' + setup
                for fragment, expected in (("spocitej --ucel dop", "doplatek"), ("run --purpose dop", "doplatek"),
                                           ("zaloz --sablona zam", "zamestnani"), ("init --template zam", "zamestnani"),
                                           ("epo export --na", "--nace"), ("epo check --fo", "--form"),
                                           ("epo over --fo", "--formular"), ("snimek vytvor --vy", "--vystup"),
                                           ("snimek vytvor --ou", "--out")):
                    query = command.format(args=fragment)
                    actual = subprocess.check_output([shell, flag, "-c", setup + "\n" + query], text=True)
                    self.assertIn(expected, actual.split())
                    self.assertNotIn("--detail", actual.split())


if __name__ == "__main__":
    unittest.main()
