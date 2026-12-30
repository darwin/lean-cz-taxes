# Přednost místních koeficientů a jejich doklad

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dnv_koeficienty`

[Evidence nemovitostí](../doc/nemovitosti.md#koeficienty) přebírá výsledný koeficient ze vstupu a kontroluje jen jeho
meze. Zbývá vybrat koeficient z několika pravidel obce podle
[§ 12 až § 12ab zákona č. 338/1992 Sb.](https://e-sbirka.gov.cz/sb/1992/338).

- Zapsat koeficient obce, části obce, skupiny nemovitostí i jednotlivé nemovitosti a určit pořadí při překryvu.
  Vysvětlit výběr i vyřazené možnosti.
- Ke každé hodnotě zaznamenat předpis obce a účinnost. Rozlišit potvrzenou absenci místní úpravy od chybějícího údaje.
- S rokem 2028 zapojit inflační koeficient podle § 11f. Pravidlo `nextInflation` už model má, chybí mu index
  spotřebitelských cen za květen 2027 a otázka [druhého čtení](../doc/overeni.md#druhé-čtení-zákona). Z 1,0 na 1,1
  koeficient stoupne, až index od května 2023 dosáhne 110. Meziroční růst v květnu
  [2024](https://csu.gov.cz/csu/czso/cri/indexy-spotrebitelskych-cen-inflace-kveten-2024),
  [2025](https://csu.gov.cz/rychle-informace/indexy-spotrebitelskych-cen-inflace-kveten-2025)
  a [2026](https://csu.gov.cz/rychle-informace/indexy-spotrebitelskych-cen-inflace-kveten-2026) dává dohromady zhruba 107.
- Porovnat překryv dvou pravidel a změnu mezi roky s
  [vyhledávačem Finanční správy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-nemovitych-veci/danove-priznani/koeficienty-pro-podani-priznani-k-dani-z-nemovitych-veci).
