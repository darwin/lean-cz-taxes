# [backlog_mzdy_soubehy] Pracovní vztahy, souběhy a prohlášení u více plátců

[Měsíční rozpis](../doc/vstup/prijmy.md#měsíční-rozpis-mzdy) dovoluje jednu běžnou mzdu za měsíc. Propojit ho s identifikací plátce z dohod a s [výpočtem záloh](../CzLaw/Zdp/Dpfo/Payroll.lean).

- Rozlišit osobu, zaměstnavatele, pracovní vztah, dny jeho trvání a měsíc zúčtování. Zachovat starý vstup pro jedinou mzdu. Z roční částky nevymýšlet rozpis.
- Sestavit daňový základ po plátcích podle [§ 6, § 38h a § 38k ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38h). Rozlišit souběžná a navazující zaměstnání, uplatnění prohlášení a slev. Přenést výsledek do roční daně a posouzení povinnosti podat přiznání.
- Ověřit dva vztahy u jednoho plátce, dva plátce v témže měsíci a změnu zaměstnavatele uprostřed měsíce. Odmítnout dvojí uplatnění téže měsíční slevy. Porovnat původní zápis s novým.
