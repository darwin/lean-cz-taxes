# Podíly na zisku, samostatný základ a zahraniční daň

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dppo_podily`

[Propojený roční plán](../doc/fond-a-holding.md) řeší i výplatu mezi českými s.r.o. a
[vybrané zahraniční převody](../doc/fond-a-holding.md#zahraniční-převody). Rozšířit posouzení
na další právní formy a zbývající zahraniční případy podle
[§ 19, § 20b, § 21, § 36, § 38d a § 38f](../sources/esbirka/sb-1992-586/2026-08-01.md#-20b).

- Navázat na [posouzení vztahu a doby držby](../model/CzLaw/Zdp/Dppo/Payments.lean).
  Odlišit srážku při výplatě od daně ze samostatného základu příjemce.
- Navázat na [převody se smluvní sazbou a kurzem](../model/CzTax/Linked/International.lean).
  Doplnit případy souvisejících výdajů a různých sazeb pro jeden stát nad [dnešní rozsah](../doc/hranice-modelu.md#propojené-roční-plány).
  Společnou aritmetiku sdílet s [výpočtem zápočtu](../model/CzLaw/Zdp/Dpfo/ForeignCredit.lean).
- Ověřit výplatu rezidentovi, mateřské společnosti těsně před a po splnění podmínek a zahraniční dividendu
  s daní nad limitem. Vyloučit druhé zahrnutí téhož výnosu do obecného základu.
