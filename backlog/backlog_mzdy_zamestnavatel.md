# [backlog_mzdy_zamestnavatel] Měsíční odvody zaměstnavatele za více zaměstnanců

[Propojená firma](../doc/propojene-scenare.md#dva-zaměstnanci) už počítá náklady více zaměstnanců. [Sociální pojistné firmy](../model/CzLaw/SocialniPojistne/Zamestnanec/Model.lean) přitom vychází z úhrnu základů,
zdravotní se vyčíslí za jednotlivce. Pro souhrnné platby zaměstnavatele seskupit více výplat podle
[§ 5a, § 7 až § 10 zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#-5a) a [§ 2, § 3 a § 5 zákona č. 592/1992 Sb.](../sources/esbirka/sb-1992-592/2026-11-01.md#-5).

- Vypočítat měsíční platby zaměstnavatele a srážky zaměstnanců s příslušným pořadím součtů, slev a zaokrouhlení.
  Rozdělit zdravotní platby po pojišťovnách a daňové platby podle druhu.
- Vykázat splatnosti, celkový mzdový náklad a porovnání s uhrazenými částkami. U souhrnné sazby popsat složky tak, aby
  rozpis nezvyšoval celkový odvod.
- Ověřit dvě mzdy, u nichž se součet zaokrouhlených částek liší od zaokrouhleného součtu, dvě pojišťovny a jediného
  zaměstnance bez slev podle [srovnání s OECD](../doc/overeni.md#hromadné-srovnání-mezd-s-oecd).
