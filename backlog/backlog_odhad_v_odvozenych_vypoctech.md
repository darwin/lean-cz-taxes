# [backlog_odhad_v_odvozenych_vypoctech] Záměna parametrů odhadu za vyhlášené hodnoty ve zprávě

- Pro uvedený vstup ukáže `lake exe dpfo --data vstup.json` hranici příjmu pro bonus 180 000 Kč a vyšší sazby 1 800 000 Kč. `python3 tools/report.py vstup.json` uvádí 134 400 Kč a 1 762 812 Kč, tedy hodnoty vyhlášené pro rok 2026.
- [Zpráva](../tools/report.py#L108-L111) načítá doklad z původního vstupu. [Výpočet rezerv](../tools/reserves.py#L14-L26) znovu sestaví dotaz jen z roku a varianty, čímž ztratí objekt `odhad`. [Hranice modelu](../doc/hranice-modelu.md#L179) omezují tyto nástroje na vyhlášená období, ale vstup s odhadem pro už vyhlášený rok projde.
- V [načtení scénářů](../tools/model_cli.py#L33-L37) pro nástroje bez podpory odhadů takový vstup srozumitelně odmítnout. Při rozšíření podpory předat předpoklady každému dílčímu výpočtu i dokladu a zřetelně je označit.
- Pokrýt zprávu, rezervy, citlivost, hledání cíle i profil příjmu. Ověřit zpětný odhad pro vyhlášený rok, dosud nevyhlášený rok a zachování podpory odhadu v ročním i víceletém výpočtu.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý až střední.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [{"nazev": "test", "zamestnani": 100000, "osobni": {"deti": [false]}}],
  "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 50000, "minimalniMzda": 30000}
}
```
