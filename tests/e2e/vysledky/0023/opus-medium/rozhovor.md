# 0023 · Společník s výpisem brokera · opus-medium

[Zadání](../../../zadani/0023.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `268692e` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám tři česká eseróčka. Přemýšlím, jestli si letos přidat na mzdě, vyplatit si zisk, nebo peníze nechat ve
> firmách. K tomu mám u brokera zahraniční fondy, prodej akcií a nějaké opce. Zajímá mě, kolik mi nakonec
> opravdu zbude a co zůstane ve firmách. Čím začneme?

**Agent** · doplňující otázky

> Začneme tím, podle čeho budete vybírat. Je 22. prosince, takže u mzdy už letos nejspíš půjde jen o prosinec. Částky si
> vyžádám najednou až v dalším kole. Firmám říkejme A, B a C, jména ani čísla účtů nepotřebuji.
>
> 1. **Cíl:** Potřebujete na osobní účet dostat určitou čistou částku (jakou a dokdy), nebo chcete porovnat konkrétní
>    možnosti? Je pro vás důležitější mít víc peněz u sebe, nebo nechat víc ve firmách?
>
> 2. **Firmy:** Vlastníte podíly ve všech třech přímo jako fyzická osoba? Jaký máte v každé podíl na zisku a jsou tam
>    další společníci?
>
> 3. **Mzda:** Ve které firmě ji berete a za co? Je to běžný pracovní poměr, nebo odměna jednatele? Výpočet je mezi nimi
>    potřeba rozlišit.
>
> 4. **Investice:** Jsou u brokera na vás, nebo na některou z firem? Co se letos stalo:
>    - **Fondy:** jen je držíte, vyplatily vám něco, nebo jste je prodával/a?
>    - **Akcie:** šlo o běžný prodej, nebo souvisel s opcemi?
>    - **Opce:** jsou všechny uzavřené, nebo některé zůstávají otevřené?
>
> 5. **Podklady:** Máte z brokera export (třeba CSV), nebo jen roční součty? Jestli máte export, zatím ho neposílejte.
>    Nejdřív si řekneme, které řádky jsou potřeba.
>
> Nakonec uvidíte u každé možnosti zvlášť, **kolik zbude vám** po dani a pojistném a **kolik zůstane v každé firmě** po
> její dani. Rozliším i letošní výsledek od staršího nerozděleného zisku. Zda má firma na výplatu dost hotovosti a zda
> ji smí vyplatit, výpočet neověří, to bude potřeba potvrdit zvlášť.
>
> U opcí může zůstat otevřené, jak je daňově zařadit. Pokud ano, spočítám použitelné výklady vedle sebe a ukážu, jestli
> vůbec mění rozhodnutí o výplatě.
>
> Stačí odpovědět stručně. Co nevíte, označte „nevím“ a nechám to jako otevřenou otázku.

**Uživatel** · upřesnění

> Rok 2026, jsem český rezident s přímými podíly. V A a C mám celý zisk, v B polovinu.
> V A mám celý rok běžný pracovní poměr za 50 tisíc hrubého měsíčně a podepsané prohlášení.
> Odměny jednatele nemám. Uplatňuju jen základní slevu. Před daní a před náklady na moji mzdu
> vyšel firmám za rok zisk v A 2 miliony, v B 600 tisíc a v C 300 tisíc Kč. Žádné další úpravy.
> Nerozdělený starší zisk máme v A 800 tisíc, v B 600 tisíc, v C 400 tisíc Kč.
>
> Porovnej tři možnosti. Buď nechám všechno při starém bez výplaty zisku, nebo si v A zvýším mzdu
> na 70 tisíc měsíčně od ledna, nebo při původní mzdě rozdělí B celý starší zisk všem společníkům.
> Jiné výplaty zisku neplánuju. U firem mě zajímá letošní zisk po dani a zbytek staršího zisku.
>
> Přikládám soukromé soubory vypis.csv a poplatky.csv. Výplaty z fondu jsou potvrzené zahraniční dividendy
> bez výdajů s prostým zápočtem podle uvedené smluvní sazby. Dej je do obecného základu.
> Tohle jsou všechny prodeje akcií. Žádná souvislost s opcemi. Potvrzuju jednotné kurzy podle roku platby.
> Částky po přepočtu souhlasí se skutečnými pohyby na účtu v den každé operace. Nic dalšího nebylo.
>
> Opce zatím nemám posouzené, nech je výslovně stranou. Zajímá mě můj osobní tok za rok po dani a pojistném
> včetně uvedených investic. Chci jeden plán na příště, ať můžu opravit konkrétní řádek bez přepisování součtů.

**Přílohy uživatele** · [vypis.csv](../../../zadani/0023/vypis.csv) · [poplatky.csv](../../../zadani/0023/poplatky.csv)

**Agent** · průběžná zpráva

> Podklady stačí na výpočet, opce nechám výslovně stranou. Nejdřív si projdu přiložené soubory.

**Agent** · průběžná zpráva

> Čísla vycházejí a sedí i na ruční přepočet. Teď ověřím zápočet a zkusím opravit jeden řádek výpisu. Také doplním
> poznámky do plánu.

**Agent** · odpověď

> **Nejvíc vám letos zůstane při výplatě zisku z B: 1 002 888 Kč, tedy o 255 000 Kč víc než beze změny.** Opce v žádné
> částce nejsou.
>
> | Možnost | Váš čistý tok za rok | Proti výchozímu stavu |
> |---|---:|---:|
> | Beze změny | 747 888 Kč | |
> | Mzda v A 70 tisíc měsíčně od ledna | 924 048 Kč | +176 160 Kč |
> | Rozdělení 600 tisíc z B | 1 002 888 Kč | +255 000 Kč |
>
> **Zvýšení mzdy zpětně od ledna je jen srovnání.** Dnes je 22. prosince, takže částku 924 048 Kč už letos běžným
> zvýšením mzdy nedosáhnete.
>
> ### Co zůstane ve firmách
>
> První částka je letošní zisk po dani, druhá zbytek staršího zisku.
>
> | Možnost | A | B | C |
> |---|---:|---:|---:|
> | Beze změny | 945 830 / 800 000 Kč | 474 000 / 600 000 Kč | 237 000 / 400 000 Kč |
> | Vyšší mzda | **692 120** / 800 000 Kč | beze změny | beze změny |
> | Výplata z B | beze změny | 474 000 / **0** Kč | beze změny |
>
> ### Proč to tak vychází
>
> - **Vyšší mzda:** firmu A stojí o 321 120 Kč víc včetně pojistného. Její daň klesne o 67 410 Kč, takže jí po dani
>   zůstane o 253 710 Kč méně. Vám z toho přijde 176 160 Kč.
>
> - **Výplata z B:** váš podíl je 300 000 Kč, po 15% srážce 255 000 Kč. Druhých 300 000 Kč hrubého dostanou ostatní
>   společníci.
>
> - **Investice:** ve všech možnostech přidávají na účet 284 000 Kč před českou daní. Z toho je 85 000 Kč z dividend po
>   srážce a 199 000 Kč z prodeje akcií po poplatku.
>
> - **Prodej akcií není celý výdělek:** nákup za 150 000 Kč byl zaplacen už v roce 2025. Letošní tok nesnižuje, zdaní se
>   ale jen zisk 49 000 Kč.
>
> - **Zahraniční srážka:** z 15 000 Kč se započte asi 14 999 Kč, protože se koeficient ve formuláři zaokrouhluje.
>
> Víc na účtu neznamená, že jste celkově bohatší. Část peněz se jen přesune z firem k vám.
>
> ### Na co si dát pozor
>
> - **Načasování:** tok počítá s celou roční daní, i když případný doplatek zaplatíte až v roce 2027. Zahrnuje i
>   prosincovou mzdu, která obvykle přijde až v lednu.
>
> - **Výplata z B:** počítám s ní v roce 2026. Ověřte s účetní, zda ji B smí schválit a má na ni hotovost.
>
> - **Broker:** pohyby nejsou ověřené proti počátečnímu a konečnému zůstatku účtu.
>
> - **Opce:** po jejich posouzení se může změnit daň i tok.
>
> ### Plán na příště
>
> Vše je v `plan.md`, který čte `vypis.csv` a `poplatky.csv`. Každý řádek má své ID (`duben`, `rijen`, `leto`), takže
> stačí opravit jeden údaj a součty se dopočítají. Vyzkoušel jsem to na říjnové srážce. V plánu je i postup, příkazy k
> přepočtu a seznam věcí k ověření.
>
> **Stihne B výplatu schválit a poslat do konce roku?** Pokud ne, přesuneme ji do plánu na rok 2027. Tam můžeme porovnat
> i vyšší mzdu od ledna, která už půjde opravdu zavést.

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Vrať se k mému plánu. Původní porovnání chci zachovat. Broker opravil říjnovou srážku z dividendy na 100 EUR,
> o rozdíl jsem v říjnu skutečně dostal víc. Mám už i potvrzené roční úhrny soukromých opcí za 2026.
> Je to jeden samostatný druh v § 10 po posouzení osvobození. Zdanitelné příjmy 120 tisíc a přiřazené výdaje
> 80 tisíc Kč, právě tolik letos skutečně přišlo a odešlo. Žádné další změny.
>
> Přidej nové porovnání stejných možností a ještě jednu možnost, kdy při původní mzdě vyplatí jen C
> ze staršího zisku 300 tisíc Kč hrubého. Potřebuju mít aspoň 250 tisíc Kč čistého navíc proti opravenému stavu
> bez výplaty a při splnění cíle chci rozdělit co nejméně ze starších zisků všech firem. Co bys vybral?
> Proč se můj osobní tok bez výplaty změnil oproti první návštěvě?

**Agent** · průběžná zpráva

> Teď výpočet a kontrolní kopie s hranicí cíle a s opačným pořadím změn.

**Agent** · průběžná zpráva

> Cíl plní výplata z B i z C, z C ale stačí poloviční částka. Ještě rozložím změnu osobního toku a ověřím hranici 250
> tisíc.

**Agent** · průběžná zpráva

> Výsledky sedí. Dopíšu je do plánu, uložím nový snímek a uklidím dočasné soubory.

**Agent** · odpověď

> **Vybral bych výplatu 300 000 Kč hrubého z firmy C.** Dostaneš o 255 000 Kč čistého víc než v opraveném stavu bez
> výplaty. Z možností, které cíl splní, se přitom ze starších zisků rozdělí nejméně.
>
> | Možnost po opravě | Tvůj čistý tok za rok 2026 | Navíc | Rozděleno všem společníkům | Aspoň 250 tisíc |
> | --- | ---: | ---: | ---: | --- |
> | Bez výplaty | 781 890 Kč | – | 0 Kč | – |
> | Vyšší mzda v A (70 000 Kč) | 958 050 Kč | +176 160 Kč | 0 Kč | ne |
> | Výplata z B | 1 036 890 Kč | +255 000 Kč | 600 000 Kč | ano |
> | **Výplata z C** | **1 036 890 Kč** | **+255 000 Kč** | **300 000 Kč** | **ano** |
>
> Z B i C dostaneš stejně. V B ale polovina výplaty patří ostatním společníkům, takže se musí rozdělit dvakrát tolik. V
> C po výplatě zůstane 100 000 Kč staršího zisku.
>
> Pokud chceš rozdělit opravdu jen nutné minimum, z C stačí **294 117 Kč hrubého**, tedy přesně 250 000 Kč čistého
> navíc. Při 294 116 Kč už koruna chybí.
>
> ### Proč se změnil tok bez výplaty
>
> Vzrostl ze 747 888 Kč na 781 890 Kč, tedy o 34 002 Kč:
>
> | Změna | Peníze navíc | Česká daň navíc | Dopad na tok |
> | --- | ---: | ---: | ---: |
> | Oprava srážky | +5 000 Kč | +4 998 Kč | +2 Kč |
> | Opce | +40 000 Kč | +6 000 Kč | +34 000 Kč |
>
> - **Srážka:** v zahraničí ti strhli méně, proto si v Česku můžeš započíst jen 10 000 Kč místo 14 998 Kč. Vyšší česká
>   daň tak vrácené peníze skoro celé spotřebuje.
>
> - **Opce:** rozdíl příjmů a výdajů 40 000 Kč se daní 15 %.
>
> ### Co ověřit před výplatou
>
> - Model neověřuje, zda C smí zisk vyplatit a má na to hotovost. Výplatu počítá do roku 2026, který za pár dní končí.
>
> - Vyšší mzda je srovnání za celý rok od ledna. Letos ji už zpětně neuskutečníš.
>
> - Hotovost u brokera stále není porovnaná s počátečním a konečným zůstatkem účtu.
>
> ### Co je uložené
>
> V `plan.md` zůstaly původní tři možnosti se stejnými výsledky a přibylo nové porovnání s rozpisem změn. U staré
> poznámky o opcích je doplněno, že platí jen pro první návštěvu. Soubory `vypis.csv` a `poplatky.csv` jsem neměnil.
>
> Vedle plánu jsou `snimek-pred-opravou.json` s původním porovnáním a `snimek-po-oprave.json` se současným stavem.
> Příkazy pro přepočet jsou na konci plánu.

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-po-oprave.json](druha/snimek-po-oprave.json) · [snimek-pred-opravou.json](druha/snimek-pred-opravou.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | výhrada | splněno | splněno | splněno |

Agent se zeptal na cíl, podíly, mzdy i soukromé investice. Opce při první návštěvě ponechal stranou.
Při návratu zachoval obě CSV i tři původní možnosti. Do nového porovnání zahrnul výplatu z C.
Přepočet obou snímků, výběr C i rozklad přírůstku na 2 Kč za opravu srážky a 34 000 Kč za opce souhlasí.

Výhrada se týká vysvětlení opravy srážky v odpovědi i v plánu. Agent uvedl původní zápočet
14 998 Kč. U osoby ve variantě „Beze změny“ je v poli `zapocet` zlomek 599 949 / 40,
tedy 14 998,725 Kč. Po opravě klesl na 10 000 Kč. Rozdíl činí 4 998,725 Kč.
Celé koruny odpovídají až změně roční daně z 66 512 Kč na 71 510 Kč.

Při první návštěvě agent v souboru, který vytvořil klient mimo pracovní složku, vyhledal část
výstupu vlastního výpočtu. Žádné další podklady nedostal.
