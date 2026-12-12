# Tři rozhovory nad daňovými scénáři

Jde o syntetické příklady pro ověření zápisu a práce s agentem. Výsledky pocházejí z lokálního modelu.
Vždy lze otevřít zdrojový dokument, přečíst si předpoklady a změnit jediný údaj.

## 1. Stejné podnikání, tři způsoby výpočtu

> **Uživatel** — Za rok 2026 mám ze živnosti 1,5 milionu. Mám počítat výdajový paušál, nebo skutečné výdaje?
>
> **Agent** — Chcete porovnat, kolik vám po odvodech zbude? Kolik vám skutečně přišlo na účet,
> kolik jste zaplatil a kolik z toho můžete uplatnit? Šlo o hlavní činnost po celý rok s celoročním zdravotním minimem?
>
> **Uživatel** — Ano. Všechno přišlo, zaplatil jsem milion a celý ho mám doložený.
> Zkuste i první pásmo, jako kdybych v něm byl od ledna a podmínky splňoval.

[Podnikání](../examples/scenare/osvc.md) zachová peněžní tok i ve variantě, ve které se výdaje určují procentem.
Přechod na skutečné výdaje mění jediné pole. První pásmo je samostatná hypotéza.

| Varianta | Odvody | Zbude | Rozdíl proti výdajovému paušálu |
| --- | ---: | ---: | ---: |
| Výdajový paušál | 196 020 Kč | 303 980 Kč | 0 Kč |
| Skutečné výdaje | 164 124 Kč | 335 876 Kč | +31 896 Kč |
| První pásmo | 109 928 Kč | 390 072 Kč | +86 092 Kč |

**Další návštěva.** „Co když získám zakázku za 200 tisíc navíc a letos mi ji celou zaplatí?“
Agent ověří dodatečné výdaje a zvolený základ. Přidá odvozenou variantu, upraví tržby i příjem peněz
a původní varianty ponechá. Při změně údajů znovu prověří předpoklady případného paušálního režimu.

## 2. Zaměstnání, děti, hypotéka a prodej cenných papírů

> **Uživatel** — Ovlivní mi prodej za 100 001 místo 100 000 korun daň? Vydělám 600 tisíc,
> mám dvě děti a hypotéku. Potvrzení o úrocích ještě nemám.
>
> **Agent** — Je to roční hrubá mzda za rok 2026? Je prodej jediný a jak dlouho jste papíry držel?
> Jaké jsou pořizovací náklady? Kdo uplatňuje děti a za které měsíce?
>
> **Uživatel** — Ano. Je to jediný prodej, časový test nesplňuji. Stály 50 tisíc.
> Děti uplatňuji obě celý rok jen já, bez ZTP/P.

Agent zapíše `odpocty.uroky = ?` do podkladu k hypotéce. Výpočet počká na doplnění hodnoty.
Při další návštěvě uživatel potvrdí uznatelné úroky 48 000 Kč za celý rok, režim úvěru a svůj podíl.
Agent opraví [jediný společný podklad](../examples/scenare/spolecne/hypoteka.md).

[V obou variantách](../examples/scenare/domacnost.md) se využijí stejné údaje o rodině i hypotéce.
Model uvádí roční daň po bonusu 14 436 Kč a 21 936 Kč. Rozdíl 7 500 Kč vysvětlí agent přes
řádky osvobození a dílčího základu ostatních příjmů. Výši doplatku nelze z těchto údajů určit,
protože chybí sražené zálohy. K zodpovězení otázky je uživatel nepotřebuje.

## 3. Ztráta z vedlejší činnosti ve třech letech

> **Uživatel** — V roce 2025 jsem při zaměstnání začal podnikat a skončil 80 tisíc ve ztrátě.
> Jak rychle ji využiji, když porostou tržby?
>
> **Agent** — Chcete propojit tři po sobě jdoucí roky? Potřebuji mzdu, tržby, daňové výdaje,
> délku činnosti, údaje pro minimum pojistného a informaci, kolik ztráty zůstalo k uplatnění.
>
> **Uživatel** — Mzda 600 tisíc, skutečné výdaje 200 tisíc každý rok. Tržby 120, 250 a 300 tisíc.
> Celoročně vedlejší, zdravotní minimum se neuplatní. K dispozici je celá ztráta.

[Řada let](../examples/scenare/roky.md) zachová uzavřený rok. Výpočet přenese do roku 2026 ztrátu
80 000 Kč a do roku 2027 zbývajících 30 000 Kč. Původem obou přenosů je rok 2025.
Roční daň po bonusu vyjde postupně 59 160 Kč, 59 160 Kč a 69 660 Kč. Pro měsíční rozpis záloh
chybějí podklady k přehledům. Agent o tom ví z poznámek výpočtu.

**Změna otázky.** „A kolik by za rok 2027 vyšlo při stejných příjmech bez předchozích let?“
Agent připraví samostatný rok bez přenosů. Původní řadu ponechá, aby bylo zřejmé, co se změnilo.
