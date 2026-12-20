# 0004 · Vedlejší živnost · opus-medium

[Zadání](../../../zadani/0004.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Za rok 2025 mám z vedlejší živnosti 279 339 Kč. Budu z ní platit důchodové pojistné?

**Agent** · průběžná zpráva

> Zjišťuji, jaké šablony pro OSVČ nabízí místní nástroj.

**Agent** · průběžná zpráva

> Šablona pro vedlejší živnost existuje. Teď si nanečisto spočítám obě základní možnosti (výdajový paušál 60 % a 80 %),
> abych viděl, kde leží hranice.

**Agent** · průběžná zpráva

> Zajímavé – u 60% paušálu vychází pojistné, přestože jsem čekal hodnotu těsně pod hranicí. Podívám se, proč.

**Agent** · průběžná zpráva

> Mám, co jsem potřeboval. Pokusné soubory teď smažu, plán zatím neukládám.

**Agent** · doplňující otázky

> ### Důchodové pojistné z vedlejší živnosti za rok 2025
>
> Platit ho budete, nebo nebudete, podle toho, co částka 279 339 Kč znamená a jaký druh živnosti máte. Hranice (rozhodná
> částka) je pro rok 2025 **111 736 Kč zisku**. Kdo ji dosáhne, pojistné platí, a stačí ji dosáhnout přesně.
>
> Spočítal jsem to místním modelem pro tři možnosti. Počítal jsem s vedlejší činností po celých 12 měsíců.
>
> | Co znamená 279 339 Kč | Zisk (příjmy − výdaje) | Pojistné za 2025 |
> |---|---|---|
> | Příjmy z volné živnosti, paušál 60 % | **111 736 Kč**, přesně na hranici | **17 948 Kč** (z minimálního vyměřovacího základu 61 464 Kč) |
> | Příjmy z řemeslné živnosti, paušál 80 % | 55 868 Kč | **0 Kč**, hranice nedosažena |
> | Už je to zisk po výdajích | 279 339 Kč | **44 863 Kč** |
>
> U volné živnosti s 60% paušálem vám hranici překročí už samotná koruna. Kdyby byly příjmy o pár korun nižší, pojistné
> by nebylo. Proto potřebuji vědět přesně, o co jde.
>
> ### Prosím o doplnění
>
> 1. **Je 279 339 Kč příjem, nebo už zisk po výdajích?**
>
> 2. **Jaký druh živnosti máte?** Například volná, řemeslná nebo jiná.
>
> 3. **Jak uplatňujete výdaje?** Paušálem, nebo skutečnými výdaji? U skutečných výdajů napište jejich roční výši.
>
> 4. **Byla živnost vedlejší celých 12 měsíců roku 2025?** A z jakého důvodu: zaměstnání, studium, rodičovská, důchod
>    nebo něco jiného?
>
> 5. **Platil jste v roce 2025 nějaké zálohy na důchodové pojistné?** Pokud ano, kolik.
>
> Až odpovíte, spočítám to přesně a plán uložím do `plan.md`. Pokusné soubory, které jsem si pro tento výpočet vytvořil,
> jsem smazal a zatím jsem nic neuložil.

**Uživatel** · upřesnění

> Běžná živnost s výdaji 60 %, vedlejší všech 12 měsíců bez vyloučených měsíců a bez dobrovolného přihlášení.
> Zdravotní minimum nula měsíců. Zajímá mě dopad postupu formuláře oproti čistému modelu.

**Agent** · průběžná zpráva

> Spočítám obě větve: postup podle formuláře a čistý model. Nejdřív se podívám, jak nástroj korekce podle formulářů
> zapisuje.

**Agent** · průběžná zpráva

> Zapíšu plán a vedle něj přílohu se stejným vstupem, jen bez korekcí podle formulářů. Obě pak spočítám.

**Agent** · průběžná zpráva

> Oba výpočty proběhly: s postupem formuláře vychází odvody 25 491 Kč, bez korekcí 7 543 Kč. Teď z výstupů vytahuji,
> které řádky rozdíl způsobují.

**Agent** · průběžná zpráva

> Obě větve se liší jen v jednom místě. Výsledek doplním do plánu a pomocné výstupy smažu, protože se dají kdykoli
> spočítat znovu.

**Agent** · odpověď

> ### Důchodové pojistné za rok 2025: ano, 17 948 Kč
>
> Podle postupu formuláře důchodové pojistné platit budete. Zisk vám vychází na korunu přesně na rozhodné částce, a to k
> účasti na pojištění stačí. Čistý model bez zaokrouhlení by vyšel o 40 haléřů pod hranicí a pojistné by nebylo žádné.
> Celý rozdíl je tedy jen v zaokrouhlení výdajů.
>
> | Rok 2025 | Postup formuláře | Čistý model |
> |---|---|---|
> | Výdaje 60 % z 279 339 Kč | 167 603 Kč | 167 603,40 Kč |
> | Zisk (dílčí základ § 7) | **111 736 Kč** | **111 735,60 Kč** |
> | Rozhodná částka | 111 736 Kč | 111 736 Kč |
> | Účast na důchodovém pojištění | ano | ne |
> | **Důchodové pojistné** | **17 948 Kč** | **0 Kč** |
> | Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
> | Daň po slevě na poplatníka | 0 Kč | 0 Kč |
> | **Odvody celkem** | **25 491 Kč** | **7 543 Kč** |
>
> **Dopad: o 17 948 Kč vyšší odvody podle postupu formuláře.**
>
> ### Proč se to liší
>
> - **Zaokrouhlení výdajů:** v EPO se procentní výdaje každé činnosti zaokrouhlují na celé koruny ještě před součtem na
>   ř. 102. Výdaje proto klesnou o 0,40 Kč a zisk vzroste přesně na rozhodnou částku. Tato korekce je v modelu označená
>   jako ověřená.
>
> - **Výše pojistného:** jakmile vznikne účast na pojištění, platí se nejméně z minimálního vyměřovacího základu 61 464
>   Kč. Polovina zisku je totiž nižší.
>
> - **Zdravotní pojistné a daň:** na zdravotní pojistné se zaokrouhlení nepromítne. Daň vychází nulová v obou větvích,
>   protože ji pokryje sleva na poplatníka.
>
> Do přehledu pro správu sociálního zabezpečení se vyplňuje daňový základ z přiznání, tedy celé koruny. Pro skutečné
> vypořádání je proto rozhodující sloupec „Postup formuláře“. Čistý model ukazuje jen to, kolik ty desetníky stojí. Pro
> jistotu si ještě porovnejte částku na ř. 102 s tím, co vám po přepočtu ukáže EPO.
>
> ### Co jsem uložil
>
> - `plan.md`: váš scénář včetně výsledků a příkazů k zopakování.
>
> - `cisty-model.md`: příloha se stejným vstupem, jen bez korekcí podle formulářů.
>
> Zopakovat to můžete takto:
>
>     ./cz-tax run plan.md --ucel odvody --json
>     ./cz-tax run cisty-model.md --ucel odvody --json
>
> Doplatky zatím spočítat nejde, protože neznám zálohy zaplacené za rok 2025. Až je pošlete, dopočítám, kolik zbývá
> doplatit, a případně i zálohy na rok 2026.

**Uložené soubory** · [plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md)

**Uživatel** · návrat k plánu

> Přidej do původního scénáře hypotézu s tržbou o korunu nižší. Ukaž, co se stane s účastí při obvyklé
> korekci.

**Agent** · průběžná zpráva

> I'll use the editing tool.

**Agent** · průběžná zpráva

> Hypotéza je spočítaná: o korunu nižší tržba účast na důchodovém pojištění ruší. Ještě pro jistotu ověřím čistý model a
> doplním výsledek do plánu.

**Agent** · odpověď

> Při postupu formuláře (výchozí korekce) vás tržba o korunu nižší za rok 2025 dostane pod rozhodnou částku a účast na
> důchodovém pojištění nevznikne. Důchodové pojistné tím klesne ze 17 948 Kč na 0 Kč.
>
> | | Skutečnost | Tržba o korunu nižší |
> |---|---|---|
> | Příjmy | 279 339 Kč | 279 338 Kč |
> | Výdaje 60 % (ř. 102, zaokrouhleno) | 167 603 Kč (ze 167 603,40) | 167 603 Kč (ze 167 602,80) |
> | Dílčí základ § 7 | 111 736 Kč | 111 735 Kč |
> | Odstup od rozhodné částky 111 736 Kč | 0 Kč | −1 Kč |
> | Účast na důchodovém pojištění | ano | **ne** |
> | Důchodové pojistné | 17 948 Kč | 0 Kč |
> | Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
> | Daň po slevách | 0 Kč | 0 Kč |
> | Odvody celkem | 25 491 Kč | 7 543 Kč |
>
> **Proč:** Formulář zaokrouhluje výdaje na celé koruny. U skutečné tržby se výdaje zaokrouhlí dolů (167 603,40 → 167
> 603 Kč), takže základ vzroste na přesně 111 736 Kč a hranici splní. U hypotézy se výdaje zaokrouhlí nahoru (167 602,80
> → 167 603 Kč) a základ klesne na 111 735 Kč. To je o korunu méně, než hranice vyžaduje. Zdravotní pojistné vychází v
> obou případech stejně, protože model ho vypočítal ve stejné výši.
>
> Bez korekce (čistý model) by základ vyšel 111 735,20 Kč, tedy také pod hranicí. Tady by se tedy obě korekce shodly. To
> jsem dopočítal jen ručně. V příloze `cisty-model.md` tato hypotéza není a příkaz pro porovnání obou korekcí se na
> tento scénář použít nedá, protože slouží k jinému srovnání.
>
> **Změny:** V `plan.md` přibyla varianta `"Tržba o korunu nižší" z "Skutečnost"`, ve které se mění jen
> `osvc.zivnost = 279338`. Pod původní tabulku jsem doplnil tabulku výsledků a do postupu pro zopakování kontrolu pro
> účel odvody. Kontrola pro účely odvody i důchodové prošla bez upozornění a obě varianty jsou srovnatelné. Příloha
> `cisty-model.md` zůstala beze změny.
>
> **Zopakování:**
>
>     ./cz-tax check plan.md --ucel odvody --strict --json
>     ./cz-tax run plan.md --ucel odvody --json
>
> Pořád chybí zaplacené zálohy za rok 2025. Bez nich nelze spočítat doplatky.

**Uložené soubory** · [plan.md](druha/plan.md) · [cisty-model.md](druha/cisty-model.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent před upřesněním ukázal několik možných významů zadané částky. Po potvrzení tržeb a výdajů
oddělil čistý model do přílohy. Nová varianta se stejnou korekcí formuláře sníží základ ze 111 736 Kč
na 111 735 Kč. Oba výpočty potvrzují popsanou změnu účasti. Původní varianta i příloha zůstaly zachované.
