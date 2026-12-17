# [backlog_dppo_podily] Podíly na zisku, samostatný základ a zahraniční daň

[Výpočet dividendy](../doc/hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro) zatím řeší jednu výplatu fyzické osobě. Rozlišit společnost vyplácející a přijímající podíl podle
[§ 19, § 20b, § 21, § 36, § 38d a § 38f](../sources/esbirka/sb-1992-586/2026-08-01.md#-20b).

- Vyhodnotit podmínky osvobození včetně vztahu společností a doby držby. Odlišit srážku při výplatě od daně ze
  samostatného základu příjemce.
- U zahraničních výnosů oddělit jednotlivé státy, doložené smluvní podmínky, kurz a limit zápočtu. Společnou aritmetiku
  sdílet s [výpočtem zápočtu](../CzLaw/Zdp/Dpfo/ForeignCredit.lean).
- Ověřit výplatu rezidentovi, mateřské společnosti těsně před a po splnění podmínek a zahraniční dividendu s daní nad
  limitem. Vyloučit druhé zahrnutí téhož výnosu do obecného základu.
