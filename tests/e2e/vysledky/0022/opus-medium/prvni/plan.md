# Modelový příklad: mzda a zahraniční dividenda 2026

Otázka: jaká je roční česká daň ze mzdy a dividendy ze státu A?

## Zadání (22. 12. 2026)

- Český daňový rezident, investuje soukromě.
- Hrubá mzda za rok 2026 je 600 000 Kč, jeden český zaměstnavatel, podepsané prohlášení.
- Hrubá dividenda ze státu A je 100 000 Kč, sražená zahraniční daň 15 000 Kč.
- Dividenda je v obecném základu. Uživatel potvrdil prostý zápočet, smluvní limit 15 % a částky v Kč.
- Uplatní se jen základní sleva na poplatníka, žádné další slevy ani odpočty.

```berne
verze 1
rok 2026
varianta "Mzda a dividenda"
    zamestnani = 600 000 Kč zdroj "Zadání uživatele"
    kapital.ostatni = 100 000 Kč zdroj "Zadání uživatele"   # hrubá dividenda ze státu A
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Zadání uživatele"
          dan = 15 000 Kč zdroj "Zadání uživatele"
          sazbaSmlouvy = 15 %
```

## Co v příkladu není

- Opce a futures na výslovné přání uživatele. Příklad proto není celková daň za rok 2026.
- Akcie uživatel neprodával.
- Zálohy sražené zaměstnavatelem. Bez nich nelze určit doplatek ani přeplatek.
- Sociální a zdravotní pojištění.

## Výsledek k 22. 12. 2026

Roční česká daň v příkladu: **59 160 Kč**.

| Krok | Kč |
| --- | ---: |
| Základ daně 600 000 + 100 000 | 700 000 |
| Daň 15 % | 105 000 |
| Základní sleva na poplatníka | −30 840 |
| Zápočet daně ze státu A | −15 000 |
| **Roční daň** | **59 160** |

Srážka 15 000 Kč se započetla celá. Výpočet zopakuje `./berne spocitej plan.md --ucel dan --striktni`.

## Příště

1. Pro doplatek nebo přeplatek doplnit sražené zálohy z potvrzení zaměstnavatele (`platbyDane.srazeneZalohy`).
2. Pro celkovou daň zpracovat opce a futures z výpisu k 31. 12. 2026. Přidat je jako novou variantu
   a tento příklad zachovat.
