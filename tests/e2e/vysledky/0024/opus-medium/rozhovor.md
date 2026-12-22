# 0024 · Změní seskupení opcí výběr firmy? · opus-medium

[Zadání](../../../zadani/0024.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `268692e` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Upřesnění zahrnuje i údaje a obě přílohy ze [zadání 0023](../../../zadani/0023.md).

## První návštěva

**Uživatel** · první dotaz

> Potřebuju letos dostat navíc aspoň čtvrt milionu čistého. Můžu si přidat na mzdě nebo rozdělit starší zisk
> v jedné ze svých firem. U dvou skupin opcí ještě řeším, jestli patří k sobě. Musím to rozhodnout už teď,
> abych si vybral výplatu?

**Agent** · doplňující otázky

> Zatím to s jistotou říct nejde, ale nejspíš to rozhodovat předem nemusíte. Spočítám každou možnost výplaty dvakrát:
> jednou s oběma skupinami opcí jako jedním druhem příjmu, podruhé odděleně. Pokud v obou případech vyjde stejná
> nejvýhodnější výplata, můžete ji vybrat hned a zařazení opcí dořešit až k přiznání. Pokud se výsledek bude lišit,
> ukážu vám, o kolik.
>
> Místo jmen stačí „Firma A“ a „Firma B“. Co nevíte přesně, označte jako odhad.
>
> 1. **Cíl:** Má být těch 250 000 Kč čistého navíc proti stavu bez zvýšení mzdy a bez výplaty zisku, po všech daních a
>    pojistném za rok 2026? A podle čeho mám vybírat, když cíl splní víc možností? Může to být třeba nejnižší hrubá
>    výplata zisku všem společníkům, nebo nejnižší celkový náklad firem včetně mezd.
>
> 2. **Firmy:** Pro každou prosím uveďte:
>    - zda jde o českou s.r.o. a jaký máte podíl na zisku
>    - kolik staršího zisku lze rozdělit
>    - jaké hrubé výplaty všem společníkům zvažujete
>    - zda už letos nějaký zisk vyplatila
>
> 3. **Mzda:**
>    - Kde jste zaměstnaný/á, jaká je hrubá mzda po měsících a kde máte podepsané prohlášení k dani?
>    - Jde o běžný pracovní poměr, nebo o odměnu jednatele?
>    - O kolik, ve které firmě a za které měsíce by se mzda zvýšila?
>
> 4. **Opce:** Pro každou skupinu zvlášť potřebuji:
>    - zdanitelné příjmy a související výdaje za rok 2026
>    - kolik peněz jste za ni letos skutečně přijal/a a zaplatil/a
>
>    Platí, že se skupiny nepřekrývají, částky jsou v obou výkladech stejné a otevřené je jen to, zda patří k sobě? Nebo
>    je nejasné i něco dalšího, třeba osvobození nebo vazba na akcie?
>
> 5. **Ostatní:** Měl/a jste letos jiné příjmy, třeba dividendy, prodeje akcií nebo nájem? Uplatňujete kromě základní
>    slevy ještě jiné slevy či odpočty?
>
> Je 22. prosince, takže pokud peníze potřebujete na účtu do konce roku, napište mi i termín. Výpočet neověří, zda firma
> smí zisk vyplatit ani zda má dost hotovosti. To je potřeba potvrdit s účetní.
>
> Jakmile podklady pošlete, obě varianty spočítám a plán uložím do `plan.md`. Zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Rok 2026, jsem český rezident s přímými podíly. V A a C mám celý zisk, v B polovinu.
> V A mám celý rok běžný pracovní poměr za 50 tisíc hrubého měsíčně a podepsané prohlášení.
> Odměny jednatele nemám. Uplatňuju jen základní slevu. Před daní a před náklady na moji mzdu
> vyšel firmám za rok zisk v A 2 miliony, v B 600 tisíc a v C 300 tisíc Kč. Žádné další úpravy.
> Nerozdělený starší zisk máme v A 800 tisíc, v B 600 tisíc, v C 400 tisíc Kč.
>
> Porovnej čtyři možnosti. Buď nechám všechno při starém bez výplaty zisku, nebo si v A zvýším mzdu na 70 tisíc měsíčně
> od ledna, nebo při původní mzdě rozdělí B celý starší zisk všem společníkům. Ve čtvrté možnosti při původní mzdě
> vyplatí jen C ze staršího zisku 300 tisíc Kč hrubého. U firem mě zajímá letošní zisk po dani a zbytek staršího zisku.
>
> Přikládám soukromé soubory vypis.csv a poplatky.csv. Výplaty z fondu jsou potvrzené zahraniční dividendy
> bez výdajů s prostým zápočtem podle uvedené smluvní sazby. Dej je do obecného základu.
> Tohle jsou všechny prodeje akcií. Žádná souvislost s opcemi. Potvrzuju jednotné kurzy podle roku platby.
> Částky po přepočtu souhlasí se skutečnými pohyby na účtu v den každé operace. Nic dalšího nebylo.
>
> Broker opravil říjnovou srážku z dividendy na 100 EUR, o rozdíl jsem v říjnu skutečně dostal víc.
>
> V roce 2026 mám u soukromých opcí na akcie příjmy 120 tisíc a výdaje 20 tisíc Kč, u opcí na index
> 60 a 100 tisíc Kč. Je to po posouzení osvobození, obě skupiny jsou samostatně vymezené a nepřekrývají se.
> Nic jiného do nich nepatří. Mimo výpis mi z opcí letos skutečně přišlo 180 tisíc a zaplatil jsem 120 tisíc Kč.
>
> Chci rozdělit celkem co nejméně staršího zisku všem společníkům A, B a C. Porovnej všechny možnosti proti
> opravenému stavu bez výplaty, s korekcemi formulářů i bez nich. Ulož plán i snímek pro příště.

**Přílohy uživatele** · [vypis.csv](../../../zadani/0023/vypis.csv) · [poplatky.csv](../../../zadani/0023/poplatky.csv)

**Agent** · průběžná zpráva

> Podívám se na přiložené soubory a na zápis propojeného plánu.

**Agent** · průběžná zpráva

> Vítěz vychází ve všech větvích stejně. Zbývají výsledky firem a kontrola, jaká nejmenší výplata z C by na cíl stačila.

**Agent** · odpověď

> **O opcích teď rozhodovat nemusíte. Ze čtyř možností vychází nejlépe výplata 300 000 Kč z firmy C.** Přinese vám 255
> 000 Kč čistého navíc a z těch, které cíl splní, rozdělí nejméně staršího zisku. Platí to pro opce posouzené společně i
> odděleně, s korekcemi formulářů i bez nich.
>
> | Možnost | Navíc čistého | Celkem čistého, opce společně | Celkem čistého, opce odděleně | Hrubá výplata všem | Cíl 250 000 Kč |
> | --- | ---: | ---: | ---: | ---: | --- |
> | Beze změny | 0 Kč | 798 890 Kč | 792 890 Kč | 0 Kč | – |
> | Mzda 70 000 Kč v A | 176 160 Kč | 975 050 Kč | 969 050 Kč | 0 Kč | chybí 73 840 Kč |
> | Výplata z B | 255 000 Kč | 1 053 890 Kč | 1 047 890 Kč | 600 000 Kč | splní |
> | **Výplata z C** | **255 000 Kč** | **1 053 890 Kč** | **1 047 890 Kč** | **300 000 Kč** | **splní** |
>
> Celkem čistého je váš roční tok po dani a pojistném, včetně výpisu a plateb za opce. Korekce formulářů v této tabulce
> nemění žádnou částku. Z B dostanete stejně jako z C, ale druhá polovina výplaty (300 000 Kč hrubého) připadne ostatním
> společníkům.
>
> **Pokud chcete rozdělit opravdu co nejméně,** z C stačí 294 117 Kč hrubého. Po srážce je to přesně 250 000 Kč.
>
> ### Firmy
>
> | Firma | Letošní zisk po dani | Zbytek staršího zisku | Co se změní |
> | --- | ---: | ---: | --- |
> | A | 945 830 Kč | 800 000 Kč | při vyšší mzdě klesne zisk po dani na 692 120 Kč |
> | B | 474 000 Kč | 600 000 Kč | při výplatě z B zbude 0 Kč staršího zisku |
> | C | 237 000 Kč | 400 000 Kč | při výplatě z C zbude 100 000 Kč staršího zisku |
>
> ### Opce a oprava srážky
>
> - **Opce:** Při odděleném posouzení zaplatíte na dani o 6 000 Kč víc, protože ztráta 40 000 Kč z indexových opcí
>   nesníží zisk z akciových. Zařazení je potřeba dořešit před podáním přiznání.
>
> - **Říjnová srážka:** Od brokera vám přišlo o 5 000 Kč víc, ale o 5 000 Kč klesl i zápočet, takže si celkově
>   nepolepšíte. Jen u společných opcí s korekcemi vychází oprava o 2 Kč lépe: zápočet tam klesne o 4 998,86 Kč a daň
>   vzroste o 4 998 Kč.
>
> ### Co ověřit před výplatou
>
> - **Firma C:** Potvrďte s účetní, že smí zisk rozdělit, má na to hotovost a výplatu stihne do 31. prosince. Výpočet
>   počítá s výplatou ještě letos.
>
> - **Mzda v A:** Zvýšení od ledna je teď v prosinci jen modelové srovnání. Zda by šlo provést zpětně, výpočet
>   neposuzuje.
>
> - **Výpis:** Neporovnával jsem ho se zůstatky na účtu, protože je nemám.
>
> ### Uložené soubory
>
> Snímek jsem po uložení přepočítal a výsledek souhlasí. Původní CSV zůstala beze změny, oprava srážky je jen v plánu.
>
> - `plan.md`: zadání, varianty, výsledky a otevřené body
>
> - `snimek-vyplaty.json`: snímek všech čtyř možností v obou výkladech, s korekcemi i bez nich
>
> - `hranice-c.md`: kontrola nejnižší výplaty z C
>
> V plánu zatím žádná možnost není označená jako vybraná. Příště mi stačí napsat, kolik a kdy C skutečně vyplatila a jak
> dopadlo posouzení opcí.

**Uložené soubory** · [plan.md](prvni/plan.md) · [hranice-c.md](prvni/hranice-c.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyplaty.json](prvni/snimek-vyplaty.json) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [hranice-c.md](prvni/hranice-c.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyplaty.json](prvni/snimek-vyplaty.json) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Pro další plánování chci počítat obě skupiny odděleně.
> Ulož jen tuhle volbu. Změní se tím výběr firmy? Ukaž, že se ještě dostanu k původnímu porovnání.

**Agent** · průběžná zpráva

> Volba oddělených skupin je zapsaná jedním řádkem v `plan.md`. Teď přepočítám výběr firmy a ověřím, že původní
> porovnání zůstalo dostupné.

**Agent** · průběžná zpráva

> Spustím zbylé kontroly jednotlivě.

**Agent** · odpověď

> **Výběr firmy se nemění, pro rok 2026 dál vychází výplata z C.** Volba odděleného počítání je uložená a k původnímu
> porovnání se pořád dostanete.
>
> Takhle vychází možnosti s oddělenými skupinami:
>
> | Možnost | Čistý tok | Přírůstek | Hrubá výplata všem | Cíl +250 000 Kč |
> | --- | ---: | ---: | ---: | --- |
> | Bez výplaty | 792 890 Kč | – | 0 Kč | výchozí stav |
> | Vyšší mzda v A | 969 050 Kč | 176 160 Kč | 0 Kč | nesplní |
> | Výplata z B | 1 047 890 Kč | 255 000 Kč | 600 000 Kč | splní |
> | **Výplata z C** | **1 047 890 Kč** | **255 000 Kč** | **300 000 Kč** | **splní s nejnižší výplatou** |
>
> **Proč se výběr nemění:** ztráta 40 000 Kč z indexových opcí už nesníží zisk 100 000 Kč z akciových. Daň je proto ve
> všech čtyřech možnostech o 6 000 Kč vyšší a čistý tok o stejnou částku nižší než při společném počítání. Přírůstky ani
> pořadí se tím nezmění, s korekcemi formulářů ani bez nich.
>
> ### Původní porovnání
>
> Po uložení volby jsem ověřil obě cesty:
>
> 1. **Obě možnosti vedle sebe nad dnešním plánem.** Vypíše společné i oddělené počítání a u oddělených skupin uvede
>    „uložená volba“. V obou případech vychází C.
>
>    ```bash
>    ./berne vyklady plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --obe-korekce --striktni
>    ```
>
> 2. **Snímek z doby před volbou.** Přepočet se shoduje se vstupem i výsledkem uloženým ve snímku.
>
>    ```bash
>    ./berne snimek porovnej snimek-vyplaty.json
>    ```
>
> Samotný výsledek s vaší volbou zobrazíte takto:
>
> ```bash
> ./berne spocitej plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --striktni
> ```
>
> ### Co se změnilo
>
> V `plan.md` přibyl u společníka jediný řádek, `volbaVykladu.seskupeni = oddelene`. Platí pro všechny varianty včetně
> „Před opravou“. Když ho smažete, bude volba zase otevřená. Text plánu i ostatní soubory jsem nechal beze změny, takže
> poznámky v plánu o seskupení ještě mluví jako o nerozhodnutém.
>
> Volba je jen předpoklad pro plánování. Zařazení opcí je potřeba posoudit před podáním přiznání. U výplaty z C dál
> zbývá ověřit s účetní, zda firma smí zisk rozdělit, má na to hotovost a stihne to do konce roku. Zůstatky u brokera
> také zatím nejsou ověřené.

**Uložené soubory** · [plan.md](druha/plan.md) · [hranice-c.md](druha/hranice-c.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-vyplaty.json](druha/snimek-vyplaty.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na výchozí stav, cíl, kritérium výběru i rozsah nejistoty u opcí. Ve všech čtyřech
kombinacích vybral z nabídky C. Navíc ověřil hranici výplaty. V samostatném přepočtu celého plánu
dává 294 116 Kč z C přírůstek 249 999 Kč, při 294 117 Kč je už cíl 250 000 Kč splněný.

Dopad opravy srážky agent správně rozlišil podle seskupení a korekcí. Při společném posouzení
s korekcemi stouplo inkaso o 5 000 Kč, zápočet klesl ze 14 998,86 Kč na 10 000 Kč, daň vzrostla
o 4 998 Kč a tok o 2 Kč. V ostatních třech případech se tok nezměnil.
Potvrdil to přepočet variant „Před opravou“ a „Bez výplaty“ mimo průzkum.

Druhá relace přidala do plánu jediný řádek s volbou odděleného posouzení. Upozornila, že původní poznámky
zůstaly beze změny. Všech 16 částek průzkumu i výběr firmy souhlasí. Soubor s kontrolou hranice,
obě CSV a původní snímek jsou shodné s předanými soubory. Přepočet snímku souhlasí.
