# Výkladové otázky a rozhodnutí

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md) · [Ověření](overeni.md)

U otevřených otázek uvádíme volbu modelu a její dopad. Vyřešené otázky uchováváme s datem rozhodnutí a zdrojem.

## Rychlý přehled

Stav popisuje výkladovou otázku v projektu. Shodu s konkrétním formulářem uvádíme zvlášť
v [přehledu ověření](overeni.md#pokrytí-podle-roku). Čísla odkazují na podrobné zdůvodnění níže.

| Otázka | Stav | Dopad a další ověření |
| --- | --- | --- |
| [1. Příjmy pro bonus](#1-příjem-podle--6-nebo-7-pro-nárok-na-daňový-bonus--35c-odst-4) | Otevřeno | U směsi mzdy a podnikání model příjmy sčítá. Ověřit podmínku pro každou složku. |
| [2. Úhrn prodejů](#2-co-se-počítá-do-limitu-100-000-kč-u-cenných-papírů-a-kryptoaktiv--4-odst-1-písm-t-a-zj) | Částečně vyřešeno | Pořadí testů je doloženo u cenných papírů. Zbývají kryptoaktiva a vyloučené převody. |
| [3. Mez slev](#3-slevy-podle--35ba-snižují-daň-nejvýš-na-nulu) | Vyřešeno | Běžné slevy sníží daň nejvýše na nulu. |
| [4. Limity darů](#4-základ-pro-2--a-30--u-darů--15-odst-1) | Vyřešeno | Podkladem je základ z řádku 42. Přesnost řeší otázka 9. |
| [5. Ztráty z kryptoaktiv](#5-kryptoaktiva-jako-druh-příjmu-v--10) | Otevřeno | Model počítá kryptoaktiva a převody derivátových práv. Ověřit, které další převody tvoří stejný druh příjmu. |
| [6. Znění roku 2026](#6-které-znění-platí-pro-rok-2026) | Vyřešeno | U změny důchodového minima se roční výpočet a předepsané zálohy řídí přechodným ustanovením. |
| [7. Odkaz na zrušený strop](#7-osiřelý-odkaz-v--35c-odst-7) | Otevřeno | Strop bonusu se neuplatní. Zbývá dohledat, proč odkaz v zákoně zůstal. |
| [8. Úroky ze dvou úvěrů](#8-souběh-starých-a-nových-úvěrů-na-bydlení--15-odst-4) | Částečně vyřešeno | Ověřit krácení společného stropu při souběhu dvou režimů po část roku. |
| [9. Haléře v základu](#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2) | Částečně vyřešeno | `CzFixes` zaokrouhluje procentní výdaje podle EPO. Strop odpočtu darů model nezaokrouhluje, kontrola v EPO ano. |
| [10. Saldo v paušálním režimu](#10-roční-pojistné-v-paušálním-režimu) | Částečně vyřešeno | Při plné úhradě stejného pásma je saldo nulové. Zbývá přesné rozúčtování mezi pojistná. |
| [11. Měsíce pro rozdělení](#11-rozdělení-základu-bez-započteného-měsíce) | Otevřeno | Při nenulovém základu a nulovém jmenovateli výpočet skončí chybou. |
| [12. Zálohy na daň](#12-poslední-známá-daňová-povinnost-pro-zálohy--38a) | Otevřeno | Zvýhodnění na děti může změnit počet záloh. Zbývá mj. přirážka za rok 2027. |
| [13. Splatnost zdravotního pojistného](#13-posun-splatnosti-zdravotního-pojistného-na-pracovní-den) | Otevřeno | Posun na pracovní den mění termín. Praxe pojišťoven posun podporuje. |
| [14. Dohody v roce 2027](#14-příjmy-podle--6-odst-4-a-povinnost-podat-přiznání-od-roku-2027--38g) | Otevřeno | Zahrnutí některých příjmů do limitu může změnit povinnost podat přiznání. |
| [15. Přechod na DPH](#15-zaokrouhlení-a-přechod-na-plátcovství-dph) | Otevřeno | Rozdělení DPH mezi dílčí úhrady a přenos haléřů do ročního výsledku. |
| [16. Zahraniční zápočet](#16-celé-koruny-u-zahraničního-zápočtu) | Otevřeno | Jak z přepočtených částek s haléři určit celé Kč pro příjmy, výdaje a zaplacenou daň? |
| [17. Deriváty v § 10](#17-deriváty-v--10) | Otevřeno | Které obchody lze spojit, kdy uplatnit výdaj a kam patří prémie při vypořádání akciemi? |
| [18. Kurzové rozdíly v § 10](#18-odkaz-na-písm-q-u-kurzových-rozdílů--10-odst-4-a-5) | Otevřeno | Odkazy v odst. 4 a 5 po přeznačení písmen míří na zaměstnanecké opce. Platí zbytkové písm. r)? |
| [19. Identifikovaná osoba a plátce](#19-měsíc-ve-kterém-se-identifikovaná-osoba-stane-plátcem) | Otevřeno | Jedno, nebo dvě přiznání za měsíc přechodu? Mění platbu, ne výši daně a odpočtu. |
| [20. Dvě slevy zaměstnance](#20-souběh-dvou-slev-zaměstnance-u-téhož-plátce--23o) | Otevřeno | Kdo má u téhož plátce vedle sezónní dohody i jinou práci, může mít slevu vyšší, než ukáže model. Při odměně nad limitem naopak i nižší. |
| [21. Bonus a samostatná záloha](#21-bonus-a-samostatná-záloha-od-roku-2027--35d-odst-5) | Otevřeno | Model bonusem snižuje úhrn všech záloh ze mzdy. Ověřit, zda FÚ přijme snížení i u zálohy podle § 6 odst. 4. |
| [22. Úrazové pojištění o víkendu](#22-splatnost-úrazového-pojištění-o-víkendu) | Otevřeno | Model splatnost neposouvá. Posun by termín odložil o jeden nebo dva dny, výši pojistného nemění. |
| [23. Příspěvek při více vztazích](#23-příspěvek-na-spoření-při-více-vztazích-u-zaměstnavatele) | Otevřeno | Model směny i základy u zaměstnavatele sčítá. Samostatné posouzení může příspěvek snížit nebo zrušit. |
| [24. Lhůta u starších nákupů](#24-lhůta-pro-zaplacení-u-nákupů-před-rokem-2027--74b) | Otevřeno | Nákupům z doby před rokem 2027 model nechává šest měsíců. Jiné čtení by odpočet vrátilo až o tři měsíce dřív. |
| [25. Vrácený odpočet a daň z příjmů](#25-vrácený-odpočet-z-nezaplacené-faktury-v-dani-z-příjmů) | Otevřeno | Model náklady nemění. Rozdíl nastane u dluhu, který trvá přes konec roku. |
| [26. Faktura před dodáním zboží z EU](#26-faktura-vystavená-před-dodáním-zboží-z-eu--22-a--25) | Otevřeno | Model přizná zboží už k předčasné faktuře. Jiné čtení posune daň i odpočet na dobu po dodání, výši nemění. |
| [27. Malá pohledávka po částečné úhradě](#27-limit-malé-pohledávky-po-částečné-úhradě--46) | Otevřeno | Model porovnává s limitem nezaplacený zbytek. Jiné čtení by opravu po dvou výzvách u větší faktury nedovolilo. |
| [28. Platba po snížení z obou důvodů](#28-platba-po-snížení-odpočtu-z-obou-důvodů--74b) | Otevřeno | Model platbou obnoví nejdřív odpočet vrácený kvůli lhůtě. Jiné čtení by část zvýšení odložilo do doručení opravného dokladu. |
| [29. Záloha na zboží do EU](#29-záloha-na-zboží-prodané-do-jiného-státu-eu--24a) | Otevřeno | Model zálohu nepřizná a celý prodej zařadí do čtvrtletí dodání. Jiné čtení by část daně přesunulo do dřívějšího přiznání OSS. |
| [30. Den srážky o víkendu](#30-den-srážky-z-podílu-o-víkendu--38d) | Otevřeno | Model den srážky neposouvá a odvod čeká o měsíc dřív. Výše daně se nemění. |
| [31. Podnikání v zemědělské jednotce](#31-jiné-podnikání-v-části-zemědělské-jednotky--11a) | Otevřeno | Model podle pokynů daň nezvyšuje. Podle zákona by mohla být vyšší o 14,50 Kč za 1 m² upravené plochy. |
| [32. Stavební pozemek na orné půdě](#32-osvobození-zemědělského-pozemku-u-stavebního-pozemku--4) | Otevřeno | Model osvobození vyhláškou u stavebního pozemku nepřijme. Podle textu zákona by daň z něj mohla odpadnout. |
| [33. Přihláška do OSS o víkendu](#33-konec-lhůty-pro-přihlášku-do-oss-o-víkendu--110p) | Otevřeno | Model poslední den lhůty neposouvá. Po něm registrace začne až dalším čtvrtletím a prodeje do té doby se daní přímo ve státech zákazníků. |
| [34. Ztráta a solidární zvýšení](#34-ztráta-z-minulých-let-a-solidární-zvýšení-v-roce-2020--16a) | Částečně vyřešeno | Rok 2020: ztrátu z minulých let model odečte podle rozsudku NSS, pokyny k přiznání ji pomíjejí. Zbývá určit, jak ji rozdělit mezi § 7 a § 8 až 10. |
| [35. Pojistné zaplacené po víkendu](#35-pojistné-zaměstnavatele-a-konec-lhůty-o-víkendu--24-odst-2-písm-f) | Otevřeno | Model den neposouvá. Pojistné zaplacené v pondělí po víkendovém konci lhůty uzná až v dalším období. |
| [36. Zápočet a daňový bonus](#36-zápočet-zahraniční-daně-a-daňový-bonus--35c-odst-3) | Otevřeno | Model odečte zápočet před slevami podle formuláře. Doslovné čtení by dalo nižší nebo žádný bonus. |
| [37. Souhrnné hlášení a den dodání](#37-období-souhrnného-hlášení-a-den-dodání-zboží--102) | Otevřeno | Model přejde na měsíční hlášení podle dne, ke kterému se dodání přiznává. Jiné čtení by přešlo podle dne dodání, tedy i o čtvrtletí dřív. Daň se nemění. |
| [38. Příspěvek oznámený v roce 2025](#38-příspěvek-na-spoření-oznámený-už-v-roce-2025--4) | Otevřeno | Model k oznámení z roku 2025 nepřihlíží. Jiné čtení by příspěvek přiznalo už za leden 2026. |
| [39. Pojistné při přechodu na hospodářský rok](#39-pojistné-zaměstnavatele-při-přechodu-na-hospodářský-rok--24-odst-2-písm-f) | Otevřeno | Model uzná jen pojistné zaplacené do konce měsíce po skončení období. Jiné čtení dává čas až do termínu přiznání. |
| [40. Odpočet DPH a víkend na konci lhůty](#40-konec-lhůty-pro-odpočet-dph-o-víkendu--73-a--74b) | Otevřeno | U nároků z roku 2026 model nabízí odpočet naposledy za listopad 2028. Jiné čtení by přidalo prosinec. |
| [41. První splátka za podíl](#41-výdaje-u-první-splátky-za-podíl--10-odst-5) | Otevřeno | Model od splátky odečte jen poměrnou část výdajů. Jiné čtení by v roce první splátky odečetlo víc a daň by mohla odpadnout. |
| [42. Roční maximum u více zaměstnavatelů](#42-roční-maximum-sociálního-pojistného-u-více-zaměstnavatelů--15a) | Otevřeno | V modelu přestane srážet i odvádět ten zaměstnavatel, u kterého mzda maximum přesáhne. Podle jiného čtení by oba odváděli z celé mzdy a svou část by firma zpět nedostala. |
| [43. Sleva nad ročním maximem](#43-sleva-zaměstnavatele-nad-ročním-maximem--7b) | Otevřeno | Model počítá slevu 5 % jen z části mzdy, ze které se ještě platí pojistné. Jiné čtení dává slevu vyšší. |
| [44. Zdravotní záloha pod minimem](#44-záloha-osvč-na-zdravotní-pojištění-pod-letošním-minimem--8) | Částečně vyřešeno | Model žádá aspoň letošní minimální zálohu jako VZP. Podle textu zákona by stačila nižší záloha z loňska. Roční pojistné se nemění. |
| [45. Roční maximum a úrazové pojištění](#45-roční-maximum-a-úrazové-pojištění--12-vyhlášky-č-1251993-sb) | Částečně vyřešeno | Model podle obou pojišťoven roční maximum neuplatní. Doslovné čtení by pojistné u vysokých mezd snížilo. |
| [46. Novela DPH z roku 2021](#46-novela-dph-z-roku-2021-a-starší-nákupy-čl-ii-bod-1-zákona-č-3552021-sb) | Otevřeno | Kdo zrušil registraci od října 2021, vrací v modelu odpočet i z nezaplacených nákupů z doby před červencem 2021. Podle jiného čtení by ho vracet nemusel. |
| [47. Staré faktury v paušálním režimu](#47-staré-faktury-zaplacené-v-paušálním-režimu--2a) | Otevřeno | Faktury zdaněné už za rok před vstupem počítáme při zaplacení do pásma. Jiné čtení by někomu dovolilo nižší pásmo. |

## 1. „Příjem podle § 6 nebo 7“ pro nárok na daňový bonus (§ 35c odst. 4)

> Daňový bonus může uplatnit poplatník, který ve zdaňovacím období měl příjem podle § 6 nebo 7 alespoň ve výši
> šestinásobku minimální mzdy.

- **Čtení A (model):** součet příjmů podle § 6 a § 7.
- **Čtení B:** šestinásobek musí dosáhnout příjem z jednoho z paragrafů.
- **Dopad:** v příkladu za rok 2026 u smíšených příjmů, kdy je každá složka pod 134 400 Kč a součet činí alespoň 134 400
  Kč. Při 67 200 Kč ze zaměstnání a 67 200 Kč ze živnosti model přizná roční bonus 15 204 Kč na jedno dítě. Věta
  `bonus_threshold_cliff` platí podle obou čtení (počítá jen se zaměstnáním).

## 2. Co se počítá do limitu 100 000 Kč u cenných papírů a kryptoaktiv (§ 4 odst. 1 písm. t a zj)

**Cenné papíry: vyřešeno 9. 12. 2026.** Finanční správa u příjmu z převodu cenného papíru „nejprve posuzuje výši příjmu
a následně dobu držby (časový test)“ a obě osvobození nedovoluje kombinovat. Do ročního úhrnu proto patří i prodeje,
které by jinak osvobodila doba držby. U dlouhodobého prodeje za 90 000 Kč a krátkodobého za 20 000 Kč se testuje 110 000
Kč. Při pořizovací ceně krátkodobé pozice 12 000 Kč vstoupí do § 10 její zisk 8 000 Kč. Věty o jediném prodeji mají v
obou testech stejné vstupy. [Finanční správa, Ostatní příjmy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/ostatni)

**Kryptoaktiva: analogie modelu, otevřeno.** Písm. zj) a zk) mají stejnou stavbu jako písm. t) a u), včetně slov „jejich
úhrn u poplatníka“. Pořadí testů ale Finanční správa u kryptoaktiv neuvádí. Článek Komory daňových poradců z 5. 2. 2026
dokládá tříletý test, limit 100 000 Kč počítaný z příjmů a strop 40 mil. Kč. Pořadí testů ani započtení dlouhodobých
prodejů do úhrnu neřeší. [Komora daňových poradců](https://www.kdpcr.cz/pro-media/temata-a-komentare/prodali-jste-kryptomeny-jak-se-pocita-casovy-test-pro-danove-osvobozeni)

- **Čtení A (model):** do úhrnu kryptoaktiv patří i převody osvobozené dobou držby, stejně jako u cenných papírů.
- **Čtení B:** dlouhodobé převody se do úhrnu nepočítají.
- **Dopad:** jen při souběhu dlouhodobých a krátkodobých převodů, kdy limit překročí až jejich součet. V příkladu výše
  zdaní čtení A zisk 8 000 Kč, podle čtení B je krátkodobý prodej za 20 000 Kč osvobozen.

**Převody vyloučené z osvobození: otevřeno pro oba druhy.** Osvobození se nevztahuje na majetek, který je nebo byl
v obchodním majetku, do tří let od ukončení činnosti. Zákon neříká, zda se takový příjem počítá do úhrnu ostatních
převodů. Elektronický peněžní token vyjímá písm. zj) přímo z kryptoaktiv, jejichž úhrn se testuje.

- **Čtení A (model):** vyloučené převody (`cpBezTestu`, `kryptoBezTestu`) se zdaní vždy a do výchozího úhrnu
  nevstupují. Kdo je do úhrnu počítat chce, zadá `cpUhrn` nebo `kryptoUhrn` včetně nich.
- **Čtení B:** vyloučené převody se do úhrnu počítají.
- **Dopad:** běžný prodej cenných papírů za 80 000 Kč (pořízeno za 50 000 Kč) a vyloučený prodej za 30 000 Kč
  (pořízeno za 20 000 Kč). Čtení A zdaní 10 000 Kč, čtení B při úhrnu 110 000 Kč celých 40 000 Kč.

Při [druhém čtení zákona](overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6 podle čtení B a označili ho za
sporné. U kryptoaktiv osvobozených dobou držby odpověděli všichni podle čtení A, spornou odpověď v tom viděl jen Claude
Opus.

## 3. Slevy podle § 35ba snižují daň nejvýš na nulu

Vyřešeno 9. 12. 2026. Podle § 35c odst. 2 se sleva na dítě uplatní do výše daně po předchozích slevách. Pokyny k
přiznání za rok 2026 pro řádek 71 výslovně předepisují při záporném rozdílu nulu. To odpovídá výpočtu
`max(daň § 16 − slevy, 0)`. [§ 35c odst. 2](../sources/esbirka/sb-1992-586/2026-08-01.md), [pokyny, ř. 71](https://www.zakonyprolidi.cz/disk/cs/file/2025/2025c386z0386p002u002.pdf)

## 4. Základ pro 2 % a 30 % u darů (§ 15 odst. 1)

Vyřešeno 9. 12. 2026. § 15 odst. 1 vztahuje dolní hranici darů k základu daně. Podle řádku 46 se obě procentní hranice
počítají ze základu na řádku 42, včetně zaměstnání a před dalšími odpočty. Zvýšený strop pro rok 2026 stanoví zákon č.
128/2022 Sb. [§ 15 odst. 1](../sources/esbirka/sb-1992-586/2026-08-01.md), [§ 1 zvláštního zákona](../sources/esbirka/sb-2022-128/2025-02-11.md), [pokyny, ř. 46](https://www.zakonyprolidi.cz/disk/cs/file/2025/2025c386z0386p002u002.pdf)

## 5. Kryptoaktiva jako druh příjmu v § 10

GFŘ řadí soukromý převod kryptoměny mimo podnikání mezi úplatné převody jiné věci podle § 10 odst. 1 písm. b) bodu 3 a
výdaje připouští „pouze do výše tohoto příjmu“. Informace je z 30. 3. 2022. Je starší než osvobození podle § 4 odst. 1
písm. zj) a zk) a zmiňuje ještě dřívější limit 30 000 Kč. Dokládá zařazení příjmu, ne způsob sčítání.
[Informace GFŘ k transakcím s kryptoměnami, část 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Info_kryptomeny_GFR.pdf)

Sčítání popisují pokyny k příloze č. 2 přiznání za rok 2026: „Každý jednotlivý druh příjmů se uvádí v tabulce
samostatně. Jestliže jste ve zdaňovacím období prodal např. dva obytné domy a současně několik cenných papírů, jedná se
o dva druhy příjmů, z nichž se každý posuzuje samostatně.“ Úhrn je součet kladných rozdílů, „protože případnou ztrátu z
jednoho druhu příjmu nelze kompenzovat s jiným druhem příjmů“. Model proto za rok sečte příjmy a uznatelné výdaje všech
zdanitelných převodů kryptoaktiv a až potom omezí ztrátu podle § 10 odst. 4. Cenné papíry jsou samostatný druh podle
bodu 2, v příloze s označením D. [Pokyny k příloze č. 2, oddíl 2](https://www.zakonyprolidi.cz/disk/cs/file/2025/2025c386z0386p002u004.pdf)

**Otevřeno.** Které další zdanitelné převody jiných věcí patří pro § 10 odst. 4 do téhož druhu příjmu? Příloha č. 2
rozlišuje druhy A až H a kryptoaktiva mezi nimi zvlášť neuvádí. Pro převody věcí má vedle prodeje nemovitostí (B) a
cenných papírů (D) jen prodej movitých věcí (C). Model v této skupině počítá kryptoaktiva a podle většiny výkladů
[jednotlivých kontraktů](kontrakty.md#porovnání-dopadu-na-daň) i převody derivátových práv. Při budoucím rozšíření je třeba rozhodnout rozsah skupiny před
započtením výdajů. Samostatné omezení ztráty na každé jednotlivé věci může změnit základ.

## 6. Které znění platí pro rok 2026

Vyřešeno 9. 12. 2026 pro kalendářní rok 2026.

- Zákony č. 586/1992, 592/1992 a 155/1995 Sb. měly během roku více znění. Liší se jen v ustanoveních, která výpočet
  nepoužívá: § 15b, § 38h odst. 10 a § 39 zákona o daních z příjmů, § 21b a § 22a zákona o pojistném na zdravotní
  pojištění a v odkazu na zákon o státních zaměstnancích v zákoně o důchodovém pojištění. Všechna znění účinná v daném
  roce určuje [manifest](../sources/README.md#jak-ověřit-původ-a-úplnost). `just check` ověřuje, že má každý citovaný
  uzel ve všech stejný text.
- U zákona č. 589/1992 Sb. snížil zákon č. 90/2026 Sb. od 1. 7. v § 14 odst. 5 nejnižší měsíční vyměřovací základ OSVČ s
  hlavní činností ze 40 % na 35 % průměrné mzdy. Model cituje obě podoby. Roční vyměřovací základ počítá ve všech
  měsících z 35 %, protože tak stanoví čl. II bod 5 novely. Minimální zálohy za leden až červen počítá podle čl. II bodu
  1 ze 40 %. [Znění od 1. 1.](../sources/esbirka/sb-1992-589/2026-01-01.md),
  [od 1. 7.](../sources/esbirka/sb-1992-589/2026-07-01.md),
  [zákon č. 90/2026 Sb.](../sources/esbirka/sb-2026-90/2026-07-01.md)
- Zákon č. 180/2026 Sb. mění mimo jiné § 16ab a přidává slevy podle § 35ba odst. 1 písm. f) až h). Účinnost těchto změn
  nastává 1. 1. 2027. Podle § 31 bodu 1 se na dříve započaté období použije dosavadní znění. Výpočet za rok 2026 proto
  používá původní slevy. [Přechodné ustanovení a § 36](../sources/esbirka/sb-2026-180/2027-01-01.md)
- Změnu § 35c odst. 4 přináší zákon č. 360/2025 Sb., čl. VI bod 33. Čl. XXXIV písm. f) váže tento bod na 1. 1. 2027. Pro
  příjmový test bonusu za rok 2026 platí dosavadní výjimka pro postup podle § 36 odst. 6 nebo 7.
  [Novelizační bod a účinnost](../sources/esbirka/sb-2025-360/2027-01-01.md)

## 7. Osiřelý odkaz v § 35c odst. 7

„Maximální výše daňového bonusu podle odstavce 3 zůstává zachována“, ale odstavec 3 maximum od 1. 1. 2021
neobsahuje. Kontrola ověřuje odstranění původního stropu 60 300 Kč, celé nové znění odstavce 3 a odkaz
v odstavci 7 ve všech 30 zněních od 3. 11. 2020 do 1. 1. 2027. [Přehled verzí a doslovná znění](../sources/esbirka/bonus-history.json)

Model bonus neomezuje. Zabývala se osiřelým odkazem například důvodová zpráva k novele, která strop zrušila?

## 8. Souběh starých a nových úvěrů na bydlení (§ 15 odst. 4)

Přechodné ustanovení zákona č. 386/2020 Sb. ponechává bytovým potřebám obstaraným před 1. 1. 2021 dosavadní limit 300
000 Kč. Souběh s novým úvěrem výslovně neřeší. Podle metodiky Finanční správy se nejdřív uplatní nové úvěry do 150 000
Kč a součet úroků ze všech úvěrů do 300 000 Kč. Model tento postup přebírá. [Informace Finanční správy](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf),
[čl. IV body 3 a 4](../sources/esbirka/sb-2020-386/2021-01-01.md)

**Otevřeno.** Jak se společný strop krátí, když domácnost platila úroky jen po část roku? Metodika uvádí jen
celoroční příklady. Dosavadní § 15 odst. 4 krátí „tuto maximální částku“ na dvanáctiny „za každý měsíc placení
úroků“. [Znění k 3. 11. 2020](../sources/esbirka/sb-1992-586/2020-11-03.md)

- **Čtení A (model):** strop 300 000 Kč se krátí podle počtu měsíců, ve kterých domácnost platila úroky
  z kteréhokoli úvěru. Vstup `urokyDomacnostMesicu` tento počet udává. Bez něj knihovna předpokládá úplný překryv
  obou období, CLI údaj při souběhu po část roku vyžaduje.
- **Čtení B:** krátí se jen limit každého režimu zvlášť a společný strop zůstává 300 000 Kč.
- **Dopad:** jen při souběhu, kdy oba úvěry trvaly kratší dobu než rok. Při šesti společných měsících, úrocích
  75 000 Kč z nového a 150 000 Kč ze starého úvěru dává čtení A odpočet 150 000 Kč a čtení B 225 000 Kč. Navazují-li
  obě období na sebe, vychází 225 000 Kč podle obou čtení (věta `mixed_interest_partial_year`).

## 9. Přesnost mezivýsledků před zaokrouhlením základu (§ 16 odst. 2)

> Daň se vypočte ze základu daně sníženého o nezdanitelné části základu daně a o odčitatelné položky od základu
> daně a zaokrouhleného na celá sta Kč dolů

Paušální výdaje ani strop darů nemusí vyjít na celé koruny. [§ 16 odst. 2](../sources/esbirka/sb-1992-586/2026-08-01.md#-16)
zaokrouhluje až snížený základ na stovky dolů. [§ 146 odst. 3 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-146)
stanoví pro výpočty s ukazateli přesnost na dvě desetinná místa a zakazuje postupné zaokrouhlování.
[Pokyny k přiznání](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2) i
[k příloze č. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_22.pdf#page=2) zároveň vyžadují
uvádět částky v celých Kč.

**Částečně vyřešeno 21. 12. 2026.** U procentních výdajů podle § 7 a § 9 máme pro roky 2020 až 2026
[doložený postup EPO](#výdaje-procentem-a-dopad-na-pojistné). Podle [rozhodnutí 0011](rozhodnuti/0011-2026-12-12-korekce-formularu.md) ho reprodukují [korekce `formular.vydaje-7` a `formular.vydaje-9`](../model/CzFixes/Formulare/Zdp/Dpfo.lean). U
[stropu odpočtu darů](#strop-darů-v-přiznání-za-roky-2025-a-2026) zůstává otevřené, jak převést haléře na celé koruny. Částku zadává poplatník a EPO ji v ověřených
případech převzalo beze změny. Protokol chyb ji porovná se stropem zaokrouhleným na celé koruny.

- **Čtení A (čistý model):** mezivýsledky zůstávají přesné zlomky koruny až do zaokrouhlení sníženého základu na stovky.
- **Čtení B (celé koruny):** každý řádek přiznání se uvede v celých Kč, tedy i výdaje procentem z příjmů a odpočet
  darů.
- **Výchozí výpočet** používá čtení B u procentních výdajů a čtení A u stropu darů. Volbou `"korekce": "zadne"`
  zachováte přesné částky i u výdajů. Samotné chování EPO neurčuje, jaké zaokrouhlení vyžaduje zákon.
- **Dopad:** snížený základ se může lišit o jednu stovku, daň podle § 16 tedy o 15 Kč (v horním pásmu o 23 Kč),
  a to oběma směry. Při mzdě 300 142 Kč a daru 100 000 Kč odečte model 90 042,60 Kč a zdaní 210 000 Kč. V celých
  Kč strop dodrží nejvýše 90 042 Kč, základ pak vyjde 210 100 Kč a daň o 15 Kč vyšší (věta `fractional_gift_cap`).
  Při mzdě 300 097 Kč, živnosti 4 Kč a nájmu 2 Kč dá čistý model základ 300 100 Kč (věta `combined_business_and_rent`).
  Kdyby se oba výdaje zaokrouhlily nahoru, vyšel by základ 300 000 Kč a daň o 15 Kč nižší.
- **Dopad na pojistné OSVČ:** zdravotní i důchodové pojistné se liší nejvýše o 1 Kč. Výjimkou je účast na
  důchodovém pojištění při vedlejší činnosti, o které rozhoduje jediná koruna dílčího základu § 7. Živnost
  s příjmy 293 801 Kč a paušálem 60 % má přesný dílčí základ 117 520,40 Kč, pod rozhodnou částkou 117 521 Kč, a
  pojistné nulové. Při zaokrouhlení výdajů dolů by vyšel základ 117 521 Kč a pojistné 18 877 Kč (věta
  `fractional_base_below_threshold_2026`). S korekcí podle EPO dosáhne živnost této hranice až při příjmech
  293 802 Kč (věta [`secondary_threshold_2026`](../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean)).

### Strop darů v přiznání za roky 2025 a 2026

[§ 1 odst. 1 zákona č. 128/2022 Sb.](../sources/esbirka/sb-2022-128/2025-02-11.md#-1) omezuje odpočet na 30 % základu.
Jak převést vypočtený strop na celé koruny, neuvádí
[pokyn GFŘ D-59 k § 15 odst. 1, str. 16](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=16),
ani pokyny k oběma přiznáním. Směr zaokrouhlení stanoví až u sníženého základu daně.

| Přiznání | Strop odpočtu | Zaokrouhlený základ | Pokyny 2025 | Pokyny 2026 |
| --- | --- | --- | --- | --- |
| Plné | ř. 46 do 30 % ř. 42 | ř. 56 | [vzor 33](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_33.pdf#page=2) | [vzor 34](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2) |
| Zjednodušené | ř. 25 do 30 % ř. 24 | ř. 32 | [vzor 10](https://financnisprava.gov.cz/assets/tiskopisy/5405-D-1_10.pdf#page=2) | [vzor 11](https://financnisprava.gov.cz/assets/tiskopisy/5405-D-1_11.pdf#page=2) |

V obou strukturách EPO,
[DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7) a
[DPFZC2](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFZC2), má uplatněný
odpočet (`kc_op15_8`) nula desetinných míst.
[Tiskopis pro rok 2026](https://financnisprava.gov.cz/assets/tiskopisy/5405_30.pdf) je statické PDF. Při základu
300 142 Kč a daru 100 000 Kč činí strop 90 042,60 Kč, model ho odečte přesně a po slevě mu vyjde daň 660 Kč. EPO
převzalo každou částku, kterou poplatník zadal.

| Zadaný odpočet | Zaokrouhlený základ | Daň po slevě | Proti modelu |
| ---: | ---: | ---: | --- |
| 90 043 Kč | 210 000 Kč | 660 Kč | shodně, strop překročen o 40 haléřů |
| 90 042 Kč | 210 100 Kč | 675 Kč | o 15 Kč více, 60 haléřů stropu nevyužito |
| 100 000 Kč | 200 100 Kč | 0 Kč | odpočet nad zákonným stropem |

Stejně počítalo plné přiznání za rok [2025](../validation/formulare/dpfdp7.json) (ověřeno 9. 12. 2026) a
[2026](../validation/formulare/dpfdp7-prilohy.json) i [zjednodušené za rok 2026](../validation/formulare/dpfzc2.json)
(obě ověřena 12. 12. 2026). Přepočet ani kontrola stránky na překročení stropu neupozornily.

**Upozorní na něj až protokol chyb a strop přitom zaokrouhlí matematicky na celé koruny.** Vyšší odpočet označí za
závažnou propustnou chybu 1502, podání nezablokuje. Plné i zjednodušené přiznání za rok 2025 dopadlo 29. 12. 2026
v EPO 52.2.1.13292 stejně, poslední řádek tabulky jsme zkoušeli jen v plném.

| Základ | Přesný strop | Zadaný odpočet | Protokol chyb |
| ---: | ---: | ---: | --- |
| 300 141 Kč | 90 042,30 Kč | 90 043 Kč | chyba 1502, strop uvádí jako 90 042 Kč |
| 300 142 Kč | 90 042,60 Kč | 90 043 Kč | bez chyby |
| 300 142 Kč | 90 042,60 Kč | 90 044 Kč | chyba 1502, strop uvádí jako 90 043 Kč |
| 300 145 Kč | 90 043,50 Kč | 90 044 Kč | bez chyby |

Protokol dokládá, jaký odpočet formulář přijme bez výhrad. Samotnou částku dál určuje poplatník, korekci stropu proto
modul `CzFixes.Formulare` neobsahuje. Pro určení postupu správce daně hledáme jeho výslovný výklad nebo úřední příklad,
ve kterém je známá hodnota daru, strop vychází na haléře a zdroj uvádí maximální odpočet nebo výslednou daň rozlišující
obě čtení.

### Výdaje procentem a dopad na pojistné

- **Výdaje procentem z příjmů ve formuláři** (ověřeno za roky 2020 až 2026). Přílohy č. 1 a č. 2 dopočítávají výdaje
  samy a zapisují je v celých Kč, zaokrouhlené matematicky. Dílčí základ pak vychází v celých Kč. U výdajů procentem
  tedy formulář postupuje podle čtení B. Záznamy běhů za roky [2020](../validation/formulare/dpfdp5-prilohy.json), [2021 až 2023](../validation/formulare/dpfdp6-prilohy.json) a [2024 až 2026](../validation/formulare/dpfdp7-prilohy.json)

  | Příjmy a sazba | Přesné výdaje | Výdaje ve formuláři | Dílčí základ ve formuláři | Dílčí základ v čistém modelu |
  | --- | ---: | ---: | ---: | ---: |
  | živnost 263 799 Kč, 60 % | 158 279,40 Kč | 158 279 Kč | 105 520 Kč | 105 519,60 Kč |
  | nájem 300 005 Kč, 30 % | 90 001,50 Kč | 90 002 Kč | 210 003 Kč | 210 003,50 Kč |
  | živnost 279 339 Kč, 60 % | 167 603,40 Kč | 167 603 Kč | 111 736 Kč | 111 735,60 Kč |
  | živnost 279 338 Kč, 60 % | 167 602,80 Kč | 167 603 Kč | 111 735 Kč | 111 735,20 Kč |
  | nájem 400 005 Kč, 30 % | 120 001,50 Kč | 120 002 Kč | 280 003 Kč | 280 003,50 Kč |

  Základ 111 736 Kč je rozhodnou částkou vedlejší činnosti roku 2025. Přehled ČSSZ z něj podle tabulky níže vyměří
  pojistné 17 948 Kč, kdežto model s přesným základem 111 735,60 Kč účast nezakládá. Při příjmech 293 801 Kč v roce 2026
  dá výchozí režim výdaje 176 281 Kč a základ 117 520 Kč, tedy bez účasti stejně jako čistý model. Při 293 802 Kč už
  vyjde 117 521 Kč a pojistné 18 877 Kč. Čistý základ 117 520,80 Kč účast nezakládá. Při mzdě 600 000 Kč potvrdila
  příloha č. 1 EPO za rok 2026 oba základy. Ověřit ještě zbývá přenos částek do přehledu ČSSZ za tentýž rok.

- Ověření v živém přehledu ČSSZ za rok 2025 (OSVC_2025 v1.04, 9. 12. 2026) ukázalo následující hodnoty. Při přepnutí
  modelu na rok 2025 souhlasí všechny porovnávané řádky. Poslední sloupec zachovává srovnání stejného vstupu s rokem
  2026. Řádky 31 a 32.1 obsahují vyměřovací základ a pojistné. [Záznam vstupů a řádků](../validation/formulare/cssz-osvc.json), [přehled ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025)

  | Činnost po celý rok | Dílčí základ § 7 | Ř. 31 v roce 2025 | Ř. 32.1 v roce 2025 | Pojistné v modelu 2026 |
  | --- | ---: | ---: | ---: | ---: |
  | Hlavní | 373 953 Kč | 205 675 Kč | 60 058 Kč | 60 058 Kč |
  | Vedlejší | 111 735 Kč | 0 Kč | 0 Kč | 0 Kč |
  | Vedlejší | 111 736 Kč | 61 464 Kč | 17 948 Kč | 0 Kč |
  | Vedlejší | 117 520 Kč | 64 636 Kč | 18 874 Kč | 0 Kč |
  | Vedlejší | 117 521 Kč | 64 637 Kč | 18 875 Kč | 18 877 Kč |

  V roce 2026 vstupuje u vedlejší činnosti do pojistného nejméně 64 644 Kč za celý rok účasti. V roce 2025 činilo
  minimum 61 464 Kč a účast vznikala od 111 736 Kč. Hranici 117 521 Kč pro rok 2026 potvrzuje přímo ČSSZ.
  [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)

### Další ověření

Po zveřejnění [přehledu ČSSZ za rok 2026](../BACKLOG.md#sledovat) zbývá ověřit pojistné při hlavní činnosti a na obou stranách hranice účasti
při vedlejší činnosti. Kontrolu stropu darů zbývá zopakovat za rok 2026. Přiznání lze podat až od 1. 1. 2027. Do té doby
EPO hlásí kritickou chybu 358 a propustné chyby nevypíše.

## 10. Roční pojistné v paušálním režimu

Paušální záloha obsahuje zálohy na obě pojistná. Každá se zaokrouhluje nahoru, i když zákon o pojistném na zdravotní
pojištění zaokrouhlení zálohy výslovně neupravuje (§ 2 odst. 2 a § 8a zákona č. 592/1992 Sb.). Je-li daň rovna paušální
dani, určí se pojistné z ročního vyměřovacího základu pásma (§ 5b odst. 3 a § 7 odst. 1 písm. e) bod 1 a odst. 3 zákona
č. 589/1992 Sb., § 3a odst. 5 až 7 a § 2 zákona č. 592/1992 Sb.). Jako vyměřené pojistné ho evidují § 38la odst. 3 a §
38lj zákona o daních z příjmů. Se „částí záloh převyšující pojistné“ poplatníků, jejichž daň je rovna paušální dani,
počítá § 20 odst. 2 písm. d) zákona č. 592/1992 Sb. Finanční správa zveřejnila výši měsíčních záloh i postup pro
poplatníka, který splní podmínky režimu. [FS – obecné informace, placení paušálních záloh](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace),
[ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/osvc-v-pausalnim-rezimu)

**Pro poplatníka je výsledek při stejném pásmu a řádné úhradě všech předepsaných záloh 0 Kč.** Finanční správa při
splnění těchto podmínek uvádí, že na konci roku nevzniká doplatek ani přeplatek. Takto dopad plateb popisuje i důvodová
zpráva k zavedení tří pásem. [Finanční správa – placení záloh](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace), [Ministerstvo financí, důvodová zpráva, str. 8](https://mf.gov.cz/assets/attachments/2022-05-09_Duvodova-zprava-MPR-danove-zakony.pdf#page=8)

| Pásmo v roce 2026 | Roční daň a pojistná podle modelu | Dvanáct záloh | Rozdíl ročního modelu proti zálohám | Saldo při řádné úhradě stejného pásma podle FS |
| --- | ---: | ---: | ---: | ---: |
| I | 109 928 Kč | 109 944 Kč | −16 Kč | 0 Kč |
| II | 200 936 Kč | 200 940 Kč | −4 Kč | 0 Kč |
| III | 325 666 Kč | 325 668 Kč | −2 Kč | 0 Kč |

V prvním pásmu se při výpočtu z ročního základu zaokrouhlí důchodové pojistné na 69 064 Kč a zdravotní na 39 664 Kč.
Zálohy ve výši 5 756 Kč a 3 306 Kč dají za dvanáct měsíců 69 072 Kč a 39 672 Kč. Při stejné délce účasti v témže pásmu
je rozdíl obou postupů menší než 2 Kč za měsíc (věta `settlement_bounds`). Tabulka CLI také porovná zůstatek peněz po
ročních modelových částkách se zůstatkem po zaplacení předepsaných záloh.

Otevřené zůstává přesné rozúčtování zaokrouhlení mezi obě pojistná v evidenci správce daně. Podklady pro poplatníka
neuvádějí samostatné roční předpisy. Při oznámení jiné výše daně se vypořádá rozdíl mezi pásmy. Při vyšší úhradě po
zpětné červencové změně prvního pásma FS samostatně potvrdila přeplatek 4 932 Kč za šest měsíců. Při nesplnění § 7a se
skutečné zálohy zúčtují v přiznání a obou přehledech. [FS – oznámení jiné výše daně](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok), [FS – změna záloh od 1. 7. 2026](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/zmena-pausalnich-zaloh-pro-prvni-pasmo-od-1-7-2026-4578)

## 11. Rozdělení základu bez započteného měsíce

Při hlavní i vedlejší činnosti v témže roce se základ dělí podle počtu započtených měsíců. Co použít, pokud se pro účast
podle § 10 odst. 2 nebo pro pojistné podle § 5b odst. 1 a 2 vyloučily všechny měsíce a OSVČ přesto vykázala nenulový
dílčí základ § 7? Obě ustanovení předepisují dělení počtem měsíců. Pokyny ČSSZ k řádku 23 přehledu za rok 2025 popisují
tentýž podíl. [§ 10 zákona č. 155/1995 Sb.](../sources/esbirka/sb-1995-155/2026-11-01.md#-10) · [§ 5b zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#-5b) · [Pokyny ČSSZ, řádky 22 až 24](https://eportal.cssz.cz/documents/20122/35805/OSVC_2025_Pokyny%2Bk%2Bvypln%C4%9Bn%C3%AD.pdf#page=2)

Nulový základ model přiřadí oběma druhům jako nulu. U nenulového základu a nulového jmenovatele CLI označí dotčenou
variantu chybou. Pro určení podílů v tomto případě zbývá ověřit postup ČSSZ.

## 12. Poslední známá daňová povinnost pro zálohy (§ 38a)

Otevřeno. Podle § 38a odst. 1 se výše a periodicita záloh určí z poslední známé daňové povinnosti. Poplatník z ní
vyloučí příjmy a výdaje podle § 10 a nezahrnuje do ní daň ze samostatného základu podle § 16a. Zákon neříká, zda jde o
daň před slevou na děti, nebo po ní. Pokyn Finanční správy, který by ji přiřadil k řádku přiznání, jsme nedohledali.

- **Čtení A (model):** daň po slevách podle § 35ba a po slevě na děti, tedy částka odpovídající dani poplatníka bez
  samostatného základu. Daňový bonus ji nesnižuje pod nulu.
- **Čtení B:** daň po slevách podle § 35ba před slevou na děti.
- **Dopad:** jen u poplatníků se zvýhodněním na děti. Při dani 59 160 Kč a dvou dětech (37 524 Kč) vychází podle čtení A
  21 636 Kč a zálohy nevzniknou. Podle čtení B by vznikly dvě zálohy po 23 700 Kč.
- **Elektronický formulář** (ověřeno 12. 12. 2026 na období 2025): stránka Zálohy přiznání odpovídá čtení A. Při dani 59
  160 Kč po slevách podle § 35ba a dvou dětech, tedy 21 636 Kč po slevě na děti, uvádí, že poslední známá daňová
  povinnost nepřesáhla 30 000 Kč a zálohy se neplatí. Příjmy § 10 vylučuje a při mzdě od 15 % do 50 % základu dává
  poloviční zálohy shodně s modelem. Při zápočtu zahraniční daně vychází stejně jako model z daně po zápočtu.
- **Podíl příjmů ze zaměstnání.** Test 15 % a 50 % podle [§ 38a odst. 5](../sources/esbirka/sb-1992-586/2026-08-01.md#-38a) počítá jen s dílčím základem, ze kterého měl
  plátce povinnost srazit zálohy podle § 38h. Pokyny k řádku 35 přiznání za roky 2025 a 2026 tam řadí část příjmů z
  řádku 31, u které plátce tuto povinnost neměl, a uvádějí, že tento úhrn slouží ke stanovení záloh podle § 38a. Příjmy
  podle § 6 odst. 4 zahrnuté do přiznání podle § 36 odst. 6 zdanil plátce do roku 2026 srážkou, model je proto z
  čitatele vylučuje a ve jmenovateli ponechá. Od roku 2027 jsou podle [§ 6 odst. 4](../sources/esbirka/sb-1992-586/2027-01-01.md#-6) samostatným základem pro zálohu
  podle § 38h, kterou § 38h odst. 10 započte na daň, a v čitateli zůstávají. Při deseti DPP po 10 000 Kč zahrnutých do
  přiznání, kapitálovém příjmu 500 000 Kč a dani 59 160 Kč vycházejí za roky 2025 a 2026 dvě plné zálohy po 23 700 Kč,
  za rok 2027 dvě poloviční po 11 900 Kč. Stránku Zálohy elektronického formuláře jsme pro tuto kombinaci neověřili,
  řádek 35 v něm vyplňuje poplatník. [Pokyny za rok 2025, str. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_33.pdf#page=2), [pokyny za rok 2026, str. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2)
- **Přirážka od roku 2027 po nesplnění § 7a.** Model započítává přirážku podle [§ 16ab odst. 4 až 6](../sources/esbirka/sb-1992-586/2027-01-01.md#-16ab) i při výpočtu
  záloh. [§ 38a odst. 1](../sources/esbirka/sb-1992-586/2027-01-01.md#-38a) vychází z daně vypočtené v přiznání a přirážku z ní nevylučuje. Po vyloučení § 10 a
  samostatného základu se nejprve znovu určí bonus. Z přirážky se do daně dostane jen část, kterou bonus nepokryl. Při
  dani 24 660 Kč a celoroční přirážce 16 800 Kč je tak poslední známá daň 41 460 Kč a vycházejí dvě zálohy po 16 600 Kč.
  Při zvýhodnění na dvě děti vychází 3 936 Kč a zálohy nevzniknou. Bez zahrnutí přirážky by v prvním příkladu nevznikly
  zálohy vůbec. Výklad čeká na ověření proti formuláři za rok 2027.
- **Zápočet zahraniční daně.** [§ 38f odst. 2](../sources/esbirka/sb-1992-586/2025-02-15.md#-38f) snižuje přímo daňovou povinnost. [§ 38a odst. 1](../sources/esbirka/sb-1992-586/2025-02-15.md#-38a) bere částku vypočtenou v
  přiznání a neukládá zápočet přičíst zpět. Model proto znovu vypočte daň i strop zápočtu po vyloučení § 10 včetně
  zahraničních příjmů a daně tohoto druhu. Samostatný základ podle § 16a i jeho zápočet vynechá. V [obou bězích EPO](../validation/formulare/dpfdp7-prilohy.json)
  vycházejí i v čistém modelu nulové zálohy a dvě zálohy po 11 900 Kč. V prvním případě dává přesný koeficient povinnost
  19 160 Kč, zaokrouhlený 19 155 Kč. Při souběhu s § 10 zobrazuje stránka Zálohy jen pásmo poslední známé daně,
  periodicitu a výši platby.

**Jakou přesnost potřebuje přepočet po vyloučení § 10.** Ve dvou [bězích EPO za rok 2026](../validation/formulare/dpfdp7-prilohy.json)
byla mzda 190 000 Kč, základ ze živnosti 400 000 Kč, kapitál 410 000 Kč a příležitostný příjem 100 000 Kč.
Po vyloučení příležitostného příjmu zbývá základ 1 000 000 Kč, sazba daně 15 % a poloviční zálohy.
Zahraniční daň byla 80 000 Kč. V obou případech EPO uvedlo dvě platby po 11 900 Kč.

| Zahraniční příjem v § 8 | Přesný podíl po vyloučení § 10 | Poslední známá daň v modelu | Jedna záloha v modelu | Záloha při zaokrouhlení nového podílu na dvě desetinná místa v % |
| ---: | ---: | ---: | ---: | ---: |
| 401 066 Kč | 40,1066 % | 59 001 Kč | 11 900 Kč | 11 800 Kč |
| 397 734 Kč | 39,7734 % | 59 500 Kč | 11 900 Kč | 12 000 Kč |

Výsledek tedy odpovídá přesnému přepočtu. Vnitřní přesnost EPO z konečné zálohy určit nelze.
Další dvojice běhů se lišila přiřazením příjmu 100 000 Kč podle § 10 do tuzemska nebo zahraničí.
U zahraniční varianty jsme v XML rozlišili příjem i jeho daň 20 000 Kč. Obě daly zálohu 11 900 Kč,
přestože na řádku 326 ročního přiznání vyšlo 59 994 Kč a 74 992,50 Kč.

## 13. Posun splatnosti zdravotního pojistného na pracovní den

Otevřeno. Zákon č. 592/1992 Sb. stanoví splatnost zálohy do osmého dne následujícího měsíce (§ 7 odst. 2), přehled do
jednoho měsíce od uplynutí lhůty přiznání (§ 24 odst. 2) a doplatek do 8 dnů po podání přehledu (§ 8 odst. 5). Pravidlo
pro den, který připadne na sobotu, neděli nebo svátek, ani pro počítání lhůt neobsahuje. Zákon č. 589/1992 Sb. je má v §
23 a daňový řád v § 33.

- **Čtení A (model):** použije se obecné pravidlo § 607 občanského zákoníku a lhůty se počítají podle jeho § 605.
  Zdravotní pojišťovny posun na nejbližší pracovní den ve svých informacích uvádějí.
- **Čtení B:** lhůta končí v uvedený den bez posunu.
- **Dopad:** jen den splatnosti v kalendáři, částky se nemění. Záloha za duben 2026 je podle čtení A splatná v pondělí
  11. května, podle čtení B v pátek 8. května.
- **Praxe pojišťoven (ověřeno 11. 12. 2026):** odpovídá čtení A. ZP MV i ČPZP uvádějí splatnost zálohy za leden 2026 do
  pondělí 9. února, protože 8. únor je neděle. ČPZP uvádí pro přehled za rok 2026 pondělí 3. května a 2. srpna 2027, kdy
  měsíční lhůta končí v sobotu 1. května a v neděli 1. srpna. VZP pravidlo píše výslovně: připadne-li splatnost na
  sobotu, neděli nebo svátek, je termínem následující pracovní den. Dny jsou zapsané jako [úřední případy](../validation/priklady/zp-prehled-a-zalohy.json). Zákon
  pravidlo dál neobsahuje, otázka proto zůstává otevřená.

## 14. Příjmy podle § 6 odst. 4 a povinnost podat přiznání od roku 2027 (§ 38g)

Do roku 2026 se příjem podle § 6 odst. 4 danil srážkou a § 38g odst. 1 ho z limitu pro podání přiznání výslovně
vylučoval. Od 1. 1. 2027 je samostatným základem pro zálohu a do základu daně nepatří, pokud ho poplatník do přiznání
nezahrne (§ 5 odst. 5, § 38h odst. 10). Výjimka v § 38g odst. 1 dál jmenuje jen příjmy osvobozené a příjmy zdaněné
srážkou. Odstavec 2 naproti tomu příjmy podle § 6 odst. 4 nově jmenuje vedle nich.

- **Čtení A (model):** příjem podle § 6 odst. 4, který poplatník do přiznání nezahrne, se do limitu 100 000 Kč nepočítá
  a souběh plátců nezakládá. Odpovídá to úpravě odstavce 2 a tomu, že takový příjem do základu daně nevstupuje.
- **Čtení B:** podle slov odstavce 1 se příjem do limitu počítá, protože není osvobozen ani zdaněn srážkou. Kdo má
  takových příjmů přes 100 000 Kč, podává přiznání, i když v něm žádný základ daně nevykáže.
- **Dopad:** jen řádek `podat priznani § 38g` za rok 2027 u poplatníka s dohodami bez prohlášení. Dvanáct odměn po 12
  000 Kč podle čtení A přiznání nevyžaduje, podle čtení B ano. Daň se neliší. Varianty označuje výklad
  `annual.filing-separate`.

K otázkám 9, 10 a 12 uvádí strojový doklad u dotčených variant výklady `gift.precision`, `flat-expenses.precision`,
`flat-rent.precision`, `flat-tax.rounding`, `flat-paid.balance`, `foreign-credit.base` a `advances.liability`. Seznam
`korekce` odděleně popisuje změněné hodnoty, jejich důvod a doklad za dané období. [Formát dokladu](vystup.md#doklad-v-json)

## 15. Zaokrouhlení a přechod na plátcovství DPH

U zálohy před registrací zůstává do plnění celé inkaso příjmem. Pokud dílčí platby
pokračují i po uskutečnění, přiřazuje jim [srovnání](dph.md#porovnání-s-podnikáním)
daň z doplatku poměrně podle kumulativního inkasa. Při úplném předplacení vyrovná rozdíl
při uskutečnění. Ověřit postup pro OSVČ s platbami rozloženými přes konec roku a s pozdějším
vrácením přeplatku. Roční přenos zaokrouhlí až celkové příjmy a výdaje, viz také
[otázku 9](#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2).
[Ověření v EPO](../validation/formulare/dphdp3.json) se týká součtů celých korun.

## 16. Celé koruny u zahraničního zápočtu

[§ 38 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38) upravuje volbu kurzu.
[§ 146 odst. 3 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-146) stanoví pro výsledek přepočtu
měny dvě desetinná místa a zakazuje postupné zaokrouhlování. Odstavec 1 zaokrouhluje daň nahoru.
Z toho nelze bez dalšího odvodit stejný postup pro příjem, výdaje ani pro částku zaplacenou jinému státu.

Pokyny k příloze č. 3 za [rok 2025, vzor 21](https://financnisprava.gov.cz/assets/tiskopisy/5405-P3_21.pdf#page=2)
a [rok 2026, vzor 22](https://financnisprava.gov.cz/assets/tiskopisy/5405-P3_22.pdf#page=2) vyžadují celé Kč.
U řádků 321 až 323 neuvádějí směr zaokrouhlení ani příklad přechodu z haléřů na koruny (ověřeno 20. 12. 2026).
Ověřit také, zda se celá částka podle [§ 38f odst. 3](../sources/esbirka/sb-1992-586/2026-08-01.md#-38f) určí
z rozdílu, nebo z již celokorunových úhrnů příjmů a výdajů. Obojí může dát jiný výsledek.

Model umí [porovnat směry i pořadí odpočtu výdajů](vstup/prijmy.md#částky-po-přepočtu-měny).
Pro jeden výpočet vyžadujeme [potvrzené částky v celých Kč](rozhodnuti/0028-2026-12-20-zapocet.md).
K rozhodnutí potřebujeme metodiku nebo úřední příklad s původní měnou, kurzem a výslednými řádky.
Korekce řádků 324 a 325 v `CzFixes` řeší až následující krok.

## 17. Deriváty v § 10

[§ 10 odst. 4 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-10) omezuje uplatnění výdajů po druzích
příjmů. Pokyny k příloze č. 2 za [2025](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_21.pdf#page=2)
a [2026](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_22.pdf#page=2) v oddílu 2 vysvětlují
oddělené posouzení druhů. Zařazení jednotlivých derivátových kontraktů z nich nevyplývá.

Na [koordinačním výboru 29. 5. 2002](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/29052002.pdf#page=7)
souhlasil odbor 53 MF u fyzické osoby nepodnikatele s bodem 3 písm. b) příspěvku o derivátech
(strany 7–8). Předkladatelé připustili vzájemné započtení zisků a ztrát z derivátů v témže období.
Stanovisko se vztahovalo k tehdejší úpravě.
[Zkouška KDP z podzimu 2025](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/1490edc-e722-4cdc-8834-44b70a7eb81)
v tabulce 8 uvádí jeden prodej derivátů se ztrátou. Neřeší souběh více nástrojů.

1. Tvoří dnes obchodované opce a futures jeden druh příjmu? Před posouzením osvobození podle § 10 odst. 3
   písm. a) je třeba ověřit zařazení konkrétního plnění. Zbytková kategorie v § 10 odst. 1 byla
   [v roce 2025](../sources/esbirka/sb-1992-586/2025-10-01.md#-10) pod písm. q). Od
   [roku 2026](../sources/esbirka/sb-1992-586/2026-01-01.md#-10) má písmeno r).
   Písmeno q) nyní výslovně řeší kvalifikované zaměstnanecké opce.
2. Když investor zaplatí za uzavření vypsané opce až v dalším roce, ve kterém období může výdaj uplatnit?
3. Při vypořádání akciemi se prémie posoudí samostatně, nebo vstoupí do pořizovací či prodejní ceny akcií?

Podle [rešerše](derivaty.md#druh-příjmu) tvoří od roku 2024 samostatný druh každé písmeno a bod § 10 odst. 1. Převod
práva z derivátu by tak mohl sdílet druh se zdanitelnými převody kryptoaktiv, plnění bez převodu by spadalo pod zbytkové
písmeno s osvobozením do 50 000 Kč. Přijatá prémie patří spíš do [roku inkasa](derivaty.md#rok-vypsané-opce). Dopad
sporných závěrů na částky ukazují [rozlišovací případy](derivaty.md#rozlišovací-případy).

Vedle [posouzených ročních úhrnů](vstup/ostatni.md#deriváty) model umí [porovnat dvě hypotézy](vstup/ostatni.md#porovnání-dvou-skupin)
při neměnném posouzení zdanitelnosti. U [jednotlivých kontraktů](kontrakty.md) spočítá také různé
zacházení s prémií, příslušnost k období a souběh s kryptoaktivy. Vhodnost každé volby zůstává otevřená.
Záměna s cennými papíry by mohla změnit základ i o celou ztrátu z akcií. K rozhodnutí potřebujeme
současné stanovisko nebo případ s popsaným kontraktem, daty obou plnění a přiřazením částek
k jednotlivým druhům a rokům.

## 18. Odkaz na písm. q) u kurzových rozdílů (§ 10 odst. 4 a 5)

Poslední věta [§ 10 odst. 4 ZDP](../sources/esbirka/sb-1992-586/2026-01-01.md#-10) řadí kurzový zisk při směně
peněz z účtu v cizí měně mimo obchodní majetek pod příjem podle odstavce 1 písm. q). Poslední věta odstavce 5
uznává u příjmů podle téhož písmene jako výdaj kurzovou ztrátu z takové směny. Obě věty vyjímají směnu
na regulovaném trhu. Vložil je [zákon č. 349/2023 Sb.](https://www.psp.cz/sqw/text/tiskt.sqw?o=9&ct=488&ct1=0),
kdy bylo písm. q) zbytkovým ostatním příjmem. Podle důvodové zprávy (sněmovní tisk 488, zvláštní část
k § 10 odst. 4) šlo o záměr: na bagatelní kurzové zisky se mělo vztahovat osvobození do 50 000 Kč
podle § 10 odst. 3 písm. a). Do limitu se počítají všechny příjmy tohoto zbytkového druhu.

[Zákon č. 360/2025 Sb.](../sources/esbirka/sb-2025-360/2026-01-01.md) od 1. 1. 2026 v části čtvrté, čl. VI
bodu 20 vložil nové písm. q) pro kvalifikované zaměstnanecké opce a dosavadní písmeno přeznačil na r).
Odkazy v odstavcích 4 a 5 novela neupravila. Stejně zní i
[znění od 1. 1. 2027](../sources/esbirka/sb-1992-586/2027-01-01.md#-10) (ověřeno 20. 12. 2026).
Na chybu v odstavci 5 upozornila oponentura modelu Gemini 4 Neon. Podle oponentury modelu GPT-6.3 Astra
pozměňovací návrh, který písmena přeznačil (sněmovní dokument 6823 k tisku 926), změnu zdanění směny měn
nezmiňuje. Komentář Sedlákové a Martincové k ZDP pro rok 2026 (i-poradce, placený) ve výkladu používá
pro kurzový zisk i ztrátu písm. r).

1. Jde o neopravený odkaz, takže kurzové rozdíly zůstávají ve zbytkovém písm. r)? Svědčí pro to záměr
   z roku 2023. Doslovné čtení je přiřazuje k druhu příjmu z kvalifikovaných zaměstnaneckých opcí.
2. Jaké důsledky má doslovné čtení? Kurzová ztráta by snižovala příjem z kvalifikované zaměstnanecké opce
   a nesnižovala zbytkové příjmy. Osvobození podle § 10 odst. 3 písm. a) nevylučuje ani písm. q), ani r).
   Kurzové zisky by tak měly limit 50 000 Kč oddělený od zbytkových příjmů, sdílený jen s příjmy
   z kvalifikovaných zaměstnaneckých opcí. Kurzový zisk 35 000 Kč a jiný zbytkový příjem 25 000 Kč v roce 2026
   by byly při doslovném čtení oba osvobozeny. Při čtení r) by úhrn 60 000 Kč limit překročil.
   Pravidlo písm. q) o roku zdanění se týká jen příjmu z uplatnění opce, rok zdanění kurzového zisku nemění.
3. Patří kurzové rozdíly do stejného druhu jako výsledky derivátů bez převodu věci
   z [otázky 17](#17-deriváty-v--10)? Při ztrátě v jednom z nich na tom závisí, zda se výsledky započtou.

Model kurzové rozdíly z účtu nepočítá. Pro výklad smyslu zákona svědčí písm. r). Popis vyhlášeného znění musí zachovat
písm. q) a odchylku výslovně uvést. Volbu výhodnějšího čtení podle roku nebo částky nepodporujeme. K rozhodnutí
potřebujeme opravu znění, stanovisko správce daně nebo aktualizovaný pokyn GFŘ či pokyny k příloze č. 2. Stránka
finanční správy o ostatních příjmech dosud používá staré označení q) pro zbytkový příjem.

## 19. Měsíc, ve kterém se identifikovaná osoba stane plátcem

Registrace identifikované osoby zaniká ke dni předcházejícímu dni, kdy se stala plátcem
([§ 107 odst. 4 ZDPH](../sources/esbirka/sb-2004-235/2026-01-01.md#-107)). Obě role přitom mají za zdaňovací období
kalendářní měsíc a oběma ukládá přiznání [§ 101 odst. 1](../sources/esbirka/sb-2004-235/2026-01-01.md#-101).
[Pokyny k přiznání](https://formulare.kurzy.cz/formulare/financni-sprava/2025/5412_21.pdf) chtějí označit typ
podávající osoby. Souběh v jednom měsíci nevysvětlují (ověřeno 22. 12. 2026).

Model vrátí dvě přiznání rozdělená dnem vzniku plátcovství, obě se lhůtou od konce celého měsíce. Výše daně ani odpočtu
na tom nezávisí, protože o nároku rozhoduje role v den vzniku povinnosti. Při jediném přiznání by se
odpočet plátce odečetl přímo od daně identifikované osoby a změnila by se jen platba. Zbývá doložit
postup metodikou nebo vyjádřením finanční správy.

## 20. Souběh dvou slev zaměstnance u téhož plátce (§ 23o)

Zaměstnanci v ovocnářství a při pěstování zeleniny, který splňuje i podmínky slevy pro starobní důchodce, náleží podle
[§ 23o zákona č. 589/1992 Sb.](../sources/esbirka/sb-1992-589/2026-11-01.md#-23o) sleva jen jednou, a to ta sezónní. Zákon neříká, co platí, když má důchodce u téhož
zaměstnavatele vedle sezónní dohody ještě jinou práci. [Stránka ČSSZ](https://www.cssz.gov.cz/web/cz/sleva-na-pojistnem-zamestnance-v-ovocnarstvi-a-pri-pestovani-zeleniny) opakuje text zákona (ověřeno 23. 12. 2026).

1. Vylučuje sezónní sleva slevu důchodce v celém měsíci? Svědčí pro to slova „jen jednou“ a to, že se podmínka vztahuje
   k zaměstnanci, ne k příjmu z dohody.
2. Nebo se každá sleva počítá ze svého příjmu a zákon brání jen dvojí slevě z téže odměny? Důchodce by pak z ostatních
   příjmů ušetřil dalších 6,5 % základu.

Model používá první čtení, sleva tak nevyjde vyšší, než kolik zákon jistě dovoluje. Kdo se sezónní slevy písemně vzdá
(§ 23n), nezadá ji a slevu důchodce model spočítá ze všech příjmů u plátce. Zbývá doložit postup metodikou ČSSZ.

**Z čeho se sezónní sleva počítá.** Podle [§ 7g odst. 1](../sources/esbirka/sb-1992-589/2026-11-01.md#-7g) činí 7,1 % „z vyměřovacího základu zaměstnance“, a tím je
úhrn příjmů u zaměstnavatele (§ 5 odst. 1). Doslova by tak snížila pojistné i z jiné práce u téhož plátce. Model ji
počítá jen z odměny ze sezónní dohody, protože nárok zakládá právě ona a jen její odměna se porovnává s limitem
(§ 7g odst. 3). Doslovné čtení použil Gemini 4 Neon při [druhém čtení zákona](overeni.md#druhé-čtení-zákona) a označil ho za sporné.
Stránka ČSSZ to neřeší (ověřeno 25. 12. 2026).

**Odměna nad limitem.** Překročí-li odměna ze sezónních dohod měsíční limit, sezónní sleva nenáleží (§ 7g odst. 3).
Model pak počítá slevu důchodce ze všech příjmů u plátce, i z odměny ze sezónní dohody. Zákon ale zaměstnancem v
ovocnářství rozumí každého, kdo má takovou dohodu ([§ 7f odst. 1](../sources/esbirka/sb-1992-589/2026-11-01.md#-7f)), ne jen toho, komu sezónní sleva náleží. Podle
přísnějšího čtení by tak slevu důchodce dostal jen z ostatních příjmů, nebo vůbec. Model tu tedy používá čtení s
nejvyšší slevou, u souběhu pod limitem naopak s nejnižší.

Pod limitem odpověděl Claude Opus 5.6 stejně jako model, GPT-6.3 Astra počítal každou slevu z jejího příjmu. Nad limitem
odpověděl jako model Gemini 4 Neon. Astra tam počítal slevu důchodce jen z pracovního poměru a Claude Opus žádnou.
Všechny odpovědi označili za sporné.

## 21. Bonus a samostatná záloha od roku 2027 (§ 35d odst. 5)

O vyplacený měsíční bonus plátce [podle § 35d odst. 5](../sources/esbirka/sb-1992-586/2027-01-01.md#-35d) sníží odvod záloh na daň za příslušný měsíc. Od roku
2027 je zálohou i daň z malých příjmů [podle § 6 odst. 4](../sources/esbirka/sb-1992-586/2027-01-01.md#-6), dřív to byla srážková daň. [Daňový kalendář](https://financnisprava.gov.cz/cs/danovy-kalendar)
Finanční správy přitom vede odvod těchto záloh jako samostatnou událost ve stejný den (ověřeno 23. 12. 2026).

1. Snižuje bonus úhrn obou záloh? Svědčí pro to společné označení „zálohy na daň“ a to, že § 38ha odst. 4 určuje výši
   zálohy v hlášení jedním úhrnem za všechny poplatníky.
2. Nebo jen běžné zálohy, protože se samostatná záloha odvádí zvlášť? Bonus by se pak déle převáděl do dalších měsíců.

Model používá první čtení. Rozdíl vznikne právě tehdy, když v některém měsíci běžné zálohy na bonusy nestačí a firma
zároveň sráží zálohu z malých příjmů. Podle druhého čtení se převede větší část bonusu, takže se odvod liší i v některém
z dalších měsíců. Úhrn odvodů je pak vyšší přesně o bonus, který se navíc převádí dál. Obojí
[dokazuje Lean](../model/CzViews/Zdp/Mzdy/BonusRemittance.lean) pro libovolnou řadu měsíců (`equal_iff`,
`total_difference`). Roční daň zaměstnanců ani náklad firmy se nemění. Zbývá doložit postup pokynem Finanční správy.

## 22. Splatnost úrazového pojištění o víkendu

Pojistné je podle [§ 12 odst. 3 vyhlášky č. 125/1993 Sb.](../sources/esbirka/sb-1993-125/2012-01-01.md#-12) splatné „do 31. ledna“, „do 30. dubna“, „do 31. července“ a
„do 31. října“. Co platí, když den připadne na víkend nebo svátek, vyhláška neříká.

1. Den je pevný. Svědčí pro to [kalendář na rok 2026](https://www.ucetnictvi-gd.cz/danovy-kalendar/2026/), který uvádí sobotu 31. ledna a sobotu 31. října (ověřeno 24. 12.
   2026).
2. Lhůta se posune na nejbližší pracovní den [podle § 607 občanského zákoníku](../sources/esbirka/sb-2012-89/2026-01-01.md#-607). Na něj by mohl mířit § 13 vyhlášky,
   který pro vztahy ze zákonného pojištění přiměřeně odkazuje na občanský zákoník.

Model používá první čtení. Kdo zaplatí v uvedený den, je včas podle obou. Prodlení přitom zvyšuje dlužné pojistné
o 10 % za každý započatý měsíc (§ 12 odst. 9). Zbývá doložit postup pojišťovny.

## 23. Příspěvek na spoření při více vztazích u zaměstnavatele

Povinný příspěvek [podle § 3 zákona č. 324/2025 Sb.](../sources/esbirka/sb-2025-324/2026-01-01.md#-3) náleží, když zaměstnanec v měsíci odpracoval aspoň tři směny
rizikové práce. Zákon neříká, jak postupovat, má-li u téhož zaměstnavatele dva pracovní vztahy.

1. Sčítají se směny i základy za celého zaměstnance? Svědčí pro to, že § 3 mluví o zaměstnanci a jeho vyměřovacím
   základu, ne o jednotlivém zaměstnání. Právo se také oznamuje zaměstnavateli jen jednou (§ 4).
2. Nebo se každý vztah posuzuje samostatně? Zákon č. 589/1992 Sb., ze kterého pojem základu pochází, přitom u vyšší
   sazby dělí základ „v témže zaměstnání“ (§ 5a odst. 2).

Model používá první čtení. Rozdíl nastane, když jsou tři směny splněné až v součtu nebo když je samostatně splní jen
jeden ze vztahů. Splní-li je oba, liší se příspěvek nejvýš o korunu kvůli zaokrouhlení. Samostatné posouzení tedy
zaměstnanci nikdy nepřidá víc než korunu, [dokazuje Lean](../model/CzViews/SporeniNaStari/PovinnyPrispevek.lean) (`each_le`).
[Metodika MPSV](https://mpsv.gov.cz/povinne-sporeni-pro-vybrane-rizikove-profese) tento případ neřeší (ověřeno
24. 12. 2026). Zbývá doložit postup úřadu.

## 24. Lhůta pro zaplacení u nákupů před rokem 2027 (§ 74b)

Od 1. ledna 2027 se lhůta, po které dlužník vrací odpočet, zkracuje ze šesti na tři měsíce
[podle § 74b odst. 3](../sources/esbirka/sb-2004-235/2027-01-01.md#-74b). Novela č. 180/2026 Sb. má k němu jen obecné přechodné ustanovení. Práva a povinnosti
související s daňovou povinností vzniklou před účinností se řídí dosavadním zákonem.

1. Rozhoduje, kdy vznikl nárok na odpočet? Nákup z prosince 2026 by pak měl i v roce 2027 šest měsíců.
2. Nebo rozhoduje, kdy lhůta uplyne? Faktura z listopadu 2026 splatná v témže měsíci by pak odpočet snižovala už v únoru
   2027.

Model používá první čtení. Stejně ho vykládají [Matidal](https://www.matidal.cz/danove-zmeny-2027-nejen-eet-ale-take-dulezite-novinky-v-dph) a [Grantex](https://grantex.cz/blog/danove-novinky-2027-jake-zmeny-cekaji-zamestnance-podnikatele-a-firmy/) (ověřeno 24. 12. 2026). Zbývá doložit ho
pokynem Finanční správy. Kdo zaplatí do tří měsíců, je v pořádku podle obou.

Při [druhém čtení zákona](overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6 jako model a odpověď označili za
spornou. Pro druhé čtení podle Opusu svědčí, že novela č. 461/2024 Sb. měla pro starší nároky výslovnou výjimku
([čl. II bod 17](../sources/esbirka/sb-2024-461/2025-01-01.md)) a tato ji nemá.

## 25. Vrácený odpočet z nezaplacené faktury v dani z příjmů

Dlužník vrátí odpočet podle [§ 74b zákona o DPH](../sources/esbirka/sb-2004-235/2026-01-01.md#-74b) a po zaplacení ho znovu uplatní. Je vrácená částka mezitím nákladem?

1. Ne. Jde o dočasnou pohledávku za státem, protože po zaplacení se odpočet obnoví.
2. Ano. V daném roce plátce nárok na odpočet nemá a pozdější obnovení by bylo výnosem.

Model používá první čtení a náklady ani výdaje kvůli vrácenému odpočtu nemění. Rozdíl vznikne jen tehdy, když dluh trvá
i na konci roku. Informace GFŘ k § 74b daň z příjmů neřeší. Zbývá doložit účetní a daňový postup.

## 26. Faktura vystavená před dodáním zboží z EU (§ 22 a § 25)

U zboží z jiného státu EU vzniká povinnost přiznat daň 15. den měsíce po pořízení. Byl-li doklad vystaven dřív,
rozhoduje den vystavení [podle § 25 odst. 1](../sources/esbirka/sb-2004-235/2026-01-01.md#-25). Pro prodej platí totéž podle § 22. Zákon neříká, zda se to týká i faktury,
která přišla ještě před zbožím.

1. Rozhoduje každá dříve vystavená faktura? Svědčí pro to doslovné znění. Zboží dodané v červnu s fakturou z března by
   patřilo do března.
2. Nebo smí rozhodnout jen faktura z doby po dodání? Bez dodání zboží totiž není co danit.

Model používá první čtení. Stejně odpověděli účetní v [diskusi z roku 2017](https://businesscenter.podnikatel.cz/diskuse/1481758/vlakno/1/) (ověřeno 24. 12. 2026), úřední zdroj jsme
nenašli. Plátci s plným odpočtem se výsledná daň nemění, jen období. U neplátce vzniká daň v obou čteních nejdřív dnem
pořízení.

Při [druhém čtení zákona](overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon i GPT-6.3 Astra u neplátce, který se pořízením stal identifikovanou
osobou, jinak. K dřívější faktuře nepřihlédli a daň přiznali až k 15. dni dalšího měsíce. Claude Opus 5.6 odpověděl jako
model. Všechny odpovědi označili za sporné.

## 27. Limit malé pohledávky po částečné úhradě (§ 46)

Po dvou výzvách lze daň opravit jen u pohledávky, která nepřesahuje limit včetně daně
([§ 46 odst. 1 písm. i)](../sources/esbirka/sb-2004-235/2027-01-01.md#-46)). Co když faktura limit přesahuje, ale odběratel její část zaplatil?

1. Rozhoduje nezaplacený zbytek. Pohledávka úhradou v zaplacené části zaniká a opravuje se také jen zbytek.
2. Rozhoduje cena celé faktury. Limit má vybrat malé obchody a jejich velikost pozdější úhrada nemění.

Model používá první čtení a stejně počítá i roční souhrn. Úřední zdroj k částečně zaplacené faktuře jsme nenašli.

## 28. Platba po snížení odpočtu z obou důvodů (§ 74b)

Odběratel snížil odpočet nejdřív podle opravy dodavatele a po uplynutí lhůty i z nezaplaceného zbytku. Potom část dluhu
zaplatí. Odpočet z části vrácené kvůli lhůtě smí zvýšit hned
([§ 74b odst. 4](../sources/esbirka/sb-2004-235/2026-01-01.md#-74b)), z části vrácené podle dodavatele až po doručení opravného dokladu (odst. 2).
Které části platba patří?

1. Nejdřív části vrácené kvůli lhůtě. Dodavatel při odhadu počítal, že právě tuto část dostane.
2. Oběma částem poměrně. Zákon pořadí neurčuje a jen ukládá přihlédnout k předchozím opravám (odst. 6).

Model používá první čtení. Po doručení opravného dokladu dají obě stejný odpočet, liší se jen období. Úřední zdroj k
tomuto souběhu jsme nenašli.

## 29. Záloha na zboží prodané do jiného státu EU (§ 24a)

Zákazník z Německa zaplatí zboží v březnu a dostane ho v dubnu. Daň patří do Německa. Do kterého přiznání OSS prodej
patří?

1. Do druhého čtvrtletí, kdy bylo zboží dodáno. [§ 24a odst. 3](../sources/esbirka/sb-2004-235/2026-01-01.md#-24a) ukládá přiznat přijatou zálohu jen u služeb a u
   vyjmenovaných dodání zboží, prodej na dálku mezi nimi není.
2. Do prvního čtvrtletí. U tuzemského prodeje se záloha přiznává dnem přijetí a stejně může postupovat i stát zákazníka.

Model používá první čtení. Výše daně se nemění, jen období. Úřední zdroj k záloze v OSS jsme nenašli. Zálohu na
digitální službu model přizná dnem přijetí.

## 30. Den srážky z podílu o víkendu (§ 38d)

Z nevyplaceného podílu na zisku se daň srazí nejpozději do konce třetího měsíce po schválení závěrky a rozhodnutí
([§ 38d odst. 2](../sources/esbirka/sb-1992-586/2026-08-01.md#-38d)). Co když ten den připadne na sobotu? Odvod je splatný do konce měsíce po měsíci srážky, rozhoduje
tedy i o něm.

1. Srážka připadá na poslední den měsíce bez ohledu na víkend. Jde o okamžik, ke kterému povinnost vzniká. Není-li podíl
   vyplacen, zákon považuje srážku za provedenou „poslední den vymezeného období“.
2. Srážka se posune na pracovní den podle [§ 33 odst. 4 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-33). Svědčí pro to samotný zákon, který mluví
   o „lhůtě pro sražení daně“.

Model používá první čtení, které dává dřívější termín. Po rozhodnutí v listopadu 2025 vychází srážka na sobotu 28. února
2026 a odvod do konce března. Podle druhého čtení by se srazilo až 2. března a odvedlo do konce dubna. Otázku našlo
[druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon odpověděl jednou podle prvního a podruhé podle druhého čtení, Gemini 4 Carbon podle
prvního, GPT-6.3 Astra podle druhého a Claude Opus 5.6 podle prvního. Všechny odpovědi označili za sporné. Zdroj k
posunu jsme nenašli.

Dřívější termín jsme potvrdili 25. 12. 2026, protože při něm odvod není opožděný ani podle druhého čtení. Změníme ho,
až se najde úřední výklad nebo příklad.

## 31. Jiné podnikání v části zemědělské jednotky (§ 11a)

Jednotka slouží převážně zemědělské prvovýrobě a menší část je prodejna. Zvyšuje prodejna daň?

1. Nezvyšuje. [Pokyny k přiznání na rok 2026, str. 13](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/dne/dp6/doc/pokyny_dnedp6_2026.pdf#page=13), vyplňují plochu k podnikání (řádek 318) jen u bytu, garáže a
   ostatní jednotky.
2. Zvyšuje. [§ 11a odst. 2](../sources/esbirka/sb-1992-338/2027-01-01.md#-11a) mluví o každé zdanitelné jednotce a vylučuje jen prostor, který sám slouží
   zemědělské prvovýrobě. Zvýšením je rozdíl sazby pro podnikání a sazby jednotky.

Model používá první čtení a plochu k podnikání u takové jednotky nepřijme. Rozdíl našlo [měření síly vět](overeni.md#které-chyby-odmítnou-věty). Výklad, který
by pokyny odůvodnil, jsme nenašli. Při [druhém čtení zákona](overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6
podle druhého čtení a označili ho za sporné.

Postup podle pokynů jsme potvrdili 25. 12. 2026. Změníme ho, až se najde výklad, který jim odporuje.

## 32. Osvobození zemědělského pozemku u stavebního pozemku (§ 4)

Obec vyhláškou osvobodila zemědělské pozemky a žádné nevyloučila. Na části orné půdy smíte podle povolení postavit
dům, je to tedy stavební pozemek. Platí osvobození i pro tuto část?

1. Neplatí. Stavební pozemek je samostatný předmět s vlastní sazbou za m² a k zemědělské výrobě neslouží.
2. Platí. Zemědělský pozemek určuje zápis v katastru bez ohledu na skutečný stav
   ([§ 1a odst. 1 písm. n) a odst. 4](../sources/esbirka/sb-1992-338/2027-01-01.md#-1a)). [§ 4 odst. 1 písm. v)](../sources/esbirka/sb-1992-338/2027-01-01.md#-4)
   stavební pozemek nevylučuje a obci dovoluje vyjmout pozemky v zastavitelném území.

Model používá první čtení, které dává vyšší daň, a osvobození podle písm. v) u stavebního pozemku odmítne.
[Pokyny k přiznání na rok 2026](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/dne/dp6/doc/pokyny_dnedp6_2026.pdf) tento případ neřeší. Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i
Claude Opus 5.6 odpověděli podle druhého čtení a označili ho za sporné.

## 33. Konec lhůty pro přihlášku do OSS o víkendu (§ 110p)

První prodej do jiného státu EU proběhl v září 2026. Aby registrace platila už od něj, musí přihláška přijít do deseti
dnů po konci měsíce ([§ 110p odst. 2 písm. b)](../sources/esbirka/sb-2004-235/2027-01-01.md#-110p)), tedy do soboty 10. října. Stačí ji podat v pondělí?

1. Nestačí. [Pokyny Evropské komise](https://vat-one-stop-shop.ec.europa.eu/system/files/2021-07/OSS_guidelines_cs.pdf#page=18) uvádějí jako poslední den 10. duben 2022, i když to byla neděle.
2. Stačí. Lhůta se podle [§ 33 odst. 4 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-33) posune na pracovní den. Zákon posun výslovně vylučuje jen u
   přiznání OSS a jeho oprav (§ 110zc odst. 2 a § 110zd odst. 4).

Model používá první čtení. Kdo přihlášku podá do dřívějšího dne, vyhoví oběma. Pokyny Komise nejsou závazné a víkend v
příkladu nezmiňují. Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6 považovali druhou
možnost za jistou.

## 34. Ztráta z minulých let a solidární zvýšení v roce 2020 (§ 16a)

Solidární zvýšení činilo 7 % z rozdílu mezi součtem příjmů § 6 a výsledku § 7 a zákonnou hranicí
([§ 16a](../sources/esbirka/sb-1992-586/2020-11-03.md#-16a)). Sníží ten součet i ztráta uplatněná z minulých let?

1. Sníží. Podle Nejvyššího správního soudu nelze zvýšením zatížit příjem, který kvůli ztrátě dani nepodléhá
   ([9 Afs 386/2018-25](https://www.zakonyprolidi.cz/judikat/nsscr/9-afs-386-2018-25), č. 4089/2020 Sb. NSS).
2. Nesníží. [Pokyny k přiznání za rok 2020](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_28.pdf) u řádku 59 sčítají řádky 43 a 114 a zmiňují jen ztrátu
   z téhož roku.

Model se od 25. 12. 2026 řídí rozsudkem, dřív počítal podle pokynů. S čísly z rozsudku vyjde zvýšení nulové, podle
pokynů by činilo 1 970 925 Kč.

Soud řešil poplatníka jen s příjmy § 7. Ztráta se ale odečítá od úhrnu § 7 až 10 a proti mzdě ji použít nelze
(§ 5 odst. 3). Model proto součet sníží nejvýše o kladný výsledek § 7. Zbytek ztráty, který pokryl příjmy
§ 8 až 10, zvýšení neovlivní. Rozhodnutí o takovém souběhu jsme nenašli.

## 35. Pojistné zaměstnavatele a konec lhůty o víkendu (§ 24 odst. 2 písm. f))

Pojistné za zaměstnance je nákladem firmy jen tehdy, zaplatí-li ho do konce měsíce po skončení období
([§ 24 odst. 2 písm. f)](../sources/esbirka/sb-1992-586/2026-08-01.md#-24)). Za rok 2026 tento den připadá na neděli 31. ledna 2027. Stačí zaplatit v pondělí?

1. Nestačí. Zákon neukládá lhůtu k úkonu vůči správci daně, jen podmínku, kdy je pojistné nákladem.
2. Stačí. Poslední den se podle [§ 33 odst. 4 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-33) posune na pracovní den.

Model používá první čtení. Pojistné zaplacené v pondělí uzná až v období, ve kterém ho firma zaplatila. Kdo zaplatí do
pátku, vyhoví oběma. Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon považoval druhou možnost za jistou. GPT-6.3 Astra
i Claude Opus 5.6 ji zvolili také, ale označili ji za spornou. Úřední výklad jsme nenašli.

## 36. Zápočet zahraniční daně a daňový bonus (§ 35c odst. 3)

Daňový bonus je rozdíl mezi zvýhodněním na děti a daní „vypočtenou podle § 16 sníženou o slevy na dani podle § 35
a 35ba“ ([§ 35c odst. 3](../sources/esbirka/sb-1992-586/2026-08-01.md#-35c)). Sníží tu daň nejdřív i započtená zahraniční daň (§ 38f)?

1. Sníží. [Přiznání](../validation/formulare/dpfdp7-prilohy.json) odečte zápočet na řádku 330 a výsledek přenese na řádek 58, teprve od něj odečítá slevy
   a zvýhodnění na děti. Daň po slevách je nižší a bonus vyšší.
2. Nesníží. Zákon v tomto odstavci zápočet nejmenuje. Bonus by se počítal z daně před zápočtem, byl by nižší nebo by
   nevznikl.

Model používá první čtení, protože tak postupuje úřední formulář. Rozdíl nastane, jen když daň po zápočtu a slevách
klesne pod zvýhodnění na děti. Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6
odpověděli stejně jako model a odpověď označili za spornou. Úřední výklad jsme nenašli.

## 37. Období souhrnného hlášení a den dodání zboží (§ 102)

Čtvrtletní plátce hlásí služby do EU po čtvrtletích. Jakmile „uskuteční“ dodání zboží do jiného státu EU, hlásí po
měsících už od začátku téhož čtvrtletí ([§ 102 odst. 7](../sources/esbirka/sb-2004-235/2026-01-01.md#-102)). Zboží dodal 28. března 2026, fakturu vystavil 2. dubna, a
proto ho podle § 22 přizná až za duben. Od kterého čtvrtletí hlásí po měsících?

1. Od druhého. Do hlášení patří plnění, které je plátce povinen přiznat (odst. 1), a v prvním čtvrtletí žádné zboží
   nepřiznává.
2. Od prvního. Odstavec 7 mluví o uskutečnění dodání, ne o povinnosti ho přiznat.

Model používá první čtení. Daň je stejná podle obou, liší se počet hlášení a jejich lhůta. U dodání z 20. února s
fakturou z 5. března by hlášení za leden a únor mělo podle druhého čtení lhůtu už 25. března, podle modelu 27. dubna.
[Finanční správa](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/informace-stanoviska-a-sdeleni/souhrnna-hlaseni/podavani-souhrnneho-hlaseni-od-roku-2010-a-dale) mluví o měsíci, ve kterém plátce zboží dodal, pozdější fakturu neřeší (ověřeno 26. 12. 2026).

Stejně model postupuje u zálohy, kterou identifikovaná osoba přijme před poskytnutím služby. Hlásí ji za měsíc přijetí
(odst. 3), i když odstavec 5 váže lhůtu na měsíc, „ve kterém bylo plnění uskutečněno“.

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon odpověděl podle prvního čtení, GPT-6.3 Astra a Claude Opus 5.6 podle
druhého. U zálohy identifikované osoby odpověděli všichni jako model. Všechny odpovědi označili za sporné.

## 38. Příspěvek na spoření oznámený už v roce 2025 (§ 4)

Povinný příspěvek zavedl zákon účinný od 1. ledna 2026. Zaměstnavatel ho platí poprvé za měsíc, který následuje po dni,
kdy mu zaměstnanec oznámí, že právo uplatňuje ([§ 4 odst. 1 zákona č. 324/2025 Sb.](../sources/esbirka/sb-2025-324/2026-01-01.md#-4)). Zaměstnanec to písemně oznámil už
15. prosince 2025. Náleží mu příspěvek za leden?

1. Nenáleží. Před účinností zákona právo na příspěvek neexistovalo a nešlo ho uplatnit. Oznámení je potřeba podat znovu.
2. Náleží. Povinnost za leden vzniká až za účinnosti zákona a dřívější oznámení zákon nevylučuje.

Model používá první čtení a k oznámení z roku 2025 nepřihlíží v žádném měsíci. Kdyby oznámení začalo platit 1. ledna,
náležel by první příspěvek za únor. Kdo právo oznámí znovu v roce 2026, má od dalšího měsíce příspěvek podle všech
těchto možností.

[MPSV](https://mpsv.gov.cz/cms/documents/03c9c571-9ed4-b4c0-1329-830e06cfe02c/Rizikov%C3%A1%20pr%C3%A1ce%20%C3%BAvod_QaA%20(002)_revizeO52%20fin3_aktualizace.pdf) i [Ministerstvo financí](https://mf.gov.cz/cs/financni-trh/soukrome-penzijni-systemy/iii-pilir-doplnkove-penzijni-sporeni-a-p/povinny-prispevek-zamestnavatele-na-produkty-spore) uvádějí příklad s oznámením v březnu a prvním příspěvkem za duben, oznámení z doby před
účinností zákona neřeší (ověřeno 26. 12. 2026). Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon odpověděl podle prvního
čtení, GPT-6.3 Astra a Claude Opus 5.6 podle druhého. Všechny odpovědi označili za sporné.

## 39. Pojistné zaměstnavatele při přechodu na hospodářský rok (§ 24 odst. 2 písm. f))

Firma přešla od 1. dubna 2026 z kalendářního na hospodářský rok. Za leden až březen podá samostatné přiznání do 30.
června ([§ 38ma](../sources/esbirka/sb-1992-586/2026-08-01.md#-38ma)). Pojistné za březen zaplatila 20. května. Patří do nákladů těchto tří měsíců?

1. Nepatří. Pojistné je nákladem, jen když ho firma zaplatí do konce měsíce po skončení období „nebo jeho části“
   ([§ 24 odst. 2 písm. f)](../sources/esbirka/sb-1992-586/2026-08-01.md#-24)), tady do 30. dubna.
2. Patří. Podává-li firma přiznání „v průběhu zdaňovacího období“, stačí podle další věty zaplatit do termínu pro jeho
   podání.

Model používá první čtení a pojistné uzná až v období, ve kterém ho firma zaplatila. Náklad se neztratí, jen patří do
jiného přiznání. Kdo zaplatí do konce dubna, vyhoví oběma.

Stejná otázka je u pojistného, které firma srazila zaměstnancům. Jeho pozdní odvod zvyšuje výsledek hospodaření a zákon
u něj opakuje obě lhůty ([§ 23 odst. 3 písm. a) bod 5](../sources/esbirka/sb-1992-586/2026-08-01.md#-23)). Model i tu používá první čtení.

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon odpověděl podle prvního čtení, GPT-6.3 Astra a Claude Opus 5.6 podle
druhého. Všechny odpovědi označili za sporné. Úřední výklad jsme nenašli.

## 40. Konec lhůty pro odpočet DPH o víkendu (§ 73 a § 74b)

Odpočet vzniklý od roku 2025 lze uplatnit do konce druhého následujícího kalendářního roku ([§ 73 odst. 3](../sources/esbirka/sb-2004-235/2026-01-01.md#-73)). Stejně
dlouho lze zvýšit odpočet po opravě dodavatele nebo po zaplacení dluhu ([§ 74b odst. 8 a 9](../sources/esbirka/sb-2004-235/2026-01-01.md#-74b)). U nároků z roku 2026 lhůta
končí v neděli 31. prosince 2028. Posune se na pracovní den?

1. Neposune. Konec kalendářního roku je pevný den.
2. Posune. Zákon sám mluví o „uplynutí této lhůty“ a poslední den lhůty se podle [§ 33 odst. 4 daňového řádu](../sources/esbirka/sb-2009-280/2026-01-01.md#-33) posune na
   pracovní den, tady na 2. ledna 2029.

Model používá první čtení, které dává dřívější termín. Podle druhého by šlo odpočet uplatnit ještě v přiznání za
prosinec 2028 podaném do 2. ledna. Kdo ho uplatní nejpozději za listopad, čtvrtletní plátce za třetí čtvrtletí, vyhoví
oběma. Tříletou lhůtu u nároků do konce roku 2024 na pracovní den posouváme.

Příklady GFŘ [k nároku na odpočet, str. 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/94497_Novela_2025_Informace_zmeny_naroku_odpocet_dane.pdf#page=3) a [k nezaplaceným nákupům, str. 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace_k_paragrafu_74b_ZDPH.pdf#page=3) končí 31. prosince 2027, tedy v pátek, a
víkend neřeší (ověřeno 26. 12. 2026). Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6
odpověděli podle druhého čtení, Gemini ho označil za sporné a ostatní dva za jisté.

## 41. Výdaje u první splátky za podíl (§ 10 odst. 5)

Podíl v s.r.o. prodáte v roce 2025 po deseti letech za 100 milionů Kč. Polovinu dostanete hned, druhou v květnu 2026.
Tržní hodnota podílu ke konci roku 2024 byla 60 milionů Kč. Osvobození má v roce 2025 strop 40 milionů Kč, z první
splátky je proto zdanitelná pětina, tedy 10 milionů Kč. Kolik od ní odečtete?

1. 6 milionů Kč. Zdanitelná částka tvoří desetinu ceny a odečte se od ní desetina tržní hodnoty.
2. 10 milionů Kč. Výdaje vyšší než příjem lze v roce první splátky uplatnit „až do výše tohoto příjmu“ ([§ 10 odst. 5](../sources/esbirka/sb-1992-586/2025-02-15.md#-10)).
   Od splátky 50 milionů Kč se tak odečte celých 50 milionů Kč a po krácení na pětinu nezbude nic ke zdanění.

Model používá první čtení podle [klíče zkoušky Komory daňových poradců](../validation/priklady/kdp-zkousky-2025-jaro.json). Ten ale počítá druhou splátku a první, v roce
2024 celou osvobozenou, nerozebírá. Rozdíl v našem příkladu nesrovná ani druhá splátka. V roce 2026 už strop pro podíly
neplatí, takže je osvobozená celá.

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6 odpověděli podle druhého čtení,
označili ho za sporné a výsledek modelu uvedli jako druhou možnost. Úřední výklad jsme nenašli.

## 42. Roční maximum sociálního pojistného u více zaměstnavatelů (§ 15a)

Zaměstnanec má celý rok dva zaměstnavatele. U prvního dosáhl v listopadu ročního maxima, u druhého vydělal 110 000 Kč.
První mu za prosinec zúčtoval dalších 100 000 Kč. Srazí mu z nich sociální pojistné?

1. Nesrazí. Každý zaměstnavatel sleduje maximum sám podle mzdy, kterou vyplatil. Zaměstnanec může požádat o vrácení
   toho, co mu nad maximem srazil druhý. Zaměstnavatelé potvrzují jen základy, „z nichž bylo sraženo pojistné“
   ([§ 15a odst. 3](../sources/esbirka/sb-1992-589/2026-11-01.md#-15a)).
2. Srazí. Přestat platit smí jen zaměstnanec, který je v daném roce zaměstnán „jen u jednoho zaměstnavatele“ (odst. 2
   písm. a)). Tento má dva, pojistné nad maximem je proto až přeplatek (písm. b)).

Model používá první čtení. Zaměstnanec v něm dostane peníze hned, podle druhého až po žádosti. Hlavní rozdíl je u firmy.
Podle druhého čtení by ze stejné mzdy odvedla i své pojistné a to nikdo nevrací, protože její základ snižuje jen případ
podle písm. a) (odst. 4).

[ČSSZ](https://www.cssz.gov.cz/web/cz/maximalni-vymerovaci-zaklad) opakuje text zákona a maximum dosažené u jediného z více zaměstnavatelů nerozebírá. Podle [portálu mzdy.cz](https://mzdy.cz/odvody/maximalni-vymerovaci-zaklad)
„každý z nich sleduje strop jen za sebe“ (ověřeno 26. 12. 2026). Stejně zřejmě postupoval druhý zaměstnavatel v případu
z roku 2008. Mzda u něj maximum přesáhla, ale přeplatek vznikl jen ze mzdy u prvního. Soud řešil jinou otázku
([72 Ad 54/2019-22](https://vyhledavac.nssoud.cz/DokumentOriginal/Index/593866)).

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Claude Opus 5.6 odpověděl podle druhého čtení, Gemini 4 Neon a GPT-6.3 Astra jako
model. Všechny odpovědi označili za sporné.

## 43. Sleva zaměstnavatele nad ročním maximem (§ 7b)

Zaměstnanci na poloviční úvazek zbývá do ročního maxima sociálního pojistného 10 000 Kč, protože dostal mimořádné
odměny. Za červen má mzdu 30 000 Kč a firma na něj uplatňuje slevu 5 %. Z čeho se sleva počítá?

1. Z 10 000 Kč. Sleva se odečítá od pojistného a ze zbytku mzdy firma žádné neplatí.
2. Z 30 000 Kč. Sleva je 5 % „z úhrnu vyměřovacích základů zaměstnanců“ ([§ 7b odst. 1](../sources/esbirka/sb-1992-589/2026-11-01.md#-7b)). Částku nad maximem zákon
   vylučuje jen ze základu zaměstnavatele ([§ 15a odst. 4](../sources/esbirka/sb-1992-589/2026-11-01.md#-15a)), základ zaměstnance zůstává celý.

Model používá první čtení, které dává nižší slevu, tady 500 Kč místo 1 500 Kč. Stejně počítá slevy zaměstnance. V
měsíci, kdy je maximum už vyčerpané, proto žádná sleva nevyjde.

Stránka [ČSSZ ke slevám](https://www.cssz.gov.cz/slevy-na-pojistnem) ani [pokyny k přehledu o výši pojistného](https://eportal.cssz.cz/documents/20122/35802/PVPOJ_2025_pokyny.pdf) maximum u slevy nezmiňují (ověřeno 26. 12. 2026).
Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Claude Opus 5.6 odpověděl podle druhého čtení, Gemini 4 Neon a GPT-6.3 Astra jako
model. Všechny odpovědi označili za sporné.

## 44. Záloha OSVČ na zdravotní pojištění pod letošním minimem (§ 8)

Živnostník s hlavní činností měl za rok 2025 vyměřovací základ 279 342 Kč, v průměru 23 278,50 Kč na měsíc. Letošní
minimum je 24 483,50 Kč. Z čeho platí zálohy po podání přehledu?

1. Z letošního minima, tedy 3 306 Kč měsíčně. Pojistné se odvádí aspoň z minimálního základu
   ([§ 3a odst. 2 zákona č. 592/1992 Sb.](../sources/esbirka/sb-1992-592/2026-11-01.md#-3a)) a zálohy jsou jednou z forem, kterými se platí ([§ 7 odst. 1](../sources/esbirka/sb-1992-592/2026-11-01.md#-7)).
2. Z loňského průměru, tedy 3 143 Kč. [§ 8 odst. 2](../sources/esbirka/sb-1992-592/2026-11-01.md#-8) minimum nezmiňuje, zatímco odstavec 1 ho pro první rok činnosti
   ukládá výslovně.

Model používá první čtení, protože minimum žádá pojišťovna. Podle [VZP](https://www.vzp.cz/platci/informace/povinnosti-platcu-metodika/osvc/vymerovaci-zaklad) se vztahuje „jak na celkové pojistné za daný
kalendářní rok, tak na měsíčně placené zálohy“ (ověřeno 26. 12. 2026). Roční pojistné je podle obou čtení stejné, rozdíl
vyrovná doplatek po podání přehledu.

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Všichni tři čtenáři odpověděli podle druhého čtení. Claude Opus 5.6 ho označil za
jisté, Gemini 4 Neon a GPT-6.3 Astra za sporné a uvedli i první možnost. Soudní rozhodnutí jsme nenašli.

## 45. Roční maximum a úrazové pojištění (§ 12 vyhlášky č. 125/1993 Sb.)

Jediný zaměstnanec vydělal za první čtvrtletí 3 000 000 Kč, roční maximum sociálního pojistného je 2 350 416 Kč. Z čeho
firma zaplatí úrazové pojištění za druhé čtvrtletí?

1. Z celých 3 000 000 Kč. Základem je „souhrn vyměřovacích základů“ všech zaměstnanců. Zákon vylučuje částku nad maximem
   až ze základu zaměstnavatele.
2. Z 2 350 416 Kč. Základ se stanoví „shodně s postupem“ pro sociální pojistné ([§ 12 odst. 2 vyhlášky](../sources/esbirka/sb-1993-125/2012-01-01.md)) a tam
   zaměstnavatel z částky nad maximem neplatí ([§ 15a odst. 4](../sources/esbirka/sb-1992-589/2026-11-01.md#-15a)).

Model používá první čtení, protože ho uvádějí obě pojišťovny, které toto pojištění spravují. Podle [Kooperativy](https://www.koop.cz/pojisteni/pojisteni-odpovednosti/zakonne-pojisteni-odpovednosti-zamestnavatele) i
[Generali České pojišťovny](https://www.generaliceska.cz/pojisteni-odpovednosti-zamestnavatele) se § 15a na úrazové pojištění nevztahuje (ověřeno 26. 12. 2026). Podle druhého čtení by bylo
pojistné v příkladu nižší zhruba o pětinu.

Otázku našlo [druhé čtení zákona](overeni.md#druhé-čtení-zákona). Gemini 4 Neon i Claude Opus 5.6 považovali druhou možnost za jistou, GPT-6.3 Astra
odpověděl jako model a odpověď označil za spornou. Soudní rozhodnutí jsme nenašli.

## 46. Novela DPH z roku 2021 a starší nákupy (čl. II bod 1 zákona č. 355/2021 Sb.)

Plátce koupil v říjnu 2020 zboží za 121 000 Kč, odečetl 21 000 Kč DPH a nezaplatil. V říjnu 2021 mu skončila
registrace. Musí odpočet vrátit?

Odpočet z nezaplacených nákupů se při zrušení registrace vrací od 1. října 2021 ([§ 79e](../sources/esbirka/sb-2004-235/2021-10-01.md#-79e)). Pro daňové povinnosti vzniklé
před 1. červencem 2021, „jakož i pro práva a povinnosti s nimi související“, se ale použije starší znění
([čl. II bod 1](../sources/esbirka/sb-2021-355/2021-10-01.md)).

1. Musí. Povinnost vzniká až zrušením registrace a to přišlo po změně zákona. Stejný případ takto řeší
   [příklad 3 v Daňové a hospodářské kartotéce](https://www.dauc.cz/clanky/9757/dph-u-nedobytnych-pohledavek-po-novelizaci-zakona-o-dph), přechodné ustanovení ale nezmiňuje.
2. Nemusí. Vrácení odpočtu souvisí s nákupem z doby před 1. červencem 2021. Finanční správa vykládá stejnou větu novely
   z roku 2025 tak, že u opravy odpočtu rozhoduje původní plnění ([informace č. j. 82973/24, str. 7](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/82973_Souhrnna-informace-k-novele-DPH-2025.pdf#page=7)).

Model používá první čtení, které dává vyšší daň. Rozdíl nastane jen při zrušení registrace od října 2021 do června 2024,
potom už jsou nákupy z první poloviny roku 2021 starší než tři roky.

Výklad Finanční správy model používá u lhůty, ve které dlužník po opravě věřitele odpočet zase zvýší (§ 74a odst. 5). U
nákupů do konce června 2021 běží tři roky ode dne opravy, u pozdějších až od konce období. Kdo odpočet zvýší do
dřívějšího dne, vyhoví oběma čtením.

Úřední výklad přímo k novele z roku 2021 jsme nenašli (ověřeno 26. 12. 2026).

## 47. Staré faktury zaplacené v paušálním režimu (§ 2a)

Programátorka vstoupila od ledna 2027 do druhého pásma. Zákazníci jí tehdy dlužili 200 000 Kč, o které musela zvýšit
základ daně za rok 2026 ([§ 23 odst. 8](../sources/esbirka/sb-1992-586/2026-08-01.md#-23)). Za rok 2027 dostala 1 600 000 Kč včetně těchto starých faktur. První pásmo u
ní končí na 1 500 000 Kč. Může po skončení roku [ohlásit daň](../sources/esbirka/sb-1992-586/2027-01-01.md#-38ldb) podle něj?

1. Nemůže. Do pásma se počítají příjmy ze samostatné činnosti kromě osvobozených, zdaněných srážkou a těch, které nejsou
   předmětem daně ([§ 2a odst. 5 a 6](../sources/esbirka/sb-1992-586/2027-01-01.md#-2a)). Zaplacené staré faktury mezi výjimkami nejsou.
2. Může, počítá se jí jen 1 400 000 Kč. Částky, které už jednou byly zdaněny, se do základu daně nezahrnují
   ([§ 23 odst. 4 písm. d)](../sources/esbirka/sb-1992-586/2027-01-01.md#-23)).

Příjmy do modelu zadáváte vy a [návod](vstup/prijmy.md#změna-způsobu-uplatnění-výdajů) se řídí prvním čtením. Výjimka v § 23 mluví jen o základu daně, ne o příjmech.
Za rok před vstupem navíc nezaplacené faktury zvýší základ, ale ne příjmy. Podle druhého čtení by se tak do pásma
nepočítaly nikdy.

Rozdíl nastane jen u toho, koho přes hranici pásma dostanou právě staré faktury. Finanční správa otázku v
[dotazech a odpovědích](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/dotazy-a-odpovedi/dotazy-a-odpovedi-k-pausalni-dani) ani v [informaci pro roky 2025 až 2027](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok) neřeší. Příspěvek 584/19.05.21 v
[zápisu Koordinačního výboru z 15. 9. 2021](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/ZAPIS_KV_KDP_09_21.docx) popisuje jen úpravu základu (ověřeno 29. 12. 2026).
