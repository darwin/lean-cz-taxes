# Jeden mezisoučet pro všechny srážky

V této smyšlené rekapitulaci vidím dividendu 100 EUR a náhradu dividendy 10 EUR na samostatných řádcích.
Za všechny tři srážky včetně srážky z úroku uvádí výpis jedinou částku −16,80 EUR.
Přepíšu ji do [jedné buňky](srazky/mezisoucty.csv). Rozpis jednotlivých srážek pochází z pohybů na účtu.

Srážka 15 EUR je už v [řádku dividendy](rekapitulace/dividendy.csv).
V [dalších pohybech](srazky/pohyby.csv) mám náhradu dividendy se srážkou 1,50 EUR a úrok se srážkou
0,30 EUR. Tyto pohyby kontroluji v hotovosti. Jejich daňové posouzení vedu v samostatných rozpisech.

```alenka
verze 1
rok 2026
varianta Srážky
    investicniVypis.metodaKurzu = denni
    investicniVypis.zaklad = obecny
    investicniVypis.udalosti = csv rekapitulace/dividendy.csv
    investicniVypis.pohyby = csv srazky/pohyby.csv
    investicniVypis.zustatky.eura:
        mena = EUR
        pocatek = 0
        konec = 95,20
    investicniVypis.mezisoucty = csv srazky/mezisoucty.csv
    investicniVypis.posouzeni.nahradaDividendy = "Soupis náhrad N1"
    investicniVypis.posouzeni.srazkaNahrady = "Srážka k náhradě N1"
    investicniVypis.posouzeni.urok = "Soupis úroků U1"
    investicniVypis.posouzeni.srazkaUroku = "Srážka k úroku U1"
```

<!-- overit -->
```bash
./alenka kontrakty examples/scenare/srazky.md --striktni
```

Kontrola sečte šest pohybů a ověří zůstatek 95,20 EUR. U společného mezisoučtu uvidíte v JSON
`pocet` 3 a `rozdil` 0. Záměnu dvou srážek uvnitř skupiny samotný součet neodhalí.
Podrobnosti popisuje [kontrola mezisoučtů](../../doc/kontrakty.md#kontrola-mezisoučtů).
