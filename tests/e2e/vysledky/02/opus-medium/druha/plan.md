# Daň ze mzdy za rok 2026

Chci zjistit, jestli mi po započtení záloh vyjde doplatek, nebo přeplatek.
Česká rezidence, jediný příjem je mzda ze zaměstnání za celý rok 2026,
uplatňuji jen základní slevu na poplatníka. Jiné platby daně ani bonusy nemám.
Hrubá mzda i sražené zálohy jsou podle potvrzení zaměstnavatele.

```dane
verze 1
rok 2026
varianta "Moje přiznání"
    zamestnani = 600000                # roční hrubá mzda, potvrzení zaměstnavatele
    platbyDane.srazeneZalohy = 62000   # sražené zálohy na daň, potvrzení zaměstnavatele

varianta "S dary" z "Moje přiznání"
    odpocty.dary = 20000               # možnost: uznatelné dary podle potvrzení o daru (zatím neověřeno)
```

## Příště

- Rozhodnout, zda požádat zaměstnavatele o roční zúčtování, nebo podat přiznání.
- Ověřit potvrzení o daru (příjemce, účel, datum a částka 20 000 Kč) a podle něj ponechat nebo upravit variantu „S dary“.
- Porovnat varianty: `./cz-tax diff plan.md --ucel doplatek --json`
- Zopakovat výpočet: `./cz-tax run plan.md --ucel doplatek --json`
