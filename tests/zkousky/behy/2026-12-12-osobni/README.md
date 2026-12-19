# 12. 12. 2026 · Osobní scénáře

[Zadání rozhovorů](../../README.md#zkouškové-rozhovory) · [Všechny běhy](../../README.md#záznamy-běhů)

**Obě návštěvy** · Codex CLI 0.177.3 · model `gpt-6.3-astra` · effort `max`

Při prvním běhu jsme použili rozhovory **01–10**. Zajímalo nás, co si agent vyjasní před výpočtem
a zda jeho plán stačí jinému agentovi při návratu. Níže jsou [otázky agentů](#na-co-se-agent-doptal)
a [scénáře v Markdownu](../../../../doc/scenare.md) s výsledky obou návštěv.

Po vydání gramatiky a katalogu jsme stejná zadání [zopakovali s dalšími agenty](../2026-12-19-opakovani/README.md).

## Co vyšlo

Částky jsou v Kč. Sloupec `--ucel` určuje, na kterou otázku odpovídají. Záporný doplatek znamená
přeplatek. U ztráty čtěte postupně roky 2025, 2026 a 2027, u ostatních řádků dvě varianty téhož roku.

| Scénář | `--ucel` | Původní výsledek | Po doplnění | Co se změnilo |
| --- | --- | ---: | ---: | --- |
| [01 Zakázka](01/plan.md) | `tok` | 692 088 | 769 664 | Po zaplacení nákladů a odvodů zbývá o 77 576 víc. |
| [02 Dary](02/plan.md) | `doplatek` | −2 840 | −5 840 | Přeplatek roste o 3 000. |
| [03 Prodej akcií](03/plan.md) | `dan` | 65 160 | 72 660 | O korunu vyšší nabídka zvyšuje daň o 7 500. |
| [04 Vedlejší živnost](04/plan.md) | `duchodove` | 17 948 | 0 | Po snížení tržby o korunu zaniká účast. |
| [05 Nájem](05/plan.md) | `dan` | 6 960 | 5 160 | Se skutečnými výdaji klesá daň o 1 800. |
| [06 Přenos ztráty](06/plan.md) | `dan` | 59 160 a 59 160 | 69 660 | V posledním roce se uplatní zbývajících 30 000. |
| [07 Úroky z hypotéky](07/plan.md) | `dan` | 31 236 | 29 886 | Potvrzení banky snižuje daň proti odhadu o 1 350. |
| [08 Zvýšení mzdy](08/plan.md) | `tok` | 471 240 | 493 260 | Přidání od července zvýší čistý tok o 22 020. |
| [09 Odhad pro rok 2028](09/plan.md) | `odvody` | 133 632 | 136 632 | Při stejných předpokladech rostou odvody o 3 000. |
| [10 Lednová dohoda](10/plan.md) | `dan-celkem` | 1 500 | 0 | Zahrnutím dohody do přiznání klesne celková daň o 1 500. |

## Co zkouška odhalila

- **Dohoda** ukázala, jak snadno se dá přehlédnout srážka mimo přiznání. Samotná roční daň po bonusu
  vychází v obou variantách nulová. Proto je nově k dispozici
  [volba `dan-celkem`](../../../../doc/scenare.md#stačí-údaje-pro-moji-otázku).
- **Vedlejší živnost** vyžaduje rozlišit účast a výši pojistného. Příkaz `diff --ucel duchodove` ukazuje
  obojí. Při původní tržbě vychází v [čistém modelu](04/cisty.md) nula, po korekci podle formuláře
  17 948 Kč. Oba výpočty používají [týž podklad](04/zivnost.md).
- **Ztráta** se do roku 2026 přenesla ve výši 80 000 Kč. Z toho se skutečně uplatnilo 50 000 Kč.
  Agent musel ověřit roční doklad zvlášť. Nyní [přehled let](../../../../doc/vstup/roky.md) ukazuje
  čerpání i zůstatek přímo.
- **Hypotéka** ověřila, že lze ponechat [rodinný podklad](07/rodina-2026.md) s odhadem a převzít
  skutečnou částku jen do nové varianty. Příkaz `./cz-tax show` ukáže, odkud obě částky pocházejí.
  V tomto záznamu byl odhad jen v próze. V [novém podkladu](../2026-12-19-opakovani/07/rodina.md)
  ho rozpozná i `pending`.

Vyzkoušejte si tři z těchto situací z kořene sestaveného projektu.

<!-- overit -->
```bash
./cz-tax diff tests/zkousky/behy/2026-12-12-osobni/10/plan.md --ucel dan-celkem --strict
./cz-tax diff tests/zkousky/behy/2026-12-12-osobni/04/plan.md --ucel duchodove --strict
./cz-tax years tests/zkousky/behy/2026-12-12-osobni/06/plan.md --ucel dan --strict
```

## Jak zkouška probíhala

Dne 12. prosince 2026 si tři agenti stejného modelu rozdělili deset syntetických zadání.
Měli k dispozici [návod pro agenta](../../../../skills/cz-taxes/SKILL.md), veřejnou dokumentaci
a příkazy projektu. U všech deseti případů se nejprve doptali. Po upřesnění vytvořili scénář,
provedli výpočet a odpověděli. Při druhé návštěvě převzal každý případ jiný agent. Dostal jen
uložené podklady a nový požadavek bez předchozí konverzace.

Ve všech deseti případech zůstalo původní znění scénáře zachované. Nezměnil se ani jeden
ze sdílených souborů. Zkouška prověřila předání práce mezi agenty stejného modelu.
Vypovídá jen o těchto zadáních. Správnost vůči formulářům a dalším nezávislým podkladům
sledujeme [samostatně](../../../../doc/overeni.md).

Příkaz `python3 -BEs tests/test_visits.py` zopakuje výpočty obou návštěv bez volání agentů.
V každém `plan.md` odděluje původní obsah od doplnění dodatečně vložená značka
`<!-- dalsi-navsteva -->`. [Test](../../../test_visits.py) porovná původní vstup a výsledek
s odpovídající částí rozšířeného scénáře a ověří částky v tabulce.

## Na co se agent doptal

U každého rozhovoru jsou otázky z první návštěvy. V nadpisu najdete odkaz na zadání pro obě návštěvy.

### [01 · Zakázka](../../zadani/01.md)

1. Chcete vědět, kolik vám za celý rok 2026 zůstane po provozních výdajích, dani, zdravotním a důchodovém
   pojistném? Je 1,2 milionu Kč celoroční tržba, dosud vystavené faktury, nebo zisk?
2. Kolik za rok skutečně přijmete a kolik zaplatíte za provoz bez daně z příjmů a pojistného? Pokud se
   daňové příjmy liší od přijatých peněz, kolik činí?
3. O jakou živnost jde? Uplatňujete výdaje procentem z příjmů, nebo platíte paušální daň? V jaké sazbě,
   případně v jakém pásmu a za kolik měsíců?
4. Ve kterých měsících byla živnost hlavní a ve kterých vedlejší? Platilo pro vás snížené minimum při
   zahájení podnikání nebo výjimka z minima pojistného? Pokud ano, kdy?

### [02 · Dary](../../zadani/02.md)

1. Za který rok to řešíte? Je 600 000 Kč úhrn hrubých zdanitelných příjmů ze všech zaměstnání podle
   potvrzení, nebo čistá mzda? Pokud jde o čistou mzdu, kolik činil hrubý zdanitelný příjem?
2. Kolik vám podle potvrzení zaměstnavatelé celkem srazili na zálohách na daň před vrácením případného
   přeplatku? Kolik už vám vrátili a platil jste nějaké zálohy sám? Uveďte i případné nuly.

### [03 · Prodej akcií](../../zadani/03.md)

1. Chcete spočítat roční daň pro případ, že nabídku přijmete? Kdy byste akcie převedl a kdy dostal peníze?
   Je 100 000 Kč přesná prodejní cena před poplatky, nebo zisk?
2. Jde o soukromé akcie, které jste sám koupil? Kdy a za kolik jste prodávané akcie pořídil a kolik činí
   související poplatky?
3. Kolik za tentýž rok utržíte za všechny prodeje cenných papírů včetně této nabídky? U dalších prodejů
   prosím uveďte také data nákupu a prodeje, obě ceny a poplatky.
4. Budete mít ve stejném roce ještě jiné zdanitelné příjmy, například ze zaměstnání? Pokud ano, jaké a v
   jaké výši?

### [04 · Vedlejší živnost](../../zadani/04.md)

1. Je 279 339 Kč tržba před výdaji, nebo už daňový základ po výdajích? Pokud jde o tržbu, jaký druh živnosti
   provozujete a jaké výdaje uplatňujete v přiznání (procento, nebo přesnou částku)?
2. Ve kterých měsících roku 2025 jste podnikal? Byla činnost po celou dobu vedlejší i pro ČSSZ? Byly některé
   měsíce vyloučené kvůli dávkám z nemocenského pojištění OSVČ?
3. Přihlásil jste se z vedlejší činnosti k důchodovému pojištění dobrovolně? Pokud jste byl zároveň
   zaměstnaný, jaký byl roční vyměřovací základ ze zaměstnání pro sociální pojištění?

### [05 · Nájem](../../zadani/05.md)

1. Za který rok počítáme a jde o běžný nájem soukromého bytu, krátkodobé ubytování, nebo jiný příjem? Je 360
   000 Kč vaše hrubé nájemné bez záloh na služby?
2. Jaké další zdanitelné příjmy v tom roce máte, třeba roční hrubou mzdu? Chcete zjistit, o kolik vám byt
   zvýší daň a kolik z něj zbude i po nákladech?
3. Kolik za byt skutečně zaplatíte a kolik činí daňově uznatelné výdaje včetně případných odpisů? Chcete je
   porovnat s výdajovým paušálem?

### [06 · Přenos ztráty](../../zadani/06.md)

1. Kolik z pravomocně stanovené daňové ztráty za rok 2025 vám zbývá k uplatnění v roce 2026? Chcete letos
   využít maximum, nebo jen část?
2. Jakou máte letos hrubou roční mzdu, druh podnikání, tržby a daňové výdaje? Uplatňujete skutečné výdaje,
   nebo paušál? Pokud ztrátu teprve potřebujeme určit, doplňte stejné údaje i za loňský rok.
3. Zajímá vás vedle daně a zbytku ztráty i pojistné OSVČ? Pokud ano, kolik měsíců byla činnost hlavní či
   vedlejší a za kolik měsíců platí zdravotní minimum?

### [07 · Úroky z hypotéky](../../zadani/07.md)

1. Z čeho máte v roce 2026 příjmy a v jaké roční výši? U zaměstnání stačí hrubá zdanitelná mzda, u podnikání
   doplňte i druh činnosti a výdaje.
2. Které vyživované děti ve společné domácnosti uplatňujete vy a které druhý rodič? U každého uveďte pořadí,
   měsíce nároku a případný průkaz ZTP/P.
3. Kdy jste pořídili bydlení, na které hypotéka slouží, a splňujete podmínky odpočtu pro vlastní bydlení?
   Kolik uznatelných úroků za celou domácnost uvádí banka za rok 2026, za kolik měsíců a jak se o odpočet
   dělíte?

### [08 · Zvýšení mzdy](../../zadani/08.md)

- Za který rok chcete výsledek? Je 50 000 Kč hrubá, nebo čistá mzda z běžného pracovního poměru u jednoho
  zaměstnavatele? Platí pro všech 12 měsíců, případně jaké byly hrubé mzdy po měsících?
- Jde vám o částku po roční dani a obou pojistných bez dalších výdajů, nebo o součet výplat na účet? U
  výplat prosím uveďte i měsíce s podepsaným prohlášením poplatníka.

### [09 · Odhad pro rok 2028](../../zadani/09.md)

- Je 900 000 Kč roční hrubá mzda, tržby z podnikání před výdaji, zisk, nebo jiný příjem? Má odhad zahrnout
  roční daň i obě pojistná?
- U zaměstnání prosím uveďte hrubé mzdy po měsících. U podnikání prosím upřesněte druh činnosti, výdajový
  paušál či částku skutečných výdajů, případně pásmo paušální daně. Kolik měsíců bude činnost hlavní a kolik
  vedlejší? Platí běžná minima pojistného?
- Pro rok 2028 můžu vyjít z pravidel roku 2027. Jaký růst průměrné a minimální mzdy mám předpokládat u každé
  z nich, případně jaké částky použít?

### [10 · Lednová dohoda](../../zadani/10.md)

- Jde v roce 2026 o DPP, nebo DPČ? Je 10 000 Kč hrubá odměna za jediný měsíc, nebo se opakuje? Ve kterých
  měsících a v jaké výši byla zúčtována?
- Máte u zaměstnavatele na tyto měsíce podepsané prohlášení poplatníka? Zajímá vás daň při výplatě i možnost
  získat ji zpět přes přiznání? Pokud už proběhla výplata, kolik zaměstnavatel na dani strhl?
