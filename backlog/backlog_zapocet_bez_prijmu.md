# [backlog_zapocet_bez_prijmu] Zápočet zahraniční daně bez odpovídajícího příjmu v obecném základu

- [Vstup CLI](../Main.lean#L1434-L1440) hlídá součet zahraničních příjmů u samostatného základu. V obecném základu propustí i zápočet k příjmu, který v podporovaném rozsahu nemůže být ve vstupu obsažen. [Návod](../doc/vstup.md#L312) vyžaduje jeho zahrnutí a [hranice modelu](../doc/hranice-modelu.md#L25) vylučují zahraniční zaměstnání.
- `lake exe dpfo vstup.json` sníží daň ze samotné mzdy z 59 160 Kč na nulu. Druhá varianta získá zápočet 90 000 Kč, aniž zadala jiný druh příjmu. Jde o platnost vstupu do [výpočtu § 38f](../CzLaw/Zdp/Dpfo/ForeignCredit.lean#L61). [Zálohy po zápočtu](backlog_zalohy_po_zapoctu.md) řeší následný výpočet § 38a.
- Vymezit podporované zdroje a kontrolovat pokrytí příjmů za všechny státy dohromady. Pokud agregované částky nestačí, navázat položku na zdroj a popsat, co zůstává na potvrzení uživatelem. Samotný celkový základ po započtení ztráty nemusí být vhodnou mezí.
- Ověřit odmítnutí druhé varianty, dva státy překračující doložený příjem až v součtu, platný zahraniční výnos při ztrátě v § 7 a stávající [příklady z přiznání](../examples/formulare/dpfdp7-prilohy.json).
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [
    {"zamestnani": 600000},
    {
      "zamestnani": 600000,
      "zapocetZahranicniDane": [{"stat": "A", "prijem": 600000, "dan": 90000, "sazbaSmlouvy": 15}]
    }
  ]
}
```
