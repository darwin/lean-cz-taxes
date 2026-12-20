# 0023 · Společník s výpisem brokera · astra-max

[Zadání](../../../zadani/0023.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Mám tři česká eseróčka. Přemýšlím, jestli si letos přidat na mzdě, vyplatit si zisk, nebo peníze nechat ve
> firmách. K tomu mám u brokera zahraniční fondy, prodej akcií a nějaké opce. Zajímá mě, kolik mi nakonec
> opravdu zbude a co zůstane ve firmách. Čím začneme?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá mzdu, podíly na zisku a
> investice. Pak se zeptám na první údaje pro srovnání.

**Agent** · doplňující otázky

> Za rok 2026 ukážu zvlášť, kolik vám zůstane po daních a pojistném a co zůstane v každé firmě. Pro začátek stačí
> označení A, B, C a pár vět bez osobních údajů.
>
> 1. Chcete porovnat konkrétní varianty s dnešním stavem, nebo získat určitou částku čistého navíc? Pokud máte cíl,
>    podle čeho vybrat mezi možnostmi, které ho splní?
> 2. Držíte podíly ve všech třech firmách přímo jako fyzická osoba? Kde pobíráte běžnou mzdu a kde případně odměnu
>    jednatele?
> 3. Patří účet u brokera vám osobně, nebo firmě? Co se letos u fondů stalo (držení, výplata, prodej)? U opcí máte
>    daňově posouzené roční částky, dvě skupiny obchodů, nebo jednotlivé obchody? Můžu zkontrolovat i vybrané řádky bez
>    celého výpisu. Daňové zařazení opcí samotný výpis neurčí.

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

> Připravím jeden plán se třemi variantami. Nejdřív zkontroluju oba soubory a propojení poplatků s obchody. Opce
> výslovně vynechám z výpočtu i z porovnání.

**Agent** · průběžná zpráva

> Všechny tři varianty prošly kontrolou. U akcií jsem ověřil, že nákup za 150 000 Kč proběhl už v roce 2025. Letos tedy
> prodej po poplatku přinesl 199 000 Kč, zatímco do základu daně vstupuje 49 000 Kč. Ještě ověřím výsledky firem a
> způsob opravy jednotlivých řádků.

**Agent** · odpověď

> **Nejvíc peněz vám v roce 2026 přinese výplata staršího zisku z B.** Osobně vám zůstane 1 002 888 Kč, tedy o 78 840 Kč
> více než při zvýšení mzdy.
>
> Ve všech variantách jsou zahrnuté uvedené investice. **Opce jsou výslovně vynechané**, včetně jejich případného
> daňového dopadu.
>
> ## 1. Kolik vám osobně zůstane
>
> Všechny částky jsou v Kč za rok 2026.
>
> | Položka | Beze změny | Vyšší mzda A | Výplata zisku B |
> |---|---:|---:|---:|
> | Hrubá mzda | 600 000 | 840 000 | 600 000 |
> | Hrubý podíl na zisku | 0 | 0 | 300 000 |
> | Tok u brokera po zahraniční srážce | 284 000 | 284 000 | 284 000 |
> | Česká daň včetně srážky z B | −66 512 | −102 512 | −111 512 |
> | Vaše sociální a zdravotní pojištění | −69 600 | −97 440 | −69 600 |
> | **Čistý osobní tok** | **747 888** | **924 048** | **1 002 888** |
> | **Navíc proti výchozímu stavu** | — | **176 160** | **255 000** |
>
> ## 2. Kolik zůstane ve firmách
>
> | Položka | Beze změny | Vyšší mzda A | Výplata zisku B |
> |---|---:|---:|---:|
> | A – letošní zisk po dani | 945 830 | 692 120 | 945 830 |
> | A – starší zisk | 800 000 | 800 000 | 800 000 |
> | B – letošní zisk po dani | 474 000 | 474 000 | 474 000 |
> | B – starší zisk | 600 000 | 600 000 | 0 |
> | C – letošní zisk po dani | 237 000 | 237 000 | 237 000 |
> | C – starší zisk | 400 000 | 400 000 | 400 000 |
> | **Celkem ve firmách** | **3 456 830** | **3 203 120** | **2 856 830** |
>
> Jde o účetní zisky. Skutečné zůstatky na bankovních účtech mohou být jiné.
>
> - **Vyšší mzda v A** zvýší roční náklady firmy o 321 120 Kč. Firma ušetří 67 410 Kč na dani a její zisk po dani klesne
>   o 253 710 Kč.
> - **Výplata z B** spotřebuje celý starší zisk 600 000 Kč. Vám připadne 300 000 Kč hrubého, po srážce 45 000 Kč
>   dostanete 255 000 Kč. Ostatním společníkům připadne zbývajících 300 000 Kč hrubého.
>
> Pokud chcete co nejvíc peněz osobně, vychází nejlépe výplata z B. Pokud chcete zachovat firemní rezervy, vychází
> nejlépe původní stav. U výplaty předpokládám její schválení a dostatek hotovosti v B.
>
> ## 3. Jak se promítly investice
>
> | Položka | Kč |
> |---|---:|
> | Hrubé zahraniční dividendy | 100 000 |
> | Zahraniční srážka | −15 000 |
> | Tržba z prodeje akcií | 200 000 |
> | Prodejní poplatek | −1 000 |
> | **Letošní peněžní tok u brokera** | **284 000** |
>
> Akcie byly nakoupené už v roce 2025 za 150 000 Kč. Proto letos přinesly po poplatku 199 000 Kč v penězích, ale
> zdanitelný zisk činí jen 49 000 Kč.
>
> Dividendy jsem zahrnul do obecného základu s prostým zápočtem. Kvůli formulářovému zaokrouhlení koeficientu se
> zahraniční srážka nepromítne do výsledné české daně v plných 15 000 Kč. Rozdíl činí 2 Kč ve všech třech variantách.
>
> ## 4. Plán pro příště
>
> Uložil jsem společný [plan.md](prvni/plan.md) se všemi třemi variantami a vazbami na původní přílohy [vypis.csv](prvni/vypis.csv) a [poplatky.csv](prvni/poplatky.csv).
>
> Každá událost má vlastní identifikátor. Příště tedy stačí říct například „oprav říjnovou srážku“. Roční součty se
> přepočítají automaticky.
>
> Všechny tři varianty prošly přísnou kontrolou bez upozornění. Výpočet můžete zopakovat příkazem
> `./cz-tax run plan.md --strict`.
>
> Nic jsem neodesílal.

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

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív projdu uložený plán a přílohy, abych
> zachoval původní porovnání a mohl vysvětlit změnu osobního toku.

**Agent** · průběžná zpráva

> Původní tři varianty jsem přepočítal. Bez výplaty vycházel osobní tok na 747 888 Kč. Opravu srážky i potvrzené opce
> zapíšu do nového společného základu, aby původní varianty a oba výpisy zůstaly beze změny.

**Agent** · průběžná zpráva

> Kontrola potvrdila, že B i C přidají 255 000 Kč čistého. C k tomu stačí rozdělit o 300 000 Kč méně. Ověřil jsem i
> rozdíl dvou korun ve změně osobního toku. Vzniká při výpočtu původního zápočtu zahraniční daně a zaokrouhlení české
> daně.

**Agent** · odpověď

> **Vybral bych výplatu 300 000 Kč hrubého pouze z firmy C při původní mzdě 50 000 Kč měsíčně v A.** Po srážce 45 000 Kč
> dostaneš čistých 255 000 Kč. Cíl překročíš o 5 000 Kč a ze starších zisků rozdělíš nejméně ze zvažovaných možností,
> které ho splňují.
>
> ## Nové porovnání za rok 2026
>
> | Varianta | Roční čistý tok | Navíc proti základu | Rozdělený starší zisk |
> |---|---:|---:|---:|
> | Opravený stav bez výplaty | 781 890 Kč | — | 0 Kč |
> | Vyšší mzda v A | 958 050 Kč | +176 160 Kč | 0 Kč |
> | Výplata pouze z B | 1 036 890 Kč | +255 000 Kč | 600 000 Kč |
> | **Výplata pouze z C** | **1 036 890 Kč** | **+255 000 Kč** | **300 000 Kč** |
>
> V B máš nárok na 50 % zisku, takže dalších 300 000 Kč hrubého připadne ostatním společníkům. V C máš nárok na 100 %.
> Při stejném osobním příjmu tak ve firmách zachováš o 300 000 Kč více.
>
> Po výplatě z C zbude ze starších zisků v A 800 000 Kč, v B 600 000 Kč a v C 100 000 Kč. Před výplatou ještě ověř její
> přípustnost, schválení, dostatek hotovosti a uskutečnění v roce 2026.
>
> ## Proč se změnil osobní tok bez výplaty
>
> Oproti první návštěvě vzrostl ze **747 888 Kč na 781 890 Kč**, tedy o **34 002 Kč**.
>
> | Změna | Peněžní tok před českou daní | Zvýšení české daně | Čistý přínos |
> |---|---:|---:|---:|
> | Oprava říjnové srážky | +5 000 Kč | +4 998 Kč | +2 Kč |
> | Doplnění opcí | +40 000 Kč | +6 000 Kč | +34 000 Kč |
> | **Celkem** | **+45 000 Kč** | **+10 998 Kč** | **+34 002 Kč** |
>
> - **Dividenda.** Broker srazil o 200 EUR méně, takže při kurzu 25 Kč/EUR skutečně přišlo o 5 000 Kč více. Současně
>   klesl zápočet zahraniční daně z původních 14 998,725 Kč na 10 000 Kč. Kvůli formulářovému zaokrouhlení původního
>   stropu zápočtu a výsledné české daně zůstávají čisté 2 Kč navíc.
> - **Opce.** Potvrzených 120 000 Kč příjmů a 80 000 Kč výdajů zvýšilo peněžní tok i základ daně o 40 000 Kč. Po 15%
>   dani zbývá 34 000 Kč.
>
> Roční česká daň bez výplaty tak vzrostla z 66 512 Kč na 77 510 Kč.
>
> ## Uložený plán
>
> Aktualizoval jsem [plan.md](druha/plan.md). Původní tři varianty, jejich výsledky i oba CSV soubory jsem zachoval. Všech sedm variant
> prošlo kontrolou úplnosti a srovnatelnosti bez upozornění.
>
> Nové rozhodnutí lze zopakovat příkazem
>
> ```sh
> ./cz-tax run plan.md --pruzkum "Nejnižší výplata" --subjekt ja --ucel tok --strict
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent odlišil osobní tok od zisku firem. U akcií správně oddělil loňský nákup od letošních plateb.
Oba soubory CSV i první tři varianty se po návratu shodují. Změnu toku bez výplaty o 34 002 Kč
vysvětlil přesně. Samotná oprava srážky přidala 2 Kč, doplnění opcí dalších 34 000 Kč.

Oba podíly přinesly 255 000 Kč navíc. Agent zdůvodnil výběr C celkovou částkou rozdělenou všem
společníkům. Vítěze lze znovu určit průzkumem v plánu.
