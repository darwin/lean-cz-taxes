# 21 · Cílová výplata ze tří firem

[Zadání](../../../zadani/21.md) · [Upravená ukázka](../../../../../examples/navstevy/21/plan.md) · [Údaje běhu](beh.json)

**Souhrn dvou návštěv z 19. 12. 2026.** Doslovný přepis se zde nedochoval.
Obě návštěvy vedl Codex CLI 0.179.0, model `gpt-6.3-astra`, úsilí `max`.

## První návštěva

Agent se zeptal na rezidenci, přímé vlastnictví, druh odměny a na to, kdo zahraniční investici drží
a zda z ní už přišly peníze. Pro každou firmu si vyžádal podíl na zisku a dostupný starší zisk.
Po upřesnění sestavil výchozí stav a tři návrhy. Mzdy i zahraniční příjem ponechal mimo srovnání.

A i B vyšly pro příjemce stejně. Agent v první větě doporučil B, protože by celkem rozdělila méně.
Teprve později v odpovědi tuto podmínku pojmenoval. Společník takovou prioritu nezadal.
Do [návodu pro agenta](../../../../../skills/cz-taxes/SKILL.md#jak-odpovědět) jsme před druhou návštěvou
doplnili pokyn uvést shodu hned a další kritérium nabídnout podmíněně.

## Druhá návštěva

Jiný agent převzal plán bez historie konverzace. Doplnil společnou výplatu B a C. Všechny částky jsou v Kč.

| Návrh | Firmy rozdělí celkem | Společníkovi hrubého | Společníkovi po srážce | Ostatním hrubého |
| --- | ---: | ---: | ---: | ---: |
| Bez výplaty | 0 | 0 | 0 | 0 |
| A | 1 200 000 | 360 000 | 306 000 | 840 000 |
| B | 720 000 | 360 000 | 306 000 | 360 000 |
| C | 300 000 | 300 000 | 255 000 | 0 |
| B + C | 420 000 | 360 000 | 306 000 | 60 000 |

Agent začal shodou tří návrhů. Při společné výplatě rozdělí firmy nejméně ze všech možností nad cílem,
ale C zbude jen 10 000 Kč staršího zisku. Při výplatě pouze z B zůstane v C všech 310 000 Kč.
Uživatel mezitím upřesnil, že zahraniční platba pochází z odkupu ETF. Agent v plánu zaznamenal,
co doplnit z výpisu. Zdanění odkupu zůstává otevřené.
