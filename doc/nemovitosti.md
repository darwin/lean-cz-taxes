# Daň z nemovitých věcí

[Ukázka scénáře](../examples/scenare/nemovitosti.md) · [Co zadat](#co-zadat) · [Koeficienty](#koeficienty) · [Osvobození](#osvobození) · [Přiznání a platby](#přiznání-a-platby) · [Listy a řádky přiznání](#listy-a-řádky-přiznání) ·
[Hranice modelu](hranice-modelu.md#daň-z-nemovitých-věcí)

Kolik zaplatíte za byt, dům, garáž nebo pozemek a co napsat do přiznání? Evidence nemovitostí spočítá daň na roky 2025
až 2027 a rozdělí nemovitosti na výpočtové listy i s čísly řádků.

<!-- overit -->
```bash
./alenka nemovitosti examples/scenare/nemovitosti.md
```

Scénář popisuje byt 80 m², garáž ve stejném domě a třetinu zahrady ve vedlejší obci. V druhé variantě zvýší město místní
koeficient z 1 na 3.

| Místní koeficient města | Byt | Garáž | Třetina zahrady | Daň celkem |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 858 | 334 | 90 | 1 282 |
| 3 | 2 574 | 1 002 | 90 | 3 666 |

Za zahradu vychází 35 Kč, při přiznání za podíl se ale platí nejméně 90 Kč. Vyšší koeficient ji neovlivnil. Leží v jiné
obci a koeficient celé obce se navíc na zemědělskou půdu nevztahuje.

## Co zadat

Rozhoduje stav k 1. lednu roku. Údaje najdete na listu vlastnictví, v kupní smlouvě a v prohlášení vlastníka.

<!-- overit -->
```alenka
verze 1
rok 2027

varianta Dům se zahradou
    nemovitosti.uzemi.ves:
        koeficientObce = 1,4
        mistniKoeficient = 2
        cenaPudy = 7,12 Kč

    nemovitosti.stavby.dum:
        uzemi = ves
        druh = obytnyDum
        zastavenaPlocha = 118
        dalsiPodlazi = 1

    nemovitosti.stavby.kolna:
        uzemi = ves
        druh = prislusenstviDomu
        zastavenaPlocha = 24

    nemovitosti.pozemky.dvur:
        uzemi = ves
        druh = zastavenaPlocha
        vymera = 410
        zastaveno = 142

    nemovitosti.pozemky.zahrada:
        uzemi = ves
        druh = zahrada
        vymera = 620
```

| Tabulka | Co do ní patří |
| --- | --- |
| `uzemi` | Katastrální území a jeho [koeficienty](#koeficienty). U území v různých krajích doplňte `kraj`, daň se pak sečte zvlášť za každý finanční úřad. |
| `pozemky` | Druh pozemku z katastru, `vymera` a v `zastaveno` plocha pod zdanitelnou stavbou. U ostatní plochy uveďte i `vyuziti`. |
| `stavby` | Dům, příslušenství, chata, garáž nebo stavba pro podnikání se zastavěnou plochou a počtem dalších podlaží. |
| `jednotky` | Byt, garáž nebo nebytový prostor zapsaný v katastru jako jednotka, s podlahovou plochou a údajem `podilNaPozemku`. |

- **Pozemek pod domem.** Celou stavební parcelu zadejte jako `zastavenaPlocha` a do `zastaveno` napište plochu domu.
  Za ni platíte jen daň ze stavby. Pozemek u bytového domu, který patří k jednotkám, nezadávejte vůbec.
- **Stavební pozemek.** Jako `stavebniPozemek` zadejte jen část, kterou smíte podle platného povolení zastavět, a to v
  rozsahu plochy nadzemní části stavby. Zbytek pozemku zadejte zvlášť s jeho druhem z katastru. Pozemek pro stavbu
  rozvodů energií a vody, kanalizace nebo dopravy, která bude aspoň zčásti osvobozená podle § 9 odst. 1 písm. g), i)
  nebo j), stavebním pozemkem není (§ 1a odst. 2).
- **Zpevněná plocha.** Jako `zpevnenaPlocha` zadejte jen plochu, kterou užíváte k podnikání nebo máte v obchodním
  majetku (§ 1a odst. 1 písm. o)). Soukromý dvůr nebo příjezd zadejte druhem pozemku z katastru.
- **Zastavěná plocha stavby.** Zadejte půdorys nadzemní části i s obvodovými zdmi, lodžiemi a arkýři, bez balkonů.
  Stavební zákon sice od 1. ledna 2027 arkýře vynechává, pro stavby dokončené nebo užívané dřív ale
  [platí původní definice](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/91154_26_MP_urceni_zastavene_plochy.pdf#page=4) (§ 19c).
- **Příslušenství domu.** U kolny nebo dílny zadejte celou zastavěnou plochu. Prvních 16 m² každé budovy model odečte.
- **Další podlaží.** Počítejte nadzemní podlaží nad prvním, která přesahují dvě třetiny zastavěné plochy. U staveb
  pro podnikání stačí třetina. Patří k nim i ustoupené podlaží a účelově určené podkroví. První nadzemní podlaží
  smí mít podlahu nejvýš 0,80 m pod nejnižším bodem okolního terénu, pokud projekt neurčuje jinak (§ 11 odst. 3).
- **Podíl.** Vlastníte-li nemovitost s někým dalším a podáváte přiznání jen za sebe, doplňte `podil.citatel`
  a `podil.jmenovatel`. Společné jmění manželů podíl nemá. Nejnižší daň za podíly je 90 Kč zvlášť za pozemky a zvlášť
  za stavby a jednotky, u každého finančního úřadu znovu. Neplatí, když jsou všechny podíly zcela osvobozené.
- **Provozovna doma.** Do `podnikaniPlocha` napište podlahovou plochu nebytového prostoru, ve kterém podnikáte.
  Zemědělskou prvovýrobu, lesní a vodní hospodářství vynechte (§ 11a odst. 1 a 2). Patří sem i místnost, ve které
  podnikáte v ubytování. Osvobozenou část vynechte. Převažuje-li v nadzemní části domu, chaty
  nebo garáže plocha k podnikání, zadejte celou stavbu jako `podnikani` (§ 10a odst. 3).
- **Obchodní majetek.** Stavbu nebo jednotku v obchodním majetku zadejte jako `podnikani`, i když v ní nepodnikáte.
  Výjimku má obytný dům s příslušenstvím, garáž zapsaná jako jednotka a jednotka bez jiného nebytového prostoru než
  garáže, sklepa nebo komory (§ 10a odst. 4).
- **Rekreace.** Rodinný dům, který užíváte k rodinné rekreaci, zadejte jako `rekreace` (§ 1a odst. 1 písm. b)).

Všechna pole vypíše `./alenka katalog evidenceNemovitosti nemovitosti.stavby.dum`.

## Koeficienty

Hodnoty pro své katastrální území najdete ve [vyhledávači Finanční správy](https://adisspr.mfcr.cz/pmd/vyhledani-koeficientu). Model je nedohledává, hlídá jen jejich
zákonné meze. Bez `mistniKoeficient` počítá s 1, jako by obec žádný nevyhlásila (§ 12 odst. 3), a uvede to mezi
předpoklady. Když ho obec opravdu nemá, zapište 1.

| Pole | Co znamená | Kde se použije |
| --- | --- | --- |
| `koeficientObce` | Koeficient podle počtu obyvatel, 1 až 5 | Obytný dům a příslušenství, byt, ostatní jednotka a stavební pozemek |
| `mistniKoeficient` | Koeficient vyhlášený obcí, 0,5 až 5 | Všechno kromě zemědělské půdy, travních porostů a nevyužitelných ploch |
| `cenaPudy` | Průměrná cena půdy za m² | Orná půda, chmelnice, vinice, zahrada, sad a travní porost |

Obec může vyhlásit zvláštní koeficient pro skupinu nemovitostí nebo pro vybrané z nich. Zapište ho přímo k nemovitosti,
výpočet ho použije místo koeficientu území. Platí-li zároveň koeficient pro skupinu a pro katastrální území nebo
městskou část, patří tam zpravidla vyšší z nich (§ 12 odst. 7 a 8). U zemědělské půdy, travních porostů
a nevyužitelných ploch zapisujte jen koeficient vyhlášený pro celou jejich skupinu, nejvýš 1,5 (§ 12ab odst. 6).

## Osvobození

Do `osvobozeni.pismeno` patří písmeno z § 4 odst. 1 u pozemku a z § 9 odst. 1 u stavby nebo jednotky. Zda podmínky
splňujete, ověřte v [zákoně](../sources/esbirka/sb-1992-338/2027-01-01.md#-9).

| Důvod | Zápis | Jak dlouho |
| --- | --- | --- |
| Ekologicky významný prvek nebo ochranné pásmo vodního zdroje I. stupně | pozemek, `pismeno = k` | Trvale |
| Zemědělská půda osvobozená vyhláškou obce | pozemek, `pismeno = v` | Podle vyhlášky |
| Bydlení držitele průkazu ZTP nebo ZTP/P s dávkou na živobytí | dům nebo byt, i s převažující provozovnou, `pismeno = n` | Trvale |
| Přechod z pevných paliv na obnovitelný zdroj | stavba nebo jednotka, `pismeno = r` | 5 let od roku po změně |
| Kulturní památka po stavební úpravě | stavba nebo jednotka, `pismeno = p` | 8 let od roku po kolaudaci |

- **Část nemovitosti.** U pozemku doplňte `osvobozeni.vymera`, u stavby `osvobozeni.podlahovaPlocha`
  a `osvobozeni.celkovaPodlahovaPlocha`. Bez nich je osvobozená celá nemovitost.
- **Časové omezení.** V `osvobozeni.rokUdalosti` uveďte rok změny vytápění, kolaudace nebo rekultivace. Výpis ukáže
  poslední rok a po něm už daň počítá. Konec se do přiznání nepíše, pokud nemovitost nemá další osvobození.
- **Přiznání.** Většinu nároků uplatníte v přiznání a nemovitost v něm zůstane i s nulovou daní. Osvobození podle
  vyhlášky platí samo a nemovitost do přiznání nepatří.

## Přiznání a platby

Přiznání podáváte jen tehdy, když se proti poslednímu něco změnilo. Každý kraj má vlastní finanční úřad, proto se
posuzuje zvlášť.

<!-- overit -->
```bash
./alenka nemovitosti examples/scenare/nemovitosti-zmeny.md
```

V ukázce jste koupili garáž ve městě, kde už máte byt, a prodali jedinou chatu v jiném kraji. Nejpozději 1. února 2027
podáte za garáž přiznání se změnami, prodej chaty jen oznámíte. Zapíše-li katastr garáž až v březnu, prodlouží se lhůta
pro její přiznání do 30. června.

| Co se stalo | Zápis | Co podat |
| --- | --- | --- |
| Koupě, dar, dědictví nebo nová stavba | `zmena = nabyti` | První přiznání u úřadu, nebo přiznání se změnami |
| Jiná výměra, druh, užívání, podíl nebo osvobození | `zmena = uprava` | Přiznání se změnami |
| Prodej, darování nebo zánik | řádek v `prodane` s polem `uzemi` | Přiznání se změnami, u poslední nemovitosti v kraji jen oznámení |
| Nové osvobození na omezenou dobu | `osvobozeni.rokUdalosti` | Přiznání se změnami v prvním roce |
| Jiný koeficient, sazba nebo cena půdy | nic neoznačujte | Nic, úřad daň upraví sám |

- **Lhůta.** Přiznání i oznámení se podávají do 31. ledna. Pokud katastr do konce roku nerozhodl o vašem návrhu na
  vklad, doplňte den zápisu do `zapsano`. Lhůta pak končí třetím měsícem po měsíci zápisu.
- **Splátky.** Daň do 5 000 Kč se platí celá do 31. května, vyšší ve dvou splátkách do 31. května a 30. listopadu. S
  polem `zemedelskaVyroba = ano` je první splátka až do 31. srpna. Termíny o víkendu model posune.
- **Malá daň.** Méně než 50 Kč u jednoho úřadu se neplatí, změny ale přiznáváte dál.

Bez pole `zmena` model předpokládá, že poslední přiznání stále platí. Kdo vlastní nemovitosti od loňska a přiznání ještě
nepodal, označí je všechny jako `nabyti`.

## Listy a řádky přiznání

Nemovitosti se stejným druhem, územím, koeficienty, podlažími a podílem patří na společný list. Každý krok listu se
zaokrouhluje na celé koruny nahoru, proto na rozdělení záleží. Společný list
[nikdy nevyjde dráž](../model/CzLaw/Dnv/Vypocet/Theorems.lean) než dva samostatné.

- Stavba nebo jednotka s osvobozením má vždy vlastní list.
- Za rok 2025 má vlastní list i každá budova s jednotkami. Pole `budova` proto vyplňte, máte-li byty ve více domech.

S `--json` má každý list `pismeno` předmětu daně, seznam `nemovitosti` a `radky` podle tiskopisu. Řádky 210 až 226 patří
pozemkům, 307 až 328 stavbám a jednotkám. Pole `pozemky`, `stavby` a `celkem` v `kraje` odpovídají řádkům 401 až 403
přiznání pro daný finanční úřad, `podani` a `platby` jeho termínům. V `mimoListy` najdete nemovitosti, které do přiznání
nepatří, a důvod. V `predpoklady` jsou nemovitosti bez zadaného místního koeficientu a pole, kterým ho doplníte.

Výpočet jsme porovnali s [formulářem EPO za rok 2026](../validation/formulare/dnedp6.json) a s
[nezávislým modelem Jana Žáčka pro rok 2027](../validation/priklady/zacek-nemovitosti.json).
[Přehled ověření](overeni.md#přehled-a-pokrytí)
