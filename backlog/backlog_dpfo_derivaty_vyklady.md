# [backlog_dpfo_derivaty_vyklady] Opce a futures ve více druzích a obdobích

[Roční součet](../doc/vstup/ostatni.md#deriváty) už předpokládá rozhodnutí o druhu, roce a ceně podkladu.
Ze dvou celkových částek nelze tato rozhodnutí zpětně změnit. [Knihovna CzViews](../CzViews/README.md)
proto začíná porovnáním dopadu dvou hypotéz nad již vymezenými skupinami.
Před přiřazením výkladu konkrétnímu typu obchodu posoudit
[otázku 17](../doc/otazky.md#17-deriváty-v--10) pro každý případ samostatně.
U každého dohledat aktuální oporu pro roky 2025–2027 a číselný příklad s doloženým vypořádáním.

## Podklady a příklady, které odliší výklady

- **Jeden druh, nebo dva.** Vyžádat úhrny příjmů i výdajů zvlášť za opce a futures. Na zdanitelných
  obchodech s výsledky +100 000 a −40 000 Kč musí jít rozlišit příspěvek 60 000 a 100 000 Kč.
  Znovu posoudit i případné osvobození při rozdílném seskupení. Historický souhlas MF se společným
  započtením sám nerozhoduje o dnešním rozsahu druhu.
- **Uzavření vypsané opce v jiném roce.** Spojit přijetí prémie 80 000 Kč v prosinci 2025 a úhradu
  30 000 Kč za uzavření v lednu 2026 společným ID kontraktu. Srovnat náklad v roce úhrady s přiřazením
  k roku prémie. Určit, zda by druhý postup vyžadoval změnit dřívější přiznání. Nepřenášet ztrátu automaticky.
- **Přiřazení opce a akcie.** U vypsané prodejní opce spojit prémii 10 000 Kč s nákupem akcií za 200 000 Kč
  a pozdějším prodejem. Porovnat samostatnou prémii s pořizovací cenou 190 000 Kč. Ověřit i časově osvobozený
  prodej. Prémii nezapočítat dvakrát. Zvlášť vymezit opce vedoucí k prodeji akcií.

Příklady rozlišují možné dopady. Neurčují, který postup je přípustný. Nejdřív doložit výklad a minimální
vstupy, teprve poté rozhodnout v ADR podle [verzování scénářů](../adrs/0017-2026-12-15-verze-scenaru.md),
zda má jít o samostatné varianty nebo výslovnou volbu v modelu. Požadovat stálé ID výkladu v dokladu,
původ částek a porovnání přes `diff` včetně dotčených let. Volba bez potřebných údajů musí být odmítnuta.
Pro účetní operace brokera neodvozovat žádný výklad z názvu sloupce nebo znaménka částky.

## Rešerše zdrojů (ověřeno 19. a 20. 12. 2026)

Žádný závazný ani úřední zdroj nerozhoduje žádnou ze tří otázek pro burzovní opce a futures. Úřední prameny
ale rozhodují dílčí premisy: co tvoří druh příjmu, kdy se nabývá akcie a jak se přiřazují výdaje k prodeji.
Rešerši 20. 12. 2026 oponovaly modely Gemini 4 Neon (xhigh, Antigravity CLI 1.5.31) a GPT-6.3 Astra (max,
Codex CLI 0.179.0). Převzali jsme jen výtky ověřené v zákoně nebo v otevřeném zdroji. Placené zdroje,
které jsme sami neotevřeli, nesou poznámku „podle oponentury“.

### Druh příjmu

- **Druh je písmeno nebo bod § 10 odst. 1.** [Důvodová zpráva k zákonu č. 349/2023 Sb.](https://www.psp.cz/sqw/text/tiskt.sqw?o=9&ct=488&ct1=0)
  (sněmovní tisk 488, zvláštní část k § 10 odst. 1) od roku 2024 uvádí, že „každý pododstavec a bod
  představuje jednotlivý druh příjmu“. Samostatný druh „deriváty“, ani zvlášť „opce“ a „futures“, tak zákon
  nezná. O druhu rozhoduje, pod které písmeno nebo bod každé plnění spadá.
- **Převod práva z derivátu je převodem jiné věci.** [Pokyn GFŘ D-59](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=15)
  účinný od roku 2023 převzal z D-22 větu k § 10 odst. 1 písm. b): „Za jinou věc se považuje také nehmotná věc,
  např. právo na pohledávku nebo měnový pár.“ Bod 3 pro deriváty uvádějí i [DAUČ v roce 2017](https://www.dauc.cz/clanky/328/dotazy-a-odpovedi-dan-z-prijmu-fyzickych-osob)
  a podle oponentury také Eva Sedláková v textu „ZDP po novelách“ z dubna 2026 (i-poradce, placené).
- **Kryptoaktiva leží ve stejném bodě.** Zdanitelný převod kryptoaktiv řadí pod bod 3
  [Informace GFŘ z 30. 3. 2022](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Info_kryptomeny_GFR.pdf#page=12)
  i podle oponentury rozsudek KS v Brně 30 Af 29/2020-48. Převedené derivátové právo a kryptoaktivum
  pak tvoří jeden druh. Zisk 100 000 Kč z prodeje opce a ztráta 40 000 Kč z kryptoaktiva dají základ 60 000 Kč.
  Věta o nezávislosti výsledku derivátů na kryptoaktivech v [ročním součtu](../doc/vstup/ostatni.md#deriváty)
  platí jen jako omezení vstupu na předem oddělenou skupinu, ne jako pravidlo zákona
  ([otázka 5](../doc/otazky.md#5-kryptoaktiva-jako-druh-příjmu-v--10)).
- **Plnění bez převodu míří spíš do zbytkového písmene.** Prostá expirace, peněžní vypořádání a definitivní
  denní vypořádání futures nepřevádějí existující právo. Zbývá pro ně písm. q) v roce 2025 a r) od roku 2026.
  Vypsání opce zakládá nové právo protistrany, takže přijatá prémie také spíš spadá do zbytkového písmene.
  Uzavření protisměrným obchodem je převodem jen tehdy, když se původní právo skutečně převádí.
  Jedno portfolio se tak dělí podle právního mechanismu plnění. Záznam `SELL` nebo `BUY` ve výpisu
  mechanismus neurčuje. Rozhodují pravidla burzy a clearingu, například [OCC](https://www.theocc.com/getmedia/a151a9ae-d784-4a15-bdeb-23a029f50b70/riskstoc.pdf#page=14)
  nebo [CME](https://www.cmegroup.com/clearing/files/CME-Money-Calculations-Futures-and-Options.pdf#page=1).
- **Osvobození do 50 000 Kč.** Výluka v § 10 odst. 3 písm. a) zahrnuje písm. b), ne zbytkové písmeno.
  Rozhoduje úhrn příjmů druhu před výdaji. Prémie 80 000 Kč s odkupem 30 000 Kč dá v obou čteních
  základ 50 000 Kč. Praxe osvobození u derivátů odmítá, většinou jen s odkazem na limit cenných papírů.
- **Směna měn jako analogie.** Podle téže důvodové zprávy (k § 10 odst. 4) se kurzový zisk ze směny
  na regulovaném trhu zdaňuje podle písm. b) bodu 3. Směnu z ostatních účtů zákonodárce zařadil
  do zbytkového písmene záměrně, kvůli osvobození bagatelních částek. Závěr se týká jen směny měn,
  ne všech obchodů na regulovaném trhu.
- **Praxe.** Kódy přílohy č. 2 nejsou druhy příjmu. [Pokyny za rok 2026](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_22.pdf#page=2)
  mají C pro movité věci a F pro jiné ostatní příjmy. [Taxomat](https://taxomat.cz/jak-na-dane/druhy-prijmu-z-investic),
  [Hedger](https://hedger.cz/blog/zdaneni-opci-v-cesku-pravidla-priklady-a-prakticky-postup) a
  [Alocano](https://alocano.cz/dane-z-akcii/tastytrade) dávají deriváty pod F a kryptoaktiva pod C.
  [Taxero z 16. 12. 2026](https://taxero.cz/blog/zapocteni-ztrat-akcie-krypto-derivaty) uvádí oba výklady
  započtení s kryptoaktivy a odlišuje prodej opčního práva od vypořádání futures. Podle oponentury
  [Patria](https://cdn.patria.cz/Danove-principy-2024-FO.pdf#page=11) zpochybňuje započtení mezi různými
  deriváty. [KV KDP 29. 5. 2002](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/29052002.pdf#page=7)
  podle tehdejší úpravy připustil započíst všechny derivátové operace v témže období.
  [Informace XTB z roku 2022](https://xtb.scdn5.secure.raxcdn.com/file/0102/53/2022-04-25%20Informace%20pro%20klienty_zdaneni%20prijmu%20z%20obchodovani%20s%20derivaty_c9d0656cb5.pdf)
  uvádí, že finanční správa rozsah druhu nedefinovala. Hedger se odvolává na Taxomat, nejde tedy
  o nezávislé názory.
- Související vada znění: § 10 odst. 4 a 5 i od roku 2026 řadí kurzový zisk a kurzovou ztrátu z účtu
  v cizí měně pod [písm. q)](../sources/esbirka/sb-1992-586/2026-01-01.md#-10), které nyní upravuje
  kvalifikované zaměstnanecké opce. Směna na regulovaném trhu je z obou vět vyňata. Řeší ji
  [otázka 18](../doc/otazky.md#18-odkaz-na-písm-q-u-kurzových-rozdílů--10-odst-4-a-5).

### Rok vypsané opce

- **Prémie patří do roku přijetí.** [§ 5 odst. 1](../sources/esbirka/sb-1992-586/2026-08-01.md#-5) počítá
  s příjmy plynoucími ve zdaňovacím období. [NSS 8 Afs 261/2023-56](https://vyhledavac.nssoud.cz/DokumentOriginal/Html/747022)
  ze 14. 11. 2025 odmítl, že by ostatní příjem vyžadoval skutečné zvýšení majetku. Definitivně přijatá prémie
  je proto příjmem roku inkasa i přes trvající závazek. Výjimkou mohou být opce, jejichž prémie se podle
  pravidel clearingu při otevření definitivně nehradí. Postup Taxomatu, Hedgeru a
  [Daní se Standou](https://danesestandou.cz/blog/financni-derivaty/) tomu odpovídá.
  [Taxero](https://taxero.cz/blog/opcni-obchody-zdaneni-cesko) zdaní pozici až v roce uzavření. Tento postup
  má slabší oporu. Příklad přelomu let 2026 a 2027 uvádí [jiný článek Taxera](https://taxero.cz/blog/jak-zdanit-opce-z-interactive-brokers).
- **Odkup v dalším roce lze přiřadit k roku prémie, jistota chybí.** U převodu věci podle § 10 odst. 5
  GFŘ v [KV 563/18.03.20](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/ZAPIS_KV_KDP-09_2020.docx)
  souhlasilo s výdaji souvisejícími s prodejem „nezávisle na tom, ve kterém období byly hrazeny“.
  [NSS 1 Afs 37/2014-46](https://vyhledavac.nssoud.cz/DokumentOriginal/Html/631319) v bodu 22 uznal daň
  z převodu nemovitostí, i když byla uhrazena v jiném období. Zákon pozdější úhradu výslovně řeší
  i u vrácené zálohy a u převodu jmění na společníka. Analogie se týká převodu věci. U prémie ze zbytkového
  písmene a u odkupu jako nového protisměrného obchodu zůstává sporná.
- **Uplatnění v roce úhrady není automatické.** Výdaj musí sloužit k dosažení konkrétního příjmu
  ([NSS 1 Afs 37/2023-30](https://vyhledavac.nssoud.cz/DokumentOriginal/Index/719340#page=6), body 24 a 25).
  Shodné písmeno s jiným příjmem roku 2026 tuto vazbu samo nezakládá. Odkup obvykle není vrácením
  příjmu podle § 5 odst. 6 ani vrácenou zálohou.
- **Proces.** Okamžik podání přiznání o hmotném právu nerozhoduje. Před podáním lze výdaj zahrnout
  do řádného přiznání. Poté přichází v úvahu opravné přiznání podle § 138 daňového řádu, po stanovení daně
  dodatečné podle § 141. Tvrzení aplikací, že výdaj „propadá“, není pravidlem zákona.
- **Kurz.** Podle [NSS 2 Afs 4/2019-35](https://vyhledavac.nssoud.cz/DokumentOriginal/Html/653186) se výdaj
  při jednotném kurzu přepočte kurzem roku vynaložení. Rozsudek se týkal nákupu cenných papírů v roce 2011
  a prodeje v roce 2012. Pro odkup přiřazený k roku prémie jde o analogii, ne o výrok soudu.
- **Futures přes konec roku.** Počáteční marže je zajištění bez příjmu. Definitivní denní vypořádání
  může být příjmem nebo výdajem v jednotlivých dnech, pouhé přecenění ne. Taxero čeká na uzavření pozice.
  Bez doložených podmínek vypořádání nelze mezi postupy rozhodnout.

### Přiřazení a uplatnění opce

- **Čtyři případy podle směru platby.** Zaplacená prémie uplatněného koupeného callu patří do pořizovací ceny
  akcií. Zaplacená prémie uplatněného koupeného putu je výdajem souvisejícím s převodem. Obojí podporuje
  věta [§ 10 odst. 5](../sources/esbirka/sb-1992-586/2026-08-01.md#-10) o nabývací ceně akcie a výdajích
  souvisejících s převodem a § 24 odst. 7 písm. c). Přijatou prémii vypsaného putu i callu je přesvědčivější
  posoudit samostatně. Investor si ji ponechá i bez uplatnění a snížení ceny nebo zvýšení tržby o ni zákon
  nepopisuje. Taxero tak postupuje u všech případů. Taxomat a Hedger u vypsané opce, s přepínačem pro cenu
  akcií, Hedger jen při přiřazení v roce prémie.
- **Limit 100 000 Kč.** [§ 4 odst. 1 písm. t)](../sources/esbirka/sb-1992-586/2026-08-01.md#-4) testuje příjmy.
  Koupený put se strike 104 000 Kč a prémií 6 000 Kč limit překročí, i když aplikace ukáže tržbu 98 000 Kč.
  U vypsaného callu se strike 98 000 Kč by prémie 6 000 Kč zahrnutá do tržby limit překročila.
- **Časový test běží od nabytí akcií.** Pokyn [D-59 k § 4](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=3)
  určuje u zaknihovaných cenných papírů den připsání na účet majitele. Ten se může lišit od dne uplatnění
  nebo přiřazení. U koupeného putu a krytého callu se prodávají už držené akcie a test se počítá od jejich
  původního nabytí. V roce 2025 navíc platí společný strop 40 mil. Kč podle § 4 odst. 3, od roku 2026
  už jen pro kryptoaktiva.
- **Krytý call vypsaný před uplynutím 3 let.** [§ 4 odst. 1 písm. u)](../sources/esbirka/sb-1992-586/2026-08-01.md#-4)
  vylučuje příjem z budoucího převodu uskutečněného do 3 let od nabytí, i když kupní smlouva bude uzavřena
  později. Odborný příklad Sedlákové se smlouvou o smlouvě budoucí (i-poradce, podle oponentury) z toho
  dovozuje zdanitelnost. U burzovního callu protistrana nemusí právo využít, prémie se nevrací a vypisovatel
  může pozici uzavřít. Riziko je reálné, jeho automatické použití na každý krytý call ne.
- **Oprava podaného přiznání.** Hedger tvrdí, že zdaněnou prémii nelze přesunout. Opravu za zákonných
  podmínek umožňují § 138 a § 141 daňového řádu.

### Co z toho plyne pro návrh

- **Čtvrtá otázka: výdaj bez vlastního příjmu.** Propadlá koupená opce nemá příjem. Taxomat a Hedger výdaj
  neuznají, Taxero ano. Podle NSS 1 Afs 37/2023-30 je vyloučení osamocené propadlé opce obhajitelné.
  U doložené strategie, například spreadu, může jít o výdaj k příjmu jiné části. Rozlišit uznatelnost
  výdaje od omezení výsledku druhu na nulu.
- **Příklady.** Kromě tří úvodních doplnit: prodej opce se ziskem a kryptoaktivum se ztrátou, prémii 40 000 Kč
  s dalším zbytkovým příjmem 15 000 Kč, propadlou koupenou opci vedle ziskové, spread s propadlou ochrannou
  opcí, denní vypořádání futures přes 31. prosinec, koupený put a vypsaný call u limitu 100 000 Kč
  a připsání akcií až po dni uplatnění.
- **Vstupy.** U každého plnění ID kontraktu, otevřené množství, roli investora, právní mechanismus
  (otevření, převod, protisměrné uzavření, splnění, zánik), data obchodu, vzniku nároku, platby a vypořádání,
  příznak definitivního vypořádání, hrubé částky, poplatky a měnu zvlášť. Dále vazbu na konkrétní akcie
  a mezi částmi strategie a doklad o pravidlech burzy. Bez mechanismu nelze druh příjmu určit.
- **Výklady.** Kandidáti stálých ID: druh `b3` proti `zbytkove`, rok `inkaso` proti `uzavreni`, prémie
  `samostatne` proti `v-cene`. Nepouštět jejich volný kartézský součin. Zařazení pod bod 3 musí spojit všechny
  příjmy bodu včetně kryptoaktiv. Prémie v ceně akcií nesmí zůstat samostatným výdajem. Pouhá blokace
  peněz není alternativním rokem zdanění. Žádný výklad není výchozí.
- **Cesta k rozhodnutí.** Projednání derivátů fyzických osob v KV KDP po roce 2014 jsme nenašli, Codex prošel
  zápisy 2015–2026. Závazné posouzení podle [§ 24a](../sources/esbirka/sb-1992-586/2026-08-01.md#-24a) se týká
  jen rozdělení výdajů mezi zdanitelné a osvobozené příjmy, ne zařazení příjmu. Poplatek je 10 000 Kč.
  Nejlevněji: získat [odpověď DAUČ č. 43891](backlog_zdroj_dauc_43891.md) z 8. 4. 2024 o započtení
  derivátů s kryptem a [výklady Poradce](backlog_zdroj_poradce_2026.md),
  [vlastní dotaz finanční správě](backlog_dotaz_fs_opce.md) místo neidentifikované odpovědi, na kterou se
  odvolávají Taxomat a Hedger, a existující metodiku GFŘ
  podle zákona č. 106/1999 Sb. Otázku 18 řešit samostatným podnětem ministerstvu financí. Pro ostatní
  otázky připravit příspěvek do KV KDP s příklady výše. Závazný výklad přinese jen rozsudek v konkrétní věci.
