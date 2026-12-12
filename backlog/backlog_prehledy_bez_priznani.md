# [backlog_prehledy_bez_priznani] Lhůty obou přehledů OSVČ bez povinnosti podat přiznání

- [Kalendář](../tools/payment_calendar.py#L27-L76) vyžádá [termíny](../Main.lean#L1578) ještě před vyhodnocením povinnosti podle § 38g. Při záporném výsledku skryje přiznání, ale pro přehledy ponechá lhůtu odvozenou od přiznání. Výjimku u zdravotního pojistného už [hranice modelu](../doc/hranice-modelu.md#L155) zmiňují.
- Po spuštění `python3 tools/payment_calendar.py vstup.json` vyjdou oba přehledy na 4. 5. 2026 a obě platby na 12. 5. [VZP](https://www.vzp.cz/platci/informace/osvc/prehled-o-vysi-danoveho-zakladu-osvc-a-doplatek-pojistneho/predlozeni-prehledu) uvádí 8. 4. a [ČSSZ](https://www.cssz.gov.cz/dotazy-a-zajimavosti) 31. 7. Opora je v [§ 24 odst. 2 zákona č. 592/1992 Sb.](../sources/esbirka/sb-1992-592/2025-01-01.md#L643) a [§ 23a zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2025-01-01.md#L745).
- Do výpočtu termínů předat výsledek posouzení povinnosti. Odlišit běžnou OSVČ bez přiznání, daň rovnou paušální dani a neurčenou povinnost. Doplnit citace, doklad a popis rozsahu.
- Při podání v poslední den očekávat splatnost 16. 4. a 10. 8. 2026 po posunu ze soboty. Ověřit i vlastní data podání, nezávislost na volbě `--lhuta` a zachování běžných lhůt při povinném přiznání.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2025,
  "varianty": [
    {
      "osvc": {"zivnost": 40000},
      "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
    }
  ]
}
```
