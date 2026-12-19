# Vlastní scénář s agentem

[Dokumentace](README.md) · [Příběhy](pribehy.md) · [Soukromé podklady](podklady.md) · [Jak číst výsledky](vystup.md)

Agent potřebuje přístup k tomuto projektu, k soukromé složce se scénáři a k terminálu.
Stačí mu ukázat [instrukce projektu](../skills/cz-taxes/SKILL.md). Příkazy může spouštět za vás.

Předání si můžete vyzkoušet na [smyšleném zadání bez výsledků](../examples/zkousky/2026-12-19-propojene/zadani.md).
Začněte třeba rozdělením měsíců mezi rodiče nebo změnou mzdy ve firmě se dvěma zaměstnanci.

## První návštěva

> Přečti si `skills/cz-taxes/SKILL.md`. Podnikám a chci vědět, kolik mi za rok 2026
> zbude při skutečných výdajích a při výdajích procentem. Projdi se mnou chybějící údaje.
> Co zatím nevím, nech s otazníkem. Plán ulož do `~/moje-dane/2026.md`.

Připravte si údaje o příjmech, skutečných platbách a měsících činnosti. K modelovému výpočtu
nepotřebujete jméno, rodné číslo ani čísla účtů. Scénář, snímky i HTML zprávy se skutečnými
částkami patří mimo projekt. Výpočet běží místně. Co z podkladů vidí poskytovatel vašeho agenta,
závisí na nastavení agenta.

## Změna plánu

> Vrať se k `~/moje-dane/2026.md`. Vedle původního plánu přidej variantu s další zakázkou.
> Za stejnou činnost bych ještě letos dostal 200 tisíc Kč navíc, výdaje se nezmění.
> Ukaž, která pole se změnila a o kolik mi vzrostou odvody a čistý tok.

Zkontrolujte, s jakou variantou agent výsledek porovnává. U této změny se zvýší tržby
i skutečně přijaté peníze. [Stejnou otázku si můžete projít krok za krokem](rychly-start.md).

## Po konci roku

> Do plánu přidej variantu „Skutečnost“. Uveď, které částky ještě vycházejí z odhadů.
> Chci znát doplatek daně. Rozepiš roční daň a už zaplacené zálohy. Z potvrzené
> varianty pak připrav výhled na rok 2027.

V odpovědi hledejte rok, variantu, předpoklady a konkrétní chybějící údaje.
Roční daň, doplatek a budoucí zálohy jsou [tři různé částky](vystup.md).
[Příklad přes tři roky](../examples/denik/README.md) ukazuje, které údaje se převzaly a které je třeba zadat znovu.
