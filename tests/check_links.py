#!/usr/bin/env python3
"""Kontrola webovych odkazu a historickych souboru z projektove dokumentace."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
from http.client import HTTPConnection, HTTPException
from ipaddress import ip_address
import json
import re
import socket
import ssl
import subprocess
import sys
import time
from typing import NamedTuple, Optional
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit

from fixtures import ROOT
from fixtures.markdown import anchors, links
from fixtures.web import HASHES

from check_markdown import documents

HISTORY = re.compile(r"https://github\.com/darwin/lean-cz-taxes/blob/([a-f0-9]{40})/([^?#]+)(?:#(.*))?")
COMMIT = re.compile(r"https://github\.com/darwin/lean-cz-taxes/commit/([a-f0-9]{40})")
MAX_BYTES = 16 * 1024 * 1024
LABELS = {"chyba": "chyba", "zmena": "změna obsahu", "docasne": "dočasně nedostupné", "bezdat": "dosud bez dat",
          "omezeno": "omezený přístup", "presun": "přesměrování", "historie": "ověřeno v Gitu", "ok": "dostupné"}
FAILURES = {"chyba", "zmena"}
PRIORITY = {"doc/rychly-start.md", "doc/epo.md"}
FORM_PAGES = ("https://adisspr.mfcr.cz/", "https://eportal.cssz.gov.cz/tiskopis", "https://portal.cpzp.cz/",
              "https://financnisprava.gov.cz/cs/dane/danove-tiskopisy", "https://www.vzp.cz/platci/formulare/")
OECD = "https://sdmx.oecd.org/public/rest/"


class Reply(NamedTuple):
    status: int
    target: Optional[str] = None
    digest: Optional[str] = None
    no_records: bool = False


def targets(scope):
    """Cteme jen verzovane dokumenty. Kotvu overime u historie, web ji na server neposila."""
    tracked = set(subprocess.check_output(["git", "ls-files", "-z", "--", "*.md"], cwd=ROOT,
                                          encoding="utf-8").split("\0"))
    found = defaultdict(set)
    core = set(HASHES)
    for path in documents():
        name = path.relative_to(ROOT).as_posix()
        if name not in tracked or path.is_symlink():
            continue
        for line, raw in links(path.read_text(encoding="utf-8")):
            url = raw.strip("<>")
            if not url.startswith(("https://", "http://")):
                continue
            if HISTORY.fullmatch(url) or COMMIT.fullmatch(url):
                core.add(url)
            elif scope == "history":
                continue
            else:
                url = url.partition("#")[0]
                if name in PRIORITY or url.startswith(FORM_PAGES):
                    core.add(url)
            found[url].add(f"{name}:{line}")
    return {url: sorted(locations) for url, locations in sorted(found.items()) if scope != "core" or url in core}


def committed(revision):
    """Commit musi lezet v historii HEAD. Prepsany commit totiz v mistnim repozitari jeste nejakou dobu zustava."""
    proc = subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], cwd=ROOT, capture_output=True)
    if proc.returncode:
        return dict(stav="chyba", duvod=f"Commit {revision} není v historii. Ověřte úplnost historie Gitu.")
    return dict(stav="historie")


def historical(match):
    revision, path, fragment = match.groups()
    ref = f"{revision}:{unquote(path)}"
    proc = subprocess.run(["git", "show", ref], cwd=ROOT, capture_output=True)
    if proc.returncode:
        return dict(stav="chyba", duvod=f"Chybí {ref}. Ověřte úplnost historie Gitu.")
    if fragment:
        fragment = unquote(fragment)
        if lines := re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment):
            valid = 1 <= int(lines[1]) <= int(lines[2] or lines[1]) <= len(proc.stdout.splitlines())
        else:
            valid = fragment in anchors(proc.stdout.decode("utf-8"))
        if not valid:
            return dict(stav="chyba", duvod=f"V historickém souboru chybí kotva {fragment}.")
    return dict(stav="historie")


def connect(host, port):
    """Pro spojeni pouzijeme primo overenou IP, vcetne kazdeho presmerovani."""
    failure = OSError("Chybí adresa serveru.")
    for *_, address in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM):
        ip = ip_address(address[0])
        if not ip.is_global or ip.is_multicast:
            raise ValueError("Cíl není veřejná adresa.")
        try:
            return socket.create_connection((str(ip), port), timeout=12)
        except OSError as error:
            failure = error
    raise failure


def request(url, method, digest):
    """Cele telo odpovedi potrebujeme jen pro porovnani otisku."""
    parts = urlsplit(url)
    if (parts.scheme not in ("https", "http") or not parts.hostname or parts.username is not None
            or parts.port not in (None, 80, 443)):
        raise ValueError("Odkaz musí vést na veřejný web bez přihlašovacích údajů.")
    secure = parts.scheme == "https"
    port = parts.port or (443 if secure else 80)
    client = HTTPConnection(parts.hostname, port)
    try:
        client.sock = connect(parts.hostname, port)
        if secure:
            client.sock = ssl.create_default_context().wrap_socket(client.sock, server_hostname=parts.hostname)
        path = (parts.path or "/") + ("?" + parts.query if parts.query else "")
        headers = {"Host": parts.netloc.encode("idna"), "User-Agent": "lean-cz-taxes documentation check"}
        client.request(method, quote(path, safe="/%?=&:;,+@!$'()*~-"), headers=headers)
        with client.getresponse() as response:
            if digest and response.status == 200:
                content = response.read(MAX_BYTES + 1)
                if len(content) > MAX_BYTES:
                    raise ValueError("Podklad překročil limit 16 MiB.")
                if response.length:
                    raise OSError("Server odeslal jen část souboru.")
                return Reply(200, digest=hashlib.sha256(content).hexdigest())
            if method == "GET" and response.status == 404 and url.startswith(OECD):
                return Reply(404, no_records=response.read(64).strip() == b"NoRecordsFound")
            return Reply(response.status, response.getheader("Location"))
    finally:
        client.close()


def probe(url, digest):
    if not digest:
        # Nektere servery HEAD odmitnou nebo spoje rovnou uzavrou.
        try:
            reply = request(url, "HEAD", False)
            if reply.status < 400 or reply.status == 429:
                return reply
        except ConnectionResetError:
            pass
    return request(url, "GET", digest)


def inspect(url):
    expected = HASHES.get(url)
    current = url
    result = {}
    try:
        for _ in range(6):
            reply = probe(current, bool(expected))
            status = reply.status
            if status in (301, 302, 303, 307, 308) and reply.target:
                current = urldefrag(urljoin(current, reply.target)).url
                result["cil"] = current
                result.setdefault("presmerovani", []).append(status)
                continue
            result["http"] = status
            if reply.no_records:
                return dict(result, stav="bezdat", duvod="OECD vrátila NoRecordsFound.")
            if 200 <= status < 300:
                if expected:
                    if not reply.digest:
                        return dict(result, stav="chyba", duvod="Chybí úplný obsah souboru.")
                    result["sha256"] = reply.digest
                    if reply.digest != expected:
                        return dict(result, stav="zmena", ocekavano=expected, duvod="Změnil se otisk souboru.")
                return dict(result, stav="presun" if "cil" in result else "ok")
            if status in (401, 403, 451):
                return dict(result, stav="omezeno")
            if status in (408, 425, 429) or status >= 500:
                return dict(result, stav="docasne")
            return dict(result, stav="chyba")
        return dict(result, stav="chyba", duvod="Příliš mnoho přesměrování.")
    except (OSError, HTTPException) as error:
        return dict(result, stav="docasne", duvod=str(error))
    except ValueError as error:
        return dict(result, stav="chyba", duvod=str(error))


def check_host(urls):
    """Pozadavky na stejny web radi za sebe a respektuji omezeni poctu pozadavku."""
    results = {}
    limited = False
    for index, url in enumerate(urls):
        if limited:
            results[url] = dict(stav="docasne", duvod="Vynecháno po HTTP 429 na témže webu.")
            continue
        if index:
            time.sleep(0.25)
        results[url] = inspect(url)
        limited = results[url].get("http") == 429
    return results


def check(locations):
    results = {}
    hosts = defaultdict(list)
    for url in locations:
        try:
            if match := HISTORY.fullmatch(url):
                results[url] = historical(match)
            elif match := COMMIT.fullmatch(url):
                results[url] = committed(match[1])
            else:
                hosts[urlsplit(url).hostname].append(url)
        except ValueError as error:
            results[url] = dict(stav="chyba", duvod=str(error))
    with ThreadPoolExecutor(max_workers=6) as pool:
        for group in pool.map(check_host, hosts.values()):
            results.update(group)
    rows = []
    for url, sites in locations.items():
        result = results[url]
        # Chybejici data jsou ocekavana jen u polozky cekajici na vydani OECD.
        if result["stav"] == "bezdat" and not all(s.startswith("backlog/backlog_oecd_rok_2026.md:") for s in sites):
            result["stav"] = "chyba"
        rows.append(dict(url=url, mista=sites, **result))
    return rows


def report(rows):
    counts = Counter(row["stav"] for row in rows)
    print(f"Cílů celkem {len(rows)}")
    for key, label in LABELS.items():
        if counts[key]:
            print(f"{counts[key]:5}  {label}")
    pinned = [row for row in rows if row["url"] in HASHES]
    if pinned:
        matches = sum(row.get("sha256") == HASHES[row["url"]] for row in pinned)
        print(f"Shodné otisky SHA-256 u {matches} z {len(pinned)} souborů.")
    for row in sorted(rows, key=lambda row: row["stav"] not in FAILURES):
        if row["stav"] in ("ok", "historie"):
            continue
        codes = row.get("presmerovani", []) + ([row["http"]] if "http" in row else [])
        status = " HTTP " + " → ".join(map(str, codes)) if codes else ""
        print(f"\n{LABELS[row['stav']].capitalize()}{status} · {row['url']}")
        if "cil" in row:
            print(f"  → {row['cil']}")
        if "duvod" in row:
            print("  " + row["duvod"])
        if "ocekavano" in row:
            print(f"  SHA-256 {row['ocekavano']} → {row['sha256']}")
        print("  " + ", ".join(row["mista"]))


def main():
    parser = argparse.ArgumentParser(description="Prověřit odkazy v dokumentaci projektu.")
    parser.add_argument("--scope", choices=("all", "core", "history"), default="all",
                        help="vše, instalace a formuláře včetně historie, nebo jen historie Gitu")
    parser.add_argument("--json", action="store_true", help="všechny výsledky v JSON")
    args = parser.parse_args()
    rows = check(targets(args.scope))
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        report(rows)
    return int(not rows or any(row["stav"] in FAILURES for row in rows))


if __name__ == "__main__":
    sys.exit(main())
