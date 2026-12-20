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
```

## Příště

- Rozhodnout, zda požádat zaměstnavatele o roční zúčtování, nebo podat přiznání.
- Zopakovat výpočet: `./cz-tax run plan.md --ucel doplatek --json`
