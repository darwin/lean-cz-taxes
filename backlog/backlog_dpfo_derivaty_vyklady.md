# [backlog_dpfo_derivaty_vyklady] Opce a futures ve více druzích a obdobích

[Roční součet](../doc/vstup/ostatni.md#deriváty) už předpokládá rozhodnutí o druhu, roce a ceně podkladu.
Ze dvou celkových částek nelze tato rozhodnutí zpětně změnit. Před návrhem přepínačů vyřešit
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

## Rešerše zdrojů (ověřeno 19. 12. 2026)

Žádný závazný ani úřední zdroj nerozhoduje žádnou ze tří otázek pro současné znění. Zákon deriváty v § 10 nejmenuje.
[NSS 2 Afs 58/2011](https://sbirka.nssoud.cz/cz/dan-z-prijmu-okamzik-vzniku-zdanitelneho-prijmu-pri-vyuziti-opce.p2529.html)
se týká nepřevoditelné opce člena orgánu, ne obchodované opce. Praxe brokerů a daňových aplikací se rozchází
ve všech třech bodech. Volby proto musí zůstat výslovné a podložené.

### Druh příjmu

- [Pokyn GFŘ D-59](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf)
  účinný od roku 2023 převzal z D-22 větu k § 10 odst. 1 písm. b): „Za jinou věc se považuje také nehmotná věc,
  např. právo na pohledávku nebo měnový pár.“ Úplatný převod derivátu tak lze číst jako převod jiné věci
  podle bodu 3. Stejně odpověděl [DAUČ v roce 2017](https://www.dauc.cz/clanky/328/dotazy-a-odpovedi-dan-z-prijmu-fyzickych-osob).
  K § 10 odst. 4 pokyn jen opakuje, že druhy odpovídají § 10 odst. 1 a posuzují se samostatně.
- Do stejného druhu by pak patřila i kryptoaktiva a další jiné věci. Model je dnes vede
  jako samostatný případ bodu 3 ([otázka 5](../doc/otazky.md#5-kryptoaktiva-jako-druh-příjmu-v--10)).
  Věta „příspěvek derivátů nezávisí na výsledku kryptoaktiv“ z [ročního součtu](../doc/vstup/ostatni.md#deriváty)
  by při tomto čtení neplatila.
- Uplynutí vypsané opce, finanční vypořádání futures ani denní vyrovnání marže není převodem věci.
  Pro tato plnění zbývá zbytkové písm. q) v roce 2025 a písm. r) od roku 2026. Jedno portfolio se tak může
  rozpadnout do dvou druhů podle druhu plnění, ne podle typu kontraktu. U zbytkového písmene se navíc
  neuplatní výluka z osvobození v § 10 odst. 3 písm. a). Úhrn příjmů tohoto druhu do 50 000 Kč by byl osvobozen.
  Praxe osvobození u derivátů odmítá bez rozlišení.
- Kódy přílohy č. 2 nejsou druhy příjmu. [Pokyny za rok 2026](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_22.pdf#page=2)
  mají kód C pro movité věci a F pro jiné ostatní příjmy. Pod F výslovně spojují hazardní hry podle
  písm. h) bodů 2 až 6, které § 10 odst. 3 písm. b) posuzuje jako jednotlivé druhy. Weby
  [Taxomat](https://taxomat.cz/jak-na-dane/daneni-opci-a-jejich-vypocty-v-taxomatu),
  [Hedger](https://hedger.cz/blog/zdaneni-opci-v-cesku-pravidla-priklady-a-prakticky-postup),
  [Taxero](https://taxero.cz/blog/opcni-obchody-zdaneni-cesko) a [Alocano](https://alocano.cz/dane-z-akcii/tastytrade)
  dávají deriváty pod F a kryptoaktiva pod C. Písmeno ani bod zákona neuvádějí.
- Opce a futures od sebe žádný zdroj neodděluje. [KV KDP 29. 5. 2002](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/29052002.pdf#page=7)
  připustil u nepodnikatele započíst zisky a ztráty z derivátových operací v témže období.
  Taxero výslovně spojuje opce, futures a CFD. [Informace XTB z roku 2022](https://xtb.scdn5.secure.raxcdn.com/file/0102/53/2022-04-25%20Informace%20pro%20klienty_zdaneni%20prijmu%20z%20obchodovani%20s%20derivaty_c9d0656cb5.pdf)
  uvádí, že finanční správa rozsah jednoho druhu u derivátů nedefinovala. Taxomat počítá výdaje
  po jednotlivých opcích, takže ztrátu propadlé koupené opce nezapočte proti jiným obchodům.
- Související vada znění: § 10 odst. 4 i od roku 2026 řadí kurzový zisk z účtu v cizí měně pod
  [písm. q)](../sources/esbirka/sb-1992-586/2026-01-01.md#-10), které nyní upravuje kvalifikované zaměstnanecké
  opce. Výjimka pro směnu na regulovaném trhu tento zisk z písmene vyjímá. Řeší ji
  [otázka 18](../doc/otazky.md#18-odkaz-na-písm-q-u-kurzového-zisku--10-odst-4).

### Rok vypsané opce

- [§ 5 odst. 1](../sources/esbirka/sb-1992-586/2026-08-01.md#-5) vychází z příjmů plynoucích ve zdaňovacím období
  a z výdajů vynaložených na jejich dosažení. Pravidlo pro výdaj zaplacený po roce příjmu chybí v zákoně, D-59
  i pokynech k příloze č. 2.
- **Rok inkasa:** Taxomat, Hedger a [Daně se Standou](https://danesestandou.cz/blog/financni-derivaty/) zdaní
  prémii v roce přijetí. Zpětný odkup přiřadí k témuž roku, a to jen při znalosti před podáním. Jinak jej
  uplatní dodatečným přiznáním. Taxomat uvádí příklad prodeje v roce 2025 a odkupu v lednu a srpnu 2026.
- **Rok uzavření:** Taxero zdaní celou pozici až v roce expirace, odkupu nebo přiřazení. Uvádí příklad
  putu vypsaného v prosinci 2026 s expirací v lednu 2027.
- Hedger nabízí druhý postup jako přepínač a označuje ho za názor části poradců. Žádný ze zdrojů neopírá
  volbu o stanovisko správce daně.

### Přiřazení a uplatnění opce

- **Samostatně:** Taxero u obou stran a Taxomat a Hedger u vypsané opce zdaní prémii v § 10. Akcie
  pak mají cenu strike. Časový test a limit 100 000 Kč se počítají jen pro akcie.
- **V ceně akcií:** Taxomat a Hedger u koupené opce zvýší pořizovací cenu nebo sníží prodejní cenu akcií.
  Taxomat s Hedgerem nabízejí stejný postup i pro vypsanou opci. Alocano uvádí cenu upravenou o prémii
  bez rozlišení. Opora je v [§ 10 odst. 5](../sources/esbirka/sb-1992-586/2026-08-01.md#-10), podle kterého je
  výdajem cena, za kterou poplatník věc prokazatelně nabyl. U přijaté prémie vypsaného putu jde o snížení
  ceny, které ustanovení nepopisuje.
- Při druhém postupu se prémie může stát součástí prodeje osvobozeného časovým testem. Taxero to
  označuje za méně opatrnou variantu. Hedger upozorňuje, že prémii už zdaněnou v podaném přiznání nelze
  přesunout. Časový test akcií všechny zdroje počítají ode dne přiřazení nebo uplatnění.

### Co z toho plyne pro návrh

- Doplnit k prvnímu příkladu variantu, kde jeden zisk vznikne prodejem a druhý expirací vypsané opce.
  Rozlišení opce a futures samo nestačí. Doplnit i souběh se ztrátou z kryptoaktiv a úhrn příjmů do 50 000 Kč.
- Vstup musí u každého plnění nést ID kontraktu, datum, druh plnění a částku. Druhy plnění jsou nákup, prodej,
  vypsání, odkup, expirace, přiřazení, uplatnění a finanční nebo denní vypořádání. Bez druhu plnění nelze
  volbu druhu příjmu provést.
- Kandidáti stálých ID výkladu: druh příjmu `b3` proti `zbytkove`, rok vypsané opce `inkaso` proti `uzavreni`
  a prémie při přiřazení `samostatne` proti `v-cene`. Každý nese odkazy výše, žádný není výchozí.
- Rozhodnutí nemůže vycházet z praxe aplikací. Předtím ověřit, zda KV KDP po roce 2014 deriváty u fyzických
  osob neprojednal. Jinak zvážit dotaz na GFŘ nebo příspěvek do KV s těmito příklady.
