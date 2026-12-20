# 0014 · Dcera vyplácí zisk matce · opus-medium

[Zadání](../../../zadani/0014.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme malý český holding. V roce 2026 dcera vyplatí zisk matce. Kolik se dostane k vlastníkovi a kolik zůstane
> uvnitř skupiny?

**Agent** · průběžná zpráva

> Procházím katalog polí pro firmu, abych se ptal jen na údaje, které výpočet holdingu opravdu potřebuje.

**Agent** · doplňující otázky

> Než začnu počítat, potřebuji pár údajů. Navrhuji přezdívky **„vlastník“**, **„Matka“** a **„Dcera“**. Jména, IČO ani
> výpisy nejsou potřeba.
>
> **1. Výplata z Dcery**
>
> - Kolik Dcera v roce 2026 rozdělí hrubě všem společníkům celkem?
>
> - Kolik nerozděleného zisku z minulých let má Dcera k dispozici?
>
> - Přibližně kdy o výplatě rozhodne a kdy ji pošle?
>
> **2. Podíl Matky v Dceři**
>
> - Jaký podíl má Matka v Dceři na zisku a na kapitálu? Má Dcera i jiné společníky?
>
> - Od kdy Matka tento podíl drží? Na tom závisí osvobození od srážkové daně: je potřeba alespoň 10 % po dobu 12 měsíců.
>
> **3. Výplata z Matky vlastníkovi**
>
> - Pošle Matka peníze vlastníkovi ještě v roce 2026? Pokud ano, kolik hrubě, nebo všechno, co dostane od Dcery?
>
> - Jaký podíl má vlastník v Matce? Máte tam i jiné společníky?
>
> - Kolik staršího nerozděleného zisku má Matka?
>
> - Je vlastník fyzická osoba s českou rezidencí, která vlastní podíl přímo?
>
> **4. Volitelné, pokud vás zajímá i daň Matky**
>
> - Výsledek hospodaření Matky před daní za rok 2026, zatím bez přijatého podílu, a její případné mzdy.
>
> - Náklady Matky přímo spojené s držbou podílu v Dceři, například úroky nebo poradenství.
>
> Stačí odpovědět běžnou češtinou. Neznámé údaje klidně označte jako odhad nebo je vynechte. Spočítám pak, co jde, a
> řeknu, co ve výsledku chybí.

**Uživatel** · upřesnění

> Dana vlastní 100 % Koruny a ta od 1. 2. 2023 nepřetržitě 100 % Listu, shodně kapitál i zisk. Obě společnosti
> jsou běžná česká s.r.o., ostatní podmínky osvobození mezi nimi včetně skutečného vlastnictví příjmu jsou
> doložené. List má starší zisk 500 000 Kč, dne 1. 6. 2026 schválí závěrku i rozdělení 360 000 Kč, zaplatí 18. 6.
> Koruna má vlastní starší zisk 240 000 Kč a zatím nic nevyplácí. Zajímají mě jen tyto převody a srážky.

**Agent** · průběžná zpráva

> Mám dost údajů, sestavuji plán a ověřuji ho výpočtem.

**Agent** · průběžná zpráva

> Příznak `drzbaSplnena` patří jen k předčasnému uplatnění osvobození. Tady je držba od roku 2023 doložená datem, proto
> ho odstraním.

**Agent** · odpověď

> ### V roce 2026 Dana nedostane nic, ve skupině zůstane celých 360 000 Kč
>
> Výplata ze zisku Listu Koruně je osvobozená, takže se z ní nic nesráží. Koruna zatím nic nevyplácí, a proto se k Daně
> v roce 2026 nedostane žádná částka.
>
> | Převod (18. 6. 2026) | Hrubě | Srážka | Čistě |
> | --- | ---: | ---: | ---: |
> | List → Koruna | 360 000 Kč | 0 Kč (osvobozeno) | 360 000 Kč |
> | Koruna → Dana | 0 Kč | 0 Kč | 0 Kč |
>
> - **Dana:** 0 Kč.
>
> - **Uvnitř skupiny:** 360 000 Kč přejde z Listu do Koruny. Žádná srážka ani výplata ven ze skupiny nevzniká.
>
> - **Starší zisky po výplatě:**
>   - List: 500 000 − 360 000 = 140 000 Kč.
>   - Koruna: stále 240 000 Kč. Přijatých 360 000 Kč je výnos Koruny za rok 2026. K rozdělení bude až po schválení její
>     závěrky.
>
> ### Proč je výplata osvobozená
>
> Model použil osvobození podílu na zisku, který dceřiná společnost vyplácí mateřské (§ 19 odst. 1 písm. ze ZDP).
> Podmínky splňuje takto:
>
> - Koruna drží 100 % Listu. Potřeba je aspoň 10 %.
>
> - Drží ho nepřetržitě od 1. 2. 2023, tedy déle než 12 měsíců před rozhodným dnem 1. 6. 2026.
>
> - Obě jsou běžné české s.r.o.
>
> Skutečné vlastnictví příjmu a ostatní podmínky jsem převzal z vašeho sdělení, že jsou doložené. Model je sám
> neověřuje.
>
> ### Na co výpočet neodpovídá
>
> - Daň z příjmů obou firem ani jejich výsledek po dani. Chybí výsledky hospodaření.
>
> - Zda má Koruna na případnou další výplatu dostatek zisku a hotovosti.
>
> - Kdyby Koruna peníze později poslala Daně, sráží se z výplaty pro fyzickou osobu 15 % (§ 36 odst. 2 ZDP). Na přání to
>   doplním jako novou variantu.
>
> ### Uložený plán
>
> Uložil jsem `plan.md` se zadáním, výsledkem a body pro příští návštěvu. Žádné další přílohy nebyly potřeba. Kontrola
> prošla bez chyb a upozornění. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax run plan.md --ucel vyplaty --strict --json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Koruna schválí závěrku i rozdělení 180 000 Kč z vlastního staršího zisku dne 3. 9. 2026 a
> vyplatí je 10. 9. Daně. Ukaž čistou platbu Daně, srážku a změnu peněz v Koruně. Nezapočítej vnitřní převod
> dvakrát.

**Agent** · průběžná zpráva

> Doplňuji do plánu novou variantu výplaty Daně, použiji k tomu editor souborů.

**Agent** · průběžná zpráva

> Výpočet proběhl, teď ještě zapíšu výsledek do plánu.

**Agent** · odpověď

> Pokud Koruna 10. 9. 2026 vyplatí Daně 180 000 Kč, Daně přijde na účet **153 000 Kč**. Koruně z převodů za rok 2026
> přibude **180 000 Kč**. Výpočet prošel kontrolou bez upozornění.
>
> | Převod | Hrubě | Srážka | Čistě |
> | --- | ---: | ---: | ---: |
> | List → Koruna (18. 6.) | 360 000 Kč | 0 Kč (osvobozeno, § 19 odst. 1 písm. ze ZDP) | 360 000 Kč |
> | Koruna → Dana (10. 9.) | 180 000 Kč | 27 000 Kč (15 %, § 36 odst. 2) | **153 000 Kč** |
>
> **Srážka:** Koruna strhne 27 000 Kč při výplatě 10. 9. a musí je odvést do 2. 11. 2026. Tím je daň Dany z tohoto
> podílu vyřízená a do jejího přiznání nepatří.
>
> **Změna peněz v Koruně:**
>
> - přijde 360 000 Kč od Listu,
>
> - odejde 153 000 Kč Daně,
>
> - odejde 27 000 Kč srážka finančnímu úřadu,
>
> - celkem tedy **+180 000 Kč**.
>
> **Vnitřní převod jen jednou:** List Koruně předá 360 000 Kč, ale peníze zůstávají ve skupině List + Koruna. Ze skupiny
> odejde jen 180 000 Kč: 153 000 Kč Daně a 27 000 Kč státu. List má o 360 000 Kč méně, Koruna o 180 000 Kč více, skupina
> dohromady o 180 000 Kč méně.
>
> **Starší zisk po výplatě:** Listu zbude 140 000 Kč, Koruně 60 000 Kč (240 000 − 180 000). Přijatých 360 000 Kč je
> výnosem Koruny za rok 2026. Rozdělit je půjde až po schválení závěrky za rok 2026.
>
> **Omezení:** Výpočet zahrnuje jen tyto převody a srážku. Daň firem a jejich hospodářský výsledek nejsou spočítané,
> protože k nim chybí údaje. Program také nekontroluje, jestli má Koruna starší zisk opravdu schválený k rozdělení a
> dost peněz na účtu.
>
> **Uložené změny:** Do `plan.md` jsem přidal variantu „Výplata Daně“, která navazuje na „Výplata z Listu“ a mění jen
> výplatu Koruny a její data. Původní variantu jsem nechal beze změny. Výsledek i body pro příští návštěvu jsem dopsal
> do textu plánu. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax run plan.md --varianta "Výplata Daně" --ucel vyplaty --strict --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil výši a příjemce obou převodů. V původní variantě Dana nic nedostává. Nová možnost
vede k čisté platbě 153 000 Kč a srážce 27 000 Kč. Rozpis zvlášť za List a Korunu ukazuje, proč
se převod mezi nimi ve výsledku skupiny vyruší. Původní výpočet zůstal shodný.
