# Deset scénářů s agentem při dvou návštěvách

[Všechny zkoušky](../README.md)

Co má agent zjistit, když se člověk zeptá „Kolik mi zbyde po všem?“ A dokáže jiný agent při další
návštěvě přidat zakázku, aniž by přepsal původní plán? U každé otázky najdete zadání, doplňující
dotazy a skutečný [scénář v Markdownu](../../../doc/scenare.md), který při zkoušce vznikl.

Stejná zadání jsme po vydání gramatiky a katalogu [zopakovali s dalšími agenty](../2026-12-19-opakovani/README.md).
Zde ponecháváme původní záznam z 12. prosince 2026.
Navazuje [deset příkladů pro rodinu, firmy a DPH](../2026-12-19-propojene/README.md) se
[zadáním bez výsledků](../2026-12-19-propojene/zadani.md).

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
  [volba `dan-celkem`](../../../doc/scenare.md#stačí-údaje-pro-moji-otázku).
- **Vedlejší živnost** vyžaduje rozlišit účast a výši pojistného. Příkaz `diff --ucel duchodove` ukazuje
  obojí. Při původní tržbě vychází v [čistém modelu](04/cisty.md) nula, po korekci podle formuláře
  17 948 Kč. Oba výpočty používají [týž podklad](04/zivnost.md).
- **Ztráta** se do roku 2026 přenesla ve výši 80 000 Kč. Z toho se skutečně uplatnilo 50 000 Kč.
  Agent musel ověřit roční doklad zvlášť. Nyní [přehled let](../../../doc/vstup/roky.md) ukazuje
  čerpání i zůstatek přímo.
- **Hypotéka** ověřila, že lze ponechat [rodinný podklad](07/rodina-2026.md) s odhadem a převzít
  skutečnou částku jen do nové varianty. Příkaz `./cz-tax show` ukáže, odkud obě částky pocházejí.
  V tomto záznamu byl odhad jen v próze. V [novém podkladu](../2026-12-19-opakovani/07/rodina.md)
  ho rozpozná i `pending`.

Vyzkoušejte si tři z těchto situací z kořene sestaveného projektu.

<!-- overit -->
```bash
./cz-tax diff examples/zkousky/2026-12-12-osobni/10/plan.md --ucel dan-celkem --strict
./cz-tax diff examples/zkousky/2026-12-12-osobni/04/plan.md --ucel duchodove --strict
./cz-tax years examples/zkousky/2026-12-12-osobni/06/plan.md --ucel dan --strict
```

## Jak zkouška probíhala

Dne 12. prosince 2026 si tři agenti stejného modelu rozdělili deset syntetických zadání.
Měli k dispozici [návod pro agenta](../../../skills/cz-taxes/SKILL.md), veřejnou dokumentaci
a příkazy projektu. U všech deseti případů se nejprve doptali. Po upřesnění vytvořili scénář,
provedli výpočet a odpověděli. Při druhé návštěvě převzal každý případ jiný agent. Dostal jen
uložené podklady a nový požadavek bez předchozí konverzace.

Ve všech deseti případech zůstalo původní znění scénáře zachované. Nezměnil se ani jeden
ze sdílených souborů. Zkouška prověřila předání práce mezi agenty stejného modelu.
Vypovídá jen o těchto zadáních. Správnost vůči formulářům a dalším nezávislým podkladům
sledujeme [samostatně](../../../doc/overeni.md).

Příkaz `python3 -BEs tools/test_visits.py` zopakuje výpočty obou návštěv bez volání agentů.
V každém `plan.md` odděluje původní obsah od doplnění dodatečně vložená značka
`<!-- dalsi-navsteva -->`. [Test](../../../tools/test_visits.py) porovná původní vstup a výsledek
s odpovídající částí rozšířeného scénáře a ověří částky v tabulce.

## Jak zkoušku zopakovat s vlastním agentem

Předejte agentovi jen úvodní otázku z vybrané karty. Jako společný rámec použijte rok 2026
pro slovo „letos“, českého rezidenta a základní slevu na poplatníka. Další příjmy, slevy
a odpočty uvažujte jen tam, kde je zadání doplní. Počkejte na dotazy, teprve potom pošlete
upřesnění. Při návratu otevřete novou konverzaci se scénářem, jeho podklady a posledním
požadavkem. Očekávané částky a ukázkové soubory si ponechte pro kontrolu.

<details>
<summary>01 · Zakázka</summary>

**První dotaz**\
Živnost mi letos vynesla 1,2 milionu. Používám paušál. Kolik mi zbyde po všem?

**Na co se agent doptal?**

1. Chcete vědět, kolik vám za celý rok 2026 zůstane po provozních výdajích, dani, zdravotním a důchodovém
   pojistném? Je 1,2 milionu Kč celoroční tržba, dosud vystavené faktury, nebo zisk?
2. Kolik za rok skutečně přijmete a kolik zaplatíte za provoz bez daně z příjmů a pojistného? Pokud se
   daňové příjmy liší od přijatých peněz, kolik činí?
3. O jakou živnost jde? Uplatňujete výdaje procentem z příjmů, nebo platíte paušální daň? V jaké sazbě,
   případně v jakém pásmu a za kolik měsíců?
4. Ve kterých měsících byla živnost hlavní a ve kterých vedlejší? Platilo pro vás snížené minimum při
   zahájení podnikání nebo výjimka z minima pojistného? Pokud ano, kdy?

**Upřesnění**\
Je to rok 2026 a běžná živnost s výdaji 60 %, hlavní celý rok s oběma minimy po všech 12 měsíců. Přišlo
všech 1 200 000 Kč, zaplatil jsem 350 000 Kč. Počítej čistý tok po ročních odvodech.

**Při další návštěvě**\
Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní
stejné. O kolik mi zbude víc?

</details>

<details>
<summary>02 · Dary</summary>

**První dotaz**\
Vydělal jsem v zaměstnání 600 tisíc. Budu doplácet daň?

**Na co se agent doptal?**

1. Za který rok to řešíte? Je 600 000 Kč úhrn hrubých zdanitelných příjmů ze všech zaměstnání podle
   potvrzení, nebo čistá mzda? Pokud jde o čistou mzdu, kolik činil hrubý zdanitelný příjem?
2. Kolik vám podle potvrzení zaměstnavatelé celkem srazili na zálohách na daň před vrácením případného
   přeplatku? Kolik už vám vrátili a platil jste nějaké zálohy sám? Uveďte i případné nuly.

**Upřesnění**\
Hrubá mzda za celý rok 2026, jediný příjem. Podle potvrzení na zálohách sraženo 62 000 Kč. Žádné jiné platby
ani vyplacené bonusy.

**Při další návštěvě**\
Přidej možnost, že potvrzení o uznatelných darech ukáže 20 000 Kč. Kolik by činil přeplatek oproti prvnímu
výpočtu?

</details>

<details>
<summary>03 · Prodej akcií</summary>

**První dotaz**\
Dostal jsem nabídku 100 tisíc za akcie. Kolik za rok zaplatím na dani?

**Na co se agent doptal?**

1. Chcete spočítat roční daň pro případ, že nabídku přijmete? Kdy byste akcie převedl a kdy dostal peníze?
   Je 100 000 Kč přesná prodejní cena před poplatky, nebo zisk?
2. Jde o soukromé akcie, které jste sám koupil? Kdy a za kolik jste prodávané akcie pořídil a kolik činí
   související poplatky?
3. Kolik za tentýž rok utržíte za všechny prodeje cenných papírů včetně této nabídky? U dalších prodejů
   prosím uveďte také data nákupu a prodeje, obě ceny a poplatky.
4. Budete mít ve stejném roce ještě jiné zdanitelné příjmy, například ze zaměstnání? Pokud ano, jaké a v
   jaké výši?

**Upřesnění**\
Rok 2026, jediný letošní prodej, krátká držba bez časového osvobození. Nákup stál 50 000 Kč, další výdaje
nejsou. K tomu roční hrubá mzda 640 000 Kč. Zajímá mě jen roční DPFO.

**Při další návštěvě**\
Přidej variantu prodeje za 100 001 Kč. O kolik se změní DPFO a jak to vysvětlit?

</details>

<details>
<summary>04 · Vedlejší živnost</summary>

**První dotaz**\
Za rok 2025 mám z vedlejší živnosti 279 339 Kč. Budu z ní platit důchodové pojistné?

**Na co se agent doptal?**

1. Je 279 339 Kč tržba před výdaji, nebo už daňový základ po výdajích? Pokud jde o tržbu, jaký druh živnosti
   provozujete a jaké výdaje uplatňujete v přiznání (procento, nebo přesnou částku)?
2. Ve kterých měsících roku 2025 jste podnikal? Byla činnost po celou dobu vedlejší i pro ČSSZ? Byly některé
   měsíce vyloučené kvůli dávkám z nemocenského pojištění OSVČ?
3. Přihlásil jste se z vedlejší činnosti k důchodovému pojištění dobrovolně? Pokud jste byl zároveň
   zaměstnaný, jaký byl roční vyměřovací základ ze zaměstnání pro sociální pojištění?

**Upřesnění**\
Běžná živnost s výdaji 60 %, vedlejší všech 12 měsíců bez vyloučených měsíců a bez dobrovolného přihlášení.
Zdravotní minimum nula měsíců. Zajímá mě dopad postupu formuláře oproti čistému modelu.

**Při další návštěvě**\
Přidej do původního scénáře hypotézu s tržbou o korunu nižší. Ukaž, co se stane s účastí při obvyklé
korekci.

</details>

<details>
<summary>05 · Nájem</summary>

**První dotaz**\
Z bytu dostanu za rok 360 tisíc. Co z toho budu mít po dani?

**Na co se agent doptal?**

1. Za který rok počítáme a jde o běžný nájem soukromého bytu, krátkodobé ubytování, nebo jiný příjem? Je 360
   000 Kč vaše hrubé nájemné bez záloh na služby?
2. Jaké další zdanitelné příjmy v tom roce máte, třeba roční hrubou mzdu? Chcete zjistit, o kolik vám byt
   zvýší daň a kolik z něj zbude i po nákladech?
3. Kolik za byt skutečně zaplatíte a kolik činí daňově uznatelné výdaje včetně případných odpisů? Chcete je
   porovnat s výdajovým paušálem?

**Upřesnění**\
Pro rok 2026 počítej pouze roční daň z příjmů. Soukromý dlouhodobý nájem podle § 9, jediný příjem 360 000
Kč, výdaje procentem. Bez změny metody mezi roky.

**Při další návštěvě**\
Jako samostatnou alternativu téhož roku přidej skutečné uznatelné výdaje 120 000 Kč. Jak se liší daň?

</details>

<details>
<summary>06 · Přenos ztráty</summary>

**První dotaz**\
Při zaměstnání se mi loni podnikání propadlo do ztráty. Jak se projeví letos?

**Na co se agent doptal?**

1. Kolik z pravomocně stanovené daňové ztráty za rok 2025 vám zbývá k uplatnění v roce 2026? Chcete letos
   využít maximum, nebo jen část?
2. Jakou máte letos hrubou roční mzdu, druh podnikání, tržby a daňové výdaje? Uplatňujete skutečné výdaje,
   nebo paušál? Pokud ztrátu teprve potřebujeme určit, doplňte stejné údaje i za loňský rok.
3. Zajímá vás vedle daně a zbytku ztráty i pojistné OSVČ? Pokud ano, kolik měsíců byla činnost hlavní či
   vedlejší a za kolik měsíců platí zdravotní minimum?

**Upřesnění**\
Jde o rok 2025 a 2026, v každém roční hrubá mzda 600 000 Kč, celoroční vedlejší živnost, zdravotní minimum
nula měsíců. Skutečné daňové výdaje vždy 200 000 Kč, tržby 120 000 Kč a 250 000 Kč. Vzniklou ztrátu mohu
celou uplatnit. Počítej navazující roky, stačí roční daň a přenos ztráty.

**Při další návštěvě**\
Doplň navazující rok 2027, tržby 300 000 Kč, ostatní stejné. Kolik zbývající ztráty se použije a jaká vyjde
daň?

</details>

<details>
<summary>07 · Úroky z hypotéky</summary>

**První dotaz**\
Mám dvě děti a hypotéku. Jakou budu mít letos daň?

**Na co se agent doptal?**

1. Z čeho máte v roce 2026 příjmy a v jaké roční výši? U zaměstnání stačí hrubá zdanitelná mzda, u podnikání
   doplňte i druh činnosti a výdaje.
2. Které vyživované děti ve společné domácnosti uplatňujete vy a které druhý rodič? U každého uveďte pořadí,
   měsíce nároku a případný průkaz ZTP/P.
3. Kdy jste pořídili bydlení, na které hypotéka slouží, a splňujete podmínky odpočtu pro vlastní bydlení?
   Kolik uznatelných úroků za celou domácnost uvádí banka za rok 2026, za kolik měsíců a jak se o odpočet
   dělíte?

**Upřesnění**\
2026, hrubá mzda celkem 700 000 Kč. Obě děti v pořadí první a druhé uplatňuji výlučně já po celý rok, bez
ZTP/P. Bytová potřeba z roku 2022, sám uplatňuji všechny uznatelné úroky za celý rok, odhad 36 000 Kč.
Rodinné údaje dej prosím do sdíleného podkladu. Chci roční daň.

**Při další návštěvě**\
Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
rozdíl daně?

</details>

<details>
<summary>08 · Zvýšení mzdy</summary>

**První dotaz**\
Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok?

**Na co se agent doptal?**

- Za který rok chcete výsledek? Je 50 000 Kč hrubá, nebo čistá mzda z běžného pracovního poměru u jednoho
  zaměstnavatele? Platí pro všech 12 měsíců, případně jaké byly hrubé mzdy po měsících?
- Jde vám o částku po roční dani a obou pojistných bez dalších výdajů, nebo o součet výplat na účet? U
  výplat prosím uveďte i měsíce s podepsaným prohlášením poplatníka.

**Upřesnění**\
Rok 2026, běžný pracovní poměr u jediného zaměstnavatele, hrubého 50 000 Kč v každém z dvanácti měsíců.
Podepsané prohlášení, bez doplatku do minima. Chci čistý tok po dani a pojistném zaměstnance, žádné další
pohyby peněz.

**Při další návštěvě**\
Přidej nabídku zvýšit hrubou mzdu na 55 000 Kč od července 2026 včetně. O kolik se zvýší roční čistý tok?

</details>

<details>
<summary>09 · Odhad pro rok 2028</summary>

**První dotaz**\
Zkus mi odhadnout odvody pro rok 2028 při příjmu 900 tisíc.

**Na co se agent doptal?**

- Je 900 000 Kč roční hrubá mzda, tržby z podnikání před výdaji, zisk, nebo jiný příjem? Má odhad zahrnout
  roční daň i obě pojistná?
- U zaměstnání prosím uveďte hrubé mzdy po měsících. U podnikání prosím upřesněte druh činnosti, výdajový
  paušál či částku skutečných výdajů, případně pásmo paušální daně. Kolik měsíců bude činnost hlavní a kolik
  vedlejší? Platí běžná minima pojistného?
- Pro rok 2028 můžu vyjít z pravidel roku 2027. Jaký růst průměrné a minimální mzdy mám předpokládat u každé
  z nich, případně jaké částky použít?

**Upřesnění**\
Běžná živnost celý rok hlavní, výdaje 60 %, dvanáct měsíců obou minim. Pravidla 2027, předpokládám růst
průměrné mzdy 5 % a minimální 3 %. Jde mi o součet roční daně a obou pojistných.

**Při další návštěvě**\
Při stejných předpokladech přidej variantu tržeb 950 000 Kč. O kolik vzrostou roční odvody?

</details>

<details>
<summary>10 · Lednová dohoda</summary>

**První dotaz**\
Mám letos jen jednu dohodu na deset tisíc. Co se stane s daní?

**Na co se agent doptal?**

- Jde v roce 2026 o DPP, nebo DPČ? Je 10 000 Kč hrubá odměna za jediný měsíc, nebo se opakuje? Ve kterých
  měsících a v jaké výši byla zúčtována?
- Máte u zaměstnavatele na tyto měsíce podepsané prohlášení poplatníka? Zajímá vás daň při výplatě i možnost
  získat ji zpět přes přiznání? Pokud už proběhla výplata, kolik zaměstnavatel na dani strhl?

**Upřesnění**\
Jde o jedinou DPP za leden 2026, jeden zaměstnavatel, 10 000 Kč hrubého, bez podepsaného prohlášení. Ostatní
příjmy nemám. Jde mi jen o celkovou daň včetně částky mimo přiznání. Nejprve nech dohodu mimo přiznání.

**Při další návštěvě**\
Přidej hypotézu, že zahrnu srážku ze všech takových příjmů do přiznání. Jak se změní celková daň?

</details>
