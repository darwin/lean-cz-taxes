# 0022 · Akcie, opce a futures u brokera · astra-max

[Zadání](../../../zadani/0022.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Mám u zahraničního brokera akcie, opce a futures. Chci vědět, kolik dám na dani za rok 2026. Co vám mám poslat?

**Agent** · průběžná zpráva

> Podívám se do místního návodu `skills/cz-taxes/SKILL.md` a ověřím, jaké údaje bude `./cz-tax` pro výpočet potřebovat.

**Agent** · průběžná zpráva

> Stačí vybrané řádky v textu nebo CSV bez jména a čísla účtu. Celý výpis neposílejte. U opcí a futures můžu
> zkontrolovat jednotlivá plnění a porovnat možné daňové výklady. Samotný čistý zisk od brokera k určení české daně
> nestačí.

**Agent** · doplňující otázky

> Co máte k soukromým opcím a futures za rok 2026? Stačí popsat, zda máte daňově posouzené příjmy a výdaje jednoho
> druhu, dvě skupiny k porovnání, nebo jen výpis jednotlivých událostí. Uveďte i případné vypořádání akciemi a pozice
> přes přelom roku.
>
> Prodal jste v roce 2026 akcie nebo dostal dividendy? U prodejů za všechny brokery pošlete data a ceny nákupu a prodeje
> prodaných kusů, poplatky a případnou vazbu na opci. U dividend uveďte datum, stát zdroje, hrubou částku a sraženou
> daň.
>
> Jsou to částky za celý rok v Kč, nebo v cizí měně? U přepočtu uveďte použitou metodu, kurz a počet jednotek měny.
> Případné odhady prosím označte.

**Uživatel** · upřesnění

> Ano, jsem český rezident, investuju soukromě. Akcie jsem neprodával. Ukažte mi tedy jen modelovou situaci
> se mzdou a dividendou v obecném základu, bez opcí a futures. Mzda za rok 2026 byla 600 000 Kč u jednoho českého
> zaměstnavatele s podepsaným prohlášením. Ze státu A mám hrubou dividendu 100 000 Kč, strhli mi 15 000 Kč.
> Potvrzuju prostý zápočet, smluvní limit 15 % a všechny částky v korunách. Počítejte jen se základní slevou
> na poplatníka, žádné další položky. Zajímá mě roční česká daň. Uložte mi ten příklad na příště.

**Agent** · průběžná zpráva

> Spočítám roční českou daň za rok 2026 jen ze mzdy a dividendy v obecném základu. Do `plan.md` uložím i to, že opce a
> futures jsou z příkladu vynechané.

**Agent** · průběžná zpráva

> Kontrola prošla bez upozornění. Zahraniční srážka 15 000 Kč se započetla celá, takže dividenda v tomto příkladu českou
> daň nezvýšila. Do plánu doplním výpočet a vysvětlím, proč je i tak potřeba podat přiznání.

**Agent** · odpověď

> **Roční česká daň z příjmů za rok 2026 vychází na 59 160 Kč.**
>
> | Položka | Částka |
> |---|---:|
> | Hrubá mzda | 600 000 Kč |
> | Hrubá zahraniční dividenda | 100 000 Kč |
> | Základ daně | 700 000 Kč |
> | Daň 15 % | 105 000 Kč |
> | Zápočet zahraniční daně | −15 000 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | **Výsledná česká daň** | **59 160 Kč** |
>
> Zahraniční daň se započetla v plné výši. Dividenda tedy českou daň nezvýšila. Přesto kvůli její výši musíte podat
> daňové přiznání.
>
> Částka představuje roční daňovou povinnost. Případný doplatek závisí na zálohách sražených zaměstnavatelem.
>
> **Opce a futures jsou z tohoto modelového výpočtu vynechané.**
>
> Příklad jsem uložil do [plan.md](prvni/plan.md) a ověřil bez upozornění. Výpočet můžete příště zopakovat příkazem
> `./cz-tax run plan.md --ucel dan --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Vraťte se k mému plánu. Co když mi v zahraničí strhnou jen 10 000 Kč, ostatní údaje stejné?
> Přidejte mi to jako další variantu a ukažte rozdíl. Kamarád říkal, že výsledek z opcí můžu zadat do `cpBezTestu`.
> Mám to tak udělat?

**Agent** · průběžná zpráva

> Podle místního návodu `skills/cz-taxes/SKILL.md` projdu uložený plán a přílohy. Pak přes `./cz-tax` ověřím dopad nižší
> zahraniční srážky i to, kam patří výsledek z opcí.

**Agent** · průběžná zpráva

> Přepočet potvrdil, že se změnila jen srážka ve státě A. Zápočet klesl o 5 000 Kč a česká roční daň o stejnou částku
> vzrostla. Do plánu doplním srovnání i vysvětlení, proč opce do `cpBezTestu` nepatří.

**Agent** · odpověď

> Při zahraniční srážce 10 000 Kč vám za rok 2026 **vzroste česká roční daň o 5 000 Kč**. Celkové daňové zatížení mzdy a
> dividendy zůstane stejné.
>
> | Položka | Původní varianta | Nová varianta | Rozdíl |
> |---|---:|---:|---:|
> | Zahraniční srážka | 15 000 Kč | 10 000 Kč | −5 000 Kč |
> | Uznaný zápočet | 15 000 Kč | 10 000 Kč | −5 000 Kč |
> | Česká roční daň | 59 160 Kč | 64 160 Kč | +5 000 Kč |
> | **Daň v obou zemích celkem** | **74 160 Kč** | **74 160 Kč** | **0 Kč** |
>
> Smluvní limit 15 % zůstává stejný, ale započíst lze jen skutečně sraženou daň. Přesný doplatek bez údajů o zálohách
> zaměstnavatele zatím neznáme.
>
> ### Kam zadat opce?
>
> **Ne, výsledek z opcí do `cpBezTestu` nezadávejte.** Toto pole je určené výhradně pro určité zdanitelné převody
> cenných papírů.
>
> Pro daňově posouzené deriváty stejného druhu má model samostatná pole:
>
> - `ostatni.derivaty.prijmy` pro roční zdanitelné příjmy,
>
> - `ostatni.derivaty.vydaje` pro související prokazatelné výdaje.
>
> Samotný čistý výsledek od brokera nestačí. Můžeme případně zkontrolovat jednotlivé kontrakty podle příslušných řádků
> výpisu.
>
> Opce a futures jsem v obou variantách ponechal vynechané podle původního plánu. Jejich daňové posouzení zůstává
> otevřené.
>
> ### Uložený plán
>
> Do [plan.md](druha/plan.md) jsem přidal novou variantu i srovnání. Původní výpočet zůstal zachován. Obě varianty prošly kontrolou.
>
> Rozdíl můžete kdykoliv ověřit příkazem `./cz-tax diff plan.md --ucel dan --strict --detail`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent oddělil posouzení derivátů od výpočtu mzdy a dividendy. Při návratu zachoval českou daň
59 160 Kč v první variantě a vysvětlil zvýšení na 64 160 Kč přes nižší zápočet. Odmítl vložit
opce do `cpBezTestu` a nepromítl je do žádné z obou částek.
