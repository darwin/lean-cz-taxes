# [backlog_zalohy_pri_vstupu_do_pausalu] Přenos záloh na daň při vstupu do paušálního režimu

- `python3 tools/years.py vstup.json --json` skončí chybou o nepovoleném poli `platbyDane` v roce 2026. Obě varianty samostatně projdou. [Přenos](../tools/years.py#L105-L122) vloží právě toto pole a do něj dvě zálohy po 23 700 Kč z předchozího výpočtu.
- Vyhodnotit režim cílového roku před vytvořením plateb. Odlišit zálohy podle § 38a a skutečně zaplacené složky paušálních záloh. Při chybějících údajích o úhradě uvést, co nelze přenést. Zachovat [význam ručně zadaných plateb](../doc/vstup.md#L177).
- Ověřit vstup do režimu přes `zmeny` i úplnou variantu, dokončenou paušální daň, nesplnění § 7a s ručními platbami a pozdější návrat k běžné dani. Přidat případ s březnovou čtvrtletní zálohou z ještě staršího roku.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý až střední.

**`vstup.json`**

```json
{
  "roky": [
    {"rok": 2025, "varianta": {"osvc": {"zivnost": 1500000}}},
    {"rok": 2026, "zmeny": {"pausalniRezim": {"pasmo": 1}}}
  ]
}
```
