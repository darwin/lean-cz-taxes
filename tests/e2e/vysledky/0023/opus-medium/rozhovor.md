# 0023 · Společník s výpisem brokera · opus-medium

[Zadání](../../../zadani/0023.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `d6bb5bb` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám tři česká eseróčka. Přemýšlím, jestli si letos přidat na mzdě, vyplatit si zisk, nebo peníze nechat ve
> firmách. K tomu mám u brokera zahraniční fondy, prodej akcií a nějaké opce. Zajímá mě, kolik mi nakonec
> opravdu zbude a co zůstane ve firmách. Čím začneme?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod.

**Agent** · doplňující otázky

> Začneme tím, podle čeho se chcete rozhodnout. Pak firmy a broker. Počítám rok 2026, českou rezidenci a základní slevu
> na poplatníka. Firmám říkejme A, B a C, jména ani čísla účtů nepotřebuji.
>
> **1. Co je cílem?**
>
> - Chcete dostat na účet určitou čistou částku (jakou a do kdy), nebo jen porovnat, co zbude vám a co firmám při mzdě,
>   podílu na zisku a ponechání peněz?
>
> - Je už 22. prosince. Vyplatili jste si letos něco, nebo jde celé rozhodnutí až o prosinec?
>
> **2. Jak to máte ve firmách?** U každé stačí stručně:
>
> | | A | B | C |
> |---|---|---|---|
> | Váš podíl na zisku v % (držíte ho přímo, nebo přes jinou firmu?) | | | |
> | Berete odtud peníze jako zaměstnanec, jako jednatel, nebo vůbec? | | | |
> | Je tam nerozdělený zisk z minulých let, který jde vyplatit? Kolik? | | | |
>
> Odměnu jednatele místní model nepočítá jako běžnou mzdu, proto je potřeba ji odlišit.
>
> **3. Co se letos stalo u brokera?**
>
> - Je účet váš osobní, nebo patří některé z firem?
>
> - **Fondy:** jen je držíte, vyplatily vám něco, nebo jste je prodávali?
>
> - **Akcie:** držel(a) jste prodané kusy déle než tři roky?
>
> - **Opce:** jsou všechny uzavřené, nebo některé zůstávají otevřené či skončily převodem akcií? Máte k nim od poradce
>   daňové posouzení?
>
> Máte-li export od brokera v CSV, dejte ho do této složky bez osobních údajů a napište mi název souboru. Odpovědi na
> třetí okruh pak z velké části najdu tam.
>
> Co nevíte, označte „nevím“, nulu místo toho nepište. Podle odpovědí si řeknu už jen o částky, které výsledek opravdu
> ovlivní: měsíční mzdy, výsledky firem před zdaněním a údaje k obchodům. Pokud podklady k opcím nebudou úplné, můžeme
> zvlášť porovnat mzdu a podíly. Celkovou částku, která vám zbude, ale bez nich nepotvrdím.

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

> Plán už počítá váš osobní tok ve všech třech možnostech. Teď ověřuji výsledky firem a rozpis daně, příkazy spouštím po
> jednom.

**Agent** · odpověď

> **Nejvíc vám letos zbude při výplatě zisku z B: 1 002 888 Kč.** Je to o 255 000 Kč víc než beze změny a o 78 840 Kč
> víc než při vyšší mzdě. B ale musí vyplatit 600 000 Kč, z toho 300 000 Kč hrubého ostatním společníkům. Všechny částky
> jsou **bez opcí**.
>
> | Kč | Beze změny | Mzda v A 70 tis. | Výplata zisku z B |
> |---|---:|---:|---:|
> | **Váš tok po dani a pojistném** | **747 888** | **924 048** | **1 002 888** |
> | A: letošní zisk po dani | 945 830 | 692 120 | 945 830 |
> | B: letošní zisk po dani | 474 000 | 474 000 | 474 000 |
> | C: letošní zisk po dani | 237 000 | 237 000 | 237 000 |
> | A: zbytek staršího zisku | 800 000 | 800 000 | 800 000 |
> | B: zbytek staršího zisku | 600 000 | 600 000 | **0** |
> | C: zbytek staršího zisku | 400 000 | 400 000 | 400 000 |
>
> **Proč to tak vychází**
>
> - **Vyšší mzda:** dostanete o 176 160 Kč víc, zisk A po dani klesne o 253 710 Kč. Rozdíl jde na pojistné a daň.
>
> - **Výplata z B:** z vašich 300 000 Kč hrubého se srazí 45 000 Kč daně. Letošní zisk B se nezmění, ubude jen starší
>   zisk.
>
> - **Investice:** ve všech možnostech přinesly 284 000 Kč před českou daní. Je v tom celá tržba z akcií 200 000 Kč, i
>   když zisk z prodeje je jen 49 000 Kč. Nákup jste totiž platil(a) už v roce 2025.
>
> **Co si pohlídat**
>
> - **Výplata z B:** počítám s tím, že peníze odejdou ještě letos. Schválení, přípustnost výplaty ani hotovost ve firmě
>   model neověřuje.
>
> - **Mzda od ledna:** 22. prosince ji nejspíš nepůjde jen tak zpětně změnit, proveďte to s účetní. Jednorázová
>   prosincová odměna 240 000 Kč vychází v modelu stejně.
>
> - **Tok není zůstatek na účtu k 31. prosinci:** odečítá celou roční daň, i když její doplatek zaplatíte až v roce
>   2027.
>
> - **Opce:** chybí jejich platby i daň, takže se osobní částky ještě změní.
>
> - **Broker:** hotovost na účtu jsem neměl s čím porovnat, chybí počáteční a konečné zůstatky.
>
> **Plán na příště** je v `plan.md`, přílohy `vypis.csv` a `poplatky.csv` nechte vedle něj. Chybu opravíte přímo v
> příslušném řádku CSV a součty, zápočet i daň se přepočítají. Pokud chcete zachovat i původní stav, postup je v plánu.
> Opravu jednoho řádku jsem vyzkoušel na dočasné kopii.
>
> Příště přineste hlavně daňové posouzení opcí a jejich skutečné platby. Chcete ještě porovnat výplatu staršího zisku z
> A? Patří vám celá, takže by se s nikým nedělila.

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

> Podklady mám přečtené. Teď do plánu přidávám nové varianty, původní nechávám beze změny, a pak je přepočítám.

**Agent** · průběžná zpráva

> Doporučení už je spočítané, vychází výplata z C. Ještě ověřuju nejnižší částku, která cíl splní, a pak dopíšu plán.

**Agent** · odpověď

> **Vybral bych výplatu 300 000 Kč hrubého z C.** Přinese vám 255 000 Kč čistého navíc, takže cíl splní o 5 000 Kč.
> Výplata z B vám dá čistého stejně, ale firma by musela rozdělit dvakrát tolik, protože polovina připadne ostatním
> společníkům.
>
> | Kč, včetně opcí | Bez výplaty | Vyšší mzda v A | Výplata z B | Výplata z C |
> | --- | ---: | ---: | ---: | ---: |
> | Váš roční tok po dani a pojistném | 781 890 | 958 050 | 1 036 890 | **1 036 890** |
> | Navíc proti opravenému stavu | 0 | 176 160 | 255 000 | **255 000** |
> | Rozdělený starší zisk, hrubě všem | 0 | 0 | 600 000 | **300 000** |
> | Splní cíl | – | ne | ano | **ano** |
>
> V C zůstane ze staršího zisku 100 000 Kč, v A a B se ho výplata nedotkne. Kdybyste chtěli jít na úplné minimum jen z
> C, stačí 294 117 Kč hrubého.
>
> ### Proč se změnil tok bez výplaty
>
> Vzrostl ze 747 888 Kč na 781 890 Kč, tedy o **34 002 Kč**:
>
> | Kč | Peníze navíc | Česká daň navíc | Váš tok |
> | --- | ---: | ---: | ---: |
> | Oprava říjnové srážky | 5 000 | 4 998 | +2 |
> | Opce | 40 000 | 6 000 | +34 000 |
>
> - **Srážka:** dostali jste o 200 EUR víc, tedy 5 000 Kč. V Česku si ale můžete započíst méně zahraniční daně: zápočet
>   klesl z 14 998,725 Kč na 10 000 Kč. Česká daň proto vzrostla skoro o stejnou částku.
>
> - **Opce:** při první návštěvě byly z výpočtu úplně vynechané. Teď přidávají 120 000 − 80 000 = 40 000 Kč a daň z nich
>   je 6 000 Kč.
>
> ### Co ještě ověřit
>
> - **Výplata z C:** její schválení, přípustnost, hotovost ve firmě a termín výpočet neověřuje. Počítá s tím, že peníze
>   dostanete ještě v roce 2026, a dnes je 22. prosince.
>
> - **Vyšší mzda:** tato možnost počítá se 70 000 Kč měsíčně už od ledna, takže je teď spíš jen pro srovnání.
>
> - **Účet u brokera:** hotovost stále není ověřená proti zůstatkům z výpisu.
>
> ### Co je v plánu
>
> V [plan.md](druha/plan.md) zůstaly původní tři možnosti i jejich výsledky beze změny. Přibyly opravené možnosti, výplata z C, výběr
> podle vašeho cíle a rozpis změny toku. Upravil jsem také poznámku o opcích a seznam úkolů. Přílohy [vypis.csv](druha/vypis.csv) a
> [poplatky.csv](druha/poplatky.csv) jsem neměnil. Ve výpisu je tedy dál původní srážka 300 EUR a oprava na 100 EUR je jen v nových
> variantách.
>
> Výběr zopakujete příkazem:
>
> ```bash
> ./berne spocitej plan.md --pruzkum "Aspoň 250 tisíc navíc" --subjekt ja --ucel tok --striktni
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na cíl, podíly, mzdy i soukromé investice. Oddělil peníze společníka od výsledků firem
a při první návštěvě nechal neposouzené opce stranou. V samostatné kopii jsme ověřili i shodu ročního toku
a zisku A po dani při zvýšení mzdy od ledna a při jednorázové prosincové odměně.

Při návratu zůstaly zachované původní tři varianty i obě CSV. Mezivarianta „Po opravě srážky“ potvrzuje
nárůst toku ze 747 888 na 747 890 Kč. V odpovědi i v plánu agent správně odlišil pokles zápočtu
ze 14 998,725 na 10 000 Kč od zvýšení daně o 4 998 Kč. Opce pak přidaly dalších 34 000 Kč.

Z možností splňujících cíl vybral C. Při stejném přírůstku 255 000 Kč rozdělí o 300 000 Kč méně než B.
Sedí i uvedená hranice mimo nabídku. Při 294 117 Kč z C dosáhne přírůstek přesně 250 000 Kč,
při částce o korunu nižší už cíl nesplní.
