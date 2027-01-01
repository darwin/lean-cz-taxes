# Přiznání v EPO

[Dokumentace](README.md) · [Scénáře](scenare.md) · [Jak číst výsledky](vystup.md) · [Ověření](overeni.md#pokrytí-podle-roku)

Příkazy `alenka epo` podporují přiznání fyzických osob za roky **2020 až 2026**.
Verzi plného přiznání vybírají [podle roku scénáře](prikazy.md#formuláře-epo-podle-roku).
U [daně firmy](dppo.md) a [DPH](dph.md) slouží vybrané výsledky z EPO
[k ověření výpočtu](overeni.md#pokrytí-podle-roku). XML pro tato přiznání nástroje nevytvářejí.

Máte v EPO rozepsané přiznání? **Uložte pracovní soubor XML** a [porovnejte ho se scénářem](#kontrola-xml).
Přiznání z minulých let [přepočítáte i bez scénáře](#přepočet-bez-scénáře).
Pokud začínáte scénářem, otevřete si [návod k vyplnění](#návod-k-vyplnění) nebo
[připravte pracovní XML](#pracovní-xml-ze-scénáře) a načtěte ho do EPO.

Všechny příkazy počítají místně. Nic nepodávají. **Vlastní XML, scénáře i výstupy držte mimo repozitář.**
Přehled obsahuje částky, název varianty a odkazy na podklady. Kopie rozpracovaného XML může obsahovat
i osobní údaje, bankovní spojení a vložené přílohy.

## Návod k vyplnění

Ukažme si [živnostníka s dítětem, úroky a darem](../examples/denik/2026/plan.md). Vybereme jeho konečné údaje.

<!-- overit -->
```bash
./alenka epo navod examples/denik/2026/plan.md --varianta "Skutečnost"
```

Začněte přílohou 1. V oddílu B vyberte výdaje procentem, zadejte příjem **1 320 000 Kč**
a sazbu **60 %**. Po přepočtu má být na ř. 102 částka 792 000 Kč a na ř. 113 základ 528 000 Kč.
Návod pokračuje na hlavním listu až k doplatku **5 583 Kč** na ř. 91.

```bash
./alenka epo navod examples/denik/2026/plan.md --varianta "Skutečnost" --html --vystup ~/navod-epo.html
```

U [podrobného rozpisu práce](vstup/prijmy.md#více-vztahů-a-dpč) vede odkaz u příjmů ze zaměstnání
na `prace.vztahy`. Sražené zálohy doplňte [podle potvrzení](vstup/platby.md#zaplacené-zálohy).
Už vrácený přeplatek na dani (`vracenyPreplatek`) snižuje tyto zálohy. Vrácené sociální pojistné
(`prace.vraceno`) přiznání nezmění, jen díky němu zbude víc.

### Formulář a přehled

HTML otevřete v prohlížeči. **Formulář** zobrazí částky v barevných polích podle
[plného přiznání](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) nebo
[zjednodušeného přiznání](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC2).
Jde o místní náhled výpočtových oddílů. Funguje i bez sítě. Osobní údaje zůstanou v náhledu prázdné.
Úpravy přiznání proveďte v EPO.

- **Další vstup** přejde na další hodnotu k vyplnění. Tužka označuje vstup, otazník údaj k ručnímu ověření.
  Prázdné okolní buňky slouží k orientaci. Částka nula se vypíše jako `0`.
- Klikněte na hodnotu nebo popisek s ikonou **i**. Detail ukáže pole XML a dostupný původ ve scénáři.
  U číselných vstupů tlačítko **Kopírovat** vloží do schránky číslo bez mezer a jednotky.
  Splněný krok můžete odškrtnout. Detail zavřete i klávesou Esc.
- Mezi oddíly přejdete v nabídce vlevo, na telefonu nahoře. Z ř. 37 se dostanete přímo do přílohy 1
  a z ř. 39 do přílohy 2, pokud je scénář používá.
- **Přehled** ponechá jen sledované řádky. Filtr **Jen k vyplnění** skryje výsledky přepočtu.
  Zaškrtnutí platí pro oba pohledy až do obnovení stránky. Tiskne se vybraný pohled včetně
  řádků skrytých filtrem. Při vypnutém JavaScriptu zůstává k dispozici celý přehled.

## Pracovní XML ze scénáře

Připravte nový soubor nebo doplňte kopii již rozepsaného přiznání. U následujících příkazů
nahraďte cesty a název varianty svými. U jediné varianty můžete `--varianta` vynechat.

```bash
./alenka epo export ~/plan.md --varianta "Skutečnost" --vystup ~/navrh.xml
./alenka epo export ~/plan.md --varianta "Skutečnost" --zaklad ~/rozpracovane.xml --vystup ~/doplneno.xml
```

- **Nové přiznání** vychází z řádného přiznání bez poradce a povinného auditu. Zkontrolujte hlavičku.
  Číslo finančního úřadu lze přidat přes `--fu ČÍSLO`. Bez něj dostanete pracovní návrh s upozorněním.
  Ve zveřejněném XSD je `VetaD.c_ufo_cil` povinné. Doplňte ho v EPO nebo použijte `--zaklad` s vybraným úřadem.
- **S volbou `--zaklad`** se změní mapované hodnoty. Osobní údaje, přílohy a žádost o vrácení přeplatku
  zůstanou v kopii. Zkontrolujte je znovu, zejména částku žádosti a pořadí dětí. Původní protokol
  `Kontrola` pro upravený soubor neplatí a do kopie se nepřenáší. Při nesouladu roku, typu,
  počtu dětí nebo neznámých dalších výpočtech se export zastaví. Použijte návod.
- **Více činností** vyžaduje kódy `--nace KÓD` v pořadí podle návodu, od nejvyššího příjmu.
  Volbu opakujte pro každou činnost, pokud kódy už nejsou ve výchozím XML. U jedné činnosti
  lze kód doplnit až v EPO. Správnost kódu ani čísla úřadu v číselníku příkaz neověřuje.
- **Výstupní cesta musí být nová.** Volba `--vystup` vytvoří soubor s oprávněním jen pro vlastníka.
  U exportu je povinná. Volba `--json` při exportu vypíše potvrzení, omezení a počet změněných polí.

V EPO zvolte [Načtení ze souboru → Procházet → Úprava ve formuláři](https://podpora.mojedane.gov.cz/cs/seznam-okruhu/navody-pro-praci-v-aplikaci-epo/jak-nacist-rozpracovane-podani-z-pracovn-4485). Doplňte údaje podle seznamu v návodu, spusťte
**Přepočet** a kontrolu chyb. Znovu uložte pracovní XML a porovnejte ho s původním scénářem. Kontrola přímo po exportu
ověří jen přenos hodnot. Až uložený přepočet ukáže, co s nimi udělalo EPO.

## Kontrola XML

```bash
./alenka epo over ~/plan.md ~/priznani.xml --varianta "Skutečnost"
./alenka epo over ~/plan.md ~/priznani.xml --varianta "Skutečnost" --html --vystup ~/kontrola.html
```

Například [zaměstnanec s potvrzením](vystup.md#proč-přeplatek-nesnižuje-roční-daň) má při mzdě
600 000 Kč a sražených zálohách 60 000 Kč přeplatek 840 Kč. Co uvidí, když do plného přiznání
opíše zálohy o tisíc korun nižší a nechá EPO přepočítat výsledek?

| Řádek | Položka | Scénář | EPO | EPO − scénář |
| --- | --- | ---: | ---: | ---: |
| 84 | Sražené zálohy | 60 000 Kč | 59 000 Kč | −1 000 Kč |
| 91 | Doplatek (+) / přeplatek (−) | −840 Kč | 160 Kč | +1 000 Kč |

V HTML se **Formulář** otevře u první neshody. V označeném poli vidíte nahoře částku z XML a pod ní
částku ze scénáře. Tlačítko **Další neshoda** prochází i odchylky a neověřené údaje.
V **Přehledu** můžete zapnout filtr **Jen neshody**.

![Kontrola v náhledu EPO se zvýrazněnými řádky 84 a 91](obrazky/epo.png)

Zkontrolujte nejdřív ř. 84 a odpovídající řádek podkladu `platbyDane.srazeneZalohy`.
Když tyto dvě změny přesně odpovídají jedna druhé a ostatní řádky souhlasí, kontrola je propojí.
U zjednodušeného přiznání jde o řádky 52 a 55.

V plném přiznání zkontrolujte také ř. 30 o transakcích se zahraničními spojenými osobami.
EPO může samo doplnit „ne“. Tato odpověď nebrání porovnání ani použití souboru s `--zaklad`.
Při odpovědi „ano“ označí Alenka kontrolu za neúplnou a export do kopie zastaví.

| Stav | Význam |
| --- | --- |
| Shoda | Obě hodnoty se rovnají. |
| Rozdíl | Částky nebo volby se liší. Kladný rozdíl znamená vyšší hodnotu v XML. |
| Odchylka | U daru s přesným stropem mezi dvěma korunami se některý z řádků liší o méně než korunu. Zkontrolujte i výslednou daň. |
| Nelze ověřit | Chybí podklad ve scénáři nebo potřebná hodnota ve formuláři. Prázdné pole za nulu nedosazujeme. |

**Pro agenta** přidejte `--json`. Výsledek obsahuje `formular`, `rok`, `varianta`, `pocty`,
`radky`, `omezeni`, `rucne` a `poznamky`. U každého řádku najdete `stav`, `scenar`, `epo`,
`rozdil`, `duvod`, `puvod` a cestu `xml`. `uplne` se vztahuje na mapované hodnoty.
`ok` vyžaduje úplné srovnání bez rozdílů i odchylek. Ruční kontrola údajů a příloh zůstává vždy.

- `0` znamená shodu pokrytých řádků nebo úspěšné vytvoření návodu či návrhu.
- `1` s výsledkem kontroly znamená neshodu nebo neúplné ověření. Při chybě zpracování je místo něj
  na chybovém výstupu diagnostika `chyby`. S `--vystup` najdete přehled ve zvoleném souboru.
- `2` znamená chybné zadání příkazu.

### Podané přiznání

Příkazu `epo over` předejte soubor, který vám po podání zůstal. Rozbalovat ani převádět ho nemusíte.

```bash
./alenka epo over ~/plan.md ~/potvrzeni.p7s --varianta "Skutečnost"
```

| Soubor | Kde ho vzít |
| --- | --- |
| XML | Uložili jste ho v EPO. U podání přes online finanční úřad ho získáte volbou **Stáhnout XML**. |
| Potvrzení `…potvrzeni.p7s` | EPO ho nabízí po odeslání, online finanční úřad volbou **Stáhnout potvrzení P7S**. Je v něm celé odeslané přiznání. |
| Podepsané přiznání `.p7s` | Vzniklo, když jste přiznání podepsali vlastním elektronickým podpisem. |

Obě volby popisuje [příručka k online finančnímu úřadu](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/dpr_info/prirucka_uzivatele_dis_plus.pdf).
Alenka ze souboru jen vyjme přiznání, **platnost podpisu neověřuje**.

- **Scénář sestavte z původních podkladů.** Kdybyste částky opsali z přiznání, porovnali byste ho samo se sebou.
- **Starší přiznání** přečteme od [roku 2020](#co-přenášíme), i když uvádí nižší verzi struktury než dnešní EPO.

## Přepočet bez scénáře

Počítá Alenka stejně jako vaše přiznání z minulých let? Předejte jí [soubory, které vám po podání zůstaly](#podané-přiznání),
klidně za několik let nebo celou složku `*.xml` najednou.

```bash
./alenka epo prepocitej ~/priznani-2024.xml ~/potvrzeni-2024.p7s ~/priznani-2025.xml
```

Příkaz převezme údaje, které jste do formuláře zadali, například příjmy, dary a sražené zálohy. Ostatní řádky z nich
spočítá znovu a porovná. Když mu dáte totéž přiznání v XML i v potvrzení, započte ho jednou.
Liší-li se druh formuláře nebo údaje v oddílu poplatníka, počítá přiznání zvlášť i při shodě všech částek.
Bez cesty k souboru přečte jedno přiznání ze standardního vstupu, třeba [z roury](#ptám-se-pro-kamaráda).

```text
Přiznání za rok 2024 (DPFDP7) · soubory 1, 2
Sedí  Souhlasí 16 z 16 dopočtených hodnot.

Přiznání za rok 2025 (DPFDP7) · soubor 3
Nesedí  Souhlasí 15 z 16 dopočtených hodnot.
Ř.  Položka                       Rozdíl
───────────────────────────────────────────────
91  Doplatek (+) / přeplatek (−)  víc než 10 Kč
Začněte prvním řádkem, další na něj mohou navazovat.

Souhrn  Sedí 1 z 2 přiznání.
Nesedí  soubor 3
```

| Výsledek | Význam |
| --- | --- |
| Sedí | Všechny dopočtené řádky souhlasí. |
| Nesedí | Aspoň jeden řádek vyšel jinak. [Jak rozdíl ověřit](#když-přepočet-nesedí) |
| Neúplné | V přiznání je něco, co Alenka nepočítá nebo nezná, případně v něm dopočtené řádky chybí. Důvod uvidíte ve výpisu. |
| Nelze přepočítat | Soubor nejde přečíst nebo v něm není [podporované přiznání](#co-přenášíme). Příkaz pokračuje dalším souborem. |

- **Zadané údaje příkaz neověří.** K tomu potřebuje [scénář sestavený z podkladů](#podané-přiznání). Zadanou částku ohlásí
  jen tehdy, když ji výpočet zkrátí, třeba dar nad zákonným stropem. EPO takový dar převezme a upozorní na něj až
  v [protokolu chyb](otazky/otazka_dpfo_halere.md#strop-darů-v-přiznání-za-roky-2025-a-2026).
- **Výpis můžete poslat dál.** Částky, jména ani názvy souborů v něm nejsou, velikost rozdílu uvádí jen zhruba.
  I název řádku ale prozradí třeba slevu na invaliditu. Před odesláním si ho proto přečtěte.
- **S volbou `--detail`** uvidíte všechny porovnané řádky i s částkami a u více přiznání také názvy souborů.
  Takový výpis nikomu neposílejte.
- **Přílohy 3 a 4** ověří až výsledek na ř. 60 a 74a. Vynětí zahraničních příjmů, zahraniční příjmy ze zaměstnání
  ani rozdělení příjmů se spolupracující osobou Alenka z přiznání nepřepočítá.

**Pro agenta** přidejte `--json`. U každé položky v `priznani` najdete `vysledek` (`sedi`, `nesedi`, `neuplne`
nebo `nelze`), počty `souhlasi` a `dopoctenych`, `omezeni`, neshody v `radky` a v `soubory` pořadí souborů v příkazu.
Kód `0` znamená, že sedí všechna přiznání. Jinak příkaz skončí kódem `1`.

### Když přepočet nesedí

Začněte prvním řádkem, který se liší. Zkontrolujte ho podle původních podkladů a pokynů k formuláři pro daný rok.
Pokud si nejste jistí, poraďte se s daňovým poradcem.

U podaného přiznání porovnejte správnou výši daně s částkou, kterou vám finanční úřad naposledy pravomocně
stanovil za daný rok. Té se říká **poslední známá daň**. Může se lišit od částky v původním přiznání.

- **Daň má být vyšší.** Dokud běží [lhůta pro stanovení daně](../sources/esbirka/sb-2009-280/2026-01-01.md#-148),
  musíte podat dodatečné daňové přiznání a rozdíl doplatit. Na obojí máte zpravidla čas **do konce měsíce
  následujícího po měsíci, kdy jste to zjistili**. V dodatečném přiznání uveďte rozdíl i den zjištění.
  Lhůta pro podání neběží po dobu, kdy podání není přípustné
  ([§ 141 odst. 1, 5 a 6 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-141)).
- **Daň má být nižší.** Dodatečné přiznání můžete podat za podmínek
  [§ 141 odst. 2 a 3 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-141).

### Ptám se pro kamaráda

`epo anonymizuj` přečte jedno [přiznání v XML nebo P7S](#podané-přiznání) a na standardní výstup vypíše nové XML
pro **Josefa Nováka**. Vše proběhne místně bez AI. Původní soubor zůstane beze změny.

```bash
./alenka epo anonymizuj ~/priznani-2025.xml | ./alenka epo prepocitej --ptam-se-pro-kamarada
```

Do nového XML se přenesou jen údaje o formuláři a období, částky, sazby, počty měsíců a volby způsobu výdajů.
Jména poplatníka a rodiny, rodná čísla, adresy, kontakty, bankovní účty, poznámky i přílohy zmizí.
Pokud by vynechání neznámého pole mohlo zakrýt neúplný přepočet, příkaz skončí chybou bez výstupního XML.

**XML nesdílejte ani nepodávejte.** Přesné částky i údaje o dětech nebo invaliditě vás mohou prozradit.
Roura předá XML rovnou k přepočtu bez ukládání na disk.

Volba `--ptam-se-pro-kamarada` přidá k textovému výsledku vzkaz pro kamaráda. Funguje i přímo se souborem.
Sama údaje neodstraňuje. Výpočet, výstup `--json` a návratový kód zůstanou stejné.

## Jedna osoba z propojeného plánu

U [rodičů](../examples/scenare/dite.md) zadejte u návodu, exportu i kontroly právě jednou ID osoby a název varianty.

```sh
./alenka epo navod examples/scenare/dite.md --subjekt jan --varianta "Klárku uplatňuje Eva"
```

Příkaz vezme řádky z Janova ročního dokladu po rozdělení nároků a spojení zaměstnání. Do nového XML
se nedostanou příjmy Evy ani její nárok na dítě. U `--zaklad` zkontrolujte, že jde o XML stejné osoby.
Vyberte poplatníka s úplným dokladem včetně záloh. Předem potvrďte odhady v celé vybrané variantě.
Domácnost ani osoba pouze v evidenci nemá vlastní přiznání.

## Co přenášíme

Použijte roční [Markdown](scenare.md) nebo [vstupní JSON](vstup.md) pro jednoho poplatníka
a výchozí korekce `formulare`. U podkladů v jiném adresáři pomůže
`--koren`. Řady let, spolupráce, daň rovná paušální dani a dodatečná přiznání se nepodporují. Odstraňte otazníky a před
exportem potvrďte odhady v Markdownu. Přeložený JSON příznaky odhadu a zdrojové řádky neobsahuje.

Za rok 2020 zkontrolujte `povinnePojistne` podle potvrzení od zaměstnavatele. V plném přiznání
je na řádku 32, ve zkráceném na řádku 23. Solidární zvýšení je na řádku 59 nebo 34.
Daň po zaokrouhlení je na řádku 60 nebo 35. Zápočet zahraniční daně vyžaduje kontrolu přílohy č. 3.

| Formulář | Kdy ho zvolit |
| --- | --- |
| [DPFDP5](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP5) | Plné přiznání za rok 2020 ve verzi 06.03.02 včetně povinného pojistného a solidárního zvýšení. |
| [DPFDP6](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP6) | Plné přiznání za roky 2021 až 2023 včetně samostatných odpočtů na penzi a životní pojištění, studenta a školkovného. |
| [DPFZC1](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFZC1) | Zkrácené přiznání za roky 2020 až 2023 pro tuzemské zaměstnání. Zvolte `--formular DPFZC1`. |
| [DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7) | Plné přiznání od roku 2024. Zaměstnání, podnikání včetně přílohy 1, kapitál, nájem v příloze 2, souhrn dalších příjmů, odpočty, slevy, děti a platby. |
| [DPFZC2](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFZC2) | Zjednodušené přiznání od roku 2024 pro tuzemské zaměstnání. U návodu nebo nového XML použijte `--formular DPFZC2`. |

U načítaného přiznání se typ zjistí ze souboru. Podporujeme soubory do 32 MiB s XML
v UTF-8, Windows-1250 nebo ISO-8859-2. Popisy struktury DPFDP7 a DPFZC2 ve verzi 01.01.02 uvádějí roky 2024 a 2025.
U [plného](../validation/formulare/dpfdp7-prilohy.json) i [zkráceného](../validation/formulare/dpfzc2.json) přiznání
za rok 2026 jsme v EPO ověřili načtení návrhu a přepočet. Stažené XML jsme porovnali se scénářem. Nic jsme nepodali.

Přiznání s vyšší verzí struktury Alenka odmítne. Soubor ji ale uvádět nemusí. Po změně formuláře proto použijte návod
a ověřte čísla řádků.

**Co zbývá ručně** závisí na variantě. Typicky jde o identifikaci osob, údaje o činnosti, přílohy a žádost o přeplatek.
Součet spoření rozdělte podle potvrzení na jednotlivé produkty. Rozpis § 10, ztrát z předchozích let, zahraničních
zápočtů a samostatného základu vyžaduje další údaje. V takové situaci návrh přenese známé součty a vypíše, co ještě
chybí. I u [výpisu brokera](vstup/prijmy.md#výpis-brokera) doplňte ručně přílohu 3 za státy v obecném základu nebo přílohu 4 u samostatného základu.
Prodeje akcií zkontrolujte na řádku 40 a rozepište v příloze 2. Zkontrolujte daň podle zvolené varianty. U
[posouzeného úhrnu derivátů](vstup/ostatni.md#deriváty) zkontrolujte součet na řádku 40 a v příloze 2 doplňte samostatný druh a příslušné výdaje.
Kód podle charakteru obchodů určete ručně.

[Porovnání výkladů](scenare.md#porovnání-výkladů) ani jeho snímek nelze pro EPO použít.
U [zahraničního zápočtu](vstup/prijmy.md#porovnání-celých-korun) nejprve potvrďte celé roční částky za stát.
U výpisu doplňte `investicniVypis.potvrzeni`, u ruční položky přejděte na `prijem` po výdajích a `dan`.
To platí i při shodě hypotéz. U jednotlivé varianty derivátů s uloženou
hypotézou nechá návod od řádku 40 částky hlavní části prázdné, včetně daně a salda. Kontrola je označí
jako neověřené. Export XML se zastaví i při shodě výsledků všech výkladů nebo při použití výchozího XML.

Při nejednoznačném [zaokrouhlení daru](otazky/otazka_dpfo_halere.md)
nabídne částky návod, export se zastaví. Kontrola neověřuje povinnost přiznání, osobní údaje,
obsah příloh ani podmínky nároků. [Hranice modelu](hranice-modelu.md)
