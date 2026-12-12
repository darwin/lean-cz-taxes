# [backlog_zacatek_zalohoveho_obdobi] Červnová záloha na daň při šestiměsíční lhůtě přiznání

- `python3 tools/payment_calendar.py vstup.json --lhuta 6` předepíše podle daně 59 160 Kč za rok 2025 zálohu 23 700 Kč už na 15. 6. 2026. Lhůta přiznání přitom končí 1. 7. 2026. Podle [§ 38a odst. 1 ZDP](../sources/esbirka/sb-1992-586/2025-01-01.md#L4468) začne tato nová daňová povinnost určovat zálohy až 2. 7.
- [Generátor termínů](../Main.lean#L1622) i [víceletý přenos](../tools/years.py#L105-L109) posouvají do dalšího roku jen březen. Přiřazovat zálohu podle celého data a platnosti poslední známé daňové povinnosti. V červnu 2026 může být splatná záloha ze starší povinnosti. Pro červen 2027 záleží také na lhůtě následujícího přiznání.
- Předat nebo výslovně stanovit předpoklad o lhůtě pro každý rok, včetně [víceletého výpočtu](../doc/vstup.md#L270). Při neznámé starší dani neuvádět konkrétní částku odvozenou z pozdějšího přiznání.
- Pro pololetní i čtvrtletní platby vyzkoušet lhůty 3, 4 a 6 měsíců, jejich změnu a dvě různé známé daně za sebou. Součet v kalendáři za rok má souhlasit s částkou přenesenou do plateb toho roku.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{"rok": 2025, "varianty": [{"osvc": {"zivnost": 1500000}}]}
```
