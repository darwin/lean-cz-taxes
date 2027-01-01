"""Radky ulozenych zaznamu z EPO a synteticke obalky podanych priznani."""


def archived_row(field):
    if field.tag == "VetaA":
        return "děti: " + field.label + ", měsíců"
    if field.row in ("B", "Děti"):
        # Kazdy soucet a prepinac bez vlastniho cisla radku rozlisi nazev pole v XML.
        return field.xml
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
