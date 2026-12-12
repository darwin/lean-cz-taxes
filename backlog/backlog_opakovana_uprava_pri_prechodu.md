# [backlog_opakovana_uprava_pri_prechodu] Opakované dodanění pohledávek při dědění vstupu mezi roky

- [Návod](../doc/vstup.md#L103) přiřazuje `osvc.prechod` roku před změnou výdajů. [Seznam YEARLY](../tools/years.py#L14) tuto jednorázovou úpravu neobsahuje. Při použití `zmeny` tak zůstane součástí výpočtu i v následujícím roce.
- `python3 tools/years.py vstup.json --json` přičte pohledávky 200 000 Kč za oba roky. Daň za rok 2026 vyjde 59 160 Kč. Doplněním `"prechod":null` do změn v `osvc` klesne na 29 160 Kč.
- Odstranit jednorázové údaje před sloučením změn. Prověřit stejnou vlastnost u `pausalniRezim.zaplaceneZalohy` a `pausalniRezim.oznamenePasmo`. V [návodu pro více let](../doc/vstup.md#L268) vyjmenovat, které údaje se zadávají znovu.
- Porovnat vstup přes `zmeny` se dvěma úplnými variantami. Ověřit oba směry změny výdajů i výslovně zadanou další úpravu a zachovat dědění trvalých údajů včetně roku zahájení.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.

**`vstup.json`**

```json
{
  "roky": [
    {
      "rok": 2025,
      "varianta": {"osvc": {"zivnost": 1000000, "vydaje": "skutecne", "skutecneVydaje": 600000, "prechod": {"pohledavky": 200000}}}
    },
    {
      "rok": 2026,
      "zmeny": {"osvc": {"vydaje": "pausal"}}
    }
  ]
}
```
