# 0013 · Mzda a podíl ve dvou firmách · opus-medium

[Zadání](../../../zadani/0013.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Jsem společník ve dvou s.r.o., z obou mám mzdu, jedna rozdělí zisk. Kolik mi z toho za rok 2026 zbude a kolik z
> výplaty zisku připadne jiným lidem?

**Agent** · doplňující otázky

> Rád to spočítám. Firmám můžeme říkat **A** a **B** a vám „já“ – jména, IČO ani rodná čísla nepotřebuji. Abych mohl
> počítat, pošlete mi prosím tyto údaje:
>
> **Mzdy (pro obě firmy)**
>
> 1. Hrubá měsíční mzda z A a z B. Pokud se během roku měnila nebo jste nepracoval celý rok, napište ji po měsících,
>    třeba „1–6 po 40 000, 7–12 po 50 000“.
>
> 2. Jde o běžný pracovní poměr? Nebo je to odměna jednatele či dohoda (DPP/DPČ)? Model počítá jen s běžnou mzdou.
>
> 3. Ve které firmě máte podepsané prohlášení poplatníka?
>
> **Výplata zisku (jen firma, která ho rozdělí)**
>
> 4. Která z firem zisk rozdělí?
>
> 5. Kolik vyplatí hrubého **všem společníkům dohromady**? Nebo znáte jen svou hrubou částku?
>
> 6. Jaký máte podíl na zisku, například 60 %? Podle společenské smlouvy se může lišit od podílu na kapitálu.
>
> 7. Kolik má firma k dispozici nerozděleného zisku z minulých let? Stačí přibližně, ale řekněte, že jde o odhad.
>
> **Ostatní**
>
> 8. Máte v roce 2026 ještě jiné příjmy, slevy nebo odpočty? Kromě základní slevy na poplatníka s ničím jiným nepočítám.
>
> Výsledek firem po dani tu neřeším, ptáte se jen na svůj čistý příjem a na podíl ostatních. Proto zatím nepotřebuji
> účetní výsledek firem. Pokud chcete vidět i dopad na firmy, napište k oběma firmám výsledek před započtením vaší mzdy.

**Uživatel** · upřesnění

> Radek má v Papíru 25 % a v Tisku 40 % zisku i kapitálu, zbytek patří ostatním. Obě běžné české společnosti mají
> před náklady na mé mzdy výsledek po 2 200 000 Kč bez dalších úprav. Po celý rok mám měsíčně hrubého v Papíru 60
> 000 Kč s prohlášením, v Tisku 32 000 Kč bez prohlášení. Jiný příjem nemám. Ze starších 800 000 Kč rozdělí Papír
> celkem 400 000 Kč, Tisk ze starších 600 000 Kč nic. Stačí roční pohled. U ostatních mě zajímá hrubý podíl.

**Agent** · průběžná zpráva

> Plán je uložený a výpočet proběhl. Ještě ověřím, jestli vám vyjde doplatek nebo přeplatek daně, a pak shrnu výsledek.

**Agent** · odpověď

> ### Za rok 2026 vám zbude 926 176 Kč, ostatním společníkům Papíru připadne 300 000 Kč hrubého
>
> Počítal jsem s tím, že **Radek jste vy**. Pokud je to jiný člověk, dejte vědět a přepočítám to.
>
> | Položka za rok 2026 | Částka |
> | --- | --- |
> | Hrubé mzdy (Papír 12 × 60 000 + Tisk 12 × 32 000) | 1 104 000 Kč |
> | − sociální pojistné zaměstnance | 78 384 Kč |
> | − zdravotní pojistné zaměstnance | 49 680 Kč |
> | − daň z příjmů ze mzdy (po slevě na poplatníka) | 134 760 Kč |
> | **= čisté mzdy** | **841 176 Kč** |
> | Váš podíl na zisku z Papíru: 25 % ze 400 000 = 100 000 hrubého − srážka 15 % | 85 000 Kč |
> | **Vám zbude celkem** | **926 176 Kč** |
>
> **Ostatní společníci:** z 400 000 Kč, které Papír rozdělí, připadne ostatním **300 000 Kč hrubého**. Tisk nevyplácí
> nic, takže tam ostatním nepřipadne žádný podíl.
>
> ### Co k tomu patří
>
> - **Daň ze mzdy:** 15 % z 1 104 000 Kč dělá 165 600 Kč. Po slevě na poplatníka 30 840 Kč zbývá 134 760 Kč. Pod hranicí
>   pro 23% sazbu (1 762 812 Kč) zůstáváte o 658 812 Kč.
>
> - **Daňové přiznání:** protože jste pobíral mzdu u dvou zaměstnavatelů současně, budete ho podávat. Model doplatek sám
>   neurčil a hlásí „nelze určit doplatek daně“. Moje ruční kontrola: zálohy jsou měsíčně 6 430 Kč v Papíru a 4 800 Kč v
>   Tisku. Za rok to dělá 134 760 Kč, tedy přesně celou daň. Doplatek by tak měl vyjít kolem nuly. Ověřte to podle
>   skutečných potvrzení o zdanitelných příjmech.
>
> - **Podíl na zisku:** zdaní se srážkovou daní 15 % a do přiznání ho nezahrnujete.
>
> - **Odvody v ČR celkem:** 277 824 Kč, tedy pojistné zaměstnance, daň ze mzdy a srážka z podílu. Pojistné, které za vás
>   navíc platí firmy, v tom není.
>
> - **Starší zisk:** Papíru po výplatě zbude 400 000 Kč, Tisku zůstává 600 000 Kč. Model neověřuje, jestli je výplata
>   řádně schválená a jestli na ni firma má hotovost.
>
> ### Soubory
>
> Plán je uložený v `plan.md`. Jsou v něm vaše údaje a jedna varianta „Rozhodnutí 2026“, žádné další přílohy nejsou
> potřeba. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax run plan.md --subjekt ja --ucel tok --strict
> ./cz-tax run plan.md --ucel vyplaty --strict
> ```
>
> Při další návštěvě můžeme do plánu přidat variantu s jinou výplatou, třeba aby rozdělil i Tisk. Taky můžeme spočítat
> daň a výsledek obou firem po vašich mzdách, výsledek před mzdami už v plánu je.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Papír nevyplatí zisk, ale od července mi zvýší mzdu na 66 000 Kč. Tisk rozdělí ze staršího
> zisku celkem 250 000 Kč. Jak se změní moje čisté peníze, hrubé podíly ostatních a náklad Papíru na práci?

**Agent** · průběžná zpráva

> Ověřuji zápis pololetní mzdy, pak přidám variantu a spočítám ji.

**Agent** · průběžná zpráva

> Přidám odvozenou variantu do plánu (původní zůstává beze změny).

**Agent** · odpověď

> Novou možnost jsem spočítal a přidal do plánu. Vychází pro vás lépe: za rok 2026 vám zůstane o **26 424 Kč** víc.
> Podíl na zisku dostanete stejný, přibude jen vyšší mzda v Papíru.
>
> | Rok 2026 | Původní plán (Papír rozdělí 400 000 Kč) | Nová možnost | Rozdíl |
> | --- | ---: | ---: | ---: |
> | **Vaše čisté peníze za rok** (mzdy i podíl, po dani a pojistném) | 926 176 Kč | 952 600 Kč | **+26 424 Kč** |
> | Váš hrubý podíl na zisku | 100 000 Kč z Papíru | 100 000 Kč z Tisku | 0 |
> | Váš čistý podíl po srážkové dani 15 % | 85 000 Kč | 85 000 Kč | 0 |
> | **Hrubé podíly ostatních** | 300 000 Kč z Papíru | 150 000 Kč z Tisku | **−150 000 Kč** |
> | **Náklad Papíru na vaši mzdu** (včetně pojistného firmy) | 963 360 Kč | 1 011 528 Kč | **+48 168 Kč** |
> | Daň Papíru | 259 560 Kč | 249 480 Kč | −10 080 Kč |
>
> **Proč to tak vychází:**
>
> - **Podíl na zisku je stejný.** 40 % z 250 000 Kč v Tisku je stejně jako 25 % ze 400 000 Kč v Papíru, tedy 100 000 Kč
>   hrubého.
>
> - **Rozdíl dělá vyšší mzda.** Šest měsíců o 6 000 Kč víc je 36 000 Kč hrubého. Z toho zaplatíte 5 400 Kč daně, 2 556
>   Kč sociálního a 1 620 Kč zdravotního pojištění. Zůstane vám 26 424 Kč.
>
> - **Ostatní dostanou méně.** Jejich podíl v Tisku je 60 % z 250 000 Kč. V Papíru to bylo 75 % ze 400 000 Kč. Nižší
>   výplata ostatním ale sama o sobě není daňová úspora.
>
> - **Papír na práci zaplatí víc.** Náklad vzroste o 48 168 Kč, tedy o mzdu 36 000 Kč a 12 168 Kč pojistného firmy. Daň
>   Papíru se tím sníží o 10 080 Kč. Starší zisk 800 000 Kč zůstane v Papíru celý. V Tisku zbude 350 000 Kč, dosud tam
>   zůstávalo celých 600 000 Kč. Daň Tisku se nemění.
>
> Výpočet nekontroluje, zda Tisk může výplatu schválit a má na ni dost hotovosti, ani termíny převodů.
>
> V souboru `plan.md` jsem nechal původní variantu beze změny a přidal variantu „Vyšší mzda v Papíru“. Připsal jsem k ní
> zadání i tyto výsledky. Která varianta platí, zatím není rozhodnuto. Žádné další přílohy nejsou potřeba. Výpočet
> zopakujete takto:
>
> ```sh
> ./cz-tax run plan.md --subjekt ja --ucel tok --strict --json
> ./cz-tax run plan.md --subjekt papir --ucel vysledek --strict --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal podíly i údaje o obou pracovních poměrech. Nový agent zachoval výpočet 926 176 Kč
a vysvětlil, proč se při změně firmy vyplácející zisk nezmění čistý podíl. Vyšší mzda přidá Radkovi
26 424 Kč a náklad Papíru vzroste o 48 168 Kč. Hrubé podíly ostatních klesnou na polovinu.
