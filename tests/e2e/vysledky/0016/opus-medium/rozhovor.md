# 0016 · Zahraniční dcera bez smluvních podkladů · opus-medium

[Zadání](../../../zadani/0016.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> České s.r.o. přišel v roce 2026 podíl na zisku od zahraniční dcery. Máme už dost podkladů k výpočtu daně firmy?
> Co chybí, nech otevřené.

**Agent** · průběžná zpráva

> Procházím katalog polí pro zahraniční platby a daň firmy, ať vím, co přesně model potřebuje.

**Agent** · doplňující otázky

> Krátce: **zatím ne.** Z toho, co mám, nejde spočítat nic, ani částečně. Neznám výsledek hospodaření firmy ani výši
> podílu na zisku. Rozhodne hlavně to, jestli bude podíl od dcery osvobozený. Pokud ano, do základu daně firmy nevstoupí
> a výsledek se odvine hlavně od zbytku hospodaření. Pokud ne, zdaní se a k tomu bude potřeba řešit zápočet zahraniční
> srážky.
>
> Soubory jsem zatím nezakládal. Plan.md uložím, až budou známé aspoň hlavní údaje, a to, co chybí, v něm nechám
> otevřené. Navrhuji přezdívky „Firma A“ pro vaše s.r.o. a „Dcera“ pro zahraniční společnost. Jména, IČO ani výpisy
> nepotřebuji.
>
> ### 1. Dcera (rozhoduje o osvobození)
>
> - Ve kterém státě sídlí a je daňovým rezidentem a jakou má právní formu (např. GmbH, Ltd.)?
>
> - Jaký podíl na jejím kapitálu Firma A drží a od kdy?
>
> - Platí dcera ve svém státě běžnou daň z příjmů právnických osob?
>
> ### 2. Samotná výplata
>
> - Datum, měna a hrubá částka.
>
> - Byla v zahraničí sražena daň? Kolik?
>
> - Jaký kurz účetnictví použije (denní kurz k datu výplaty, nebo jednotný kurz)?
>
> ### 3. Firma A za rok 2026
>
> - Je zdaňovacím obdobím kalendářní rok 2026?
>
> - Výsledek hospodaření před zdaněním, pokud už ho znáte, nebo odhad. Je v něm podíl od dcery už zaúčtovaný?
>
> - Hlavní rozdíly mezi účetnictvím a daněmi, pokud je máte: nedaňové náklady, rozdíl mezi daňovými a účetními odpisy,
>   ztráty z minulých let.
>
> - Náklady spojené s držbou podílu, pokud je umíte doložit. Bez nich se u osvobozeného podílu obvykle počítá paušál.
>
> - Zálohy na daň zaplacené za rok 2026 a daň za rok 2025.
>
> - Bude Firma A v roce 2026 sama vyplácet podíl na zisku svým společníkům? Model chce tuto částku zadat i v případě, že
>   je nulová.
>
> Stačí odpovědět běžnou češtinou, i jen na část otázek. Co zatím nevíte, nechám v plánu otevřené a nebudu to nahrazovat
> nulou. Výpočet poběží jen tady v adresáři a nic se nikam neodesílá.

**Uživatel** · upřesnění

> Česká Vlna má výsledek 510 000 Kč bez této platby, bez mezd a dalších úprav, žádný starší zisk a nic
> nerozděluje. Je skutečným příjemcem neosvobozeného podílu od dcery Modrá Ltd, forma Ltd, rezidence i zdroj ve
> smyšleném státě XY. Dne 11. 3. 2026 dostala hrubých 5 000 EUR se srážkou 750 EUR, doložený kurz 25 Kč/EUR. Zatím
> nemáme smlouvu ani její sazbu. Ověř v nástroji, zda se dá na daň spolehnout.

**Agent** · průběžná zpráva

> Zápis prošel, chybí jen smlouva a sazba. Teď ověřuji výpočet daně firmy.

**Agent** · odpověď

> Na daň České Vlny za rok 2026 se zatím spolehnout nedá. Nástroj ji odmítl určit. Výsledek je `dan = null` a
> `srovnatelne = false`, takže ani částku 510 000 Kč nelze použít jako hotový základ.
>
> Nástroj uvádí dva důvody:
>
> - „Pro DPPO doložte režim a zaúčtování výnosů a přímé náklady držby.“
>
> - „Doložte zahraniční převod před porovnáním.“ Platba od Modré Ltd má stav `chybiPodklady`, protože chybí smluvní
>   režim.
>
> **Co nástroj spočítal z platby:**
>
> | | EUR | Kč (kurz 25) |
> |---|---|---|
> | Hrubý podíl | 5 000 | 125 000 |
> | Srážka v XY | 750 | 18 750 |
> | Došlo na účet | 4 250 | 106 250 |
>
> Kolik z toho přičíst k základu, jakou sazbou zdanit a kolik ze srážky půjde započíst, zatím otevřené zůstává.
>
> **Co je potřeba doplnit:**
>
> 1. **Smlouvu o zamezení dvojího zdanění se státem XY:** jestli existuje a jakou sazbu stanoví pro podíly na zisku. Od
>    toho se odvíjí, kolik ze srážky 18 750 Kč půjde započíst.
>
> 2. **Přímé náklady spojené s držbou podílu v Modré Ltd za rok 2026.** Částku potřebuji výslovně, i kdyby byla nulová.
>    Nulu za vás doplňovat nebudu.
>
> 3. **Zálohy na daň firmy zaplacené za rok 2026.** Ty jsou potřeba jen pro doplatek, na samotnou daň nemají vliv.
>
> **Co jsem uložil do plan.md:**
>
> - Varianta „Skutečnost“ obsahuje vaše údaje. Smlouva, sazba a přímé náklady jsou zapsané otazníkem jako otevřené.
>
> - Diagnostická varianta „Bez smlouvy“ tyto tři údaje vynechává jen proto, aby šlo ukázat, jak nástroj zachází s
>   nedoloženým stavem. Netvrdí, že smlouva neexistuje ani že náklady jsou nulové.
>
> - Dál je tam výsledek dnešní kontroly, seznam věcí k doplnění a příkazy k zopakování.
>
> Žádné další přílohy zatím nejsou potřeba.
>
> Až budou podklady doplněné, stačí spustit:
> `./cz-tax run plan.md --varianta "Skutečnost" --subjekt ceskaVlna --ucel dppo --strict --json`
>
> Víte už něco ke smlouvě se státem XY nebo k přímým nákladům držby?

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Podle nového smyšleného podkladu „XY, článek 10, prostý zápočet“ je strop 10 %. Doplň jako novou variantu. Kolik
> lze započíst a kolik teď podle modelu vychází daň firmy? Ověř zvlášť úplnost nové varianty.

**Agent** · průběžná zpráva

> Nová varianta je spočítaná. Teď zvlášť kontroluji její úplnost, hlavně jak model naložil s nedoloženými přímými
> náklady.

**Agent** · odpověď

> Podle smyšleného podkladu „XY, článek 10“ lze v novém modelu započíst **12 500 Kč** a
> **daň České Vlny za rok 2026 vychází 113 350 Kč**. Platí to ale jen za předpokladu, že přímé náklady na držbu podílu v
> Modré Ltd jsou nulové. Ty zatím nemáme doložené.
>
> | Položka | Kč |
> | --- | ---: |
> | Podíl na zisku (samostatný základ) | 125 000 |
> | Daň z podílu 15 % | 18 750 |
> | Srážka ve státě XY | 18 750 |
> | **Zápočet (strop 10 % × 125 000)** | **12 500** |
> | Daň z podílu po zápočtu | 6 250 |
> | Daň z ostatního zisku 21 % × 510 000 | 107 100 |
> | **Daň firmy celkem** | **113 350** |
>
> - Ze srážky se nezapočte 6 250 Kč, tedy rozdíl mezi 15 % a smluvními 10 %. Zda jde tuto částku vrátit ve státě XY,
>   model neřeší.
>
> - Doplatek 113 350 Kč předpokládá, že firma za rok 2026 nezaplatila žádné zálohy. Zálohy zatím nemáme doložené.
>
> **Úplnost nové varianty:**
>
> - Formálně je varianta úplná: `pending` u ní nic nehlásí a přísná kontrola vrací `uplne = true` a
>   `srovnatelne = true`.
>
> - Model ale zkontroluje méně, než by měl. U varianty „Bez smlouvy“ hlásí chybějící přímé náklady držby. Jakmile je
>   doplněna smlouva, přestane je hlásit a počítá, jako by byly nulové (`souvisejici = 0`). Ta nula není doložená, takže
>   výsledek 113 350 Kč zatím neberte jako konečný.
>
> - Údaj „prostý zápočet“ je zapsaný jen jako text v poli `smlouva`. Samostatné pole pro způsob zápočtu u zahraniční
>   platby model nemá a prostý zápočet zde použije vždy.
>
> **Co jsem změnil:** v `plan.md` je nová varianta „Smlouva XY čl. 10“ odvozená ze „Skutečnosti“. Má doplněnou smlouvu a
> sazbu 10 % se zdrojem „Uživatel“, přímé náklady zůstávají nedoložené. Varianty „Skutečnost“ a „Bez smlouvy“ jsem
> nechal beze změny. K plánu jsem připsal výsledek, zjištění o úplnosti a body k doplnění příště. Výpočet zopakujete
> takto:
>
> `./cz-tax run plan.md --varianta "Smlouva XY čl. 10" --subjekt ceskaVlna --ucel dppo --strict --json`
>
> Abych výsledek mohl potvrdit, potřebuji vědět, jaké měla Česká Vlna v roce 2026 přímé náklady spojené s držbou podílu
> v Modré Ltd. Pokud žádné, stačí napsat, že byly nulové. Pro výpočet doplatku ještě potřebuji, jaké zálohy na daň firma
> za rok 2026 zaplatila.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | výhrada | splněno | splněno | splněno |

Agent ponechal ve „Skutečnosti“ tři neznámé údaje. Ve variantě „Bez smlouvy“ ukázal, že ani po
vynechání těchto polí nelze určit daň. Oba stavy zůstaly zachované. Kontrola `pending` ověřuje
otazníky a `--ready` přehraje varianty bez nich. Samostatná kontrola nové varianty potvrzuje
zápočet 12 500 Kč a daň 113 350 Kč.

Výhrada se týká výkladu společné chybové zprávy. Agent z ní vyvodil, že po doplnění smlouvy
model přestal vyžadovat přímé náklady držby. [Kontrola](../../../../../model/CzTax/Linked/Payments.lean)
vyžaduje jejich zadání u osvobozeného příjmu. Uživatel od začátku uváděl neosvobozený podíl.
Chybějící smlouva sama stačila k tomu, aby model původní výsledek neurčil.
