# [backlog_dppo_zaklad] Samostatný výpočet DPPO z výsledku hospodaření

[Výpočet s.r.o.](../CzLaw/Zdp/Dppo/Model.lean) vychází ze zisku bez úprav a počítá s výplatou společníkovi. Zpřístupnit samostatný výpočet pro firmu podle [§ 17 až § 21a a § 23 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-17), i když žádný podíl nevyplatí.

- Přijmout druh poplatníka, rezidentství, začátek a konec období a výsledek hospodaření před zdaněním se znaménkem. Zachovat i záporný výsledek pro další úpravy. Rozlišit kalendářní a hospodářský rok.
- Ukázat výchozí částku, základ před a po zaokrouhlení, daň a případnou ztrátu. Sdílet výpočet se `sro` a zpřístupnit ho z CLI i v JSON.
- Ověřit záporný, nulový a kladný výsledek a oba vstupy kolem milionu z [DPPDP9 a DPPD10](../doc/overeni.md#přiznání-sro-a-výplata-podílu). Bez úprav musí stávající srovnání vyjít stejně.
