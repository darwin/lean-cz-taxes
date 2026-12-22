# 0024 · Změní seskupení opcí výběr firmy? · opus-medium

[Zadání](../../../zadani/0024.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `d6bb5bb` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Upřesnění zahrnuje i údaje a obě přílohy ze [zadání 0023](../../../zadani/0023.md).

## První návštěva

**Uživatel** · první dotaz

> Potřebuju letos dostat navíc aspoň čtvrt milionu čistého. Můžu si přidat na mzdě nebo rozdělit starší zisk
> v jedné ze svých firem. U dvou skupin opcí ještě řeším, jestli patří k sobě. Musím to rozhodnout už teď,
> abych si vybral výplatu?

**Agent** · doplňující otázky

> Nejspíš ne. Spočítám výplaty pro obě možnosti, tedy když skupiny opcí patří k sobě i když ne. Pokud v obou vyjde
> stejná nejlepší výplata, můžeš ji vybrat hned a opce posoudit až k přiznání. Pokud se výsledek bude lišit, ukážu ti,
> na čem záleží. Zatím to ale potvrdit nemůžu, chybí mi podklady.
>
> Firmám můžeme říkat A a B, jména ani čísla účtů nepotřebuju. Nejdřív prosím upřesni:
>
> 1. **Cíl:** Má být těch 250 000 Kč navíc proti stavu bez mimořádné výplaty, a to po všech daních a pojistném za rok
>    2026? Musíš mít peníze na účtu do 31. prosince?
>
> 2. **Podle čeho vybírat:** Když cíl splní víc možností, chceš co nejnižší hrubou výplatu zisku všem společníkům
>    dohromady, co nejnižší celkový náklad firem včetně mezd, nebo něco jiného?
>
> 3. **Firmy:** Které přicházejí v úvahu? U každé napiš:
>    - zda jde o českou s.r.o. a držíš podíl přímo,
>    - jaký máš podíl na zisku,
>    - kolik staršího zisku lze rozdělit,
>    - jaké hrubé výplaty celkem pro všechny společníky zvažuješ.
>
> 4. **Mzda:** Ve které firmě by se zvýšila a o kolik hrubého? Jde o běžný pracovní poměr, nebo o odměnu jednatele?
>    Napiš i letošní hrubé mzdy po měsících ve všech firmách a kde máš podepsané prohlášení k dani.
>
> 5. **Opce:** Jaké jsou zdanitelné příjmy a výdaje za rok 2026 zvlášť u každé skupiny? Zbývá rozhodnout opravdu jen to,
>    jestli patří k sobě, nebo je nejisté i osvobození, vazba na akcie či jiné příjmy? Kolik jsi za opce letos skutečně
>    přijal/a a zaplatil/a?
>
> Pokud máš letos i jiné příjmy, třeba dividendy, prodeje akcií nebo podnikání, stačí je zatím vyjmenovat. Co ještě
> nevíš, označ jako „nevím“ a odhady jako odhad.
>
> Plán zatím neukládám, založím ho, až budu mít tyto údaje.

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

> Python v rouře není povolený, spustím tedy příkazy jednotlivě, jak doporučuje návod.

**Agent** · odpověď

> Plán i snímek jsou uložené a přepočtem ověřené, tady je výsledek.
>
> **O opcích teď rozhodovat nemusíš.** Ze čtyř možností vychází nejlépe výplata 300 000 Kč hrubého z C, ať opce patří k
> sobě, nebo ne, s korekcemi formulářů i bez nich. Dostaneš o 255 000 Kč čistého víc než v opraveném stavu bez výplaty.
>
> | Možnost | Čistého navíc | Rozděleno všem | Cíl 250 000 Kč |
> |---|---:|---:|---|
> | Beze změny | 0 Kč | 0 Kč | ne |
> | Mzda v A 70 000 Kč od ledna | 176 160 Kč | 0 Kč | ne, chybí 73 840 Kč |
> | Výplata z B | 255 000 Kč | 600 000 Kč | ano |
> | **Výplata z C** | **255 000 Kč** | **300 000 Kč** | **ano** |
>
> Z B dostaneš stejně, ale polovina výplaty (300 000 Kč hrubého) připadne ostatním. Z C by na cíl těsně stačilo i 294
> 117 Kč hrubého, to je přesně 250 000 Kč čistého.
>
> **Firmy**
>
> | Firma | Letošní zisk po dani | Zbytek staršího zisku |
> |---|---:|---:|
> | A | 945 830 Kč, při vyšší mzdě 692 120 Kč | 800 000 Kč |
> | B | 474 000 Kč | 600 000 Kč, po výplatě z B 0 Kč |
> | C | 237 000 Kč | 400 000 Kč, po výplatě z C 100 000 Kč |
>
> **Opce:** Bez výplaty ti za rok zbude 798 890 Kč, pokud patří k sobě, jinak 792 890 Kč. Rozdíl 6 000 Kč je stejný ve
> všech čtyřech možnostech. Pro přiznání bude potřeba seskupení posoudit.
>
> **Oprava srážky:** Od brokera máš o 5 000 Kč víc, ale zápočet klesne z 15 000 na 10 000 Kč, takže daň o tolik vzroste
> a čistý příjem se nezmění. Jen u společného posouzení s korekcemi klesne zápočet o 4 998,86 Kč a daň vzroste o 4 998
> Kč, takže získáš 2 Kč.
>
> **Na co si dát pozor**
>
> - Výplata z C musí proběhnout ještě letos. Její schválení, přípustnost ani hotovost v C výpočet neověřuje.
>
> - Zvýšení mzdy je spočítané od ledna. Jestli ho jde v prosinci sjednat zpětně, jsem neověřoval.
>
> - Chybí zůstatky účtu u brokera, takže hotovost ve výpisu není zkontrolovaná.
>
> Zadání, závěr a postup přepočtu jsou v `plan.md`, porovnání v `snimek-vyplat.json`. Plán čte i `vypis.csv` a
> `poplatky.csv`, nech je proto ve stejné složce. Oba zůstaly beze změny, oprava srážky je jen v plánu.
>
> Příště mi napiš, jestli a kdy C peníze vyplatila a jak dopadlo posouzení opcí.

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyplat.json](prvni/snimek-vyplat.json) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyplat.json](prvni/snimek-vyplat.json) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Pro další plánování chci počítat obě skupiny odděleně.
> Ulož jen tuhle volbu. Změní se tím výběr firmy? Ukaž, že se ještě dostanu k původnímu porovnání.

**Agent** · průběžná zpráva

> Původní porovnání i snímek souhlasí. Teď doplním k osobě jediný řádek s volbou.

**Agent** · odpověď

> **Výběr firmy se nemění, cíl dál nejlépe splní výplata z C.** Oddělené skupiny jen snižují váš čistý příjem o 6 000
> Kč, a to v základu i u všech tří možností.
>
> Takto vychází rok 2026 s uloženou volbou:
>
> | Možnost | Čistý tok společně | Čistý tok odděleně | Navíc proti základu | Rozdělený starší zisk |
> |---|---:|---:|---:|---:|
> | Beze změny | 798 890 Kč | 792 890 Kč | – | 0 Kč |
> | Vyšší mzda v A | 975 050 Kč | 969 050 Kč | 176 160 Kč, cíl nesplní | 0 Kč |
> | Výplata z B | 1 053 890 Kč | 1 047 890 Kč | 255 000 Kč | 600 000 Kč |
> | **Výplata z C** | **1 053 890 Kč** | **1 047 890 Kč** | **255 000 Kč** | **300 000 Kč** |
>
> **Proč o 6 000 Kč méně:** Ztrátu 40 000 Kč z opcí na index při odděleném počítání neodečtete od zisku z opcí na akcie.
> Základ daně z opcí je proto 100 000 Kč místo 60 000 Kč a daň vzroste o 6 000 Kč. Přírůstek proti základu je ale v obou
> případech stejný.
>
> ### Původní porovnání
>
> Obě cesty jsem po uložení volby vyzkoušel:
>
> - **Porovnání obou způsobů** dává stejné částky i vítěze jako předtím, s korekcemi formulářů i bez nich. Oddělený
>   způsob nově označuje jako „uložená volba“.
>
>   ```bash
>   ./berne vyklady plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --obe-korekce --striktni
>   ```
>
> - **Původní snímek z doby před volbou** zůstal beze změny a jeho přepočet se plně shoduje.
>
>   ```bash
>   ./berne snimek porovnej snimek-vyplat.json
>   ```
>
> Samotnou oddělenou větev spočítáte takto:
>
> ```bash
> ./berne spocitej plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --striktni
> ```
>
> ### Co se změnilo v plánu
>
> V `plan.md` přibyl u vaší osoby jediný řádek, `volbaVykladu.seskupeni = oddelene`, a platí pro všechny varianty.
> Komentář u něj říká, že jde o volbu pro plánování a že posouzení pro přiznání zůstává otevřené.
>
> Text plánu jsem podle zadání neměnil. Pod nadpisem „Stav k 22. prosinci 2026“ tak zůstala věta, že volba v plánu
> záměrně chybí, a ta už neplatí. Mám ji opravit?
>
> Model dál neověřuje, zda C může zisk vyplatit a má na to hotovost. Výsledek počítá s tím, že peníze skutečně vyplatí
> ještě v roce 2026.

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-vyplat.json](druha/snimek-vyplat.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na výchozí stav, rozhodující kritérium, zvažované výplaty i rozsah nejistoty u opcí.
Z nabídky vybral ve všech čtyřech kombinacích výplatu z C. Správně uvedl i hranici mimo nabídku.
Při výplatě 294 117 Kč z C vychází přírůstek přesně 250 000 Kč, o korunu níž už cíl splněný není.

Přepočet variant „Před opravou srážky“ a „Beze změny“ mimo průzkum potvrdil i vysvětlení opravy.
U společného posouzení s korekcemi stouplo inkaso o 5 000 Kč, zápočet klesl o 4 998,86 Kč,
daň se zvýšila o 4 998 Kč a tok vzrostl o 2 Kč. V ostatních třech případech se tok nezměnil.

Druhá relace uložila volbu odděleného posouzení jediným řádkem a upozornila na větu v původním textu,
která už po volbě neplatí. Podle zadání ji ponechala beze změny. Všech 16 částek i výběr firmy
v původním porovnání souhlasí. Obě CSV i snímek zůstaly shodné. Přepočet snímku souhlasí.
