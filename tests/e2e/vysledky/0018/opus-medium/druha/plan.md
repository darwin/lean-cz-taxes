# Dílna Kruh – mzdy a daň firmy 2026

Firma Dílna Kruh má dva zaměstnance, Karla a Báru. Oba pracují celý rok v běžném pracovním poměru
a u firmy mají podepsané prohlášení k dani. Nemají jiné příjmy ani další slevy, takže se počítá
jen základní sleva na poplatníka. Výsledek firmy před náklady na obě mzdy je 2 500 000 Kč.
Firma nemá žádné další úpravy základu daně, starší zisk ani výplatu zisku.

```dane
verze 1
rok 2026

osoba karel Karel
    prohlaseniU = kruh
osoba bara Bára
    prohlaseniU = kruh

firma kruh "Dílna Kruh"
    mzda.karel: 12x45000
    mzda.bara: 12x36000
    vysledekPredMzdou = 2 500 000
    starsiZisk = 0
    vyplataZisku = 0

varianta Základ

varianta "Karel od července 50 000" z Základ
    kruh.mzda.karel: 6x45000 6x50000
```

## Výsledek ze 20. 12. 2026

| | Karel | Bára | Firma celkem |
| --- | ---: | ---: | ---: |
| Hrubá mzda za rok | 540 000 Kč | 432 000 Kč | 972 000 Kč |
| Pojistné zaměstnance (sociální + zdravotní) | 62 640 Kč | 50 112 Kč | 112 752 Kč |
| Daň po slevě na poplatníka | 50 160 Kč | 33 960 Kč | 84 120 Kč |
| Čistý příjem za rok | 427 200 Kč | 347 928 Kč | 775 128 Kč |
| Pojistné placené firmou (33,8 %) | 182 520 Kč | 146 016 Kč | 328 536 Kč |
| Náklad firmy na mzdu | 722 520 Kč | 578 016 Kč | 1 300 536 Kč |

Výpočet daně firmy: 2 500 000 Kč − 1 300 536 Kč = 1 199 464 Kč. Základ daně se zaokrouhlí
na 1 199 000 Kč a daň 21 % je 251 790 Kč. Firmě zůstane výsledek po dani 947 674 Kč.

## Varianta „Karel od července 50 000“ (20. 12. 2026)

Úvaha: Karel bude mít leden až červen 45 000 Kč a červenec až prosinec 50 000 Kč hrubého měsíčně.
Bára i výsledek firmy před mzdami zůstávají stejné.

| | Základ | Karel od července 50 000 | Rozdíl |
| --- | ---: | ---: | ---: |
| Karel – hrubá mzda za rok | 540 000 Kč | 570 000 Kč | +30 000 Kč |
| Karel – pojistné zaměstnance | 62 640 Kč | 66 120 Kč | +3 480 Kč |
| Karel – daň po slevě | 50 160 Kč | 54 660 Kč | +4 500 Kč |
| Karel – čistý příjem za rok | 427 200 Kč | 449 220 Kč | +22 020 Kč |
| Bára – čistý příjem za rok | 347 928 Kč | 347 928 Kč | 0 Kč |
| Firma – náklad na obě mzdy | 1 300 536 Kč | 1 340 676 Kč | +40 140 Kč |
| Firma – daň z příjmů (21 %) | 251 790 Kč | 243 390 Kč | −8 400 Kč |
| Firma – výsledek po dani | 947 674 Kč | 915 934 Kč | −31 740 Kč |

Výpočet daně firmy ve variantě: 2 500 000 Kč − 1 340 676 Kč = 1 159 324 Kč, zaokrouhleno
na 1 159 000 Kč, daň 243 390 Kč.

Zopakování: `./cz-tax run plan.md` a kontrola `./cz-tax check plan.md --ucel auto --json`.
Změněná pole ukáže `./cz-tax diff plan.md --detail`.

## Na příští návštěvu

- Rozhodnout, zda se zvýšení Karlovy mzdy od července skutečně uskutečnilo. Pokud ano, potvrdit
  skutečně vyplacené mzdy z mzdové evidence a zapsat je do nové varianty se zdrojem.
- Po skončení roku nahradit výsledek firmy před mzdami potvrzenou částkou z účetní závěrky.
  Ověřit také daňově neuznatelné náklady, odpisy a zálohy na daň firmy.
- U zaměstnanců ověřit případné děti, další slevy nebo jiné příjmy. Ty by změnily jejich čistý příjem.
