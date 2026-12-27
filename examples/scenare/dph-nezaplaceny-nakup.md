# Co když nezaplatím fakturu, ze které jsem odečetl DPH

Tiskárna koupila v lednu papír za 121 000 Kč včetně daně a hned si odečetla 21 000 Kč. Faktura byla splatná 31. ledna.
Peníze ale chybí, protože velký zákazník platí až na podzim. Jméno, doklady i částky jsou smyšlené.

Do kdy musí zaplatit, aby odpočet nevracela? A co se stane, když zaplatí jen část?

```alenka
verze 1
rok 2026

varianta "Zaplatí v červenci"
    dph.platceOd = 01.01.2023

    dph.nakupy.papir:
        datum = 10.01.2026
        doruceno = 10.01.2026
        cisloDokladu = "FV-26-014"
        dic = CZ12345678
        ucel = plny
        sazba = 21 %
        zaklad = 100 000 Kč
        dan = 21 000 Kč
        splatnost = 31.01.2026
        zaplaceno = 31.07.2026
        uplatneni.leden:
            obdobi = 31.01.2026
            castka = 21 000 Kč

varianta "Zaplatí až v září" z "Zaplatí v červenci"
    dph.nakupy.papir.zaplaceno = 15.09.2026

varianta "Polovinu v červenci, zbytek v listopadu" z "Zaplatí v červenci"
    odeber dph.nakupy.papir.zaplaceno
    dph.nakupy.papir.platby.prvni:
        datum = 20.07.2026
        castka = 60 500 Kč
    dph.nakupy.papir.platby.druha:
        datum = 10.11.2026
        castka = 60 500 Kč

varianta "Letos nezaplatí" z "Zaplatí v červenci"
    odeber dph.nakupy.papir.zaplaceno
```

```bash
./alenka dph examples/scenare/dph-nezaplaceny-nakup.md
```

| Kdy zaplatí | Vrátí v červencovém přiznání | Dostane zpět |
| --- | ---: | ---: |
| 31. července | 0 Kč | 0 Kč |
| 15. září | 21 000 Kč | 21 000 Kč za září |
| Polovinu v červenci, zbytek v listopadu | 10 500 Kč | 10 500 Kč za listopad |
| Letos vůbec | 21 000 Kč | 0 Kč |

- **Lhůta** je šest měsíců po měsíci splatnosti. Fakturu splatnou v lednu proto stačí zaplatit do konce července.
- **Vrácená daň** se platí s přiznáním za červenec, tedy do 25. srpna.
- **Po zaplacení** si tiskárna odpočet zase zvýší. Stihnout to musí v přiznání podaném do konce roku 2028.
- **Kontrolní hlášení** uvede obě změny u původní faktury s příznakem P.
- **U nákupů od ledna 2027** je lhůta jen tři měsíce.

Jak splatnost a platby zapsat, vysvětluje [návod](../../doc/dph.md#nezaplacený-nákup).
