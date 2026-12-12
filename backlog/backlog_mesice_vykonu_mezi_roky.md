# [backlog_mesice_vykonu_mezi_roky] Měsíce výkonu pro důchodové zálohy při přenosu přehledu

- [Přenos přehledu](../tools/years.py#L123-L146) čte formátovaný řádek počtu měsíců pro vyměřovací základ podle § 5b. [Výpočet záloh](../CzLaw/SocialniPojistne/Osvc/Advances.lean#L16-L28) vyžaduje měsíce výkonu podle [§ 14 odst. 2 zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#L407).
- Po spuštění `python3 tools/years.py vstup.json --json` se do `prehled.mesicuVykonu` přenese 11 místo 12. Při opakování ročního výpočtu pro vrácenou variantu roku 2026 pomocí `lake exe dpfo --data` vyjde od června záloha 8 760 Kč. S dvanácti měsíci a stejným základem 600 000 Kč dává roční model 8 030 Kč.
- Nahradit v prvním roce `pojistne` objektem `{"duchodoveHlavniMesicu":6,"duchodoveVedlejsiMesicu":6}`. Hodnota řádku `6 + 6` způsobí `decimal.InvalidOperation` ještě před kontrolou, zda má vůbec dojít k přenosu.
- Předávat počet měsíců výkonu jako samostatné číslo ve výstupu ročního výpočtu. Vyzkoušet oba případy, samotnou vedlejší činnost a běh bez `mesicPrehledu`. Ověřit i výši zálohy od měsíce následujícího po přehledu.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{
  "roky": [
    {
      "rok": 2025,
      "varianta": {"osvc": {"zivnost": 1500000}, "pojistne": {"duchodoveHlavniMesicu": 11, "duchodoveHlavniVykonMesicu": 12}}
    },
    {
      "rok": 2026,
      "varianta": {"osvc": {"zivnost": 1500000}, "pojistne": {"duchodoveHlavniMesicu": 12}},
      "mesicPrehledu": 5
    }
  ]
}
```
