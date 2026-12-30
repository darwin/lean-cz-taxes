# Příklady podle situace

[Rychlý start](../doc/rychly-start.md) · [Práce s agentem](../doc/s-agentem.md) · [Zápis scénáře](../doc/scenare.md) · [Katalog výpočtů](../skills/alenka-dane/references/vypocty.md)

Všechny osobní příběhy a podklady jsou smyšlené. Hotové scénáře můžete spustit přímo z kořene projektu
po `./alenka sestav`. Pro vlastní údaje si [založte scénář mimo repozitář](../doc/podklady.md#začněte-šablonou).

## Co se změní, když…

| Moje otázka | Hotový scénář | Co v něm najdu |
| --- | --- | --- |
| Jaké výdaje mám uplatnit? | [Hlavní živnost](scenare/osvc.md) | Tři varianty se stejnými příjmy i platbami a kolik v každé zbude |
| Kolik stojí vstup do paušálního režimu? | [Faktury nezaplacené na konci roku](scenare/pausalni-rezim.md) a [zadání pro další rok](pausalni-rezim.json) | [Úspora v novém režimu](../doc/pro-danare.md#leden-má-klientka-vstoupit-do-paušálního-režimu) a jednorázové zvýšení daně i pojistného za rok předtím |
| Kolik mi ušetří chybějící faktura? | [Pět podnikatelů](scenare/chybejici-faktury.md) | Úspora na dani a pojistném, která [nezávisí jen na výši zisku](../doc/pro-danare.md#březen-komu-zavolat-kvůli-chybějící-faktuře) |
| Stačí mi podklady k porovnání daně z nájmu? | [Nájem bytu](scenare/najem.md) | [Ověření rozsahu](../doc/spolehlivost.md) pro roční daň a pro otázku, kolik zbude |
| Na čem závisí, který režim se vyplatí? | [Nová zakázka a dražší materiál](scenare/pruzkum.md) | [Všechny kombinace](../doc/scenare.md#průzkum-celých-variant) okolností a voleb s nejvyšší možnou ztrátou |
| Co když mi od července přidají? | [Dvě mzdy](scenare/atelier.md) | Měsíční rozpis nákladů zaměstnavatele a o kolik víc zbude rodině |
| Jak se liší dvě DPP u jednoho a dvou plátců? | [Mzda, dohody a živnost](scenare/prace.md) | Čistá odměna v měsíci a roční dopad srážkové daně |
| Kolik ušetří sleva na pojistném u důchodce na částečný úvazek? | [Důchodce na částečný úvazek](scenare/slevy.md) | [Čistá mzda a náklad zaměstnavatele](../doc/vstup/prijmy.md#slevy-na-sociálním-pojistném) se slevou i bez ní, důsledek pozdního oznámení |
| Kolik stojí zaměstnavatele riziková práce? | [Práce ve slévárně](scenare/rizikova-prace.md) | [Náklad zaměstnavatele](../doc/vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) s vyšší sazbou pojistného a s příspěvkem na penzijní spoření při třech a dvou rizikových směnách. |
| Kolik a kdy firma odvede za zaměstnance? | [Měsíční odvody pekárny](scenare/odvody.md) | [Platby podle druhu a pojišťovny](../doc/propojene-scenare.md#měsíční-odvody-firmy), jejich splatnost, rozdíl proti uhrazeným částkám a [úrazové pojištění](../doc/propojene-scenare.md#úrazové-pojištění-zaměstnanců) |
| Vyplatí se požádat o roční zúčtování? | [Dvě práce a pauza mezi nimi](scenare/zuctovani.md) | [Doplatek od zaměstnavatele](../doc/vstup/platby.md#roční-zúčtování-zaměstnavatelem), daň bez žádosti a přiznání |
| Kolik dostanu z několika firem? | [Dvě s.r.o.](scenare/spolecnik.md) | [Interaktivní zpráva](../doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk) se změnou mzdy, výplaty a zahraniční dividendy |
| Kolik má doplatit s.r.o.? | [Hospodářský rok](dppo.json) | [Výpočet DPPO](../doc/dppo.md) po odpisu, ztrátě a zaplacených zálohách |
| Ze které firmy vyplatit zisk? | [Tři firmy a opce](scenare/vyplata.md) | Nejmenší hrubá výplata při daném cíli ve dvou výkladech |
| Co se stane s cenou po registraci k DPH? | [Servis se zálohou](scenare/dph.md) | [Dvě ceny](../doc/dph.md), odpočet z dílů a skutečný odvod |
| Kolik mě stojí software ze zahraničí? | [Neplátce a plátce](scenare/dph-software.md) | [Identifikovaná osoba](../doc/dph.md#služby-ze-zahraničí), lhůty, daň a odpočet |
| Co s fakturou pro firmu z EU? | [Tři služby pro rakouskou firmu](scenare/dph-konzultace-eu.md) | [Místo plnění](../doc/dph.md#služby-do-zahraničí), obrat, řádky 21 a 26 a souhrnné hlášení |
| Kde zaplatím DPH ze zboží z EU, z dovozu a z vývozu? | [Truhlárna nakupuje a prodává za hranice](scenare/dph-zbozi.md) | [Zboží přes hranice](../doc/dph.md#zboží-přes-hranice) u neplátce a plátce, řádky 3, 7, 20 a 22 a souhrnné hlášení |
| Kdy mám zákazníkům v EU účtovat jejich DPH? | [E-shop s botami](scenare/dph-eshop.md) | [Prodej spotřebitelům do EU](../doc/dph.md#prodej-spotřebitelům-do-eu), překročení limitu 10 000 EUR, přiznání OSS a pozdní přihláška |
| Kolik DPH dostanu zpět z nákupů před registrací? | [Truhlářská dílna](scenare/dph-registrace.md) | [Odpočet při registraci](../doc/dph.md#nákupy-před-registrací) ze zásob, stroje a přestavby od března a od července |
| Kolik DPH vrátím, když majetek prodám nebo začnu používat jinak? | [Ateliér fotografky](scenare/dph-majetek.md) | [Úprava odpočtu](../doc/dph.md#změny-u-majetku) při pronájmu a při prodeji s daní i bez ní |
| Co když nezaplatím fakturu, ze které jsem odečetl DPH? | [Papír pro tiskárnu](scenare/dph-nezaplaceny-nakup.md) | [Vrácení odpočtu](../doc/dph.md#nezaplacený-nákup) po šesti měsících a jeho obnovení po úhradě celé ceny nebo části |
| Co s odpočtem, když mi schválí oddlužení? | [Dřevo pro truhláře](scenare/dph-oddluzeni.md) | [Oprava odpočtu podle dodavatele](../doc/dph.md#když-dodavatel-opraví-svou-daň), souběh se lhůtou pro zaplacení a obnovení po výplatě od správce |
| Co když mi zákazník nezaplatí a já už DPH odvedl? | [Dvě faktury grafického studia](scenare/dph-nezaplaceny-prodej.md) | [Oprava daně](../doc/dph.md#nezaplacený-prodej) po konkursu a po dvou výzvách, pozdější výplata od správce |
| Kolik DPH vrátím, když přestanu být plátcem? | [Truhlářka končí s DPH](scenare/dph-zruseni.md) | [Zrušení registrace](../doc/dph.md#zrušení-registrace) v květnu, v prosinci a při převodu do s. r. o. |
| Kolik DPH odečtu, když část domu pronajímám bez daně? | [Oprava střechy](scenare/dph-najem.md) | [Krácený a poměrný odpočet](../doc/dph.md#krácený-a-poměrný-odpočet) u kanceláří, ordinací a vlastního bytu s prosincovým vypořádáním |
| Kdo odvede DPH ze stavebních prací? | [Oprava domu u obou firem](scenare/dph-stavba.md) | [Přenesení daňové povinnosti](../doc/dph.md#přenesení-daňové-povinnosti), odběratel s odpočtem, bez něj a neplátce |
| Co patří do kontrolního hlášení? | [Čtvrtletní plátce](scenare/dph-kontrolni-hlaseni.md) | [Měsíční hlášení firmy a čtvrtletní u živnostníka](../doc/dph.md#kontrolní-hlášení), záloha na hranici 10 000 Kč a následné hlášení po chybné sazbě |
| Co opsat do přehledu pro zdravotní pojišťovnu? | [Programátorka po podání přiznání](scenare/prehled.md) | [Řádky přehledu](../doc/vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu), doplatek a nová záloha, celý rok s minimem nebo důchod od července |
| Kolik zaplatím za byt, garáž a zahradu? | [Vyšší místní koeficient](scenare/nemovitosti.md) | [Daň z nemovitých věcí](../doc/nemovitosti.md), listy s řádky přiznání, podíl a osvobozená část pozemku |
| Musím podat přiznání, když jsem koupil garáž a prodal chatu? | [Dva kraje a pozdější zápis](scenare/nemovitosti-zmeny.md) | [Přiznání a platby](../doc/nemovitosti.md#přiznání-a-platby), oznámení, lhůty a splátky u každého úřadu |
| Co změní prémie v ceně akcií? | [Přiřazení opce](scenare/prirazeni.md) | Nákup a prodej stejné dávky |
| Kam patří lednový odkup? | [Prosincová prémie](scenare/premie.md) | Dva roky, dva kurzy a původní zdanění |
| Sedí vypořádání opcí a futures? | [Kontrakty](scenare/kontrakty.md) | Platby a poplatky přiřazené podle ID |
| Jak doložím pozici drženou přes Silvestra? | [Otevřené opce](scenare/otevrene.md) | Konečný stav dvou kusů i hotovosti |
| Jak se projeví prodej práva koupeného loni? | [Převod opce](scenare/prevod-opce.md) | Rozdíl proti variantě bez opce |
| Nechybí v přepisu platba? | [Hotovost](scenare/hotovost.md) | Nezávislé zůstatky, obraty a počty plateb po měnách |
| Sedí druhy plateb? | [Rekapitulace](scenare/rekapitulace.md) | Posouzení skupiny, oprava srážky a směna s poplatkem |
| Jak ověřím jediný součet srážek? | [Společné srážky](scenare/srazky.md) | Dividenda, její náhrada a úrok s jedním mezisoučtem za měnu |
| Jak se projeví zápočet za dva státy? | [Dividendové výplaty](scenare/broker.md) a [stejný výpis z CSV](scenare/broker-csv.md) | Přepočet, volba základu a srážky po státech |
| Změní haléře výslednou daň? | [Zápočet se mzdou a bez ní](scenare/zapocet.md) | Tři směry zaokrouhlení, rozdíl v zápočtu a vliv slevy |
| Záleží na seskupení derivátů? | [Dvě skupiny obchodů](scenare/vyklady.md) | Dvě hypotézy, zápočet zahraniční daně a vliv korekcí podle formuláře |
| Co udělá s daní prodej akcií? | [Zaměstnání a prodej](scenare/domacnost.md) | Dvě ceny lišící se o korunu, společné podklady pro [děti](scenare/spolecne/rodina.md) a [úroky](scenare/spolecne/hypoteka.md) |
| Jaký bude doplatek? | [Zálohy ze mzdy](../doc/vystup.md#proč-přeplatek-nesnižuje-roční-daň) a [dar OSVČ](denik/2026/plan.md) | Rozdíl mezi roční daní a zaplacenými zálohami |
| Dostal se do přiznání i dar? | [Podklady klientky](scenare/dar-v-podkladech.md) a [přiznání bez daru](epo-bez-daru.xml) | [Dvě kontroly téhož přiznání](../doc/pro-danare.md#před-podáním-co-v-přiznání-chybí), z nichž dar odhalí až druhá |
| Kdy vznikne účast na důchodovém pojištění? | [Vedlejší živnost](../doc/halere.md) | Jak může o pojistném rozhodnout 40 haléřů |
| Jak uplatnit ztrátu z roku 2022? | [Dílna se ztrátou](scenare/roky-historie.md) | Zálohy a ztráta přes osm období |
| Jak se změní minimum po roce 2023? | [Pět let v truhlárně](scenare/roky-2023.md) | Ztráta a pojistné přes změnu pravidel |
| Jak se přenesou ztráta a zálohy z roku 2024? | [Čtyři roky živnosti](scenare/roky-2024.md) | Dva odpočty ztráty a dubnové přehledy |
| Jak se využije ztráta z minulého roku? | [Tři roky podnikání](scenare/roky.md) | Přenos zůstatku, jeho uplatnění a další rok |
| Co když znám jen část údajů? | [Deník OSVČ](denik/README.md) | Od lednového plánu přes uzavření roku až po výhled na další rok |

<!-- overit -->
```bash
./alenka porovnej examples/scenare/osvc.md
./alenka porovnej examples/scenare/prace.md
./alenka dph examples/scenare/dph.md
./alenka porovnej examples/scenare/domacnost.md --ucel dan
./alenka otazky examples/denik/2026/plan.md
./alenka roky examples/denik/vyhled.md
```

`porovnej` ukáže rozdíl proti výchozí variantě. `otazky` vypíše otazníky a odhady.
Pro výpočet hotové části rozpracovaného plánu použijte [`--pripravene`](../doc/scenare.md#odhady-a-chybějící-údaje).
`roky` spočítá propojené roky.

## Koho změna ovlivní

- [Novákovi](scenare/spolecne/novakovi.md) se rozhodují, [kdo uplatní dítě](scenare/dite.md)
  a [jak rozdělit úroky](scenare/uroky.md).
- [Společník dvou firem](scenare/spolecnik.md) může změnit mzdu i výplatu zisku.
  V [rodinné firmě](scenare/rodinna-firma.md) dostane podíl také manželka.
- [Svěřenský fond](scenare/fond.md) mění pořadí příjemců. [Holding](scenare/holding.md)
  vyplácí podíl přímo člověku nebo [na účet fondu](scenare/fond-a-holding.md).

[Jak porovnat varianty](../doc/propojene-scenare.md) · [Kdo skutečně obdrží peníze](../doc/fond-a-holding.md)

## Začínám s vlastními údaji

[Průvodce `./alenka zaloz`](../doc/podklady.md#začněte-šablonou) vytvoří scénář s otazníky `?` pro neznámé údaje.
Vyberte si [hlavní činnost](sablony/osvc.md), [mzdu a zálohy](sablony/zamestnani.md),
[vedlejší činnost](sablony/vedlejsi.md),
[děti a úroky](sablony/domacnost.md), [manžele](sablony/manzele.md),
[společníka dvou firem](sablony/spolecnik.md), [nájem](sablony/najem.md), [prodej cenných papírů](sablony/investor.md),
[službu s DPH](sablony/dph.md), [byt](sablony/nemovitosti.md) nebo [dva navazující roky](sablony/roky.md).

## Jak agent naváže na předchozí rozhovor

V [komentovaných přepisech](rozhovory.md) uvidíte, jak agent ověřil význam paušálu, zachoval
původní odhad nebo správně spočítal úsporu a přitom chybně vysvětlil podklady. Pro vlastní zkoušku
si vyberte [zadání bez řešení](../tests/e2e/README.md#zkoušky) a po druhé návštěvě porovnejte svůj
postup s přepisy v jednotlivých sloupcích.

## Ověřuji model

- Jedenáct variant můžete porovnat jako [Markdown](scenare/varianty.md), [vstupní JSON](varianty.json)
  a [výstup programu `alenka-model`](varianty.txt).
- [Vnější případy](../validation/README.md) obsahují řádky formulářů a hodnoty z publikovaných příkladů.
  Jejich [vlastní formát](../doc/overeni.md#formát-záznamu) čte [external_cases.py](../tools/external_cases.py).
- [Sněmovní tisk](navrhy/tisk-11.json) slouží k [výpočtu dopadu návrhu](../doc/aviza.md).
