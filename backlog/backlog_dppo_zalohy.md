# [backlog_dppo_zalohy] Přiznání firmy, vyúčtování, zálohy a kalendář

Z výsledku DPPO odvodit povinnost podat přiznání a jeho období podle [§ 38m až § 38mb](../sources/esbirka/sb-1992-586/2026-08-01.md#-38m). Pro [§ 38a ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38a) využít společné části [záloh DPFO](../CzLaw/Zdp/Dpfo/Advances.lean).

- Rozlišit řádné, zkrácené i hospodářské období a vliv auditu či poradce na lhůtu. Oddělit sraženou daň, zaplacené zálohy a zbývající povinnost nebo přeplatek.
- Spočítat poslední známou daňovou povinnost, výši a splatnost dalších záloh. Propojit s [platebním kalendářem](../tools/payment_calendar.py).
- Ověřit obě hranice četnosti, změnu výše záloh při podání, posun na pracovní den a odlišný konec hospodářského roku. Odsouhlasit součet plateb s vyúčtováním.
