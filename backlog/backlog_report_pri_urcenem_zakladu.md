# [backlog_report_pri_urcenem_zakladu] Sestavení zprávy při ručně zvýšeném důchodovém základu

- `lake exe dpfo --data vstup.json` přijme určený základ 230 000 Kč při povinném základu 220 000 Kč a spočítá pojistné 67 160 Kč. `python3 tools/report.py vstup.json` na témže vstupu vytkne neplatnou výši základu a zprávu nevytvoří.
- [Hledání hranice](../tools/scan.py#L75-L111) vyhodnocuje celou řadu zkušebních částek najednou. Vyšší příjem může zvýšit povinný základ nad pevně zadaný [určený základ](../doc/vstup.md#L165). Chyba umělé varianty zastaví i [rezervy](../tools/reserves.py#L14-L34) pro platný vstup.
- Oddělit validaci vstupu od hledání v přípustném rozsahu. Ponechat určený základ uživatele beze změny. Pokud hranice není dosažitelná, zobrazit dostupné výsledky a uvést omezení u příslušné hranice.
- Ověřit text i JSON rezerv a obě podoby zprávy. Platná varianta musí zachovat vypočtené pojistné. Skutečně neplatný vstup se základem pod minimem musí dál skončit chybou.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "varianty": [
    {
      "nazev": "test",
      "osvc": {"zivnost": 1000000},
      "pojistne": {"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": 230000}
    }
  ]
}
```
