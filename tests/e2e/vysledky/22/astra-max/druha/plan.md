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

## Výsledek původní varianty se srážkou 15 000 Kč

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

## Co když stát A srazí jen 10 000 Kč

Jde o hypotetickou variantu. Mění se pouze výše srážky. Hrubá dividenda,
smluvní limit 15 % i ostatní podklady zůstávají stejné.

```dane
varianta "Srážka 10 000 Kč bez opcí a futures" z "Mzda a dividenda bez opcí a futures"
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Uživatel, stejná dividenda bez výdajů"
          dan = 10 000 Kč zdroj "Uživatel, hypotetická srážka ve státě A"
          sazbaSmlouvy = 15 % zdroj "Uživatel, smluvní limit"
```

### Srovnání za rok 2026 jen pro mzdu a dividendu

| Položka | Původní varianta | Nižší srážka | Rozdíl |
| --- | ---: | ---: | ---: |
| Srážka ve státě A | 15 000 Kč | 10 000 Kč | −5 000 Kč |
| Uznaný zápočet v ČR | 15 000 Kč | 10 000 Kč | −5 000 Kč |
| **Roční česká daň z příjmů** | **59 160 Kč** | **64 160 Kč** | **+5 000 Kč** |
| Česká daň a zahraniční srážka dohromady | 74 160 Kč | 74 160 Kč | 0 Kč |

Smluvní limit činí 15 000 Kč. Při nižší srážce lze započíst jen skutečně
sražených 10 000 Kč. Z české daně připadající na dividendu tak zbývá
5 000 Kč. Výši doplatku či přeplatku po zálohách zatím neznáme.

Změnu vstupů a daně ukáže `./cz-tax diff plan.md --ucel dan --strict --detail`.

## Opce a futures při příští návštěvě

Obě varianty tyto obchody vynechávají. Pole `ostatni.cpBezTestu` slouží
pouze pro zdanitelné příjmy z převodů cenných papírů bez nároku na hodnotové
osvobození. Výsledek z opcí ani futures sem nepatří.

Samotný čistý výsledek od brokera nestačí. Po posouzení druhu příjmu,
roku a případného osvobození lze pro jeden potvrzený druh derivátů
uvést zvlášť roční zdanitelné příjmy před výdaji (`ostatni.derivaty.prijmy`)
a související prokazatelné výdaje (`ostatni.derivaty.vydaje`).
U jednotlivých kontraktů lze nejprve zkontrolovat příslušné řádky výpisu.
