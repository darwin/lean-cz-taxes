"""Vyhradni zapis noveho soukromeho souboru."""

import os


def write_private(path, text):
    # Rezim x odmitne i symbolicky odkaz. Opravneni nastavime uz pri vytvoreni.
    try:
        stream = open(path, "x", encoding="utf-8", opener=lambda name, flags: os.open(name, flags, 0o600))
    except FileExistsError:
        raise ValueError("Cíl už existuje. Zvolte jiný název souboru.") from None
    try:
        with stream:
            stream.write(text)
    except (OSError, KeyboardInterrupt):
        path.unlink(missing_ok=True)
        raise
