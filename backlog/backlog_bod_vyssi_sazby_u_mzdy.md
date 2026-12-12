# [backlog_bod_vyssi_sazby_u_mzdy] První mzda zasažená vyšší sazbou v přehledu s.r.o.

- `lake exe dpfo sro vstup.json` označí v `hledani.body` jako počátek vyšší sazby měsíční mzdu 146 902 Kč. [Funkce wageBreakpoints](../Main.lean#L1644-L1659) vydělí hranici počtem měsíců, ale vynechá [zaokrouhlení ročního základu na stovky dolů](../CzLaw/Zdp/Dpfo/Model.lean#L381-L390).
- Při 146 908 Kč měsíčně je roční mzda 1 762 896 Kč a zaokrouhlený základ 1 762 800 Kč, stále pod mezí 1 762 812 Kč. Teprve při 146 909 Kč vyjde základ 1 762 900 Kč. Chybný je popis bodu, samotná roční daň používá zaokrouhlení.
- Odvodit bod z téhož zaokrouhleného základu jako daň. Pro různé počty měsíců a všechna tři období vyzkoušet mzdu v bodě a o korunu nižší. Pod hranicí dostupného rozpočtu bod zobrazit i při hrubším kroku hledání, nad rozpočtem ho vynechat.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.

**`vstup.json`**

```json
{"rok": 2026, "zisk": 3000000, "hledatMzdu": true, "krokMzdy": 1000}
```
