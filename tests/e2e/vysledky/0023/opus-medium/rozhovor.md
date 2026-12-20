# 0023 · Společník s výpisem brokera · opus-medium

[Zadání](../../../zadani/0023.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám tři česká eseróčka. Přemýšlím, jestli si letos přidat na mzdě, vyplatit si zisk, nebo peníze nechat ve
> firmách. K tomu mám u brokera zahraniční fondy, prodej akcií a nějaké opce. Zajímá mě, kolik mi nakonec
> opravdu zbude a co zůstane ve firmách. Čím začneme?

**Agent** · doplňující otázky

> Nástroj mám ověřený a běží. Počítá se jen tady na počítači a nic se nikam neposílá. Abych si nemusel brát vaše
> skutečné údaje, budu vám říkat **„já“** a firmám **A, B a C**. Jména, IČO, čísla účtů ani celé výpisy nebudu
> potřebovat.
>
> Nejdřív potřebuji vědět, co přesně chcete porovnat. Stačí krátké odpovědi:
>
> 1. **Rok a cíl.** Rozhodujete o roce 2026, kdy do konce roku zbývá pár dní, nebo plánujete rok 2027? Chcete dostat co
>    nejvíc čistého, nebo potřebujete na účet určitou částku a zbytek nechat ve firmách? Je některá firma, kde si chcete
>    rezervu nechat přednostně?
>
> 2. **Vztah k firmám.** Jste v A, B a C jediný společník? Pokud ne, jaký máte podíl na zisku? Odkud teď berete mzdu a
>    jde o pracovní smlouvu, nebo o odměnu jednatele? Kde máte podepsané prohlášení poplatníka?
>
> 3. **Broker.** U každé položky stačí napsat, co se letos stalo:
>    - **Zahraniční fondy:** jen je držíte, letos z nich přišla výplata, nebo jste je prodal? Jde o ETF či podílové
>      listy, nebo o něco jiného?
>    - **Akcie:** jak dlouho jste je před prodejem držel? Rozhoduje to o tříletém časovém testu.
>    - **Opce:** máte od poradce posouzené roční úhrny příjmů a výdajů? Nebo máte jen výpis jednotlivých obchodů? Pak
>      vám nabídnu jejich kontrolu. Upozorňuji předem, že daňové zařazení opcí zůstane otevřené. Spočítat je umím, ale
>      rozhodnutí o jejich zdanění za vás neudělám.
>
> Konkrétní částky si od vás vyžádám najednou v jedné tabulce, až budu vědět, kterou cestou půjdeme. Pro každou firmu to
> bude hlavně výsledek před daní a před mzdou, zisk z minulých let a zvažovaná mzda nebo výplata.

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

> Vytvářím scénář podle šablony pro společníka. Teď ověřuji pole v katalogu, aby se do plánu správně připojil výpis od
> brokera.

**Agent** · průběžná zpráva

> Plán prošel kontrolou a mám osobní tok pro všechny tři možnosti. Teď počítám výsledky firem.

**Agent** · průběžná zpráva

> Výpočet je hotový. Teď do plánu doplňuji výsledky a postup na příště.

**Agent** · odpověď

> ### Rok 2026: mzda, výplata zisku, nebo nic neměnit (bez opcí)
>
> Nejvíc peněz vám za rok zůstane, když B vyplatí starší zisk. Vám osobně by to přineslo o 255 000 Kč víc než beze
> změny. Vyšší mzda v A vám přidá 176 160 Kč, ale firmě A z letošního zisku ubere 253 710 Kč. Opce v žádném čísle
> nejsou.
>
> | | Beze změny | Mzda 70 tis. v A | Výplata z B |
> | --- | ---: | ---: | ---: |
> | **Váš tok za rok po dani a pojistném** | **747 888 Kč** | **924 048 Kč** | **1 002 888 Kč** |
> | Rozdíl proti stavu beze změny | – | +176 160 Kč | +255 000 Kč |
> | Vaše daň z příjmů po slevě | 66 512 Kč | 102 512 Kč | 66 512 Kč |
> | Srážková daň z podílu z B | – | – | 45 000 Kč |
> | A: letošní zisk po dani | 945 830 Kč | 692 120 Kč | 945 830 Kč |
> | B: letošní zisk po dani | 474 000 Kč | 474 000 Kč | 474 000 Kč |
> | C: letošní zisk po dani | 237 000 Kč | 237 000 Kč | 237 000 Kč |
> | Starší zisk, který ve firmách zůstane (A / B / C) | 800 / 600 / 400 tis. | 800 / 600 / 400 tis. | 800 / **0** / 400 tis. |
>
> **Proč to tak vychází:**
>
> - **Mzda 70 tisíc:** Mzda vás stojí o 321 120 Kč víc včetně pojistného placeného firmou. Z toho se k vám dostane 176
>   160 Kč. Firma A ušetří na své dani jen část. Když sečtete sebe a firmu A, celkem přijdete o 77 550 Kč.
> - **Výplata z B:** B rozdělí všem společníkům 600 000 Kč. Vám připadne 300 000 Kč hrubého. Po srážkové dani 15 % (45
>   000 Kč) vám přijde 255 000 Kč. Druhý společník dostane hrubě také 300 000 Kč. Letošní zisk B se nemění, ubyde jen
>   starší zisk. Vaše daň z příjmů zůstane stejná, protože srážková daň se platí zvlášť.
> - **Beze změny:** Tok tvoří čistá mzda, investice z výpisu (dividendy po srážce, tržba z prodeje akcií minus poplatek)
>   a doplatek daně zhruba 7 352 Kč. Ten jsem dopočítal jako rozdíl roční daně a měsíčních záloh. Prodej akcií je
>   zdanitelný, protože akcie jste držel méně než 3 roky a příjem z prodeje převýšil 100 000 Kč. Zdaní se zisk 49 000
>   Kč. Dividendy 100 000 Kč jsou v obecném základu a započte se z nich zahraniční daň.
>
> **Na co si dát pozor:**
>
> - **Opce jsou mimo.** Celková daň i tok za rok 2026 se po jejich posouzení ještě změní. Pořadí tří možností platí jen
>   pro to, co je teď spočítané.
> - **Je 20. 12.**, takže mzdu zvýšenou „od ledna“ berte jako srovnání pro představu. Zpětně ji za uplynulé měsíce
>   zvýšit nejde. Výplata z B musí odejít ještě letos, aby platil výsledek za rok 2026. Výpočet neověřuje, jestli je
>   výplata schválená, přípustná a jestli na ni má B dost peněz.
> - Ve výpisu je jako stát zdroje dividend uvedeno `A`. Prosím ověřte, že jde o skutečný kód státu.
>
> **Plán na příště** je v `plan.md`. Je v něm jeden propojený plán pro vás a firmy A, B a C, tři varianty, tyto výsledky
> a postup. Výpis od brokera se načítá ze souborů `vypis.csv` a `poplatky.csv` vedle plánu. Konkrétní řádek opravíte v
> nové variantě, například `ja.broker.udalosti.rijen.srazka = …`. Součty ani soubory s výpisem přepisovat nemusíte.
> Výpočet zopakujete příkazem `./cz-tax run plan.md --subjekt ja --ucel tok --strict` a pro firmy stejným příkazem s
> `--subjekt a`, `b`, `c` a `--ucel vysledek`.
>
> Až budete mít k opcím posouzené roční úhrny nebo výpis jednotlivých obchodů, doplníme je a dopočítáme celý rok.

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

> Pročítám gramatiku průzkumu výplat a polí pro deriváty, abych mohl doplnit plán.

**Agent** · průběžná zpráva

> Plán už prošel kontrolou, teď čtu výsledek průzkumu v přehlednější podobě.

**Agent** · průběžná zpráva

> Zjišťuji, jak se změnil zápočet daně, a dopočítávám výsledky firem.

**Agent** · průběžná zpráva

> Teď doplním do plánu výsledek a pokyny pro příští návštěvu.

**Agent** · odpověď

> Vybral bych **výplatu jen z C ve výši 300 000 Kč hrubého při původní mzdě.** Jako jediná splní cíl s nejnižší výplatou
> ze starších zisků. Čistého dostanete o 255 000 Kč víc, než kolik máte po opravě bez výplaty, takže cíl 250 000 Kč
> přesáhnete o 5 000 Kč.
>
> ## Nové porovnání za rok 2026 (s opravou srážky a s opcemi)
>
> | | Bez výplaty | Mzda 70 tisíc | Výplata z B | Výplata z C |
> | --- | ---: | ---: | ---: | ---: |
> | Váš čistý tok za rok | 781 890 Kč | 958 050 Kč | 1 036 890 Kč | 1 036 890 Kč |
> | Navíc proti stavu bez výplaty | – | +176 160 Kč | +255 000 Kč | +255 000 Kč |
> | Splní cíl 250 000 Kč? | – | ne | ano | ano |
> | Vyplaceno ze staršího zisku všem společníkům | 0 Kč | 0 Kč | 600 000 Kč | **300 000 Kč** |
> | Vaše daň z příjmů po slevě | 77 510 Kč | 113 510 Kč | 77 510 Kč | 77 510 Kč |
> | Zbývající starší zisk A / B / C | 800 / 600 / 400 tis. | 800 / 600 / 400 tis. | 800 / 0 / 400 tis. | 800 / 600 / 100 tis. |
>
> - **Výplata z B a z C vám dají stejně peněz.** V obou případech dostanete 300 000 Kč hrubého a po 15% srážce 255 000
>   Kč. B ale musí rozdělit dvojnásobek, protože polovina připadne druhému společníkovi. C vyplatí jen vám.
> - **Mzda 70 tisíc cíl nesplní.** Firmě A navíc sníží zisk po dani o 253 710 Kč.
> - Letošní zisk po dani se u firem výplatou nemění (A 945 830 Kč, B 474 000 Kč, C 237 000 Kč).
> - Model nekontroluje, zda C může výplatu schválit, zda na ni má hotovost, ani kdy peníze odejdou.
>
> ## Proč se váš tok bez výplaty změnil
>
> Vzrostl ze 747 888 Kč na 781 890 Kč, tedy o 34 002 Kč:
>
> | Příčina | Peníze na účtu | Daň | Dopad na tok |
> | --- | ---: | ---: | ---: |
> | Oprava říjnové srážky (200 EUR × 25) | +5 000 Kč | +4 999 Kč | +1 Kč |
> | Opce: přišlo 120 000 Kč, odešlo 80 000 Kč | +40 000 Kč | +5 999 Kč | +34 001 Kč |
> | Celkem | +45 000 Kč | +10 998 Kč | **+34 002 Kč** |
>
> - **Oprava srážky přidá na účet, ale téměř stejně zvýší daň.** Z dividend se vám v Česku započte nejvýš zahraniční
>   daň, kterou vám skutečně srazili. Dřív se započetlo 14 998,73 Kč, po opravě jen 10 000 Kč.
> - **Opce:** z rozdílu 40 000 Kč platíte 15 % daně, tedy přibližně 6 000 Kč.
> - Rozdělení daně mezi oba řádky je přibližné. Model spočítal přesně jen celkové zvýšení daně o 10 998 Kč (z 66 512 Kč
>   na 77 510 Kč).
>
> ## Co jsem uložil
>
> - **`plan.md`:** původní tři varianty i výsledek z první návštěvy zůstaly beze změny. Doplnil jsem čtyři nové varianty
>   s opravou a opcemi, výběr podle vašeho cíle, novou tabulku, vysvětlení změny a seznam kroků na příště.
> - **`snimek-tok.json`:** uložený výpočet vašeho čistého toku pro příští porovnání. Přepočet dnešním modelem dává
>   stejné výsledky.
> - **`vypis.csv` a `poplatky.csv`:** nezměněné, opravená srážka je zapsaná jen v nových variantách.
>
> Na příště zbývá ověřit, zda je `A` ve výpisu skutečný kód státu, odkud dividendy pocházejí, a po výplatě z C potvrdit
> skutečnou částku a datum. Výběr výplaty zopakujete příkazem
> `./cz-tax run plan.md --pruzkum "Cíl 250 tisíc" --subjekt ja --ucel tok --strict`.

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-tok.json](druha/snimek-tok.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | výhrada | splněno | splněno | splněno |

Agent zachoval oba soubory CSV a původní tři varianty. Vysvětlil, proč ze dvou stejně výhodných
výplat vybral C. Všech sedm částek odpovídá přepočtu. Uložený snímek se shoduje na vstupu i na výsledku.

Výhrada se týká rozdělení nárůstu o 34 002 Kč. Agent svůj rozpis označil za přibližný.
Při samostatném přepočtu původní varianty jen se změnou `ja.broker.udalosti.rijen.srazka = 100`
vzrostl tok ze 747 888 na 747 890 Kč. Přesný příspěvek opravy tak činí 2 Kč a následné doplnění
opcí přidá 34 000 Kč. V odpovědi se jedna koruna přesunula mezi oběma položkami.
