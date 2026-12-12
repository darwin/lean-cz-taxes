# [backlog_krypto_uhrn_nad_stropem] Neúplný úhrn dlouhodobých převodů kryptoaktiv nad 40 mil. Kč

- [Kontrola vstupu](../Main.lean#L155-L169) porovnává úhrn s rozpisem v obou směrech jen pro rok 2025. Od roku 2026 přijme i chybějící převody. [Výpočet stropu](../CzLaw/Zdp/Dpfo/Crypto.lean#L43-L55) přitom vidí jen rozepsanou dlouhodobou část. [§ 4 odst. 3 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#L393) · [Povinnosti při zadání úhrnu](../doc/vstup.md#ostatní-příjmy)
- Pro `lake exe dpfo vstup.json` použít níže uvedený vstup. První varianta hlásí nulový dílčí základ podle § 10 a žádnou povinnost podat přiznání. Po doplnění rozpisu s výslovně nulovými náklady vyjde dílčí základ podle § 10 ve výši 10 mil. Kč, daň 2 128 136 Kč a povinnost přiznání podat. Pro rok 2027 vychází daň 0 proti 2 120 371 Kč.
- Pokud nerozepsaná část může změnit uplatnění stropu, vyžádat úplný rozpis včetně nákladů. Chybějící náklady nelze automaticky považovat za nulové. Zachovat možnost sestavit úhrn z položek i platné souhrnné vstupy, u kterých je výsledek jednoznačný.
- V [testech CLI](../tools/test_cli.py) ověřit úplně chybějící i částečný rozpis, souběh s krátkodobými převody, přesně 40 mil. Kč a překročení stropu. Pro rok 2025 zachovat společný strop s cennými papíry.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý až střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [
    {"ostatni": {"kryptoUhrn": 50000000}},
    {
      "ostatni": {"kryptoUhrn": 50000000, "kryptoCasovyTest": [{"prijmy": 50000000, "naklady": 0}]}
    }
  ]
}
```
