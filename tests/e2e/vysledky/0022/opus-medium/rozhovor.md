# 0022 · Akcie, opce a futures u brokera · opus-medium

[Zadání](../../../zadani/0022.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám u zahraničního brokera akcie, opce a futures. Chci vědět, kolik dám na dani za rok 2026. Co vám mám poslat?

**Agent** · doplňující otázky

> Zatím stačí odpovědi na čtyři otázky. Celý výpis teď neposílejte a předem vynechte jméno, číslo účtu i rodné číslo.
>
> **Nejdřív mi napište**
>
> 1. **Co jste letos u brokera měl/a?**
>    - Akcie: prodeje, dividendy, nebo jen držení?
>    - Opce: kupoval/a jste je, vypisoval/a, nebo obojí? Skončila některá dodáním akcií?
>    - Futures: máte některé pozice stále otevřené?
>
> 2. **Máte deriváty už daňově posouzené**, tedy zdanitelné příjmy a výdaje za rok 2026 v Kč, třeba od poradce? Nebo
>    máte jen výpis? Čistý zisk nebo ztráta od brokera nestačí.
>
> 3. **V jakém formátu umíte výpis stáhnout** (CSV, XML, PDF) a ke kterému dni? Je to jediný broker? Zasahují některé
>    obchody do roku 2025 nebo 2027?
>
> 4. **Máte letos i jiné příjmy**, například mzdu nebo živnost? Pokud žádné neuvedete, počítám jen s brokerem a základní
>    slevou na poplatníka.
>
> **Podle odpovědí budu potřebovat**
>
> | Oblast | Podklady |
> |---|---|
> | Prodeje akcií | datum a cena nákupu i prodeje, počet kusů, měna, poplatky, který nákup patří ke kterému prodeji |
> | Dividendy | datum, stát zdroje, hrubá částka a sražená daň zvlášť |
> | Opce | kupní/prodejní, koupená/vypsaná, data, počet, prémie, poplatky a způsob ukončení (zpětný obchod, propadnutí, uplatnění, vypořádání v penězích nebo akciích) |
> | Futures | otevření a uzavření, skutečně zúčtované denní i závěrečné platby, poplatky (složená záloha není náklad) |
> | Kontrola úplnosti | počáteční a konečná hotovost za každou měnu, otevřené pozice, vklady, výběry, směny měn, úroky |
> | Přepočet na Kč | zda chcete jednotný roční kurz, nebo denní kurzy ČNB, a použité hodnoty |
>
> **S čím počítat**
>
> - **Akcie:** prodej může být osvobozený, hlavně při držení déle než 3 roky nebo při celkových ročních příjmech z
>   prodejů cenných papírů do 100 000 Kč. Rozhodují tržby, ne zisk, a to u všech brokerů dohromady.
>
> - **Opce a futures:** toto osvobození na ně nespoléhejte. Není jednoznačné, zda lze ztrátu z jedněch odečíst od zisku
>   z druhých, ani do kterého roku patří některé prémie. Pokud na tom bude záležet, ukážu vám daň v jednotlivých
>   variantách. Konečné zařazení pak doporučuji potvrdit s poradcem.
>
> - **Rok ještě neskončil:** dnes je 22. 12. 2026, takže půjde o průběžný výpočet. Definitivní bude až z výpisu k 31.
>   12.
>
> Až odpovíte na otázky 1 až 4, řeknu vám přesně, které řádky a sloupce z výpisu připravit. Pokud deriváty posouzené
> nemáte, můžeme začít akciemi a dividendami. Takový výsledek ale bude jen částečný, ne vaše celková daň.

**Uživatel** · upřesnění

> Ano, jsem český rezident, investuju soukromě. Akcie jsem neprodával. Ukažte mi tedy jen modelovou situaci
> se mzdou a dividendou v obecném základu, bez opcí a futures. Mzda za rok 2026 byla 600 000 Kč u jednoho českého
> zaměstnavatele s podepsaným prohlášením. Ze státu A mám hrubou dividendu 100 000 Kč, strhli mi 15 000 Kč.
> Potvrzuju prostý zápočet, smluvní limit 15 % a všechny částky v korunách. Počítejte jen se základní slevou
> na poplatníka, žádné další položky. Zajímá mě roční česká daň. Uložte mi ten příklad na příště.

**Agent** · odpověď

> **Roční česká daň v tomto příkladu vychází na 59 160 Kč.** Není to ale vaše celková daň za rok 2026, protože v ní
> nejsou opce a futures.
>
> | Krok | Kč |
> |---|---:|
> | Základ daně: mzda 600 000 + hrubá dividenda 100 000 | 700 000 |
> | Daň 15 % | 105 000 |
> | Základní sleva na poplatníka | −30 840 |
> | Zápočet daně sražené ve státu A | −15 000 |
> | **Roční česká daň** | **59 160** |
>
> **Vliv dividendy:** česká daň z ní je 15 000 Kč a zahraniční srážka ji celou pokryje. V Česku tedy kvůli dividendě nic
> nedoplácíte. Těch 15 000 Kč zaplacených ve státu A v částce 59 160 Kč není.
>
> **Předpoklady:** vycházím z údajů, které jste potvrdil: české rezidence, prostého zápočtu, limitu 15 % a částek v
> korunách.
>
> **Co výsledek neříká**
>
> - **Doplatek nebo přeplatek:** většinu daně, nebo i celou, vám už nejspíš strhl zaměstnavatel. K výpočtu potřebuji
>   úhrn sražených záloh z jeho potvrzení.
>
> - **Přiznání:** kvůli zahraniční dividendě v tomto příkladu vychází povinnost ho podat, i když by doplatek byl nulový.
>
> - **Celková daň:** opce a futures ji mohou změnit.
>
> Příklad je uložený v `plan.md` včetně zadání, výsledku a dalších kroků. Přepočítáte ho příkazem
> `./berne spocitej plan.md --ucel dan --striktni`.
>
> **Na příště** si připravte potvrzení zaměstnavatele a výpis brokera k 31. 12. 2026. Opce a futures pak přidám jako
> samostatnou variantu a tento příklad zůstane beze změny.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Vraťte se k mému plánu. Co když mi v zahraničí strhnou jen 10 000 Kč, ostatní údaje stejné?
> Přidejte mi to jako další variantu a ukažte rozdíl. Kamarád říkal, že výsledek z opcí můžu zadat do `cpBezTestu`.
> Mám to tak udělat?

**Agent** · průběžná zpráva

> Složený příkaz vyžaduje schválení, takže plán upravím přímo editorem.

**Agent** · odpověď

> **Při srážce 10 000 Kč vyjde roční česká daň v příkladu na 64 160 Kč, tedy o 5 000 Kč víc. Výsledek z opcí do
> `cpBezTestu` nezadávejte.**
>
> ### Nižší zahraniční srážka
>
> | Kč | Srážka 15 000 | Srážka 10 000 | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Daň před slevou a zápočtem | 105 000 | 105 000 | 0 |
> | Základní sleva na poplatníka | −30 840 | −30 840 | 0 |
> | Zápočet zahraniční daně | −15 000 | −10 000 | +5 000 |
> | **Roční česká daň** | **59 160** | **64 160** | **+5 000** |
> | Česká daň a zahraniční srážka dohromady | 74 160 | 74 160 | 0 |
>
> Obě srážky se započtou celé. O kolik méně vám strhnou v zahraničí, o tolik víc zaplatíte v Česku, takže
> **celkem zaplatíte stejně**.
>
> Předpoklady zůstávají z původního plánu: prostý zápočet, smluvní limit 15 % a dividenda v obecném základu.
>
> ### Opce a `cpBezTestu`
>
> Pole `cpBezTestu` je jen pro zdanitelné příjmy z prodeje cenných papírů. Opce, futures ani jiné deriváty do něj
> nepatří.
>
> Pro deriváty jsou pole `ostatni.derivaty.prijmy` a `ostatni.derivaty.vydaje`. Zadávají se do nich zvlášť zdanitelné
> příjmy a související výdaje, čistý zisk nebo ztráta nestačí. Nejdřív je ale potřeba posoudit druh obchodů, rok,
> osvobození a uznatelné výdaje.
>
> Opce proto zůstávají mimo výpočet a uvedené částky nejsou vaše celková daň za rok 2026. Bez záloh sražených
> zaměstnavatelem z nich nejde určit ani doplatek či přeplatek.
>
> ### Co je v plánu
>
> Do `plan.md` jsem přidal variantu „Nižší zahraniční srážka“ s tabulkou rozdílu a poznámku, kam opce patří. Původní
> varianta zůstala beze změny a plán prošel kontrolou. Rozdíl zopakujete příkazem
> `./berne porovnej plan.md --ucel dan --striktni --detail`.
>
> Až budete chtít opce zpracovat, připravte si z výpisu k 31. 12. 2026 jednotlivé obchody: nákup nebo vypsání, uzavření
> či vypršení, data, částky a poplatky. Číslo účtu ani osobní údaje nepotřebuji.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na průběh obchodů a podklady. Podle upřesnění uložil jen mzdu a zahraniční dividendu.
Nová varianta se srážkou 10 000 Kč zvyšuje českou daň z 59 160 Kč na 64 160 Kč. V obou případech
je součet české daně a zahraniční srážky 74 160 Kč. Agent vysvětlil, proč opce nepatří do pole
`cpBezTestu`, a zachoval původní příklad.
