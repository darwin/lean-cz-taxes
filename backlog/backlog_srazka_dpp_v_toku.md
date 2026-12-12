# [backlog_srazka_dpp_v_toku] Konečná srážka z DPP v odvodech a čistém toku

- Podle [návodu k toku](../doc/vstup.md#L149) vstupuje do `tok.prijato` částka před DPFO. [Roční vypořádání](../Main.lean#L736-L777) rozlišuje zahrnutí DPP do přiznání, ale [součet odvodů](../Main.lean#L1097) u nezahrnuté dohody ztrácí konečnou srážku.
- `lake exe dpfo --data vstup.json` uvádí u obou variant srážku 1 500 Kč, nulové odvody a tok 10 000 Kč. U první zůstává srážka konečná a z hrubé odměny zbude 8 500 Kč. U druhé dává zahrnutí do přiznání přeplatek 1 500 Kč, takže po vypořádání zbude 10 000 Kč.
- Oddělit daň z ročního přiznání od součtu skutečných odvodů. Do toku a porovnání variant zahrnout konečnou srážku právě jednou. Zachovat správné řádky přiznání i při více plátcích. [Zadání DPP](../doc/vstup.md#L97)
- Srovnat tabulku, `--data` a doklad pro obě varianty, mzdu nad hranicí, souběh s paušální daní a samostatnou zálohu od roku 2027. Ověřit i variantu bez vstupu `tok`.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [
    {
      "dpp": [{"platce": 1, "mesic": 1, "odmeny": [10000]}],
      "tok": {"prijato": 10000, "zaplaceno": 0}
    },
    {
      "dpp": [{"platce": 1, "mesic": 1, "odmeny": [10000]}],
      "tok": {"prijato": 10000, "zaplaceno": 0},
      "zahrnoutSrazkuDpp": true,
      "platbyDane": {"srazeneZalohy": 0}
    }
  ]
}
```
