# 0013 · Mzda a podíl ve dvou firmách · astra-max

[Zadání](../../../zadani/0013.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Jsem společník ve dvou s.r.o., z obou mám mzdu, jedna rozdělí zisk. Kolik mi z toho za rok 2026 zbude a kolik z
> výplaty zisku připadne jiným lidem?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá mzdy ze dvou firem a rozdělení zisku.
> Pak se zeptám na údaje, které k výpočtu chybějí.

**Agent** · doplňující otázky

> Stačí označení A a B, bez jmen. Držíte podíly přímo v českých s.r.o. a jde u obou o běžný pracovní poměr? Kolik máte v
> každé firmě měsíčně hrubého v roce 2026 a kde máte podepsané prohlášení poplatníka? Při změnách uveďte měsíce.
>
> U každé firmy prosím uveďte svůj podíl na zisku v procentech a dostupný nerozdělený zisk z minulých let v Kč. Která
> firma v roce 2026 vyplatí zisk a kolik hrubého rozdělí všem společníkům dohromady?

**Uživatel** · upřesnění

> Radek má v Papíru 25 % a v Tisku 40 % zisku i kapitálu, zbytek patří ostatním. Obě běžné české společnosti mají
> před náklady na mé mzdy výsledek po 2 200 000 Kč bez dalších úprav. Po celý rok mám měsíčně hrubého v Papíru 60
> 000 Kč s prohlášením, v Tisku 32 000 Kč bez prohlášení. Jiný příjem nemám. Ze starších 800 000 Kč rozdělí Papír
> celkem 400 000 Kč, Tisk ze starších 600 000 Kč nic. Stačí roční pohled. U ostatních mě zajímá hrubý podíl.

**Agent** · průběžná zpráva

> Podklady stačí. Do `plan.md` zapíšu Radka, Papír a Tisk. Ve výpočtu oddělím čisté mzdy po roční dani, Radkův podíl po
> srážce a hrubou částku pro ostatní společníky.

**Agent** · průběžná zpráva

> Výpočet vyšel na 926 176 Kč čistého pro vás a 300 000 Kč hrubého pro ostatní. Ještě ověřím součet podle jednotlivých
> firem a do plánu doplním i poznámku k přiznání kvůli souběhu mezd.

**Agent** · odpověď

> Za rok 2026 vám zbude **926 176 Kč čistého**. Ostatním společníkům připadne ze zisku **300 000 Kč hrubého**.
>
> ### Váš roční příjem
>
> | Zdroj | Hrubého | Čistého |
> |---|---:|---:|
> | Mzda z Papíru | 720 000 Kč | 559 320 Kč |
> | Mzda z Tisku | 384 000 Kč | 281 856 Kč |
> | Podíl na zisku Papíru | 100 000 Kč | 85 000 Kč |
> | **Celkem** | **1 204 000 Kč** | **926 176 Kč** |
>
> Z obou mezd zaplatíte celkem 134 760 Kč na dani po základní slevě, 78 384 Kč na sociálním a 49 680 Kč na zdravotním
> pojištění.
>
> ### Rozdělení zisku
>
> Papír rozdělí 400 000 Kč ze staršího zisku.
>
> - **Vy dostanete 25 %**, tedy 100 000 Kč, po 15% srážkové dani 85 000 Kč.
>
> - **Ostatní dostanou 75 %**, tedy 300 000 Kč hrubého.
>
> - Tisk letos žádný zisk nevyplatí.
>
> Nerozdělený starší zisk zůstane v Papíru 400 000 Kč a v Tisku 600 000 Kč.
>
> Kvůli souběhu zaměstnání budete muset podat vlastní daňové přiznání. Vypočtené zálohy odpovídají roční dani, takže při
> jejich skutečném sražení nevznikne doplatek.
>
> ### Uložený plán
>
> Všechny vstupy i výsledky jsem uložil do [plan.md](prvni/plan.md). Výpočet prošel kontrolou bez upozornění. Příště na něj můžeme
> přímo navázat.
>
> Přepočet spustíte příkazem `./cz-tax run plan.md --subjekt radek --ucel tok --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Papír nevyplatí zisk, ale od července mi zvýší mzdu na 66 000 Kč. Tisk rozdělí ze staršího
> zisku celkem 250 000 Kč. Jak se změní moje čisté peníze, hrubé podíly ostatních a náklad Papíru na práci?

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a dosavadní plán. Pak ověřím, s čím novou variantu porovnat
> a které údaje už máme.

**Agent** · průběžná zpráva

> V obou variantách vám po srážce z podílu zůstane 85 000 Kč. Celý nárůst čistého příjmu tak pochází z vyšší mzdy. Do
> plánu doplním i rozpis odvodů Papíru a změnu jeho daně.

**Agent** · odpověď

> V nové variantě vám za rok 2026 zbude **952 600 Kč čistého, tedy o 26 424 Kč více** než při původní výplatě zisku z
> Papíru.
>
> | Za rok 2026 | Původní varianta | Nová varianta | Změna |
> |---|---:|---:|---:|
> | Vaše čisté mzdy | 841 176 Kč | 867 600 Kč | +26 424 Kč |
> | Váš čistý podíl na zisku | 85 000 Kč | 85 000 Kč | 0 Kč |
> | **Váš čistý příjem celkem** | **926 176 Kč** | **952 600 Kč** | **+26 424 Kč** |
> | Hrubé podíly ostatních | 300 000 Kč | 150 000 Kč | **−150 000 Kč** |
> | Náklad Papíru na vaši práci | 963 360 Kč | 1 011 528 Kč | **+48 168 Kč** |
>
> **Váš podíl na zisku zůstane stejný.** V Tisku máte 40 % z 250 000 Kč, což odpovídá původním 25 % ze 400 000 Kč v
> Papíru. Po 15% srážce dostanete v obou případech 85 000 Kč.
>
> **Vyšší mzda** vám od července přinese měsíčně o 4 404 Kč čistého více. Papír za ni včetně pojistného zaměstnavatele
> zaplatí měsíčně o 8 028 Kč více.
>
> Papíru zároveň klesne daň z příjmů o 10 080 Kč, takže jeho letošní zisk po dani se sníží o 38 088 Kč.
>
> Novou variantu jsem uložil do [plan.md](druha/plan.md) vedle původní. Obě varianty prošly kontrolou `./cz-tax` bez upozornění.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil podíly, mzdy a částky rozdělené všem společníkům. Obě možnosti dávají Radkovi
čistý podíl 85 000 Kč, zatímco hrubý podíl ostatních klesá o 150 000 Kč. Rozdíl 26 424 Kč v čistém
příjmu vysvětlil změnou mzdy a odlišil ho od růstu nákladu Papíru o 48 168 Kč. První výpočet se shoduje.
