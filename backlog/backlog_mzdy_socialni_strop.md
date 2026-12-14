# [backlog_mzdy_socialni_strop] Roční maximum, přeplatek zaměstnance a souběh s OSVČ

[Výpočet za rok](../CzLaw/SocialniPojistne/Zamestnanec/Model.lean) sleduje jediného zaměstnavatele. Rozšířit jej podle [§ 15a a § 17 zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#-15a) na všechny zaměstnavatele jedné osoby.

- Počítat měsíční srážky a odvody jednotlivých zaměstnavatelů z jejich vlastních údajů. V ročním součtu vyčíslit případný přeplatek zaměstnance a zbývající základ pro OSVČ.
- Porovnat vypočtený součet s potvrzeními a ručním vstupem `zakladyZeZamestnani`. Nárok na vrácení oddělit od skutečného příjmu peněz.
- Ověřit dosažení maxima uprostřed měsíčního výpočtu, souběh dvou plátců pod individuálním stropem a následnou vedlejší činnost. Porovnat s [postupem ČSSZ](https://www.cssz.gov.cz/web/cz/maximalni-vymerovaci-zaklad).
