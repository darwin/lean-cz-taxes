# [backlog_scenare_holding] Více výplat a změny podílů v holdingu

[Most a jeho dcery](../examples/scenare/holding.md) mají stálé přímé účasti a jednu výplatu staršího zisku
za firmu a rok. [Výpočet plateb](../CzTax/Linked/Payments.lean) vyžaduje celé procentní podíly a celé Kč.

- Zavést časovou platnost účastí a samostatná ID rozhodnutí a plateb. Rozlišit podíl na kapitálu
  a na zisku k rozhodnému dni. U zlomkových podílů doložit pravidla zaokrouhlení a vykázat zbytek.
- Na [kontrolu držby](../doc/fond-a-holding.md#co-musí-most-doložit) navázat splatností odvodu,
  dodatečnou srážkou a výpočtem podle [§ 38s ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38s).
  Přenést otevřenou kontrolu do [dalšího roku](backlog_scenare_roky.md).
- U matky propojit zdaněné a osvobozené výnosy s [úpravami základu a ztrátami](../doc/dppo.md).
  Rozlišit již zaúčtované částky a oddělit příjem matky od jejího rozhodnutí vyplatit zisk dál.
- Ověřit dvě výplaty téže dcery se změnou účasti mezi nimi a porušení držby s dodatečnou srážkou i bez ní.
  Součty hrubých podílů musí odpovídat každé výplatě. Původních 650 000 Kč uvnitř skupiny nepřičítat Haně.
