# Ověření zůstatků po měnách

Na jednom účtu mám ve smyšleném ročním výpisu hotovost v korunách a eurech. [Zůstatky a hrubé obraty](kontrakty/zustatky.csv)
přebírám z rekapitulace účtu nezávisle na [pohybech](kontrakty/udalosti.csv) a [poplatku](kontrakty/poplatky.csv).
Počáteční pozice jsou prázdné. Používám stejný příklad jako v [kontrole kontraktů](kontrakty.md).

Přepis si lze vyzkoušet na [smyšleném exportu XML](kontrakty/vypis.xml).
[Návod pro agenta](../../skills/alenka-dane/references/vypisy.md#zkušební-převod-xml) popisuje význam jeho značek,
přiřazení řádků a kontrolu výsledných tabulek.

```alenka
verze 1
rok 2026
varianta Kontrola
    zamestnani = 589000
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.uplnyPocatek = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.overitHotovost = ano
    investicniVypis.zustatky = csv kontrakty/zustatky.csv
    investicniVypis.kontrakty = csv kontrakty/udalosti.csv
    investicniVypis.nakladyKontraktu = csv kontrakty/poplatky.csv
    volbaVykladu.kontrakty = podlePlneni
```

Na konci roku očekávám 5 000 EUR a 160 000 CZK. Nulové otevření futures není peněžní pohyb.
Po odebrání denního vyrovnání bude na korunovém účtu chybět 60 000 CZK.
