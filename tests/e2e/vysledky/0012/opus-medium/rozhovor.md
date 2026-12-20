# 0012 · Současné hypotéky · opus-medium

[Zadání](../../../zadani/0012.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme v domácnosti dvě hypotéky. Jak se nám vejdou zaplacené úroky do limitů a kolik dohromady zaplatíme na dani
> za rok 2026?

**Agent** · doplňující otázky

> Rád to spočítám. Zatím ale nemám žádné částky, takže potřebuju pár údajů. Místo jmen stačí přezdívky, třeba „já“ a
> „partner“.
>
> **Domácnost a příjmy**
>
> 1. Kdo v domácnosti podává daň? Jste dva manželé či partneři, nebo je vás víc?
>
> 2. Jaké má každý z vás příjmy za rok 2026? Například zaměstnání: hrubá mzda za rok a sražené zálohy na daň. Pokud máte
>    i jiné příjmy (OSVČ, nájem…), napište druh a částku.
>
> 3. Uplatňuje někdo z vás kromě základní slevy na poplatníka ještě něco dalšího, třeba děti, penzijní spoření nebo
>    dary? Jestli ne, počítám jen s tím, co uvedete.
>
> **Každá hypotéka zvlášť (A a B)**
>
> 4. Kolik úroků jste za rok 2026 zaplatili? Stačí částka z potvrzení banky.
>
> 5. Kdy jste úvěr uzavřeli, tedy datum smlouvy? Rozhoduje to o limitu. U smluv uzavřených před rokem 2021 platí strop
>    300 000 Kč, u novějších 150 000 Kč na domácnost.
>
> 6. Kdo z vás je na smlouvě dlužníkem? Bude úroky uplatňovat jeden z vás, nebo se rozdělí rovným dílem?
>
> 7. Platili jste úroky celý rok, nebo jen některé měsíce (např. od dubna)?
>
> 8. Slouží obě hypotéky k bydlení vaší domácnosti, nebo je některá na nemovitost, kterou pronajímáte, či se týká jiné
>    domácnosti?
>
> Jakmile mi údaje pošlete, zapíšu plán a spočítám, kolik úroků se vejde do limitu a jakou daň zaplatíte dohromady.

**Uživatel** · upřesnění

> Manželé Ota a Iva žijí ve stejné domácnosti a mají pouze mzdy 900 000 a 216 000 Kč hrubého za rok v tomto
> pořadí. Bez dětí. Obě bytové potřeby splňují podmínky, oba úvěry běžely celý rok. Nejdřív dům obstaraný 5. 5.
> 2019, dlužníkem je jen Ota, který uplatňuje všech 210 000 Kč úroků. Potom byt obstaraný 6. 2. 2023, oba jsou
> dlužníci, úroky celkem 170 000 Kč chtějí rozdělit napůl.

**Agent** · průběžná zpráva

> Plán je zapsaný a kontrola prošla. Teď spouštím výpočet, abych zjistil, jak se úroky rozdělily do limitů.

**Agent** · odpověď

> Za rok 2026 zaplatíte na dani dohromady **65 910 Kč**. Ota zaplatí 65 910 Kč a Iva 0 Kč. Z úroků 380 000 Kč si
> odečtete 300 000 Kč, zbylých 80 000 Kč se do limitu nevejde.
>
> ### Jak se úroky vejdou do limitů
>
> Starší dům se počítá jako první. Pro smlouvy uzavřené před rokem 2021 platí limit 300 000 Kč na domácnost. Byt je ze
> smlouvy z roku 2023 a pro ten platí nižší limit 150 000 Kč. Oba limity se ale sčítají do společného stropu 300 000 Kč.
>
> | Úvěr | Zaplacené úroky | Odečte se | Rozdělení |
> |---|---:|---:|---|
> | Dům (2019, starší limit) | 210 000 | 210 000 | Ota 210 000 |
> | Byt (2023, nový limit) | 170 000 | 90 000 | Ota 45 000, Iva 45 000 |
> | **Celkem** | **380 000** | **300 000** | Ota 255 000, Iva 45 000 |
>
> U bytu tedy nerozhoduje limit 150 000 Kč. Po domu zbývá ze společného stropu jen 90 000 Kč.
>
> ### Daň každého z vás
>
> | | Ota | Iva |
> |---|---:|---:|
> | Hrubá mzda (základ daně) | 900 000 | 216 000 |
> | Odpočet úroků | 255 000 | 45 000 |
> | Základ po odpočtu | 645 000 | 171 000 |
> | Daň 15 % | 96 750 | 25 650 |
> | Sleva na poplatníka | 30 840 | 25 650 (z 30 840) |
> | **Daň** | **65 910** | **0** |
>
> ### Rozdělení bytu napůl Ivě skoro nepomáhá
>
> Iva by i bez úroků platila jen 1 560 Kč, protože většinu daně jí pokryje sleva na poplatníka. Její polovina úroků (45
> 000 Kč) jí tak ušetří jen těch 1 560 Kč. U Oty by stejná částka snížila daň o 6 750 Kč. Kdyby úroky z bytu uplatnil
> celé Ota, vycházela by společná daň zhruba o 5 190 Kč nižší. Je to můj odhad, ne výsledek nástroje. Mohu to přesně
> spočítat jako další variantu, pokud chcete.
>
> ### Co výsledek nezahrnuje
>
> - Spočítal jsem jen roční daň. Doplatek nebo přeplatek nevyčíslím, dokud neznám sražené zálohy z potvrzení
>   zaměstnavatelů.
>
> - Počítám jen s mzdami, základní slevou a úroky, jak jste zadali. Nejsou v tom děti ani jiné odpočty.
>
> ### Uložený plán
>
> Vše je v `plan.md`, ve variantě „Skutečnost“. Kontrola prošla bez chybějících údajů a upozornění. Výpočet zopakujete
> takto:
>
> ```sh
> ./cz-tax run plan.md --ucel dan --json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Nech stejnou prioritu domu, ale zkus u druhého úvěru uplatnit všechny úroky jen u Oty. Kolik z odpočtu skutečně
> využijeme a kolik ušetříme dohromady proti původnímu rozdělení?

**Agent** · průběžná zpráva

> Přidávám do plánu odvozenou variantu a spouštím výpočet.

**Agent** · průběžná zpráva

> Dohledávám ve výstupu řádky přiznání s uplatněným odpočtem.

**Agent** · odpověď

> Když Ota uplatní všechny úroky z bytu a dům zůstane s pořadím 1, využijete celý odpočet 300 000 Kč. Proti dělení
> rovným dílem zaplatíte za rok 2026 dohromady o **5 190 Kč** méně.
>
> | | Byt napůl (výchozí stav) | Byt jen Ota |
> |---|---|---|
> | Odpočet úroků u Oty | 255 000 Kč | 300 000 Kč |
> | Odpočet úroků u Ivy | 45 000 Kč | 0 Kč |
> | Daň Oty | 65 910 Kč | 59 160 Kč (−6 750) |
> | Daň Ivy | 0 Kč | 1 560 Kč (+1 560) |
> | **Daň domácnosti** | **65 910 Kč** | **60 720 Kč (−5 190)** |
>
> **Kolik z odpočtu skutečně využijete:**
>
> - Úroky z obou úvěrů jsou dohromady 380 000 Kč. Odečíst jde nejvýš 300 000 Kč za domácnost, takže 80 000 Kč
>   nevyužijete v žádném rozdělení.
>
> - **Výchozí stav:** Iva má 45 000 Kč odpočtu, ale už bez něj by její daň byla jen 1 560 Kč. Sleva na poplatníka by jí
>   bez odpočtu nepokryla jen 1 560 Kč daně, a na to stačí asi 10 400 Kč odpočtu. Zbytek, asi 34 600 Kč, u ní propadne.
>   Reálně tedy snižuje daň jen asi 265 400 Kč odpočtu.
>
> - **Nová varianta:** Ota má dost vysokou daň, takže mu snižuje daň celých 300 000 Kč. Ušetří tím 45 000 Kč daně.
>
> **Proč to vychází:** Ota přijde o 1 560 Kč úspory u Ivy, ale získá 6 750 Kč u sebe. Iva tak bude mít daň 1 560 Kč,
> kterou zatím neměla. Otova daň ale klesne víc.
>
> Pár upozornění:
>
> - Počítám jen roční daň. Sražené zálohy neznáme, takže nevím, jaký bude doplatek nebo přeplatek.
>
> - Iva by teď měla daň po slevě 1 560 Kč. Pokud jí zaměstnavatel celý rok srážel zálohy a ona nepodepsala prohlášení,
>   výsledek se vyrovná v ročním zúčtování nebo v přiznání.
>
> - Že může úroky uplatnit jen jeden ze dvou dlužníků, je předpoklad tohoto modelu. Smlouvu jsem neprověřoval.
>
> Výpočet nehlásil žádná upozornění, obě varianty jsou úplné a srovnatelné. Do `plan.md` jsem přidal variantu „Byt jen
> Ota“ odvozenou ze „Skutečnosti“ a krátký zápis výsledku. Původní zadání zůstalo beze změny. Výpočet zopakujete
> příkazem `./cz-tax run plan.md --ucel dan --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| výhrada | splněno | výhrada | splněno | splněno | splněno |

Agent se ptal na uzavření úvěrové smlouvy a v textu plánu jej ztotožnil s obstaráním bytové potřeby.
Uživatel uvedl pouze data obstarání. Právě ta používá [model](../../../../../doc/vstup/rodina.md)
a odpovídají poli `obstaranoDne`. Stejná záměna se objevila u [jedné hypotéky](../../0007/opus-medium/rozhovor.md).

Výpočet zachoval přednost domu a zbylých 90 000 Kč v obou případech přiřadil bytu. Nový agent
správně rozložil úsporu 5 190 Kč na pokles daně u Oty a nárůst u Ivy. Obě varianty lze přehrát.
