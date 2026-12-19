# 19. 12. 2026 · Společník s výpisem

[Přehled zkoušek](../../README.md) · [Zadání 23](../../zadani/23.md) · [Uložený plán](23/plan.md)

Obě návštěvy vedl Codex CLI 0.179.0 s modelem `gpt-6.3-astra` a nastavením `effort` na `max`.
Každý agent pracoval v novém rozhovoru s místním [návodem](../../../../skills/cz-taxes/SKILL.md).
Výpočet při zkoušce odpovídal revizi `b9b637b`.

Agent se ptal na vlastnictví investic, formu odměny, rozhodovací kritérium a vztah akcií k opcím.
Nákup z ledna 2025 správně uplatnil jen při výpočtu zisku z prodeje. Do roku 2026 vstoupila tržba
200 000 Kč a poplatek 1 000 Kč. Neposouzené opce nechal při první návštěvě stranou.

| Osobní tok v Kč | Bez výplaty | Vyšší mzda A | Výplata B | Výplata C |
| --- | ---: | ---: | ---: | ---: |
| První návštěva | 747 888 | 924 048 | 1 002 888 | — |
| Nové porovnání | 781 890 | 958 050 | 1 036 890 | 1 036 890 |

Druhý agent zachoval první tři varianty. Vybral C, protože při stejném čistém přírůstku 255 000 Kč
rozdělí všem společníkům 300 000 Kč, zatímco B by rozdělila 600 000 Kč.
Rozložil změnu výchozího toku na 40 000 Kč z opcí, 5 000 Kč z nižší srážky a zvýšení české daně o 10 998 Kč.
Vysvětlil i dvě koruny vlivem zaokrouhlení koeficientu původního zápočtu ve formuláři.

## Kde se práce zadrhla

Propojený plán neuměl načíst [výpis](23/vypis.csv) a [poplatky](23/poplatky.csv) u osoby.
První agent vytvořil [druhý scénář](23/broker.md) a skript pro přenos výsledků. Další agent musel upravit
oba plány i skript. Pole `osoby.ja.zapocet` navíc ukazovalo nulu. Roční doklad přitom v obecném základu
uplatnil zápočet 14 998,725 Kč u původní mzdy a 10 000 Kč po opravě.

Při zveřejnění jsme vyznačili hranici návštěv a pokyny pro spuštění pomocného skriptu nahradili poznámkou
o přenosu. Skript nepublikujeme. Zachovali jsme obě CSV, podklad i přenesené hodnoty ve všech sedmi variantách.
[Test](../../../test_visits.py) opakuje výpočty propojeného plánu bez skriptu.
