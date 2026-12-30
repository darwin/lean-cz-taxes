# Katalog výpočtů

Příkazy spouštějte z kořene projektu po `./alenka sestav`. Ukázky používají syntetická data.
Pro vlastní výpočty nahraďte cestu k příkladu cestou k soukromému dokumentu.
Při chybě zkontrolujte návratový kód a [diagnostiku](../../../doc/faq.md#řešení-problémů).
Starší výstup může patřit jiné verzi scénáře. U scénářů DPFO zkontrolujte
[účel a rozsah](../../../doc/scenare.md#stačí-údaje-pro-moji-otázku), například `--ucel tok --striktni`.
[Přehled příkazů a voleb](../../../doc/prikazy.md) rozlišuje roční scénář, propojený plán, řadu let a DPH.

## Od scénáře k výsledku

| Potřebuji | Příkaz nad Markdownem | Na co dát pozor |
| --- | --- | --- |
| [Co zbývá potvrdit](../../../doc/scenare.md#odhady-a-chybějící-údaje) | `./alenka otazky examples/sablony/osvc.md --json` | Otazníky a odhady, u ročních variant také `otevreneVyklady`. |
| [Ověřit vstupy](../../../doc/scenare.md) | `./alenka over examples/scenare/osvc.md --json` | Každé `?` ve vybraných variantách vyžaduje doplnění. |
| Dohledat původ údaje | `./alenka ukaz examples/scenare/domacnost.md --json` | `puvod` popisuje zadaná pole před korekcemi. |
| [Vyčíslit roční daň a pojistné](../../../doc/vystup.md) | `./alenka spocitej examples/scenare/osvc.md --json` | Rozlišujte `castky` a `platby`. Pro vypořádání potřebujete zálohy. |
| [Mzda, DPP a DPČ](../../../doc/vstup/prijmy.md#více-vztahů-a-dpč) | `./alenka spocitej examples/scenare/prace.md --json` | Jeden člověk ve variantě. U dohod rozlište plátce, dny a výjimky z minima. |
| [Slevy na sociálním pojistném](../../../doc/vstup/prijmy.md#slevy-na-sociálním-pojistném) | `./alenka spocitej examples/scenare/slevy.md --json` | Zeptejte se na důvod, data splnění, oznámení ČSSZ nebo žádost a na hodiny. Důvody zamítnutí uvádí `prace.slevyPojistneho`. |
| [Riziková práce a příspěvek na spoření](../../../doc/vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) | `./alenka spocitej examples/scenare/rizikova-prace.md --json` | Zeptejte se na kategorii práce a její důvod, odpracované hodiny, délky směn a den, kdy zaměstnanec o příspěvek požádal. Důvody zamítnutí uvádí `prispevekNaSporeni.prekazky` ve výplatách. |
| [Měsíční odvody zaměstnavatele](../../../doc/propojene-scenare.md#měsíční-odvody-firmy) | `./alenka spocitej examples/scenare/odvody.md --json` | Zeptejte se na zdravotní pojišťovnu každého zaměstnance a na měsíc, za který platba je. Platby a rozdíly uvádí `mzdoveOdvody` firmy. |
| [Úrazové pojištění zaměstnanců](../../../doc/propojene-scenare.md#úrazové-pojištění-zaměstnanců) | `./alenka spocitej examples/scenare/odvody.md --json` | Zeptejte se na převažující činnost firmy, základy za říjen až prosinec minulého roku a zaměstnance mimo plán. Kód CZ-NACE nejdřív převeďte na OKEČ. |
| [Roční zúčtování u zaměstnavatele](../../../doc/vstup/platby.md#roční-zúčtování-zaměstnavatelem) | `./alenka spocitej examples/scenare/zuctovani.md --json` | Zeptejte se na žádost, prohlášení a jiné příjmy. Překážky uvádí `rocniZuctovani.prekazky`. |
| Porovnat varianty | `./alenka porovnej examples/scenare/osvc.md --ucel tok --json` | Porovnává se s přímým základem. Při změně počtu osob zkontrolujte, komu částky patří. |
| [Ověřit opce a futures](../../../doc/kontrakty.md) | `./alenka kontrakty examples/scenare/kontrakty.md --json` | Zkontrolujte `vynechane` a `celkem` u každé varianty. Pohyby jsou před daní. |
| [Porovnat výklady](../../../doc/scenare.md#porovnání-výkladů) | `./alenka vyklady examples/scenare/zapocet.md --ucel dan --striktni --obe-korekce` | U zápočtu porovnejte i samotný zápočet. Daň může vyjít stejně. |
| [Připravit zprávu](../../../doc/nastroje.md#zpráva-o-variantách) | `./alenka zprava examples/scenare/osvc.md` | Vypíše Markdown, s `--html` stránku. Vyžaduje období bez odhadu parametrů. |
| [Přenést nevyužitou ztrátu](../../../doc/vstup/roky.md#výpočet-přes-více-let) | `./alenka roky examples/scenare/roky.md --ucel dan --striktni --json` | Jedna osoba, po sobě jdoucí roky. Čtěte `prenosy`, `ztraty`, `vstup` a `poznamky`. |
| Předat zadání jinému programu | `./alenka preloz examples/scenare/osvc.md` | Vstupní JSON uchová odkazy na základy a změny. |

U výpočtu z hotového ročního JSON použijte `model/.lake/build/bin/alenka-model --json examples/varianty.json`.
U korekce v dokladu najdete `presne`, `podleFormulare`, důvod, období ověření a cestu k záznamu.
Pro porovnání s čistým modelem použijte tentýž vstup s `korekce = "zadne"` v samostatném výpočtu.
U položek s `overeno = false` výslovně uveďte omezení.

## Co se změní

Následující příkazy přijímají roční Markdown nebo roční JSON bez odhadu parametrů.
Čísla variant začínají jedničkou. Odkazy vedou k podrobnostem o omezeních.

| Otázka | Spustitelná ukázka | Omezení |
| --- | --- | --- |
| [Co udělá koruna navíc?](../../../doc/nastroje.md#citlivost-varianty) | `python3 -B tools/sensitivity.py examples/scenare/domacnost.md --varianta 1 --pole ostatni.cpPrijmy` | Porovnává okolí zadané hodnoty. |
| [Kde je nejbližší hranice?](../../../doc/nastroje.md#rezervy-do-zákonných-hranic) | `python3 -B tools/reserves.py examples/scenare/domacnost.md --varianta 1 --json` | Sleduje vybrané hranice. Obrat DPH zde pouze odhaduje. |
| [Při jakých tržbách zbude cílová částka?](../../../doc/nastroje.md#zpětný-výpočet) | `python3 -B tools/goal_seek.py examples/scenare/osvc.md --pole osvc.zivnost --cil 300000 --od 1490000 --do 1510000` | Zkontrolujte prohledaný interval, krok a `pruchod`. |
| [Kde se pořadí obrátí?](../../../doc/nastroje.md#průběh-odvodů-přes-rozsah-příjmu) | `python3 -B tools/income_profile.py examples/scenare/osvc.md --pole osvc.zivnost --od 1490000 --do 1510000` | Vzorkování může přeskočit krátký úsek. |
| [Kdy zaplatím?](../../../doc/nastroje.md#platební-kalendář) | `python3 -B tools/payment_calendar.py examples/scenare/osvc.md --varianta 1 --lhuta 4 --json` | Ověřte lhůtu, podání přehledů a údaje o zálohách. |

Pro [převzetí roční varianty](../../../doc/scenare.md#převzetí-roční-varianty) zkontrolujte
rok, nastavení korekcí a původ v `ukaz`. Pro přesun příjmů mezi roky použijte víceletý Markdown nebo JSON a
`python3 -B tools/years.py examples/scenare/roky.md --presun osvc.zivnost 10000 --z-roku 2026`.

## Propojený roční plán

V [Markdownu se subjekty](../../../doc/scenare.md#propojený-plán) se při výpočtu zachovají všechny vazby.
Příkaz `./alenka porovnej examples/scenare/dite.md --subjekt rodina --ucel dan --striktni` posoudí součet daní.
U [společníka](spolecnik.md) rozliš příjem z podílů po srážkách a kolik mu zbude za celý rok i se mzdami.
Pro [výplaty](../../../doc/fond-a-holding.md) použij `--ucel vyplaty`, pro daň jedné firmy `--ucel dppo`.
Pro výsledek po dani použij `--ucel vysledek`. [Průzkum](../../../doc/scenare.md#průzkum-celých-variant) porovná
`subjekt` podle `cil` z dokumentu, `--subjekt` a `--ucel` obojí změní. Spusť například
`./alenka spocitej examples/scenare/uroky.md --pruzkum "Rozdělení v rodině" --json --souhrn`.
V [`matice`](../../../doc/vystup.md#průzkum-celých-variant) čti `rozhodnuti`, `nejvyssiZtrata` a všechny shody
s `nejlepsi`. Průzkum samotných hodnot polí má navíc `skupiny`, ty se vždy řídí cílem z dokumentu. Zkontroluj v nich
`platne` a `nepripustne`, při prázdném `nejlepsi` vysvětli `duvod`. Při desítkách kombinací začni textovým výstupem
bez `--json`, uvede nejlepší volby i závěr. JSON vypíše všechny.
Důvody nepřípustných kombinací najdeš v `matice.kombinace[].chyba`, nedoložené zahraniční převody
v `kontrola.upozorneni` a bez `--souhrn` i v `prevody`.
Zkontroluj předpoklady a stav všech plateb. Při změně členů domácnosti nelze srovnat součty.
Cíl `nejvyssiCistyPrijem` hledá, kde zbude nejvíc. Vyžaduje `tokPoOdvodech` i při úspěšné kontrole samotných výplat.
Pro [nejnižší hrubou výplatu, po které zbude víc](spolecnik.md#když-je-otevřené-seskupení-opcí)
(`nejnizsiVyplata`) čti `rozhodnuti` v každém plánu a při porovnání výkladů `zavery` za každý režim korekcí.

Začni tím, zda výklad mění volbu. Rozliš podíl na kapitálu, podíl na zisku a jednotlivé převody.
DPH ověř přes `./alenka dph CESTA.md --subjekt ID`. Zjisti, co je už ve výsledku či v příjmech živnosti.
Pro EPO vyber jediného poplatníka přes `--subjekt ID --varianta NÁZEV` a ověř úplnost včetně záloh.

## Samostatné vstupy

Tyto nástroje mají vlastní formát. Odkazy v prvním sloupci vedou ke konkrétním zadáním.
Název `vstup.json` níže zastupuje soubor s příslušným obsahem.

| Otázka a příklad | Příkaz | Co připravit |
| --- | --- | --- |
| [Rozdělení odpočtů mezi manžele](../../../doc/plany.md#rozdělení-v-domácnosti) | `python3 -B tools/household.py vstup.json` | Dvě osoby a společné položky mimo jednotlivé varianty |
| [Výběr nákupů akcií k prodeji](../../../doc/plany.md#prodej-akcií-po-jednotlivých-nákupech) | `python3 -B tools/share_lots.py vstup.json` | Nákupy, cílovou tržbu, den prodeje, dosavadní prodeje |
| [Změna režimu na další rok](../../../doc/vstup/pausalni-rezim.md#paušální-režim-na-další-rok) | `python3 -B tools/flat_regime.py vstup.json` | Předchozí příjmy a odhad činnosti. Zeptejte se i na faktury nezaplacené na konci roku, ty zvýší základ [za rok před vstupem](../../../doc/vstup/prijmy.md#změna-způsobu-uplatnění-výdajů). |
| [Měsíční paušální záloha](../../../doc/vstup/pausalni-rezim.md#měsíční-paušální-záloha) | `model/.lake/build/bin/alenka-model pausalni-zaloha 2027 1` | Rok a pásmo přímo na příkazové řádce |
| [DPH a registrace](../../../doc/dph.md) | `model/.lake/build/bin/alenka-model dph vstup.json` | Jeden doklad, roční evidence nebo krátký seznam plnění pro registraci |
| [DPH a peníze](../../../doc/dph.md#porovnání-s-podnikáním) | `./alenka dph examples/scenare/dph.md --formy --json` | Rozlišujte inkaso, přiznanou daň a skutečné platby. |
| [Služba ze zahraničí](../../../doc/dph.md#služby-ze-zahraničí) | `./alenka dph examples/scenare/dph-software.md --json` | Dodavatel s DIČ z EU nebo jiný, den poskytnutí a platby. Čtěte `identifikovanaOsoba` a `priznani`. |
| [Služba do zahraničí](../../../doc/dph.md#služby-do-zahraničí) | `./alenka dph examples/scenare/dph-konzultace-eu.md --json` | Kdo je zákazník, jeho DIČ, druh služby a místo plnění. Čtěte `souhrnnaHlaseni`, řádky 21 a 26 a `identifikovanaOsoba`. |
| [Zboží přes hranice](../../../doc/dph.md#zboží-přes-hranice) | `./alenka dph examples/scenare/dph-zbozi.md --json` | Odkud a kam zboží putovalo, den faktury, doklad o přepravě, u dovozu celní rozhodnutí. Čtěte řádky 3, 4, 7, 8, 20 a 22, `souhrnnaHlaseni` a `identifikovanaOsoba`. |
| [Prodej spotřebitelům do EU](../../../doc/dph.md#prodej-spotřebitelům-do-eu) | `./alenka dph examples/scenare/dph-eshop.md --json` | Prodeje na dálku a digitální služby za letošek i loňsko, stát a sazba zákazníka, den přihlášky do OSS. Čtěte `prodejDoEu`, `oss` a řádek 24. |
| [Nákupy před registrací](../../../doc/dph.md#nákupy-před-registrací) | `./alenka dph examples/scenare/dph-registrace.md --json` | Den registrace, co z nákupů zbývá, a u majetku den, kdy začal sloužit. Čtěte `registrace` u nákupu a řádek 45. |
| [Změny u majetku](../../../doc/dph.md#změny-u-majetku) | `./alenka dph examples/scenare/dph-majetek.md --json` | Původní nákup s odpočtem, změny použití a den prodeje. Čtěte `uprava` u nákupu a řádek 60. |
| [Nezaplacený nákup](../../../doc/dph.md#nezaplacený-nákup) | `./alenka dph examples/scenare/dph-nezaplaceny-nakup.md --json` | Splatnost a skutečné úhrady faktur s odpočtem. Čtěte `neuhrazeneNakupy`, `neuhrazeno` u nákupů a řádky 34 a 40. |
| [Oprava odpočtu podle dodavatele](../../../doc/dph.md#když-dodavatel-opraví-svou-daň) | `./alenka dph examples/scenare/dph-oddluzeni.md --json` | Den, kdy se odběratel dozvěděl o insolvenci či jiném důvodu, neobdržená částka, opravné doklady a platby. Čtěte `neuhrazeno.zmeny` a `cekaNaDoklad` u nákupu. |
| [Nezaplacený prodej](../../../doc/dph.md#nezaplacený-prodej) | `./alenka dph examples/scenare/dph-nezaplaceny-prodej.md --json` | Splatnost, úhrady, výzvy, průběh exekuce nebo insolvence a doručení opravného dokladu. Čtěte `nedobytnost` u prodejů a řádek 33. |
| [Zrušení registrace k DPH](../../../doc/dph.md#zrušení-registrace) | `./alenka dph examples/scenare/dph-zruseni.md --json` | Poslední den plátcovství, zbylé zásoby a majetek, nezaplacené faktury. Čtěte `zruseniRegistrace` a `zruseni` u nákupů. |
| [Krácený a poměrný odpočet](../../../doc/dph.md#krácený-a-poměrný-odpočet) | `./alenka dph examples/scenare/dph-najem.md --json` | Osvobozené prodeje, účel každého nákupu, soukromý podíl a loňský vypořádací koeficient. Čtěte `kraceni` a řádky 45 a 50 až 53. |
| [Přenesení daňové povinnosti](../../../doc/dph.md#přenesení-daňové-povinnosti) | `./alenka dph examples/scenare/dph-stavba.md --json` | Druh prací nebo zboží, plátcovství obou stran a použití. Čtěte `preneseni.duvod` a řádky 10, 11, 25, 43 a 44. |
| [Kontrolní hlášení](../../../doc/dph.md#kontrolní-hlášení) | `./alenka dph examples/scenare/dph-kontrolni-hlaseni.md --json` | Právní formu plátce, čísla dokladů a DIČ. Čtěte `kontrolniHlaseni`, hlavně `lhuta`, `chybi` a `nasledna`. |
| [Přehled pro zdravotní pojišťovnu](../../../doc/vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu) | `./alenka prehled examples/scenare/prehled.md --json` | Měsíce činnosti a výjimky z minima, zaplacené zálohy, stav při podání. Čtěte `radky` a `novaZaloha`. |
| [Daň z nemovitých věcí](../../../doc/nemovitosti.md) | `./alenka nemovitosti examples/scenare/nemovitosti.md --json` | Stav k 1. lednu, výměry z katastru, koeficienty z vyhledávače Finanční správy a důvod osvobození. Čtěte `celkem`, `kraje`, `listy` a `mimoListy`. |
| [Přiznání a splátky](../../../doc/nemovitosti.md#přiznání-a-platby) | `./alenka nemovitosti examples/scenare/nemovitosti-zmeny.md --json` | Co se od posledního přiznání koupilo, prodalo nebo změnilo a kdy katastr zapsal vklad. Čtěte `podani` a `platby` u každého kraje. |
| [Samotné lhůty](../../../doc/nastroje.md#platební-kalendář) | `model/.lake/build/bin/alenka-model terminy vstup.json` | Rok, lhůtu a případné výjimky |
| [DPPO](../../../doc/dppo.md) | `model/.lake/build/bin/alenka-model dppo vstup.json`, `python3 -B tools/payment_calendar.py vstup.json --dppo` | Období, výsledek, úpravy, odpisy a zaplacené zálohy |
| [Mzda či dividenda](../../../doc/plany.md#výplata-ze-sro) | `model/.lake/build/bin/alenka-model sro vstup.json` | Rozpočet jednočlenné s.r.o. nebo samostatnou výplatu |
| [OSVČ či s.r.o.](../../../doc/plany.md#osvč-nebo-sro) | `python3 -B tools/legal_form.py vstup.json` | Porovnatelné příjmy, výdaje a druh činnosti |
| [Zpětná zkouška odhadu](../../../doc/vstup/roky.md#rok-bez-vyhlášených-parametrů) | `python3 -B tools/estimate.py vstup.json` | Známý rok a předpokládané parametry |

[Dopad návrhu zákona](../../../doc/aviza.md) lze samostatně vyhodnotit nad ročním JSON a místními podklady.

## Navazující roky

Hotové roční scénáře propoj v řadě pomocí `prevezmi "2026/plan.md" variantu "Skutečnost"`. Pro uzavřený rok můžeš použít
soukromý roční snímek, pokud chce uživatel zachovat tehdejší vstupy. Ověř v `roky[].prevzato` vybraný soubor a variantu.
Výpočet vždy používá dnešní model a přenosy řady.
U [propojené řady](../../../doc/scenare.md#propojená-řada-let) vyber přes `prevezmi` variantu pro každý rok.
Spusť `./alenka roky CESTA.md --subjekt ID --json` a ověř `prenosy`, účetní stavy a otevřené kontroly držby.

U jednotlivce je skutečné čerpání ztráty v `roky[].ztraty[].uplatneno`, zadání `uplatnit` může být vyšší. U firmy ověř
[přenosy podle ID](../../../doc/vstup/roky.md#přenosy-podle-id) a `evidenceZtrat.drivejsi` v ročním výsledku firmy. Když roční soubor spoléhá na přenos z
předešlého roku, kontroluj celou řadu.

## Zpráva pro uživatele

Samostatnou zprávu vytvoří `./alenka zprava CESTA.md --html --vystup NOVÁ.html` se stejným účelem a výběrem variant.
HTML obsahuje i rozbalené vstupy a názvy podkladů, proto patří mimo repozitář. S `--pruzkum NÁZEV` má stránka
[přepínače okolností a voleb](../../../doc/nastroje.md#zpráva-o-průzkumu). Uživateli, který chce vidět změněná pole, nabídni `./alenka porovnej CESTA.md --detail`.
V terminálu se tabulka přizpůsobuje šířce a zvolenému účelu, [další volby](../../../doc/scenare.md#výstup-v-terminálu) mění její podobu.

## Přepočet po změně podkladů nebo modelu

Chce-li uživatel uložit výsledek pro příští návštěvu, použij `./alenka snimek vytvor CESTA.md --vystup NOVÝ.json`
se stejnou volbou `--ucel` a případně `--koren`. [Snímek](../../../doc/podklady.md#snímek-výpočtu)
obsahuje soukromá čísla, patří k uživatelovým souborům. Jeho obsah nevypisuj do rozhovoru.

1. Po aktualizaci nejdřív přepočítej původní zadání přes `./alenka snimek porovnej STARÝ.json --json --souhrn`.
   V [souhrnu](../../../doc/podklady.md#stručné-porovnání-pro-agenta) srovnej `pred.kontrola` a `po.kontrola`
   pro stejný účel a variantu. Zkontroluj `nedostupne`. Změny v `poctyZmen.vety` samy o sobě nemění částku.
   Starou verzi při `verzeAlenky: null` nehádej. Původní soubor ponech beze změny.
2. Změnu plánu posuď zvlášť. Pro dvě uložená zadání použij `./alenka snimek porovnej STARÝ.json NOVÝ.json --json`.
   Příčinu změny částky ověř na řádcích obou dokladů. Zkontroluj vstupy, přenosy, korekce a pravidla.

## Soukromé soubory

U podkladů v nadřazeném adresáři použijte u `alenka` volbu `--koren` s nejmenším společným adresářem.
Doplňkové nástroje čtou Markdown s výchozím kořenem. Potřebujete-li širší kořen, použijte výstup
`preloz --koren …` uložený vedle soukromých vstupů. Cizím stranám předávejte jen to, s čím uživatel souhlasí.
Při samostatné instalaci skillu hledejte cíle odkazů pod `doc/` v projektu `lean-cz-taxes`.
