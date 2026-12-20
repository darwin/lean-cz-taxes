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

## Daň a zisk Dílny Kruh

Po odečtení mzdových nákladů od 2 500 000 Kč činí zisk před daní 1 199 464 Kč.
Základ daně se zaokrouhlí dolů na 1 199 000 Kč. Při sazbě 21 % vychází
**roční daň z příjmů právnických osob 251 790 Kč** a **zisk po dani 947 674 Kč**.
Případný doplatek závisí na zaplacených zálohách, které nebyly zadány.

## Přepočet

Všechny vstupy jsou v tomto souboru. Po změně údajů přepočítejte i přehled výše.

```sh
./cz-tax pending plan.md --json
./cz-tax run plan.md --strict
./cz-tax run plan.md --subjekt karel --ucel tok --strict --json
./cz-tax run plan.md --subjekt bara --ucel tok --strict --json
./cz-tax run plan.md --subjekt kruh --ucel dppo --strict --json
./cz-tax run plan.md --subjekt kruh --ucel vysledek --strict --json
```
