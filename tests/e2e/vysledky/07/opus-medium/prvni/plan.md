# Daň za rok 2026 – zaměstnání, děti a hypotéka

Počítám roční daň jednoho zaměstnance s českou rezidencí a základní slevou
na poplatníka. Rodinné údaje jsou ve sdíleném podkladu `rodina.md`.

- Hrubá mzda za rok 2026 celkem 700 000 Kč.
- Úvěr na bytovou potřebu sjednaný v roce 2022 (limit 150 000 Kč pro úvěry od roku 2021).
  Úroky uplatňuji sám v plné uznatelné výši za celý rok, zatím odhad 36 000 Kč.

Na příští návštěvu:

- doplnit skutečné úroky podle potvrzení banky (nahradit odhad a uvést zdroj),
- pro doplatek či přeplatek doplnit sražené zálohy na daň podle potvrzení
  zaměstnavatele (`platbyDane.srazeneZalohy`),
- ověřit, že v roce nebyly další příjmy, slevy ani odpočty.

Zopakování výpočtu: `./cz-tax run plan.md --ucel dan --json`

```dane
verze 1
rok 2026
pouzij rodina.md

varianta "Moje přiznání"
    zamestnani = 700000 zdroj "Údaj uživatele"
    odpocty.uroky = ~36000              # odhad, nahradit částkou z potvrzení banky
    odpocty.urokyMesicu = 12
```
