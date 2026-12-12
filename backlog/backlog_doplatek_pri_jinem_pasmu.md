# [backlog_doplatek_pri_jinem_pasmu] Vypořádání jiného oznámeného pásma v platebním kalendáři

- Po oznámení jiné výše paušální daně [kalendář](../tools/payment_calendar.py#L34-L80) vypíše zálohy původního pásma. Protože výsledek stále splňuje § 7a, už neuvádí žádné vypořádání ani upozornění na rozdíl. Oznámení o volbě pásma na další rok má jiný účel.
- Pro uvedený vstup vrátí `python3 tools/payment_calendar.py vstup.json` dvanáct záloh po 9 162 Kč, tedy 109 944 Kč. Roční výpočet ve druhém pásmu ukáže 200 936 Kč. Rozdíl ročního modelu 90 992 Kč se kvůli zaokrouhlení nemusí shodovat s částkou k úhradě. [Otázka 10](../doc/otazky.md#10-roční-pojistné-v-paušálním-režimu)
- Rozlišit [oznámení za skončený rok](../sources/esbirka/sb-1992-586/2026-08-01.md#L5307) a [splatnost daně a pojistných](../sources/esbirka/sb-1992-586/2026-08-01.md#L5372-L5383). Ověřit výši vypořádání podle [pokynů Finanční správy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok). Kde přesnou úhradu nelze určit, uvést termín a výslovné upozornění na chybějící částku.
- Otestovat změnu nahoru i dolů, řádnou úhradu stejného pásma bez další platby a neúspěšný režim s běžným přiznáním. Text i JSON mají uvádět, za který rok se rozdíl vypořádává.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [{"osvc": {"zivnost": 1500001}, "pausalniRezim": {"pasmo": 1, "oznamenePasmo": 2}}]
}
```
