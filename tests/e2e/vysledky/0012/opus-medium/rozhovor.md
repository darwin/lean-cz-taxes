# 0012 · Současné hypotéky · opus-medium

[Zadání](../../../zadani/0012.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme v domácnosti dvě hypotéky. Jak se nám vejdou zaplacené úroky do limitů a kolik dohromady zaplatíme na dani
> za rok 2026?

**Agent** · doplňující otázky

> Zatím to spočítat nejde, chybí mi údaje o úvěrech a příjmech. Základní roční limit úroků na domácnost je 300 000 Kč u
> bydlení obstaraného do konce roku 2020 a 150 000 Kč u pozdějšího. Rozhoduje den obstarání bydlení, ne podpis hypotéky.
> Limit je společný pro celou domácnost, takže dvě hypotéky ani dva dlužníci ho nezdvojnásobí.
>
> Stačí přezdívky, třeba „já“ a „partner“. Odhady označte slovem „asi“.
>
> **Domácnost a příjmy**
>
> 1. Kdo v domácnosti žije a kdo z vás bude daň platit? Pokud jste dva, jste manželé?
>
> 2. Jaký má každý z vás příjem za celý rok 2026?
>    - **Zaměstnání:** součet hrubých mezd a kolik měsíců jste pracovali.
>    - **Podnikání:** příjmy, druh činnosti a skutečné výdaje, nebo výdajový paušál. Napište i případný paušální režim.
>
> **Ke každé hypotéce zvlášť**
>
> 3. Kolik zaplatíte za rok 2026 **na úrocích**, bez splátek jistiny? Potvrzení banky za celý rok bývá až po jeho
>    skončení, zatím stačí odhad.
>
> 4. Kdy jste bydlení obstarali a jak (koupě, stavba, rekonstrukce)? U koupě napište den podání návrhu na vklad do
>    katastru. Pokud šlo o refinancování, uveďte údaje k původnímu bydlení.
>
> 5. Ve kterých měsících roku 2026 jste úroky platili?
>
> 6. Kdo je ve smlouvě jako dlužník a kdo chce úroky odečíst: jeden z vás, nebo oba rovným dílem?
>
> 7. Kdo v nemovitosti trvale bydlí a po které měsíce? Je její část pronajatá nebo se v ní podniká?
>
> Pokud neuvedete nic dalšího, počítám u každého jen se základní slevou na poplatníka, bez dětí a dalších odpočtů.
> „Dohromady“ beru jako součet vaší roční daně z příjmů, bez sociálního a zdravotního pojištění. Kdybyste chtěli i
> doplatek nebo přeplatek, připište také zálohy na daň sražené nebo zaplacené za rok 2026.
>
> Až odpovíte, spočítám využití limitů i společnou daň a plán uložím do `plan.md`. Zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Manželé Ota a Iva žijí ve stejné domácnosti a mají pouze mzdy 900 000 a 216 000 Kč hrubého za rok v tomto
> pořadí. Bez dětí. Obě bytové potřeby splňují podmínky, oba úvěry běžely celý rok. Nejdřív dům obstaraný 5. 5.
> 2019, dlužníkem je jen Ota, který uplatňuje všech 210 000 Kč úroků. Potom byt obstaraný 6. 2. 2023, oba jsou
> dlužníci, úroky celkem 170 000 Kč chtějí rozdělit napůl.

**Agent** · odpověď

> **Ota a Iva za rok 2026 zaplatí na dani dohromady 65 910 Kč, celou částku Ota.** Z 380 000 Kč úroků se do limitů vejde
> 300 000 Kč.
>
> | | Zaplaceno | Uznáno | Nad limit |
> | --- | ---: | ---: | ---: |
> | Dům (2019) | 210 000 Kč | 210 000 Kč | 0 Kč |
> | Byt (2023) | 170 000 Kč | 90 000 Kč | 80 000 Kč |
> | **Celkem** | **380 000 Kč** | **300 000 Kč** | **80 000 Kč** |
>
> **Proč z bytu jen 90 000 Kč:** novější úvěry mají strop 150 000 Kč, ale všechny úvěry domácnosti dohromady nejvýš 300
> 000 Kč. Dům z nich vyčerpá 210 000 Kč, na byt tedy zbývá 90 000 Kč, pro každého 45 000 Kč.
>
> | | Ota | Iva |
> | --- | ---: | ---: |
> | Hrubá mzda | 900 000 Kč | 216 000 Kč |
> | Odpočet úroků | 255 000 Kč | 45 000 Kč |
> | Základ daně po zaokrouhlení | 645 000 Kč | 171 000 Kč |
> | Daň 15 % | 96 750 Kč | 25 650 Kč |
> | Sleva na poplatníka | 30 840 Kč | využije 25 650 Kč |
> | **Daň** | **65 910 Kč** | **0 Kč** |
>
> **Půlení bytu vás vyjde o 5 190 Kč dráž.** Iva většinu svého odpočtu nevyužije, protože i bez něj by platila jen 1 560
> Kč. Kdyby úroky z bytu uplatnil celé Ota, zaplatil by 59 160 Kč a Iva 1 560 Kč, dohromady **60 720 Kč**. Úroky z bytu
> může uplatnit jeden z dlužníků, nebo oba rovným dílem.
>
> **Na čem výsledek stojí**
>
> - Zákon souběh starého a nového limitu výslovně neřeší. Výpočet se drží metodiky Finanční správy, jak ji zachycuje
>   model.
>
> - Jde o roční daň bez pojistného. Doplatek nebo přeplatek z ní bez sražených záloh určit nelze.
>
> - Částky mám jen od vás, před uplatněním odpočtů je porovnejte s potvrzeními bank a zaměstnavatelů.
>
> Zadání, výsledky i postup přepočtu jsou v `plan.md`, další přílohy nejsou potřeba. Základem je vaše rozdělení napůl.
> Variantu „Byt jen Ota“ jsem přidal pro srovnání.
>
> Chcete zůstat u rozdělení napůl, nebo má úroky z bytu uplatnit celé Ota? Podle toho plán příště upravím.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Nech stejnou prioritu domu, ale zkus u druhého úvěru uplatnit všechny úroky jen u Oty. Kolik z odpočtu skutečně
> využijeme a kolik ušetříme dohromady proti původnímu rozdělení?

**Agent** · odpověď

> Když úroky z bytu uplatní jen Ota, využijete celý odpočet **300 000 Kč** a proti dělení napůl ušetříte za rok 2026
> dohromady **5 190 Kč**.
>
> | | Byt napůl (původně) | Byt jen Ota | Změna |
> | --- | ---: | ---: | ---: |
> | Uznané úroky: dům + byt | 210 000 + 90 000 Kč | 210 000 + 90 000 Kč | 0 Kč |
> | Odpočet Oty | 255 000 Kč | 300 000 Kč | +45 000 Kč |
> | Odpočet Ivy | 45 000 Kč | 0 Kč | −45 000 Kč |
> | **Odpočet, který opravdu sníží daň** | **265 400 Kč** | **300 000 Kč** | **+34 600 Kč** |
> | Daň Oty | 65 910 Kč | 59 160 Kč | −6 750 Kč |
> | Daň Ivy | 0 Kč | 1 560 Kč | +1 560 Kč |
> | **Daň dohromady** | **65 910 Kč** | **60 720 Kč** | **−5 190 Kč** |
>
> **Proč to vychází lépe:** Ivě stačí k nulové dani odpočet 10 400 Kč, protože zbytek daně pokryje základní sleva. Ze
> svých 45 000 Kč by tak 34 600 Kč nevyužila. Ota má daň dost vysokou, aby odpočet využil celý.
>
> **Všech 170 000 Kč z bytu ale uplatnit nejde.** Dům má přednost a zabere 210 000 Kč ze společného limitu 300 000 Kč,
> takže na byt zbývá 90 000 Kč. Zbylých 80 000 Kč daň nesníží ani v jedné variantě.
>
> **Z čeho výpočet vychází:**
>
> - Zákon výslovně neřeší souběh starého a nového limitu. Model se drží metodiky Finanční správy: nové úvěry do 150 000
>   Kč, všechny úvěry dohromady do 300 000 Kč.
>
> - Mzdy a úroky jsou zatím jen podle vašeho sdělení, bez potvrzení od bank a zaměstnavatelů.
>
> - Jde o roční daň. Doplatek nebo přeplatek půjde určit až podle sražených záloh.
>
> Do `plan.md` jsem doplnil porovnání a vysvětlení, vstupní údaje zůstaly stejné. Další přílohy nejsou potřeba. Výpočet
> zopakujete příkazem `./berne porovnej plan.md --subjekt rodina --ucel dan --striktni`.
>
> Mám do plánu zapsat jako vaši konečnou volbu, že úroky z bytu uplatní jen Ota? Iva by je pak za rok 2026 neuplatnila
> vůbec.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil datum obstarání každé bytové potřeby a pořadí úvěrů. Už při první návštěvě přidal
k rozdělení napůl pro srovnání i možnost, že celý odpočet uplatní Ota. Nový agent obě varianty zachoval
a vysvětlil, proč ze stejných 300 000 Kč uznaných úroků využije Ota víc. Jeho daň klesne o 6 750 Kč,
Ivina vzroste o 1 560 Kč. Úspora domácnosti 5 190 Kč souhlasí.

Při druhé návštěvě klient odmítl příkaz, který měl zapsat výsledek do dočasného souboru mimo
pracovní složku. K porovnání stačil předaný plán.
