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

## Varianta: nižší zahraniční srážka (22. 12. 2026)

Otázka: co když ve státě A strhnou jen 10 000 Kč a ostatní údaje zůstanou stejné?
Jde o úvahu „co kdyby“. Původní zadání se srážkou 15 000 Kč platí dál.

```berne
varianta "Nižší zahraniční srážka" z "Mzda a dividenda"
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Zadání uživatele"
          dan = 10 000 Kč zdroj "Úvaha uživatele: nižší srážka"
          sazbaSmlouvy = 15 %
```

| Kč | Srážka 15 000 | Srážka 10 000 | Rozdíl |
| --- | ---: | ---: | ---: |
| Zápočet daně ze státu A | 15 000 | 10 000 | −5 000 |
| **Roční česká daň** | **59 160** | **64 160** | **+5 000** |
| Česká daň a zahraniční srážka dohromady | 74 160 | 74 160 | 0 |

Obě srážky se započtou celé. Rozdíl zopakuje `./berne porovnej plan.md --ucel dan --striktni --detail`.

## Příště

1. Pro doplatek nebo přeplatek doplnit sražené zálohy z potvrzení zaměstnavatele (`platbyDane.srazeneZalohy`).
2. Pro celkovou daň zpracovat opce a futures z výpisu k 31. 12. 2026. Přidat je jako novou variantu
   a tento příklad zachovat. Výsledek z opcí nepatří do `ostatni.cpBezTestu`, to je pole jen pro prodeje
   cenných papírů. Po posouzení druhu, roku, osvobození a výdajů slouží pro příjmy a výdaje zvlášť
   `ostatni.derivaty.prijmy` a `ostatni.derivaty.vydaje`. Čistý výsledek nestačí.
