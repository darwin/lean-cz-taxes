# Mzda a zahraniční dividenda za rok 2026

Modelový výpočet roční české daně z příjmů pro českého daňového rezidenta,
který investuje soukromě. Zahrnuje pouze hrubou mzdu od jednoho českého
zaměstnavatele s podepsaným prohlášením a dividendu ze státu A v obecném
základu daně. Uplatňuje se jen základní sleva na poplatníka.

V roce 2026 nedošlo k prodeji akcií. **Opce a futures jsou na přání
uživatele z výpočtu vynechané.** Jejich daňové posouzení zůstává otevřené.

## Podklady

Uživatel potvrdil částky v celých Kč, prostý zápočet a smluvní limit 15 %.
Hrubá dividenda vstupuje do základu daně jednou. V údajích pro zápočet
se stejná částka uvádí jako příjem ze státu A.

```dane
verze 1
rok 2026
varianta "Mzda a dividenda bez opcí a futures"
    zamestnani = 600 000 Kč zdroj "Uživatel, roční hrubá mzda"
    priznani.soubezniPlatci = ne
    priznani.prohlaseniUVsech = ano
    kapital.ostatni = 100 000 Kč zdroj "Uživatel, hrubá dividenda ze státu A"
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Uživatel, stejná dividenda bez výdajů"
          dan = 15 000 Kč zdroj "Uživatel, srážka ve státě A"
          sazbaSmlouvy = 15 % zdroj "Uživatel, smluvní limit"
```

## Výsledek pro zadané částky

| Výpočet | Částka |
| --- | ---: |
| Obecný základ daně ze mzdy a hrubé dividendy | 700 000 Kč |
| Daň ve výši 15 % | 105 000 Kč |
| Prostý zápočet daně ze státu A | −15 000 Kč |
| Základní sleva na poplatníka | −30 840 Kč |
| **Roční česká daň z příjmů** | **59 160 Kč** |

Českou daň připadající na dividendu pokryl zápočet celé zahraniční srážky.
Dividenda přesáhla limit 20 000 Kč pro jiné příjmy zaměstnance, takže
v tomto příkladu je třeba podat daňové přiznání.

Pro určení doplatku nebo přeplatku by bylo potřeba znát zálohy skutečně
sražené zaměstnavatelem. Výpočet roční daně je nevyžaduje.

Výpočet lze zopakovat příkazem `./cz-tax run plan.md --ucel dan --strict`.
