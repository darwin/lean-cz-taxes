# [backlog_dppo_podily] Podíly na zisku, samostatný základ a zahraniční daň

[Propojený roční plán](../doc/fond-a-holding.md) řeší i výplatu mezi českými s.r.o. Rozšířit posouzení
na další právní formy a zahraničí podle
[§ 19, § 20b, § 21, § 36, § 38d a § 38f](../sources/esbirka/sb-1992-586/2026-08-01.md#-20b).

- Navázat na [posouzení vztahu a doby držby](../CzLaw/Zdp/Dppo/Payments.lean).
  Odlišit srážku při výplatě od daně ze samostatného základu příjemce.
- U zahraničních výnosů oddělit jednotlivé státy, doložené smluvní podmínky, kurz a limit zápočtu.
  Společnou aritmetiku sdílet s [výpočtem zápočtu](../CzLaw/Zdp/Dpfo/ForeignCredit.lean).
- Ověřit výplatu rezidentovi, mateřské společnosti těsně před a po splnění podmínek a zahraniční dividendu
  s daní nad limitem. Vyloučit druhé zahrnutí téhož výnosu do obecného základu.
