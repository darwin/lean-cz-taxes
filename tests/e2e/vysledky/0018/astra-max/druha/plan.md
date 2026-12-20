# Dílna Kruh – mzdy a daň firmy za rok 2026

Karel a Bára jsou čeští daňoví rezidenti. Oba pracují v Dílně Kruh po celý rok
v běžném pracovním poměru a mají u ní podepsané prohlášení poplatníka.
Každý uplatňuje jen základní slevu na poplatníka. Jediným příjmem každého
z nich je uvedená hrubá mzda za každý z dvanácti měsíců.

Výsledek firmy je před daní i před oběma hrubými mzdami a pojistným
zaměstnavatele. Firma nemá další úpravy základu daně ani ztrátu k uplatnění.
Vstupy vycházejí ze syntetických údajů uživatele.

```dane
verze 1
rok 2026

osoba karel "Karel"
    prohlaseniU = kruh

osoba bara "Bára"
    prohlaseniU = kruh

firma kruh "Dílna Kruh"
    vysledekPredMzdou = 2 500 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč

varianta "Základ"
    kruh.mzda.karel = 45 000 Kč
    kruh.mzda.bara = 36 000 Kč

varianta "Karel od července 50 000 Kč" z "Základ"
    kruh.mzda.karel: 6x45000 6x50000
```

## Výsledky varianty „Základ“ za rok 2026

Všechny částky jsou v Kč. Měsíční částky jsou stejné od ledna do prosince.

| Položka | Karel | Bára | Celkem |
| --- | ---: | ---: | ---: |
| Čistá mzda měsíčně | 35 600 | 28 994 | 64 594 |
| Náklad firmy měsíčně | 60 210 | 48 168 | 108 378 |
| Hrubá mzda ročně | 540 000 | 432 000 | 972 000 |
| Sociální pojistné zaměstnance ročně | 38 340 | 30 672 | 69 012 |
| Zdravotní pojistné zaměstnance ročně | 24 300 | 19 440 | 43 740 |
| Roční daň zaměstnance po slevě | 50 160 | 33 960 | 84 120 |
| **Čistá mzda ročně** | **427 200** | **347 928** | **775 128** |
| Pojistné zaměstnavatele ročně | 182 520 | 146 016 | 328 536 |
| **Náklad firmy ročně** | **722 520** | **578 016** | **1 300 536** |

Každý zaměstnanec uplatní slevu 30 840 Kč za rok. Náklad firmy zahrnuje
hrubé mzdy a pojistné placené zaměstnavatelem. Z toho na sociální pojištění
zaměstnavatele připadá 241 056 Kč a na zdravotní 87 480 Kč.

## Daň a zisk Dílny Kruh ve variantě „Základ“

Po odečtení mzdových nákladů od 2 500 000 Kč činí zisk před daní 1 199 464 Kč.
Základ daně se zaokrouhlí dolů na 1 199 000 Kč. Při sazbě 21 % vychází
**roční daň z příjmů právnických osob 251 790 Kč** a **zisk po dani 947 674 Kč**.
Případný doplatek závisí na zaplacených zálohách, které nebyly zadány.

## Varianta „Karel od července 50 000 Kč“

Od ledna do června 2026 zůstává Karlovi 45 000 Kč hrubého a 35 600 Kč čistého měsíčně.
Od července do prosince by dostával 50 000 Kč hrubého a **39 270 Kč čistého měsíčně**.
Z měsíčního zvýšení o 5 000 Kč by na sociální pojistné připadlo 355 Kč navíc,
na zdravotní 225 Kč a na zálohu na daň 750 Kč. Karlovi by tak zůstalo **o 3 670 Kč víc**.

Bára by dál dostávala 36 000 Kč hrubého a **28 994 Kč čistého měsíčně**.
Její mzda, pojistné i daň zůstávají stejné po celý rok.

### Roční srovnání zaměstnanců v Kč

| Položka | Karel v základu | Karel po zvýšení | Rozdíl u Karla | Bára v obou variantách |
| --- | ---: | ---: | ---: | ---: |
| Hrubá mzda | 540 000 | 570 000 | +30 000 | 432 000 |
| Sociální pojistné zaměstnance | 38 340 | 40 470 | +2 130 | 30 672 |
| Zdravotní pojistné zaměstnance | 24 300 | 25 650 | +1 350 | 19 440 |
| Daň po slevě | 50 160 | 54 660 | +4 500 | 33 960 |
| **Čistá mzda** | **427 200** | **449 220** | **+22 020** | **347 928** |
| Náklad firmy na zaměstnance | 722 520 | 762 660 | +40 140 | 578 016 |

### Roční srovnání Dílny Kruh v Kč

Od července by měsíční náklad na Karla vzrostl z 60 210 Kč na 66 900 Kč.
Za oba zaměstnance by firma měsíčně platila 115 068 Kč místo 108 378 Kč.

| Položka | Základ | Po zvýšení od července | Rozdíl |
| --- | ---: | ---: | ---: |
| Hrubé mzdy | 972 000 | 1 002 000 | +30 000 |
| Sociální pojistné zaměstnavatele | 241 056 | 248 496 | +7 440 |
| Zdravotní pojistné zaměstnavatele | 87 480 | 90 180 | +2 700 |
| **Celkový mzdový náklad** | **1 300 536** | **1 340 676** | **+40 140** |
| Zisk před daní | 1 199 464 | 1 159 324 | −40 140 |
| Základ daně po zaokrouhlení | 1 199 000 | 1 159 000 | −40 000 |
| **Roční daň z příjmů právnických osob** | **251 790** | **243 390** | **−8 400** |
| **Zisk po dani** | **947 674** | **915 934** | **−31 740** |

K vyšší hrubé mzdě by firma za šest měsíců přidala 10 140 Kč na pojistném.
Po zaokrouhlení základu daně dolů na celé tisíce by se základ snížil o 40 000 Kč.
Při sazbě 21 % by firma ušetřila na dani 8 400 Kč, takže by jí po dani zůstalo
**o 31 740 Kč méně**.

## Přepočet

Všechny vstupy jsou v tomto souboru. Po změně údajů přepočítejte i přehledy výše.

```sh
./cz-tax pending plan.md --json
./cz-tax run plan.md --strict
./cz-tax run plan.md --subjekt karel --ucel tok --strict --json
./cz-tax run plan.md --subjekt bara --ucel tok --strict --json
./cz-tax run plan.md --subjekt kruh --ucel dppo --strict --json
./cz-tax run plan.md --subjekt kruh --ucel vysledek --strict --json
./cz-tax diff plan.md --subjekt kruh --ucel dppo --strict --detail
```
