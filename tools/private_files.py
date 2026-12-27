"""Soubory zadane na prikazove radce. Jejich chyba nema radek ani sloupec ve scenari."""

import os
from pathlib import Path

from terminal import safe

PROJECT = Path(__file__).resolve().parents[1]


def saved_message(message, path, term):
    """Pro lidske potvrzeni zapisu. Vystup pro stroj a obsah souboru zustavaji nedotcene."""
    if not path.resolve().is_relative_to(PROJECT):
        return message
    warning = "Soubor je v repozitáři Alenky. Soukromé údaje uchovávejte mimo něj a nezahrnujte je do commitu."
    return message + "\n" + (term.line(warning, "warn") if term else warning)


class OutsideError(OSError):
    """Chyba mimo obsah scenare, treba cilova cesta nebo chybejici sestaveni. Druh cte strojovy vystup.

    Neni to ValueError, protoze tem prikazy prirazuji misto ve scenari.
    """

    def __init__(self, message, kind="soubor"):
        super().__init__(message)
        self.kind = kind


def reason(error, missing):
    """Bezne duvody cesky. Vnitrni podoba vyjimky do hlaseni nepatri."""
    if isinstance(error, FileNotFoundError):
        return missing
    if isinstance(error, PermissionError):
        return "Chybí oprávnění."
    if isinstance(error, IsADirectoryError):
        return "Cesta vede na složku."
    if isinstance(error, NotADirectoryError):
        return "Součást cesty není složka."
    return error.strerror or str(error)


def read_private(path):
    try:
        return path.read_bytes()
    except OSError as error:
        raise OutsideError(f"Nelze přečíst {safe(path)}. {reason(error, 'Soubor neexistuje.')}") from None


def write_private(path, text):
    """Vyhradni zapis noveho soukromeho souboru."""
    def failed(error):
        return OutsideError(f"Nelze uložit {safe(path)}. {reason(error, 'Složka neexistuje.')}")

    # Rezim x odmitne i symbolicky odkaz. Opravneni nastavime uz pri vytvoreni.
    try:
        stream = open(path, "x", encoding="utf-8", opener=lambda name, flags: os.open(name, flags, 0o600))
    except FileExistsError:
        raise OutsideError(f"Cíl {safe(path)} už existuje. Zvolte jiný název souboru.") from None
    except OSError as error:
        raise failed(error) from None
    try:
        with stream:
            stream.write(text)
    except KeyboardInterrupt:
        path.unlink(missing_ok=True)
        raise
    except OSError as error:
        path.unlink(missing_ok=True)
        raise failed(error) from None
