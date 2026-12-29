"""Mistni cteni a zapis pracovniho XML EPO bez pristupu k siti a bez podani."""

from contextlib import nullcontext
from decimal import Decimal
import re
import sys
import xml.etree.ElementTree as ET

from epo_envelope import SEQUENCE, signed

FULL, SHORT = "DPFDP7", "DPFZC2"
FULL_2020 = "DPFDP5"
OLD_FULL, OLD_SHORT = "DPFDP6", "DPFZC1"
SHORT_FORMS = (SHORT, OLD_SHORT)
FORMS_BY_YEAR = {
    2020: (FULL_2020, OLD_SHORT),
    **dict.fromkeys((2021, 2022, 2023), (OLD_FULL, OLD_SHORT)),
    **dict.fromkeys((2024, 2025, 2026), (FULL, SHORT)),
}
VERSIONS = {FULL_2020: "06.03.02", FULL: "01.01.02", SHORT: "01.01.02", OLD_FULL: "03.01.01", OLD_SHORT: "03.02.03"}
# Poradi vet podle xs:sequence prislusneho schematu.
ORDER = {
    FULL: "D P O S A B T c U C E F G H I V J W R L M N b d UA UB UC UD UE X Y e Z T1 T2 T3 T4 T5 T6".split(),
    SHORT: "D P O S A B T1 T2 T3 T4 T5 T6 R N b".split(),
}
ORDER.update({FULL_2020: ORDER[FULL][:ORDER[FULL].index("Z")], OLD_FULL: ORDER[FULL], OLD_SHORT: ORDER[SHORT]})
SINGLE = set("D P O S B T U V W N Z".split())
MAX_SIZE = 32 * 1024 * 1024
RELEASE = re.compile(r"[0-9]{1,2}(?:\.[0-9]{1,2}){1,2}")
NUMBER = re.compile(r"[+-]?[0-9]{1,14}(?:[.,][0-9]{1,4})?")


def release(version):
    return tuple(map(int, version.split(".")))


def parse(raw):
    """Odmitneme DTD pred rozborem. Do chyb nikdy nekopirujeme zadne casti XML."""
    try:
        match = re.match(br"""(?:\xef\xbb\xbf)?<\?xml\s+[^?]*?encoding\s*=\s*['"]([\w-]+)['"]""", raw, re.I)
        encoding = match[1].lower() if match else b"utf-8"
        codec = {b"utf-8": "utf-8-sig", b"windows-1250": "cp1250", b"iso-8859-2": "iso-8859-2"}.get(encoding)
        if not codec:
            raise ValueError("Použijte XML v UTF-8, Windows-1250 nebo ISO-8859-2.")
        text = raw.decode(codec)
        if "\0" in text or "<!DOCTYPE" in text or "<!ENTITY" in text:
            raise ValueError("Nelze načíst XML s DTD, vlastními entitami nebo nulovými bajty.")
        return ET.fromstring(text)
    except (UnicodeError, ET.ParseError, LookupError):
        raise ValueError("Nelze načíst XML. Zvolte přiznání uložené z EPO.") from None


def unwrap(raw):
    """Potvrzeni podatelny ma puvodni soubor sestnactkove v Data. I ten muze byt podepsany."""
    root = parse(signed(raw) if raw[:1] == bytes([SEQUENCE]) else raw)
    data = root.find("Data") if root.tag == "Pisemnost" else None
    if data is None:
        return root
    try:
        raw = bytes.fromhex(data.text or "")
    except ValueError:
        raise ValueError("Potvrzení neobsahuje čitelné podání. Stáhněte přiznání z EPO jako XML.") from None
    return unwrap(raw)


def read(path):
    """XML, podepsany soubor i potvrzeni podatelny. Bez cesty cteme jeden dokument ze standardniho vstupu."""
    try:
        with (path.open("rb") if path is not None else nullcontext(sys.stdin.buffer)) as stream:
            raw = stream.read(MAX_SIZE + 1)
    except OSError:
        raise ValueError("Přiznání nelze přečíst. Zkontrolujte cestu a oprávnění.") from None
    if path is None and not raw:
        raise ValueError("Na standardním vstupu chybí přiznání z EPO.")
    if len(raw) > MAX_SIZE:
        raise ValueError("Soubor přesahuje 32 MiB. Uložte přiznání z EPO bez velkých příloh.")
    root = unwrap(raw)
    if root.tag != "Pisemnost" or len(root) not in (1, 2) or (len(root) == 2 and root[1].tag != "Kontrola"):
        raise ValueError("Očekávám jedinou písemnost EPO ve formátu XML nebo P7S.")
    form = root[0]
    if form.tag not in ORDER:
        raise ValueError("Podporováno je pouze přiznání fyzických osob DPFDP5, DPFDP6, DPFZC1, DPFDP7 nebo DPFZC2.")
    # Cislo je nepovinne a podana priznani ho s upravou struktury menit nemusi. Mapa radku plati i pro nizsi.
    written, version = form.get("verzePis"), VERSIONS[form.tag]
    if written and (not RELEASE.fullmatch(written) or release(written) > release(version)):
        raise ValueError(f"Nepodporovaná verze XML. Čteme strukturu {version} a starší.")
    if len(form) > 5000 or any(item.tag != "Prilohy" and len(item) for item in form):
        raise ValueError("Neplatná struktura vět EPO.")
    known = {"Veta" + code for code in ORDER[form.tag]} | {"Prilohy"}
    if any(item.tag not in known for item in form):
        raise ValueError("XML obsahuje větu mimo podporovanou strukturu EPO.")
    for tag in ["Veta" + code for code in SINGLE] + ["Prilohy"]:
        if len(form.findall(tag)) > 1:
            raise ValueError(f"V XML se opakuje {tag}.")
    attachments = form.find("Prilohy")
    if attachments is not None and any(len(node) or node.tag not in ("ObecnaPriloha", "PredepsanaPriloha")
                                       for node in attachments):
        raise ValueError("Nepodporovaná struktura příloh.")
    header = form.find("VetaD")
    if header is None or not re.fullmatch(r"[0-9]{4}", header.get("rok", "")):
        raise ValueError("Chybí VetaD s platným rokem přiznání.")
    if header.get("dokument", form.tag[3:]) != form.tag[3:] or header.get("k_uladis", "DPF") != "DPF":
        raise ValueError("Druh dokumentu ve VetaD nesouhlasí s formulářem.")
    if header.get("dap_typ", "B") not in ("B", "O") or header.get("duvpoddapdpf"):
        raise ValueError("Podporováno je řádné přiznání nebo jeho oprava za celý rok.")
    year = int(header.get("rok"))
    for attr, day, month in [("zdobd_od", "0?1", "0?1"), ("zdobd_do", "31", "12")]:
        value = header.get(attr)
        if value and not re.fullmatch(rf"{day}\.{month}\.{year}", value):
            raise ValueError("Období přiznání neodpovídá celému roku ve VetaD.")
    return form


def value(item, attr):
    """Vracime jen hodnoty z vybranych poli. Prazdne pole neni nula."""
    if item is None or not item.get(attr, "").strip():
        return None
    raw = item.get(attr).strip()
    if attr in ("vyd7proc", "vyd9proc"):
        if raw in ("A", "N"):
            return raw
    elif NUMBER.fullmatch(raw):
        # Popis rozhrani predepisuje tecku, podana priznani ale maji i desetinnou carku.
        return Decimal(raw.replace(",", "."))
    raise ValueError(f"Neplatná hodnota pole {item.tag}.{attr} v XML.")


def encode(number):
    if isinstance(number, str):
        return number
    if number == int(number):
        return str(int(number))
    return format(number, "f")


def new(form, year):
    doc = ET.Element(form, verzePis=VERSIONS[form])
    header = ET.SubElement(doc, "VetaD", dokument=form[3:], k_uladis="DPF", rok=str(year),
                           zdobd_od=f"01.01.{year}", zdobd_do=f"31.12.{year}", dap_typ="B", pln_moc="N")
    if form not in SHORT_FORMS:
        header.set("audit", "N")
    return doc


def xml_bytes(form):
    # Puvodni kontrolni protokol se na pozmenenou pisemnost nevztahuje.
    root = ET.Element("Pisemnost", nazevSW="lean-cz-taxes")
    root.append(form)
    order = ["Veta" + code for code in ORDER[form.tag]] + ["Prilohy"]
    form[:] = sorted(form, key=lambda node: order.index(node.tag))
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def serialize(form):
    return xml_bytes(form).decode("utf-8")
