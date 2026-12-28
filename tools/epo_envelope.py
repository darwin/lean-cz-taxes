"""Obsah podepsaneho souboru P7S z EPO. Vlozena data jen vyjmeme, platnost podpisu neoverujeme."""

SEQUENCE, CONTENT, WHOLE, CHUNKED = 0x30, 0xA0, 0x04, 0x24
END = b"\0\0"


def header(raw, at):
    """Znacka, zacatek a konec obsahu prvku v kodovani BER. Neurcita delka konec predem neudava."""
    tag, size = raw[at], raw[at + 1]
    at += 2
    if size == 0x80:
        return tag, at, None
    if size > 0x80:
        count = size - 0x80
        size = int.from_bytes(raw[at:at + count], "big")
        at += count
    if at + size > len(raw):
        raise ValueError(at)
    return tag, at, at + size


def closed(raw, at, stop):
    return raw[at:at + 2] == END if stop is None else at >= stop


def after(raw, at):
    """Pozice za prvkem. Pri neurcite delce projdeme vnorene prvky az k ukoncovaci dvojici nul."""
    _, at, stop = header(raw, at)
    if stop is not None:
        return stop
    while not closed(raw, at, stop):
        at = after(raw, at)
    return at + len(END)


def enter(raw, at, expected):
    tag, at, _ = header(raw, at)
    if tag != expected:
        raise ValueError(at)
    return at


def octets(raw, at):
    """Bajty vlozeneho souboru. Pri prubeznem podepisovani byvaji rozdelene na vice casti."""
    tag, at, stop = header(raw, at)
    if tag == WHOLE and stop is not None:
        return raw[at:stop]
    if tag != CHUNKED:
        raise ValueError(at)
    parts = []
    while not closed(raw, at, stop):
        parts.append(octets(raw, at))
        at = after(raw, at)
    return b"".join(parts)


def signed(raw):
    """Projdeme SignedData (RFC 5652) k vlozenym datum. Certifikaty ani podpisy za nimi necteme."""
    try:
        at = after(raw, enter(raw, 0, SEQUENCE))  # za typ obalky
        at = enter(raw, enter(raw, at, CONTENT), SEQUENCE)
        at = after(raw, after(raw, at))  # za verzi a algoritmy otisku
        at = after(raw, enter(raw, at, SEQUENCE))  # za typ vlozenych dat
        return octets(raw, enter(raw, at, CONTENT))
    except (IndexError, ValueError, RecursionError):
        raise ValueError("Podepsaný soubor nelze přečíst. Zvolte potvrzení podání P7S nebo XML z EPO.") from None
