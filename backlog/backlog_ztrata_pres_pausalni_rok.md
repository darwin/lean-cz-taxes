# [backlog_ztrata_pres_pausalni_rok] Zůstatek dřívější ztráty po roce s paušální daní

- Po spuštění `python3 tools/years.py vstup.json --json` se ztráta 300 000 Kč z roku 2025 přenese do vstupu roku 2026. V paušálním roce se neuplatní a [přenos](../tools/years.py#L86-L103) ji už v řádcích výsledku nenajde. V roce 2027 vyjde daň 59 160 Kč.
- Při doplnění `"drivejsiZtraty":[{"rok":2025,"zustatek":300000,"uplatnit":300000}]` přímo do varianty 2027 vychází 14 160 Kč. Rozdíl 45 000 Kč vzniká jen při automatickém přenosu. [Příslib víceletého výpočtu](../doc/vstup.md#L270) · [§ 34 odst. 1 ZDP](../sources/esbirka/sb-1992-586/2027-01-01.md#L3938) · [Finanční správa k odpočtu ztráty](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/podnikatel-osvc)
- Vést nevyužité zůstatky podle roku vzniku i přes období, ve kterém se odpočet nepočítá. Rozlišit nevyčíslený odpočet a vyčerpanou ztrátu. Zachovat počátek pětileté lhůty, případné vzdání se práva i přednost ručního vstupu.
- Srovnat automatický přenos s ruční posloupností. Otestovat více ztrát, poslední použitelný rok, uplynulou lhůtu a rok s nesplněným § 7a, kdy se část ztráty skutečně uplatní.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "roky": [
    {
      "rok": 2025,
      "varianta": {"osvc": {"zivnost": 500000, "vydaje": "skutecne", "skutecneVydaje": 800000}}
    },
    {"rok": 2026, "varianta": {"osvc": {"zivnost": 900000}, "pausalniRezim": {"pasmo": 1}}},
    {"rok": 2027, "varianta": {"osvc": {"zivnost": 1500000}}}
  ]
}
```
