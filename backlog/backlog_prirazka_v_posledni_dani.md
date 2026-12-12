# [backlog_prirazka_v_posledni_dani] Ověření přirážky podle § 16ab v poslední známé daňové povinnosti

- Otevřená výkladová otázka pro rok 2027. `lake exe dpfo --data vstup.json` po nesplnění § 7a uvádí `danPoBonusu` 41 460 Kč a `posledniZnamaDan` 24 660 Kč. Rozdíl 16 800 Kč odpovídá přirážce za celý rok. V příkladu nejsou příjmy podle § 10, samostatný základ ani zahraniční zápočet.
- [Vypořádání](../Main.lean#L757-L766) přebírá přirážku, [výpočet záloh](../CzLaw/Zdp/Dpfo/Advances.lean#L35-L63) dostane původní vstup. Rozhodnout podle [§ 16ab odst. 4 až 6](../sources/esbirka/sb-1992-586/2027-01-01.md#L1438-L1442) a [§ 38a odst. 1](../sources/esbirka/sb-1992-586/2027-01-01.md#L4697), zda má poslední známá daň přirážku zahrnout. Výklad doložit v [otázkách](../doc/otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a) a promítnout do dokladu.
- Dnešní výsledek je bez záloh. Při zahrnutí přirážky by stejný mechanismus určil dvě zálohy po 16 600 Kč. Ověřit zvolenou větev i při částečném pohlcení přirážky bonusem, bez přirážky a při dani rovné paušální dani. Až bude dostupný formulář za rok 2027, porovnat s jeho výpočtem.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2027,
  "varianty": [
    {
      "osvc": {"zivnost": 800000},
      "kapital": {"ostatni": 50001},
      "pausalniRezim": {"pasmo": 1, "prirazka": true}
    }
  ]
}
```
