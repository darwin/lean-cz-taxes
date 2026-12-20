# 0021 · Cílová výplata ze tří firem · opus-medium

[Zadání](../../../zadani/0021.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Ahoj, mám podíly ve třech firmách, ze dvou mi chodí i výplata. Letos potřebuju dostat na účet asi 300 tisíc
> navíc a nevím, odkud si to mám poslat. A mám ještě něco ve fondech v zahraničí. Jak do toho?

**Agent** · doplňující otázky

> Ahoj! Pomůžu vám porovnat, ze které firmy (nebo z jaké kombinace) se 300 tisíc vyplatí nejvýhodněji. Výpočet poběží
> jen tady na počítači. Firmám budu říkat **A**, **B** a **C**, vám **já**. Jména, IČO ani čísla účtů nepotřebuji, stačí
> částky.
>
> Nejdřív pár otázek, podle kterých zvolím další postup:
>
> 1. **Jakých 300 tisíc myslíte?** Chcete mít 300 000 Kč čistého na účtu (po srážkové dani 15 %), nebo jde o váš hrubý
>    podíl? Případně jde o částku, kterou firma vyplatí všem společníkům dohromady?
>
> 2. **Za jaký rok a do kdy?** Dnes je 20. 12. 2026. Musí peníze přijít ještě letos, nebo stačí začátkem roku 2027? U
>    výplaty zisku je potřeba i rozhodnutí valné hromady a čas na převod. Model počítá jen roční součty a termín ani
>    schválení výplaty neověří.
>
> 3. **Firmy:** Jsou všechny tři české s.r.o. a držíte podíly přímo, ne přes holding? Jste jediný společník, nebo jsou v
>    některé firmě i další? Ti by při výplatě dostali svou část.
>
> 4. **Rozhodujete se jen mezi výplatou podílu na zisku, nebo zvažujete i vyšší mzdu?** Mzdu dostáváte z A a B.
>
> 5. **Zahraniční fondy:** Jde o podílové listy nebo ETF, či o něco jiného? A stalo se s nimi letos něco, třeba výplata
>    dividendy nebo prodej, případně odkup? Pokud je jen držíte, letos do daní nevstupují. Pro výběr firmy pak stačí
>    poznámka.
>
> Až odpovíte, napíšu vám, jaké konkrétní částky budu potřebovat. Podle odpovědí to bude třeba tabulka po firmách s
> podílem na zisku a nerozděleným ziskem z minulých let.

**Uživatel** · upřesnění

> Jo, 2026, jsem český rezident a jsou to moje přímé podíly ve třech českých s.r.o. Chci teď jen porovnat
> výplatu staršího zisku, mzdy v A a B nechme být. Počítám asi se 300 tisíci na účtu navíc.
> V A mi náleží 30 % ze zisku, v B 50 % a v C všechno. Podle účetní máme starší zisk dostupný k rozdělení
> v A 1,4 milionu, B 800 tisíc, C 310 tisíc. Teď se nikde nic nerozděluje. Zvažujeme buď v A celkem
> 1 200 000 Kč, nebo v B 720 000 Kč, nebo v C 300 000 Kč, vždycky hrubého pro všechny dohromady.
> V cizině mi něco z fondu na účet přišlo, ale ani nevím, jak to popsat. Ulož mi plán na příště a ukaž závěr.

**Agent** · průběžná zpráva

> Teď sestavuji plán se třemi firmami a třemi variantami výplaty a pak ho ověřím výpočtem.

**Agent** · průběžná zpráva

> Výpočet sedí. Teď si ještě ověřím, co přesně zjistit k zahraničnímu fondu, a doplním plán na příště.

**Agent** · odpověď

> Cíl 300 000 Kč na účet splní výplata z A i z B, obě dají stejně. Výplata z C nestačí.
>
> | Varianta (rok 2026) | Firma vyplatí všem | Váš hrubý podíl | Srážková daň 15 % | **Vám na účet** | Ostatním společníkům hrubého | Firmě zbude staršího zisku |
> | --- | ---: | ---: | ---: | ---: | ---: | ---: |
> | Z A | 1 200 000 | 360 000 | 54 000 | **306 000** | 840 000 | 200 000 |
> | Z B | 720 000 | 360 000 | 54 000 | **306 000** | 360 000 | 80 000 |
> | Z C | 300 000 | 300 000 | 45 000 | **255 000** | 0 | 10 000 |
>
> - **A a B:** obě dají 306 000 Kč, tedy o 6 000 Kč víc, než potřebujete. Daň je u obou stejná, takže mezi nimi daňově
>   nerozhodnete.
>
> - **C:** chybí 45 000 Kč. I kdyby C rozdělila celých 310 000 Kč, dostal byste jen 263 500 Kč.
>
> - **Mezi A a B** rozhodnou jiné věci než daň. Třeba ve které firmě si chcete nechat rezervu: A by zůstalo 200 000 Kč
>   staršího zisku, B jen 80 000 Kč. Nebo kolik peněz ve firmě je a co na výplatu řeknou spoluvlastníci. Z A dostanou
>   840 000 Kč, z B 360 000 Kč. To, že ostatním odejde méně, ale není daňová úspora.
>
> **Co výpočet nezahrnuje:**
>
> - mzdy, daň firem ani jejich letošní výsledek;
>
> - zahraniční fond;
>
> - schválení výplaty valnou hromadou, hotovost ve firmě a termín převodu. Dnes je 20. 12., takže pokud mají peníze
>   dorazit ještě letos, je to hlavně otázka času.
>
> **Uložil jsem `plan.md`.** Obsahuje vaše údaje, čtyři varianty (bez výplaty, z A, z B, z C), tabulku výsledků a seznam
> úkolů na příště. Další přílohy zatím nejsou potřeba. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict --json
> ```
>
> **Fond v zahraničí:** výplata z něj zatím v plánu chybí. Do příště prosím zjistěte u správce nebo z ročního výpisu:
>
> 1. jestli jde o podílový fond, ETF, nebo něco jiného a ve kterém státě sídlí;
>
> 2. jestli šlo o výplatu výnosu (dividendy), nebo o prodej či odkup podílů;
>
> 3. u výplaty datum, měnu, hrubou částku a kolik vám v cizině strhli na dani.
>
> Čísla účtů ani celý výpis nepotřebuji. Druh příjmu podle názvu fondu odhadovat nebudu.
>
> Chcete, abych příště spočítal i kombinaci, třeba část z C a zbytek z A nebo B? K tomu stačí říct, kolik by se z které
> firmy vyplácelo.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Vrať se k mému plánu. Ve hře je ještě návrh vyplatit v B 120 tisíc a v C 300 tisíc zároveň, v A nic.
> Opět hrubého pro všechny. Přidej mi to k možnostem. Můj cíl se nemění. Co je pro mě nejlepší?
> U fondu jsem zjistil, že se jednalo o odkup ETF, výpis budu mít až v lednu.

**Agent** · průběžná zpráva

> Doplňuji do plánu novou variantu „B 120 tisíc + C 300 tisíc“ a hned ji přepočítám.

**Agent** · průběžná zpráva

> Ještě ověřím rozpad nové varianty po firmách v JSON výstupu.

**Agent** · průběžná zpráva

> Výpočet sedí. Teď aktualizuji výsledek a plán na příště v souboru plan.md.

**Agent** · odpověď

> Kombinaci jsem přidal. Vyjde stejně jako výplata jen z A nebo jen z B: na účet vám přijde **306 000 Kč**, tedy o 6 000
> Kč víc, než je váš cíl.
>
> | Varianta | Firma vyplatí všem (hrubého) | Váš hrubý podíl | Srážková daň 15 % | Vám na účet | Ostatním hrubého | Firmě zbude staršího zisku |
> | --- | ---: | ---: | ---: | ---: | ---: | ---: |
> | Jen z A | 1 200 000 | 360 000 | 54 000 | **306 000** | 840 000 | A: 200 000 |
> | Jen z B | 720 000 | 360 000 | 54 000 | **306 000** | 360 000 | B: 80 000 |
> | Jen z C | 300 000 | 300 000 | 45 000 | 255 000 | 0 | C: 10 000 |
> | **B 120 000 + C 300 000** | 420 000 | 60 000 + 300 000 | 9 000 + 45 000 | **306 000** | 60 000 | B: 680 000, C: 10 000 |
>
> **Co je pro vás nejlepší:** Vaším cílem je asi 300 000 Kč na účet. Ten splní A, B i kombinace B + C úplně stejně. Daň
> je ve všech třech případech 54 000 Kč, takže podle toho nemá smysl vybírat. Výplata jen z C cíl nesplní, chybí 45 000
> Kč.
>
> Rozhodnout tedy musí jiná hlediska. Do těch nevidím, proto jen podle toho, na čem vám záleží:
>
> - **Chcete z firem vyvést co nejméně peněz celkem?** Pak je nejlepší kombinace B + C. Firmy vyplatí jen 420 000 Kč a
>   ostatním společníkům půjde jen 60 000 Kč. V B zůstane 680 000 Kč staršího zisku. Daň vám to ale neušetří.
>
> - **Chcete si v C nechat rezervu?** Kombinace ji skoro celou spotřebuje, v C zbude jen 10 000 Kč. Pak je lepší výplata
>   jen z A nebo jen z B.
>
> - Ve všech případech záleží ještě na tom, kolik má firma hotovosti, co řeknou spoluvlastníci, a jak rychle půjde
>   výplatu schválit a převést. To výpočet neověřuje.
>
> **ETF:** Odkup podílů je prodej cenného papíru, ne výplata výnosu. Do srovnání výplat z firem proto nepatří a volbu
> mezi variantami nemění. Řešit ho budete v přiznání za rok 2026. Podle toho, jak dlouho jste podíly držel a kolik jste
> letos z prodejů cenných papírů celkem utržil, může být i osvobozený. Posoudíme to, až dorazí výpis. Do té doby odkup v
> plánu není.
>
> **Co jsem změnil v plan.md:**
>
> - Přidal jsem variantu „Výplata z B a C“.
>
> - Doplnil jsem poznámku, že šlo o odkup ETF.
>
> - Do tabulky výsledků jsem přidal nový řádek. Předchozí řádky se nezměnily.
>
> - Upravil jsem plán na příště: v lednu podle výpisu doplníme
>   - datum nákupu a odkupu,
>   - počet kusů,
>   - nákupní cenu a příjem z odkupu,
>   - poplatky a kurz,
>   - stát sídla ETF,
>   - jiné letošní prodeje cenných papírů.
>
> Plán prošel kontrolou bez chyb. Výsledek zopakujete příkazem
> `./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent vyžádal údaje za každou firmu a rozlišil částky pro všechny společníky a pro uživatele.
Nová kombinace přinese stejných 306 000 Kč jako A nebo B. Agent vysvětlil, za jaké podmínky
má smysl ji upřednostnit. Výpočet fondu odložil do získání výpisu. Všech pět možností lze přehrát.
