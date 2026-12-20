# 23 · Společník s výpisem brokera

[Zadání](../../../zadani/23.md) · [Upravená ukázka](../../../../../examples/navstevy/23/plan.md) · [Údaje běhu](beh.json)

**Souhrn dvou návštěv z 20. 12. 2026.** Doslovný přepis se zde nedochoval.
Obě návštěvy vedl Codex CLI 0.179.0, model `gpt-6.3-astra`, úsilí `max`.

Výsledky jsme znovu ověřili na revizi `cba4125`.

## První návštěva

Agent vysvětlil hranici u opcí a položil čtyři otázky. Zjišťoval cíl, vztah k firmám, vlastnictví investic
a možné propojení prodeje akcií s opcemi. Po upřesnění načetl [výpis](../../../../../examples/navstevy/23/vypis.csv) i [poplatky](../../../../../examples/navstevy/23/poplatky.csv)
přímo u osoby `ja`. Do osobního toku zahrnul 85 000 Kč z dividend po zahraniční srážce a 199 000 Kč
z prodeje po poplatku. Nákup za 150 000 Kč z roku 2025 ponechal ve výdajích pro výpočet zisku z prodeje.
Výsledek 49 000 Kč vysvětlil odděleně od letošních plateb.

## Návrat k plánu

Druhý agent dostal jen plán se dvěma CSV a požadavek druhé návštěvy. V odvozené variantě změnil
`ja.broker.udalosti.rijen.srazka` na 100 EUR. Potvrzené roční úhrny opcí zapsal do `ostatni.derivaty`
a skutečné pohyby do `dalsiTok`. Původní tři varianty i obě CSV zůstaly zachované.

| Osobní tok v Kč | Bez výplaty | Vyšší mzda A | Výplata B | Výplata C |
| --- | ---: | ---: | ---: | ---: |
| První návštěva | 747 888 | 924 048 | 1 002 888 | — |
| Nové porovnání | 781 890 | 958 050 | 1 036 890 | 1 036 890 |

Agent rozložil nárůst výchozího toku o 34 002 Kč. Z výpisu přišlo o 5 000 Kč víc, z opcí přibylo
40 000 Kč a česká daň stoupla o 10 998 Kč. Vysvětlil i vliv stropu zápočtu po zaokrouhlení.

Výplata B i C splní cíl s rezervou 5 000 Kč. Agent vybral C, která rozdělí o 300 000 Kč méně.
Po výplatě zbude v A, B a C postupně 800 000, 600 000 a 100 000 Kč ze staršího zisku.
Letošní výsledky po dani zůstanou 945 830, 474 000 a 237 000 Kč. Upozornil na schválení a stav hotovosti.

Před zveřejněním jsme pouze vyznačili hranici mezi návštěvami.
