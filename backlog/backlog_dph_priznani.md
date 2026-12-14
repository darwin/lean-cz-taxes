# [backlog_dph_priznani] Měsíční a čtvrtletní přiznání k DPH a splatnost

Z tuzemských prodejů, záloh a uplatněných odpočtů sestavit první úplný výsledek plátce za období. Navázat na [§ 99 až § 101](../sources/esbirka/sb-2004-235/2026-01-01.md#-99), [lhůty](../CzLaw/DanovyRad/Deadlines/) a [samostatné příkazy](../CzTax/Commands.lean).

- Určit přípustné období a jeho změny. Vyčíslit daň na výstupu, odpočet, vlastní daň nebo nadměrný odpočet, termín podání a úhrady. Vypočtený odpočet a skutečně vrácené peníze vykázat zvlášť.
- Zpřístupnit rozpis od řádku přiznání po jednotlivé doklady v JSON a ve scénáři. Další režimy DPH mají vycházet ze stejné evidence i v případech, kdy mají samostatné přiznání.
- Pro měsíc roku 2026 zadat prodej za 10 000 Kč a nákup za 4 000 Kč bez daně v [základní sazbě](../sources/esbirka/sb-2004-235/2026-01-01.md#-47). Při plném odpočtu v témže měsíci má vyjít 2 100 Kč na výstupu, 840 Kč na vstupu a 1 260 Kč k úhradě. Po záměně cen očekávat nadměrný odpočet 1 260 Kč.
- Dokázat, že nemůže současně vyjít kladná vlastní daň i nadměrný odpočet. V [EPO](https://adisspr.mfcr.cz/pmd/epo/novy) porovnat oba výsledky, nulu, první neúplné období a čtvrtletí se zálohou.
