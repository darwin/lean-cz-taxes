# Co když mi schválí oddlužení a z nezaplacené faktury jsem odečetl DPH

Truhlář koupil v lednu dřevo za 121 000 Kč včetně daně a odečetl si 21 000 Kč. Faktura byla splatná 31. ledna a zůstala
nezaplacená. Soud mu 20. dubna schválil oddlužení, podle kterého má dodavatel dostat 36 300 Kč. Jméno, doklady i částky
jsou smyšlené.

Kdy a kolik z odpočtu vrátí? A co se změní, když správce dodavateli vyplatí víc?

```alenka
verze 1
rok 2026

varianta "Bez oddlužení"
    dph.platceOd = 01.01.2023

    dph.nakupy.drevo:
        datum = 10.01.2026
        doruceno = 10.01.2026
        cisloDokladu = "FV-26-014"
        dic = CZ12345678
        ucel = plny
        sazba = 21 %
        zaklad = 100 000 Kč
        dan = 21 000 Kč
        splatnost = 31.01.2026
        uplatneni.leden:
            obdobi = 31.01.2026
            castka = 21 000 Kč

varianta "Schválené oddlužení" z "Bez oddlužení"
    dph.nakupy.drevo.nedobytnost.oddluzeni:
        datum = 20.04.2026
        neobdrzeno = 84 700 Kč
        doruceno = 28.04.2026
        cisloDokladu = "OD-26-003"

varianta "Správce v září vyplatí víc" z "Schválené oddlužení"
    dph.nakupy.drevo.platby.spravce:
        datum = 15.09.2026
        castka = 60 500 Kč

varianta "V listopadu přijde opravný doklad" z "Správce v září vyplatí víc"
    dph.nakupy.drevo.nedobytnost.vyplata:
        datum = 15.09.2026
        doruceno = 12.11.2026
        cisloDokladu = "OD-26-008"
```

```bash
./alenka dph examples/scenare/dph-oddluzeni.md
```

| Změna odpočtu v přiznání za | Duben | Červenec | Září | Listopad |
| --- | ---: | ---: | ---: | ---: |
| Bez oddlužení | 0 Kč | −21 000 Kč | 0 Kč | 0 Kč |
| Schválené oddlužení | −14 700 Kč | −6 300 Kč | 0 Kč | 0 Kč |
| Správce v září vyplatí víc | −14 700 Kč | −6 300 Kč | 6 300 Kč | 0 Kč |
| V listopadu přijde opravný doklad | −14 700 Kč | −6 300 Kč | 6 300 Kč | 4 200 Kč |

- **V dubnu** truhlář vrátí daň z 84 700 Kč, které dodavatel podle oddlužení nedostane. Rozhoduje den, kdy se
  o schválení dozvěděl. Na doklad od dodavatele nečeká.
- **V červenci** uplyne lhůta pro zaplacení. Vrátí proto i zbytek odpočtu, protože nezaplatil ještě nic.
- **V září** správce vyplatí 60 500 Kč. Hned se vrátí jen část odpočtu, kterou truhlář ztratil kvůli lhůtě.
- **V listopadu** přijde opravný doklad a truhlář si zvýší i zbytek. Bez něj by musel čekat a výpis by na to upozornil.

Jak opravu dodavatele zapsat, vysvětluje [návod](../../doc/dph.md#když-dodavatel-opraví-svou-daň).
