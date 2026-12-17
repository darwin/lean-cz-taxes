# Vypořádání daně ze mzdy za rok 2026

Zajímá mě případný doplatek daně z příjmů. Jsem český rezident, uplatňuji jen základní slevu na poplatníka. Celoroční
hrubá mzda je můj jediný příjem. Z potvrzení zaměstnavatele přebírám skutečně sražené zálohy.

```dane
verze 1
rok 2026
varianta "Mzda se zálohami podle potvrzení"
    zamestnani = 600 000 Kč
    platbyDane.srazeneZalohy = 62 000 Kč
    platbyDane.vracenyPreplatek = 0 Kč
    platbyDane.ostatniDanoveZalohy = 0 Kč
    platbyDane.vyplaceneBonusy = 0 Kč
```

<!-- dalsi-navsteva -->

## Možný odpočet darů

Jak by se proti prvnímu výpočtu změnil přeplatek, kdyby potvrzení doložilo uznatelné dary za 20 000 Kč? Zálohy zůstávají
stejné.

```dane
varianta "Mzda s potvrzenými dary" z "Mzda se zálohami podle potvrzení"
    odpocty.dary = 20 000 Kč
```
