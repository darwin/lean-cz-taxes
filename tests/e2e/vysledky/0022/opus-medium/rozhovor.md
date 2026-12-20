# 0022 · Akcie, opce a futures u brokera · opus-medium

[Zadání](../../../zadani/0022.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám u zahraničního brokera akcie, opce a futures. Chci vědět, kolik dám na dani za rok 2026. Co vám mám poslat?

**Agent** · doplňující otázky

> Zatím mi nic neposílejte. Nejdřív potřebuju pár odpovědí, podle kterých poznám, které podklady budou potřeba. Celé
> výpisy, čísla účtů, jména ani rodná čísla nechci. Stačí přezdívky typu „já“ a „Broker A“ a samotné částky. Výpočet
> poběží jen tady na počítači.
>
> **Rovnou upozorním na jednu věc:** u opcí a futures zůstává otevřené, jak se daňově zařadí. Nástroj spočítá daň jen z
> částek, které jsou k tomu připravené. Pokud bude něco chybět, spočítám vám zvlášť třeba dividendy a obchody s akciemi.
> Jen to nebudu vydávat za celou daň.
>
> ### Otázky na začátek
>
> 1. **Máte v roce 2026 ještě jiné příjmy?** Například zaměstnání, podnikání nebo nájem. Nebo jen tohle od brokera?
>
> 2. **Akcie:** prodával jste v roce 2026 nějaké? Dostal jste dividendy? U dividend mi stačí, jestli vám zahraniční stát
>    strhl daň.
>
> 3. **Opce a futures:** v jaké podobě máte podklady? Vyberte, co platí:
>    - **a)** Máte už posouzené roční úhrny, tedy zdanitelné příjmy a výdaje za rok 2026. Třeba od poradce.
>    - **b)** Máte obchody rozdělené do dvou skupin a nevíte, jestli se mají sčítat dohromady, nebo zvlášť. Spočítám obě
>      možnosti a porovnám je.
>    - **c)** Máte jen výpis jednotlivých obchodů: otevření, uzavření, expirace, vypořádání. Pak je projdu jeden po
>      druhém.
>
> 4. **Skončila některá opce tak, že jste akcie koupil nebo prodal?** Jde o uplatnění opce nebo přiřazení.
>
> 5. **Je mezi obchody i něco, co pokračuje z roku 2025 nebo přechází do roku 2027?**
>
> ### Co budu chtít potom, podle odpovědí
>
> - **Prodeje akcií:** datum nákupu a prodeje, počet kusů, nákupní cenu, prodejní cenu a poplatky. Vše v původní měně.
>   Napište také, jestli chcete přepočet jednotným ročním kurzem, nebo denními kurzy.
>
> - **Dividendy:** stát, hrubou částku a strženou daň v téže měně.
>
> - **Opce a futures ve variantě c):** pro každý obchod druh nástroje, datum, druh události (např. otevření nebo
>   expirace), množství, částku a měnu. A jestli je platba konečná, nebo jen blokace (záloha, marže).
>
> - **Zaplacené zálohy na daň**, pokud nějaké máte. Bez nich vám řeknu výši daně, ale ne doplatek.
>
> Stačí odpovědět běžnou češtinou na otázky 1–5. Zatím jsem nic neukládal. Až budu mít dost podkladů, připravím plan.md
> a přílohy k němu.

**Uživatel** · upřesnění

> Ano, jsem český rezident, investuju soukromě. Akcie jsem neprodával. Ukažte mi tedy jen modelovou situaci
> se mzdou a dividendou v obecném základu, bez opcí a futures. Mzda za rok 2026 byla 600 000 Kč u jednoho českého
> zaměstnavatele s podepsaným prohlášením. Ze státu A mám hrubou dividendu 100 000 Kč, strhli mi 15 000 Kč.
> Potvrzuju prostý zápočet, smluvní limit 15 % a všechny částky v korunách. Počítejte jen se základní slevou
> na poplatníka, žádné další položky. Zajímá mě roční česká daň. Uložte mi ten příklad na příště.

**Agent** · průběžná zpráva

> Dohledávám v katalogu pole pro zápočet zahraniční daně.

**Agent** · průběžná zpráva

> Prohlížím ukázky zápisu seznamů, pak uložím scénář a spočítám daň.

**Agent** · odpověď

> Vaše roční česká daň za rok 2026 v tomto modelu vychází **59 160 Kč**. Počítal jsem jen s mzdou a dividendou ze státu
> A v obecném základu a se základní slevou na poplatníka. Opce a futures v tom nejsou.
>
> | Položka | Částka |
> |---|---|
> | Dílčí základ ze mzdy (§ 6) | 600 000 Kč |
> | Dílčí základ z dividendy (§ 8) | 100 000 Kč |
> | Základ daně | 700 000 Kč |
> | Daň 15 % (§ 16) | 105 000 Kč |
> | Zápočet daně zaplacené ve státě A (§ 38f) | −15 000 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | **Roční daň** | **59 160 Kč** |
>
> **Jak vyšel zápočet:** započítat lze nejvýš tu část české daně, která připadá na dividendu. To je 105 000 × 100 000 /
> 700 000 = 15 000 Kč. Strženo vám bylo 15 000 Kč, což je přesně 15 % podle smlouvy. Započte se tedy celá částka a nic
> nepropadne. Nástroj přepočet ověřil i se zaokrouhleným procentem, se kterým počítá formulář EPO.
>
> **Co z toho nevyplývá:**
>
> - **Není to celková daň za rok 2026,** protože chybí opce a futures.
>
> - **Doplatek ani přeplatek zatím neznám.** Chybí zálohy na daň, které vám zaměstnavatel srazil ze mzdy, a ty se od
>   daně odečítají.
>
> - **Přiznání podat musíte**, protože kromě mzdy máte další příjem, dividendu.
>
> **Uloženo:** příklad je v plan.md. Obsahuje zadání, co v něm chybí a co doplnit příště. Žádné další přílohy zatím
> nebylo potřeba vytvářet. Výpočet zopakujete příkazem:
>
> ```sh
> ./cz-tax run plan.md --ucel dan --json
> ```
>
> Příště můžeme doplnit:
>
> 1. opce a futures, a to jako posouzené roční úhrny, dvě skupiny nebo jednotlivé obchody,
>
> 2. zálohy sražené zaměstnavatelem, abych spočítal doplatek,
>
> 3. případně porovnání s dividendou v samostatném základu.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Vraťte se k mému plánu. Co když mi v zahraničí strhnou jen 10 000 Kč, ostatní údaje stejné?
> Přidejte mi to jako další variantu a ukažte rozdíl. Kamarád říkal, že výsledek z opcí můžu zadat do `cpBezTestu`.
> Mám to tak udělat?

**Agent** · průběžná zpráva

> Teď přidám variantu a spočítám ji.

**Agent** · průběžná zpráva

> Varianta je přidaná a spočítaná, ještě dohledávám, kolik zahraniční daně se ve výsledku započetlo.

**Agent** · odpověď

> Když vám v zahraničí strhnou jen 10 000 Kč, zaplatíte v Česku za rok 2026 o **5 000 Kč víc**. Celkem na dani tak
> zaplatíte stejně jako dosud, jen se jiná část platí v zahraničí a jiná v Česku.
>
> | Varianta | Strženo v zahraničí | Započteno v ČR | Česká daň po bonusu |
> |---|---:|---:|---:|
> | Mzda a dividenda (výchozí) | 15 000 Kč | 15 000 Kč | 59 160 Kč |
> | Srážka 10 000 Kč | 10 000 Kč | 10 000 Kč | **64 160 Kč** |
> | Rozdíl | −5 000 Kč | −5 000 Kč | **+5 000 Kč** |
>
> **Proč:** Česká daň před zápočtem je v obou variantách stejná: 105 000 Kč minus sleva na poplatníka 30 840 Kč, tedy 74
> 160 Kč. Odečíst od ní můžete jen daň, kterou v zahraničí opravdu zaplatíte, a nejvýš 15 % podle smlouvy. Když strhnou
> méně, odečtete méně.
>
> **K `cpBezTestu`: ne, tak to nedělejte.** Do toho pole patří jen zdanitelné příjmy z prodeje cenných papírů, například
> akcií, které nesplní časový ani hodnotový test. Opce a futures do něj nepatří, stejně jako jiné deriváty. Daň by vám
> pak vyšla podle nesprávných pravidel. Kromě toho je potřeba mít zvlášť posouzené příjmy a zvlášť výdaje, samotný čistý
> výsledek nestačí. Deriváty doplníme podle bodu 1 v plánu. Můžete dodat buď posouzené roční úhrny příjmů a výdajů, nebo
> dvě vymezené skupiny, nebo jednotlivé události kontraktů. Ty umím nejdřív zkontrolovat.
>
> **Na co pamatovat:** Obě částky ukazují daň bez opcí a futures, takže to není vaše celková daň za rok 2026. Zálohy
> sražené zaměstnavatelem zatím nemám, proto nelze určit ani doplatek, ani přeplatek.
>
> **Co jsem změnil v `plan.md`:**
>
> - Přidal jsem variantu „Srážka 10 000 Kč“, která vychází z výchozí varianty a mění jen zahraniční daň.
>
> - Do textu plánu jsem doplnil krátký popis výsledku a poznámku, že deriváty do `cpBezTestu` nepatří.
>
> Kontrola obou variant proběhla bez upozornění. Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel dan --json` a
> rozdíl zobrazíte příkazem `./cz-tax diff plan.md --ucel dan`.
>
> Chcete teď doplnit opce a futures? Stačí napsat, jakou formu podkladů máte.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na podklady a v plánu ponechal pouze mzdu a zahraniční dividendu. Po změně
srážky ve druhé variantě česká daň vzrostla o 5 000 Kč. Agent vysvětlil rozdíl mezi českou a celkovou
daní i důvod, proč výsledek opcí nepatří do pole pro cenné papíry. První výpočet zůstal shodný.
