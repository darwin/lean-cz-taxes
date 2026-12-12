# [backlog_vice_osob_v_davce] Přiřazení výsledků k variantám se spolupracujícím manželem

- [Spolupráce](../doc/vstup.md#L105) rozbalí jedinou variantu do dvou sloupců. [Výběr nákupů](../tools/share_lots.py#L65-L90) páruje každou podmnožinu prodejů s jediným výsledkem přes `zip` a výročí bere z posledního sloupce. `python3 tools/share_lots.py vstup.json --json` skončí na `anniversaries[i]` chybou `IndexError`.
- Stejný předpoklad jednoho výsledku na variantu prověřit v [přenosu mezi roky](../tools/years.py#L72-L79) a [kalendáři](../tools/payment_calendar.py#L112-L121), kde se vybírá první sloupec. Uvést, čí platby a zůstatky výstup popisuje.
- Kde nástroj podporuje jen jednu osobu, zkontrolovat počet výsledků a srozumitelně odmítnout nepodporovaný vstup podle [vzoru v průchodu](../tools/scan.py#L46-L54). Při podpoře obou osob zachovat vazbu mezi variantou a osobou v celé dávce.
- Ověřit uvedený prodej, dvě po sobě jdoucí varianty s různým počtem osob a běžný prodej bez spolupráce. Zkontrolovat přiřazení částek i v případu, kdy chyba nezpůsobí výjimku.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "denProdeje": "2026-12-15",
  "trzba": 300000,
  "varianta": {
    "osvc": {"zivnost": 1000000},
    "spoluprace": {"podilProcent": 50, "mesicu": 12, "manzel": {}}
  },
  "nakupy": [{"nabyti": "2025-01-01", "porizovaciCena": 0, "trzniCena": 300000}]
}
```
