# [backlog_drivejsi_prehled_po_pausalu] Den podání přehledu při nesplnění podmínek paušální daně

- Spustit `python3 tools/payment_calendar.py vstup.json --lhuta 4 --podani-prehledu-duchodove 2027-05-10 --podani-prehledu-zdravotni 2027-05-10`. [Kalendář](../tools/payment_calendar.py#L27-L35) stanoví oba doplatky na 18. 5. 2027. Sám přitom uvádí jako poslední den obou lhůt 3. 6. 2027.
- Pro osobu, která byla v paušálním režimu a jejíž daň se nerovná paušální dani, se při dřívějším podání uplatní poslední den lhůty. Doplnit tuto větev do výpočtu a citací podle [§ 15 odst. 1 zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#L489) a [§ 24 odst. 2 zákona č. 592/1992 Sb.](../sources/esbirka/sb-1992-592/2026-11-01.md#L681).
- Ověřit splatnost obou doplatků 11. 6. 2027 a u běžné OSVČ se stejným dnem podání zachovat 18. 5. Vyzkoušet i režim po část roku, podání v poslední den, každé pojištění zvlášť a případ daně rovné paušální dani bez přehledů.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [
    {
      "osvc": {"zivnost": 1500001},
      "pausalniRezim": {"pasmo": 1, "zaplaceneZalohy": {"dan": 1200, "duchodove": 0, "zdravotni": 0}}
    }
  ]
}
```
