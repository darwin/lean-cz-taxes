"""Spousteni prikazu na pseudoterminalu s danou sirkou a barvami."""

from concurrent.futures import ThreadPoolExecutor
import errno
import fcntl
import os
import re
import shlex
import struct
import subprocess
import termios

from . import ROOT
from .scenario import EXAMPLES, ScenarioCase
from terminal import Terminal, width

OSVC = EXAMPLES / "osvc.md"
PLAN = ROOT / "examples/denik/2026/plan.md"
YEARS = ROOT / "examples/denik/vyhled.md"
COLOR = re.compile(r"\033\[[0-9;]*m")


def read_terminal(master):
    """Linux ukonci cteni EIO, macOS koncem proudu."""
    chunks = []
    try:
        while True:
            try:
                chunk = os.read(master, 8192)
            except OSError as error:
                if error.errno == errno.EIO:
                    break
                raise
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks).decode("utf-8")
    finally:
        os.close(master)


class TerminalCase(ScenarioCase):
    def tty(self, *args, columns=80, stderr=False, status=0, answers=None, **env):
        environment = dict(os.environ, TERM="xterm-256color")
        for key in ("NO_COLOR", "COLUMNS", "FORCE_COLOR"):
            environment.pop(key, None)
        environment.update(env)
        master, slave = os.openpty()
        # macOS pri plnem vystupnim bufferu nekdy prelozi LF na CR CR LF.
        # Cteme presne znaky programu vcetne vlastnich CR ukazatele prubehu.
        attributes = termios.tcgetattr(slave)
        attributes[1] &= ~termios.ONLCR
        termios.tcsetattr(slave, termios.TCSANOW, attributes)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, columns, 0, 0))
        # Pseudoterminal cteme soubezne i pro vystupy vetsi nez jeho vyrovnavaci pamet.
        with ThreadPoolExecutor(1) as pool:
            result = pool.submit(read_terminal, master)
            try:
                if answers is not None:
                    os.write(master, answers.encode("utf-8"))
                proc = subprocess.run([ROOT / "alenka", *args], cwd=self.root, env=environment,
                                      stdin=slave if answers is not None else subprocess.DEVNULL,
                                      stdout=subprocess.PIPE if stderr else slave,
                                      stderr=slave if stderr else subprocess.PIPE, timeout=8 if answers is not None else 90)
            finally:
                os.close(slave)
            output = result.result(timeout=5)
        self.assertEqual(proc.returncode, status, (output[:400], proc.stderr))
        return output, (proc.stdout if stderr else proc.stderr).decode("utf-8")

    def fits(self, output, columns):
        for line in COLOR.sub("", output).splitlines():
            self.assertLessEqual(width(line), columns, line)

    def assert_command(self, output, command, path, *, columns=80, label=None):
        """Cesta k programu muze zalomit i mezeru pred nazvem prikazu."""
        expected = shlex.join([str(ROOT / "alenka"), command, str(path)])
        term = Terminal(columns, False)
        hint = term.pair(label, expected) if label else term.line(expected)
        self.assertIn(f"\n{hint}\n", COLOR.sub("", output))
