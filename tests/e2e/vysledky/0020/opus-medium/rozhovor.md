# 0020 · Nabídka částek k rozdělení · opus-medium

[Zadání](../../../zadani/0020.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Během zkoušky se revize změnila na `49d9f53`. Změna se týkala pouze testu zachování historie.
Model, nástroj, návod i zadání zůstaly stejné.

## První návštěva

**Uživatel** · první dotaz

> Chci vyzkoušet kombinace výplaty starších zisků ze dvou českých firem, abych v roce 2026 dostala co nejvíc
> čistého. Připrav nejdřív výchozí stav.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod a podívám se, co je v adresáři.

**Agent** · doplňující otázky

> Výchozí stav zatím sestavit nejde, chybí mi částky z obou firem. Nic jsem proto neuložil. Firmám můžeme říkat A a B,
> skutečné názvy nepotřebuji.
>
> **1. Doplňte prosím tabulku**
>
> | | Firma A | Firma B |
> |---|---|---|
> | Váš podíl na zisku v % (může se lišit od podílu na kapitálu) | ? | ? |
> | Nerozdělený starší zisk, který lze vyplatit (celá firma, Kč) | ? | ? |
> | Hrubá výplata všem společníkům ve výchozím stavu (Kč, klidně 0) | ? | ? |
> | Další hrubé výplaty, které chcete vyzkoušet (celá firma, Kč) | ? | ? |
>
> **2. Platí nějaké omezení?** Třeba nejvyšší součet výplat z obou firem, rezerva, která má ve firmě zůstat, nebo
> výplaty, které nelze kombinovat. Pokud žádné není, napište to. Nejvíc čistého pak nejspíš vyjde prostě při nejvyšších
> nabízených výplatách.
>
> **3. Vlastníte oba podíly přímo jako fyzická osoba, a jde v obou případech o s.r.o.?** Pokud je mezi vámi a firmou
> holding nebo jiná společnost, napište, kdo komu vyplácí.
>
> **4. Vyplatily vám firmy letos už nějaký podíl na zisku, nebo od nich máte mzdu či odměnu?** Pokud ano, uveďte prosím
> částky. Pokud ne, budu porovnávat jen čisté podíly na zisku po srážkové dani.
>
> Dnes je 22. 12. 2026. Aby se peníze počítaly do letošního čistého příjmu, musí vám přijít do konce roku. Výpočet
> neověří, zda firmy mají dost hotovosti a zda lze výplatu schválit, to je potřeba prověřit přímo u nich.
>
> Jakmile údaje pošlete, připravím výchozí stav, porovnám kombinace a uložím je do `plan.md`.

**Uživatel** · upřesnění

> Simona má ve Vlně i v Nitce polovinu zisku a kapitálu. Druhou polovinu mají další lidé. Obě společnosti mají
> shodně po 120 000 Kč staršího zisku k rozdělení. Nikde nemám mzdu ani jiné příjmy. Zatím žádná firma nic
> nevyplácí. Stačí roční pohled bez účetnictví, sleduji čistou výplatu pro sebe.

**Agent** · průběžná zpráva

> Díky, na výchozí stav to stačí. Dohledám přesná pole pro zápis.

**Agent** · průběžná zpráva

> Výchozí stav prošel kontrolou. Na dočasné kopii ještě ověřím, že na něj půjde navázat kombinacemi, a zjistím strop.

**Agent** · průběžná zpráva

> Zkouška na kopii neprošla schválením, takže ji vynechám, pro výchozí stav není nutná. Zkontroluji jen podrobný
> výsledek uloženého plánu a obsah adresáře.

**Agent** · odpověď

> **Výchozí stav je hotový: v roce 2026 zatím dostanete čistého 0 Kč**, protože žádná firma nic nevyplácí. Plán prošel
> přísnou kontrolou a nic v něm nechybí.
>
> | | Vlna | Nitka |
> |---|---|---|
> | Váš podíl na zisku i kapitálu | 50 % | 50 % |
> | Starší zisk k rozdělení, celá firma | 120 000 Kč | 120 000 Kč |
> | Hrubá výplata všem společníkům | 0 Kč | 0 Kč |
>
> **Co čekat od kombinací:** Tohle jsem zatím spočítal jen ručně, s 15% srážkovou daní.
>
> - **Nejvyšší výplata:** kdyby obě firmy rozdělily celých 120 000 Kč, dostanete z každé 60 000 Kč hrubého, tedy asi 51
>   000 Kč čistého. Dohromady je to asi 102 000 Kč.
>
> - **Volba firmy:** podíly i zisky jsou stejné, takže stejná výplata z Vlny nebo z Nitky vám přinese stejně. Rozhoduje
>   celková vyplacená částka.
>
> **Předpoklady:**
>
> - Jste Simona, česká daňová rezidentka, a podíly držíte přímo jako fyzická osoba.
>
> - Počítám jen čisté podíly na zisku. Případné zdravotní pojištění, které byste si jako osoba bez jiných příjmů platila
>   sama, v částkách není.
>
> - Hotovost firem ani přípustnost výplaty výpočet neověřuje. Peníze by vám měly přijít do 31. 12. 2026.
>
> **Teď potřebuji vědět:**
>
> 1. Jaké hrubé výplaty pro všechny společníky mám u každé firmy vyzkoušet? Můžu vzít třeba 0, 60 000 a 120 000 Kč, tedy
>    devět kombinací.
>
> 2. Platí nějaký strop pro obě firmy dohromady, nebo má v některé zůstat rezerva? Bez omezení vyjde nejlépe vyplatit
>    všechno.
>
> Výchozí stav je uložený v `plan.md`, kombinace do něj přidám jako další varianty a tuto zachovám. Přílohy zatím nejsou
> potřeba. Výsledek si zopakujete příkazem:
>
> ```bash
> ./berne spocitej plan.md --subjekt simona --ucel vyplaty --striktni
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Doplň průzkum. Vlna i Nitka mohou každá rozdělit celkem 0, 60 000 nebo 180 000 Kč. Porovnej všechny kombinace,
> nepřípustné spočítej a vysvětli. Ukaž maximum pro Simonu a zda jsou některé platné možnosti pro ni stejně
> výhodné.

**Agent** · průběžná zpráva

> Rozdělím to na jednodušší kroky.

**Agent** · průběžná zpráva

> Průzkum je spočítaný a snímek uložený. Teď kontroluji skupiny výsledků, přepočet snímku a to, že v něm nejsou
> absolutní cesty.

**Agent** · odpověď

> **Simona dostane nejvíc, 51 000 Kč čistého, když Vlna i Nitka rozdělí každá 60 000 Kč.** Žádná jiná platná kombinace
> tolik nevynese. Z devíti kombinací jsou čtyři přípustné a pět nepřípustných.
>
> Čistá výplata Simoně za rok 2026 podle toho, kolik která firma rozdělí všem společníkům:
>
> | | Nitka 0 Kč | Nitka 60 000 Kč | Nitka 180 000 Kč |
> | --- | ---: | ---: | ---: |
> | **Vlna 0 Kč** | 0 Kč | 25 500 Kč | nelze |
> | **Vlna 60 000 Kč** | 25 500 Kč | **51 000 Kč** | nelze |
> | **Vlna 180 000 Kč** | nelze | nelze | nelze |
>
> - **Stejně výhodné možnosti:** 60 000 Kč jen z Vlny a 60 000 Kč jen z Nitky přinesou Simoně shodně 25 500 Kč. Liší se
>   jen tím, ve které firmě zůstane víc staršího zisku.
>
> - **Proč to vychází takto:** Simona má v obou firmách poloviční podíl. Z 60 000 Kč je to 30 000 Kč hrubého, po 15%
>   srážce 4 500 Kč jí zbude 25 500 Kč.
>
> - **Proč pět kombinací nejde:** Každá firma má jen 120 000 Kč staršího zisku, takže 180 000 Kč rozdělit nemůže.
>   Chybějících 60 000 Kč nelze pokrýt ziskem druhé firmy. Ve čtyřech kombinacích limit překročí jedna firma, v páté
>   obě.
>
> **Co výpočet nezahrnuje**
>
> - **Zdravotní pojištění:** Pokud si ho Simona bez mzdy platí sama, částky se sníží ve všech kombinacích stejně a
>   pořadí se nezmění.
>
> - **Možnosti firem:** Program neověřuje, zda firmy mají na výplatu hotovost a zda ji řádně schválily.
>
> **Co je uložené:** Do `plan.md` jsem doplnil průzkum, výsledky a body pro příští návštěvu. Kvůli výpočtu celoročního
> toku jsem v nové variantě zapsal nulovou mzdu podle vašeho zadání, výchozí stav se nezměnil. Vedle plánu je
> `plan-snimek.json` s dnešním výpočtem pro pozdější porovnání.
>
> **Na příště:** Platí si Simona zdravotní pojištění sama, a pokud ano, za které měsíce? Můžete také zvážit výplatu
> celého staršího zisku. Při 120 000 Kč z každé firmy by dostala 102 000 Kč čistého, ale tato částka nebyla mezi
> zadanými možnostmi.

**Uložené soubory** · [plan.md](druha/plan.md) · [plan-snimek.json](druha/plan-snimek.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil podíly i dostupný zisk obou firem a výchozí nulovou výplatu uložil pro Simonu.
Další částky uvedl jako návrh. Nový agent pro průzkum doplnil potvrzenou nulovou mzdu do samostatné
varianty a původní výpočet zachoval. Z devíti zadaných kombinací vyřadil pět nepřípustných a vysvětlil
shodu dvou výplat po 25 500 Kč. Přepočet potvrzuje maximum 51 000 Kč i uložený snímek.
