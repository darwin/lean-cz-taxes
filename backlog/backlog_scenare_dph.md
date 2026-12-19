# [backlog_scenare_dph] Oddělené evidence DPH jednotlivých plátců

[Evidence tuzemské DPH](../doc/dph.md) se dnes počítá samostatně mimo plán osob a firem.
Umožnit připojit doklady k ID konkrétního podnikatele nebo firmy.

- Pro každého plátce oddělit obrat, registraci, odpočet, přiznání a úhrady. U vzájemného obchodu spojit
  obě strany přes ID dokladu. Zachovat oddělené datum plnění, zaúčtování a platby podle
  [ADR 0016](../adrs/0016-2026-12-15-propojeni-vypoctu.md).
- Ukázat dopad do peněžního toku a označit částky již zahrnuté v účetním výsledku nebo ve vstupu OSVČ.
  Při chybějící evidenci rozlišit neznámou povinnost a potvrzenou nulu.
- Ověřit prosincovou službu mezi dvěma firmami uhrazenou v lednu. U každé firmy porovnat výstup
  se samostatným výpočtem. Při změně data úhrady ověřit správné období a vyloučit dvojí započtení platby.
