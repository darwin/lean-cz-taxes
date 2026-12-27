# Co když mi zákazník nezaplatí a já už DPH odvedl

Grafické studio má dvě nezaplacené faktury a z obou už odvedlo daň. Velký zákazník skončil v konkursu. Malý na dvě
písemné výzvy neodpověděl. Jména, doklady i částky jsou smyšlené.

Kdy smí studio daň dostat zpět? A co když mu správce konkursu nakonec něco vyplatí?

```alenka
verze 1
rok 2026

varianta "Zatím jen čeká"
    dph.platceOd = 01.01.2023

    dph.prodeje.katalog:
        druh = sluzba
        datum = 15.01.2026
        cisloDokladu = "FV-26-003"
        dic = CZ12345678
        zarazeni = "Grafické práce"
        puvod = "Smlouva o dílo"
        sazba = 21 %
        cena = 100 000 Kč
        sDani = ne
        splatnost = 29.01.2026
    dph.prodeje.vizitky:
        druh = sluzba
        datum = 10.02.2026
        cisloDokladu = "FV-26-009"
        dic = CZ87654321
        zarazeni = "Grafické práce"
        puvod = "Objednávka"
        sazba = 21 %
        cena = 8 000 Kč
        sDani = ne
        splatnost = 24.02.2026

varianta "Opraví daň u obou faktur" z "Zatím jen čeká"
    dph.prodeje.katalog.nedobytnost.konkurs:
        duvod = insolvence
        datum = 20.04.2026
        doruceno = 06.05.2026
        cisloDokladu = "OD-26-001"
    dph.prodeje.vizitky.nedobytnost.upominky:
        duvod = vyzvy
        datum = 05.10.2026
        doruceno = 03.12.2026
        cisloDokladu = "OD-26-002"

varianta "Správce konkursu část vyplatí" z "Opraví daň u obou faktur"
    dph.prodeje.katalog.platby.konkurs:
        datum = 12.10.2026
        castka = 24 200 Kč
        cisloDokladu = "OD-26-003"
```

```bash
./alenka dph examples/scenare/dph-nezaplaceny-prodej.md
```

| Přiznání | Čeká | Opraví daň | Správce část vyplatí |
| --- | ---: | ---: | ---: |
| Leden a únor, odvedená daň | 22 680 Kč | 22 680 Kč | 22 680 Kč |
| Květen, katalog zpět | 0 Kč | 21 000 Kč | 21 000 Kč |
| Říjen, daň z vyplacené částky | 0 Kč | 0 Kč | 4 200 Kč |
| Prosinec, vizitky zpět | 0 Kč | 1 680 Kč | 1 680 Kč |

- **U konkursu** rozhoduje den, kdy zákazník dostal opravný doklad. Soud rozhodl v dubnu, daň se vrátí až za květen.
- **Po dvou výzvách** lze v roce 2026 opravit jen malé faktury a jen v prosincovém přiznání. První varianta ten den
  ukáže předem.
- **Vyplacená částka** daň zase zvýší, a to za měsíc, kdy peníze přišly.
- **Od roku 2027** stačí po splatnosti počkat tři měsíce a na konec roku se nečeká.

Další důvody, lhůty a zápis popisuje [návod](../../doc/dph.md#nezaplacený-prodej).
