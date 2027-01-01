# DPH z dokladů

[Ukázka evidence](../examples/dph.json) · [Dvě ceny stejné služby](../examples/scenare/dph.md) · [Software ze zahraničí](#služby-ze-zahraničí) · [Zakázka pro firmu z EU](#služby-do-zahraničí) · [Zboží přes hranice](#zboží-přes-hranice)
· [Prodej spotřebitelům do EU](#prodej-spotřebitelům-do-eu) · [Krácený a poměrný odpočet](#krácený-a-poměrný-odpočet) · [Nákupy před registrací](#nákupy-před-registrací) · [Automobil s limitem odpočtu](#automobil-s-limitem-odpočtu)
· [Změny u majetku](#změny-u-majetku) · [Zboží použité jinak](#zboží-použité-jinak) · [Nezaplacený nákup](#nezaplacený-nákup) · [Nezaplacený prodej](#nezaplacený-prodej) · [Zrušení registrace](#zrušení-registrace) ·
[Stavební práce mezi plátci](#přenesení-daňové-povinnosti) · [Kontrolní hlášení](#kontrolní-hlášení) · [Hranice modelu](hranice-modelu.md#obrat-pro-registraci-k-dph)

<!-- overit -->
```bash
model/.lake/build/bin/alenka-model dph examples/dph.json
./alenka dph examples/scenare/dph.md
./alenka dph examples/scenare/dph.md --formy --json
```

První příkaz vrátí JSON za rok 2026. Plátce začíná 15. února, do konce měsíce prodá služby
za 10 000 Kč bez daně a uplatní odpočet z dílů za 4 000 Kč bez daně. Na výstupu má 2 100 Kč,
na vstupu 840 Kč. Přiznání a platba 1 260 Kč připadají na 25. března. Při záměně cen
vznikne nadměrný odpočet 1 260 Kč. Stejné výsledky dopočítal [formulář EPO](../validation/formulare/dphdp3.json).

Druhý a třetí příkaz vycházejí ze zálohy 2 000 Kč přijaté před registrací. Zbytek je zaplacen po
dokončení služby. Jak se liší možnosti po úhradě dodavateli a finančnímu úřadu?

| Při původní ceně 12 100 Kč | Faktura včetně DPH | DPH na výstupu | Odpočet | Skutečný odvod | Tok před daní z příjmů a pojistným |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zachovám koncovou cenu | 12 100 | 2 100 | 840 | 1 260 | 6 000 |
| Zachovám cenu bez daně | 14 641 | 2 541 | 840 | 1 701 | 8 100 |

<a name="obrat-v-roce-2020"></a><a name="obrat-v-roce-2021"></a><a name="obrat-v-roce-2022"></a>
<a name="obrat-v-roce-2023"></a><a name="obrat-v-roce-2024"></a>

## Obrat v letech 2020 až 2024

Do roku 2024 rozhoduje obrat za nejvýše dvanáct po sobě jdoucích měsíců. Neplátce proto k prvnímu roku evidence
doloží i únor až prosinec předchozího roku. Totéž platí, když do pozdějšího roku zahrnete plnění z roku 2024.

| Začátek evidence | Pole s předchozím rokem | Limit obratu | Sazby |
| --- | --- | --- | --- |
| 2020 | `obrat2019` | 1 000 000 Kč | 21, 15 a 10 % |
| 2021 | `obrat2020` | 1 000 000 Kč | 21, 15 a 10 % |
| 2022 | `obrat2021` | Do října 1 000 000 Kč, od listopadu 2 000 000 Kč | 21, 15 a 10 % |
| 2023 | `obrat2022` | 2 000 000 Kč | 21, 15 a 10 % |
| 2024 | `obrat2023` | 2 000 000 Kč | 21 a 12 % |

- **Předchozí rok.** Za každý měsíc s kladným obratem uveďte jednu částku a při výhradně osvobozených plněních
  bez nároku na odpočet také `jenBezNaroku: true`. Vynechané měsíce mají nulový obrat. Nulu za celé období
  potvrďte prázdným seznamem, například `dph.obrat2023 = []`. Pokud vám už dříve vzniklo plátcovství,
  uveďte den v `platceOd`.
- **Pokračování.** V dalším roce ponechte v evidenci původní souhrn i prodeje a druhý souhrn nepřidávejte.
  Stav na konci prosince vrací pole s rokem, například `registrace2023`.
- **Vznik plátcovství.** Rovnost nestačí. Po překročení limitu připadá přihláška na 15. den následujícího měsíce
  a plátcovství na první den dalšího. Únor 2020 tak vede k 1. dubnu, prosinec 2023 k 1. únoru 2024.
- **Osvobozený nájem.** Kdo má jen osvobozená plnění bez nároku na odpočet, plátcem se nestane ani nad limitem. Rozhodne
  až měsíc, ve kterém poskytne první jiné plnění.
- **Změna limitu.** Pro listopad a prosinec 2022 uplatní model
  [přechodná ustanovení](../sources/esbirka/sb-2022-366/2022-12-03.md). Předpokládá, že osoba s obratem mezi oběma
  limity nepotvrdila zájem o registraci. Dobrovolné potvrzení ani zrušení existující registrace automaticky neřeší.
  Podrobnosti uvádí [Finanční správa](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/registrace-dph/informace-k-novele-zakona-dph-03122022).
- **Sazby.** Zařazení určete podle znění účinného ke dni plnění, včetně změn během roku. Obě snížené sazby
  se do roku 2023 v přiznání sčítají. U zdaněné zálohy před změnou sazby uveďte také její původní `sazba`.
  Oprava vychází ze sazby původního plnění.

<!-- overit -->
```alenka
verze 1
rok 2024
varianta Překročení
    dph.keDni = 31.01.2024
    dph.obrat2023 = [{"mesic": 2, "obrat": 1000000}]
    dph.prodeje.servis:
        druh = sluzba
        datum = 31.01.2024
        cena = 1 000 001 Kč
        sDani = ne
        sazba = 21 %
        zarazeni = Servis počítače
        puvod = Objednávka A
```

K 31. lednu je letošní `obrat` 1 000 001 Kč, ale `obratZa12Mesicu` činí 2 000 001 Kč. Přihláška připadá na
15. února, plátcovství na 1. března. Při přesných 2 000 000 Kč povinnost nevzniká. Při prodeji až v únoru
by už únor 2023 do součtu nepatřil. U plátce bez historie vracíme za neúplných dvanáct měsíců `null`.

Od ledna 2025 se obrat počítá znovu za kalendářní rok. Při přechodu ponechte v evidenci i prodeje z roku 2024. Výsledek
`registrace2024` zachytí stav na konci prosince. [Příklady GFŘ](../validation/priklady/fs-dph-platcovstvi-2025.json) ukazují, jak může lednový prodej urychlit vznik
plátcovství z 1. února na 16. ledna.

## Pojmenované doklady

V [ručním zápisu](../examples/scenare/dph.md) má prodej jméno `servis` a jeho dvě platby se jmenují
`zaloha` a `doplatek`. Když se změní den doplatku, v další variantě stačí přepsat jediné pole.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Objednávka
    dph.rozhodnuti = 31.05.2026
    dph.prodeje.servis:
        druh = sluzba
        datum = 10.06.2026
        cena = 12 100 Kč
        sDani = ano
        sazba = 21 %
        zarazeni = Servis počítače
        puvod = Objednávka A
        platby.zaloha:
            datum = 20.05.2026
            castka = 2 000 Kč
            urcite = ano
        platby.doplatek:
            datum = 18.06.2026
            castka = 10 100 Kč

varianta Pozdější úhrada z Objednávka
    dph.prodeje.servis.platby.doplatek.datum = 01.07.2026
```

- Jméno za `prodeje`, `nakupy` nebo `opravy` určuje `id` dokladu. Uvnitř ho už neopakujte.
  V jedné evidenci musí být každé ID dokladu jedinečné. Začněte písmenem, používejte písmena
  bez diakritiky, číslice a podtržítka.
- U `platby` a `uplatneni` stačí jedinečné jméno v rámci dokladu, u `vyporadani` v rámci evidence.
  Tato jména slouží jen k odkazům v Markdownu. Pořadí určuje první zápis, nová položka se řadí na konec.
- Stejně funguje `dph.nakupy.dily.uplatneni.cerven.castka = 840 Kč`. V odvozené variantě
  `odeber dph.prodeje.servis.platby.doplatek` zruší druhou platbu a ponechá zálohu.
  [Pravidla odsazení](scenare.md#skupiny-polí) platí i pro skupinu `dph:`.
- Seznamy v JSON i [řádky s pomlčkami](scenare.md#seznamy-objektů) se vyměňují celé.
  Pokud chcete upravit jednotlivý řádek, pojmenujte řádky už v základní variantě nebo je načtěte z CSV.

## Doklady z CSV

[Scénář s tabulkami](../examples/scenare/dph-csv.md) počítá obě cenové varianty z úvodu.
V první variantě načte doklady ze čtyř souborů a doplní odvod přímo v Markdownu.
Druhá mění jen vybraná pole. Žádný příkaz do tabulek nezapisuje.

<!-- overit -->
```bash
./alenka over examples/scenare/dph-csv.md
./alenka ukaz examples/scenare/dph-csv.md
./alenka dph examples/scenare/dph-csv.md --json
```

Každý řádek má `id` se stejnými pravidly jako jméno v Markdownu. Platby se přiřadí podle sloupce `prodej`, u služby ze
zahraničí podle `nakup`. Uplatnění odpočtu má vždy sloupec `nakup`. Více plateb za jeden prodej má různé `id` a stejný
`prodej`. Například v [tabulce plateb](../examples/scenare/dph/platby.csv) je doplatek na třetím řádku.

```csv
prodej;id;datum;castka;urcite
servis;zaloha;20.05.2026;2000,00;ano
servis;doplatek;18.06.2026;10100,00;
```

| Přiřazení uvnitř varianty nebo u plátce | Co obsahuje řádek kromě `id` |
| --- | --- |
| [`dph.prodeje = csv dph/prodeje.csv`](../examples/scenare/dph/prodeje.csv) | [Prodej](#uskutečnění-a-zálohy) včetně ceny, sazby a původu, případně [služba do zahraničí](#služby-do-zahraničí) nebo [podklady pro přenesení](#přenesení-daňové-povinnosti) |
| [`dph.platby = csv dph/platby.csv`](../examples/scenare/dph/platby.csv) | `prodej` nebo `nakup`, `datum`, `castka`, případně `urcite`, `ocekavanoPreneseni`, `sazba`, `cisloDokladu` a [údaje o cizí měně](#cizí-měna-více-plateb-a-dlouhé-služby) |
| [`dph.nakupy = csv dph/nakupy.csv`](../examples/scenare/dph/nakupy.csv) | [Nákup](#odpočty-a-přiznání) s údaji o dokladu a použití, případně [zahraniční službu](#služby-ze-zahraničí) nebo [podklady pro přenesení](#přenesení-daňové-povinnosti) |
| [`dph.uplatneni = csv dph/uplatneni.csv`](../examples/scenare/dph/uplatneni.csv) | `nakup`, `obdobi`, `castka`, případně `podano` a `ctvrtletne` |
| `dph.opravy = csv dph/opravy.csv` | [Oprava](#opravy) s odkazem `puvodni` na ID dokladu |
| `dph.vyporadani = csv dph/vyporadani.csv` | `obdobi`, `datum` a právě jedno z polí `odvod`, `vratka` |
| `dph.vyporadaniOss = csv dph/vyporadani-oss.csv` | Stejné sloupce pro platby [přes OSS](#přiznání-oss) |
| `dph.kurzyOss = csv dph/kurzy-oss.csv` | `obdobi`, `kurz`, `denKurzu`, případně `mena` |

První řádek obsahuje názvy polí, pořadí sloupců je volné. Soubor uložte v UTF-8. Oddělovačem může být
středník nebo čárka. Částka může mít desetinnou čárku i tečku, tisíce oddělte mezerou. Při oddělování čárkou vložte
částku s desetinnou čárkou do dvojitých uvozovek. Platí i [ruční zápis](scenare.md#ruční-zápis) částek a dat.
Například `20.5.2026` a `2026-05-20` jsou tentýž den. Pravdivostní hodnoty pište `ano` a `ne` nebo
`true` a `false`, sazbu jako `21` či `21 %`. Textové sloupce se vždy čtou jako text.
Prázdná buňka pole vynechá, v potomkovi tak zůstane zděděná hodnota.
Nulu zapište `0`, neznámou hodnotu `?` a odhad třeba `~1200,50`.
Části základu `rocniCasti` u [služby delší než rok](#cizí-měna-více-plateb-a-dlouhé-služby) do tabulky zapsat nelze, doplňte je v Markdownu pod jménem dokladu
ve stejné variantě.

Cesta k souboru `.csv` je místní, relativní vůči Markdownu s příkazem a omezená stejným
[kořenem jako u `pouzij`](scenare.md#sdílené-podklady-a-odvozené-varianty).
V `ukaz` dohledáte soubor, řádek a sloupec každé hodnoty. U víceřádkové buňky se uvádí začátek záznamu.
Výstup `ukaz --json` přidá k pojmenovaným seznamům `jmenaRadku` v pořadí položek ve vstupu.
V samostatné evidenci je najdete u každé varianty, v propojeném plánu pod názvem varianty vedle `puvod`.
[Snímek](podklady.md#snímek-výpočtu) uchová otisky tabulek a přeložené hodnoty pro pozdější přepočet.

## Jeden doklad

Příkaz `model/.lake/build/bin/alenka-model dph` rozliší [původní seznam plnění](plany.md#obrat-pro-registraci-k-dph) se stejným textovým
výstupem, samotný `doklad` plátce a roční evidenci. Vždy uveďte `rok` od 2020 do 2027.
Přímo v JSON jsou částky v Kč s přesností na haléře a data ve tvaru RRRR-MM-DD.

<!-- overit: dph -->
```json
{
  "rok": 2026,
  "doklad": {
    "hotove": true,
    "polozky": [
      {"cena": 1210, "sDani": true, "sazba": 21, "zarazeni": "Servis", "puvod": "Objednávka A"},
      {"cena": 1000, "sDani": false, "sazba": 12, "zarazeni": "Ubytování", "puvod": "Objednávka B"}
    ]
  }
}
```

Každá položka potřebuje sazbu, její věcné `zarazeni` a `puvod`. `vedlejsi` výdaje a `sleva` se zadávají
stejně jako hlavní cena, s daní nebo bez ní. Slevou lze cenu snížit až na nulu.
Výstup uvádí přesný výpočet jako celé číslo nebo zlomek, částky po sazbách a konečnou úhradu.
`hotove` zaokrouhlí až součet s daní na celé Kč. Rozdíl zůstane mimo základ a daň.

## Roční evidence a registrace

Pro celý výpočet lze zadat seznamy `prodeje`, `nakupy`, `opravy` a `vyporadani`. První tři mají
společný prostor pro jedinečná textová ID. V Markdownu patří evidence do `dph` pod pojmenovanou
variantou, rok zůstává v hlavičce. [Pojmenované doklady](#pojmenované-doklady) lze měnit po polích.
Volba `--varianta` umožňuje počítat jen jeden případ.

- Dřívější vznik plátcovství doložte dnem `platceOd`. Pro dobrovolnou registraci zadejte místo toho
  den oznámení rozhodnutí `rozhodnuti`. Plátcovství pak začíná následující den.
- Od roku 2025 se u dosavadního neplátce sečtou uskutečněná plnění za každý kalendářní rok zvlášť. Pro přechod
  do ledna ponechte v evidenci i předchozí rok. Obrat se vynuluje, stav plátce se zachová.
  `keDni` vybere den pro přehled `registrace`. Odděleně se vrací `konecRoku` a celoroční přiznání.
- Od roku 2025 po překročení 2 000 000 Kč počítáme se začátkem příštího roku. Pro dřívější vznik uveďte
  v `volba` datum přihlášky s touto volbou. Kontroluje se lhůta deseti pracovních dnů.
  Po překročení 2 536 500 Kč vznikne plátcovství další den. Pole `prihlaskaDo` a případně
  `druhaPrihlaskaDo` uvádějí lhůty. Rovnost nestačí.
- Kdo má jen osvobozená plnění bez nároku na odpočet, například nájem bytů, se obratem plátcem nestane. Tuto výjimku
  ztratí i kvůli jediné [službě do zahraničí](#služby-do-zahraničí), přestože ta do obratu nepatří. Do roku 2024 stačí služba z posledních
  dvanácti měsíců, od roku 2025 služba z téhož roku před překročením limitu. [Podrobnosti](hranice-modelu.md#obrat-pro-registraci-k-dph)
- Výchozí `rezim` prodeje je `zdanitelne`. Pro osvobozená plnění vynechte sazbu a uveďte
  `osvobozenoSNarokem`, `osvobozenoObrat` pro § 4a odst. 1 písm. c), `prilezitostneDoplnkove`
  nebo `osvobozenoOstatni`. `mimoradnyProdejMajetku: true` značí dlouhodobý majetek mimo
  obvyklou činnost. Věc koupená k dalšímu prodeji sem nepatří, ani když ji účtujete jako dlouhodobý majetek
  ([5 Afs 335/2021-29](https://www.zakonyprolidi.cz/judikat/nsscr/5-afs-335-2021-29)). U každého prodeje uvidíte příspěvek do obratu a důvod.

## Uskutečnění a zálohy

Jeden prodej obsahuje pole jedné cenové položky, `id`, `datum` a `druh`. Více sazeb téže zakázky
rozdělte na samostatné identifikovatelné položky. Den vystavení běžného dokladu je `vystaveno`.

| Druh | Rozhodný den |
| --- | --- |
| `zbozi` | Dodání |
| `sluzba` | Dřívější z poskytnutí služby a vystavení daňového dokladu |
| `dilci` | Den dílčího plnění uvedený ve smlouvě |
| `dilo` | Převzetí díla, u dílčí části případně dřívější `smluvniDen` |

Do `platby` patří skutečné inkaso včetně daně s poli `datum` a `castka`.
U zálohy uveďte `urcite`, zda byl znám předmět, místo a sazba, a případně tehdejší `sazba`.
Záloha před registrací či při neurčitém plnění je jen příjmem peněz. Zdaněné zálohy se objeví
v příslušných přiznáních a v poli `jizPriznano`. Do `vyuctovani` vstupuje zbytek. Při přeplatku
se částky odečtou od poslední zálohy v původních sazbách. Záporné `zbyvaUhradit` vyjadřuje přeplatek.
Do obratu vstupuje celé uskutečněné plnění bez daně jen jednou.

## Odpočty a přiznání

U nákupu uveďte `id`, den vzniku povinnosti dodavatele `datum`, `zaklad`, `sazba`, `dan` z dokladu a `ucel` s hodnotou
`plny`, `kraceny`, `bezNaroku` či `reprezentace`. Nákup, ze kterého lze odečíst jen část daně, popisuje
[další oddíl](#krácený-a-poměrný-odpočet).
Dárek s pořizovací cenou do 500 Kč bez daně a obchodní vzorek mají odpočet, i když jde o reprezentaci
(§ 13 odst. 7 písm. c). Zadejte u nich `plny`.
Dále lze uvést `vystaveno`, `doruceno`, `zaplaceno` a příznak pořízení `majetek`. U faktury, kterou nezaplatíte hned,
přidejte `splatnost`. Po lhůtě se totiž [odpočet vrací](#nezaplacený-nákup).
Chybějící den doručení znamená chybějící doklad. Nárok může existovat i v takovém případě.

Skutečné čerpání je seznam `uplatneni`. Zadejte za každé období jedinou `castka` a libovolný den `obdobi` uvnitř něj.
Volitelné `podano` označuje skutečné podání. U čerpání v minulém roce doložte i `ctvrtletne`. Při přenosu nároku z roku
2020 až 2024 do dalšího roku je povinné `puvodneCtvrtletne` kvůli tříleté lhůtě. Čerpání jednoho dokladu se sčítá
včetně předchozích let, odpočet nad zbývající nárok výpočet odmítne. Uplatnění za část nároku rozdělí základ poměrně.

U [květnového nákupu z příkladu GFŘ](../validation/priklady/fs-dph-odpocet-2025.json) došel doklad
3. července 2025. Nejčasnějším obdobím je červenec nebo třetí čtvrtletí. Poslední možností
je listopad nebo třetí čtvrtletí 2027, přiznání musí být podáno do 31. prosince 2027.
[Metodika GFŘ, příklad 2](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/94497_Novela_2025_Informace_zmeny_naroku_odpocet_dane.pdf#page=3)

Měsíc je výchozí. Pro čtvrtletí nastavte `ctvrtletne: true`, `minulyObrat` a datum změny `oznameno` nebo
`pokracovani: true`. Ověřuje se obrat do 10 milionů Kč do roku 2024 a do 15 milionů Kč od roku 2025, včasnost oznámení,
příznak `skupina`, den `nespolehlivyOd` a rok registrace. Pro další rok po registraci je nutná doložená `vyjimka`,
žádost o ni zároveň platí za oznámení. Po vzniku nespolehlivosti se od následujícího čtvrtletí počítá po měsících.

Každé období v `priznani` uvádí začátek a konec, řádky 1, 2, 40 a 41 s jednotlivými doklady, součty 46 a 62 až 65, lhůtu
podání a úhrady s posunem na pracovní den. [Služby ze zahraničí](#služby-ze-zahraničí) přidají řádky 5, 6, 12, 13, 43 a 44,
[služby do zahraničí](#služby-do-zahraničí) řádky 21 a 26, [zboží přes hranice](#zboží-přes-hranice) řádky 3, 4, 7, 8, 20 a 22, [částečný odpočet](#krácený-a-poměrný-odpočet) řádky 45 a 50 až
53, [zboží použité jinak](#zboží-použité-jinak) řádek 45, [změny u majetku](#změny-u-majetku) řádek 60 a [přenesení daňové povinnosti](#přenesení-daňové-povinnosti) řádky 10, 11, 25, 43 a
44. I prázdné období plátce má přiznání.

Do `vyporadani` patří skutečné platby finančnímu úřadu a od něj. `obdobi` je libovolný den uvnitř období přiznání,
`datum` den platby a částka patří buď do `odvod`, nebo do `vratka`. Den, ke kterému žádné přiznání nepatří, výpočet
odmítne. V měsíci se dvěma přiznáními uveďte u daně identifikované osoby den před vznikem plátcovství. Platba za
prosinec může přijít v lednu. U přiznání je přiřazená prosinci, v toku připadne na leden.

## Krácený a poměrný odpočet

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-najem.md
```

Kdo má zdaněná i osvobozená plnění, například nájem kanceláří a ordinací, neodečte ze společných nákupů celou daň.
Část daně neodečte ani ten, kdo koupenou věc užívá také soukromě. [Příklad](../examples/scenare/dph-najem.md) počítá
odpočet z opravy střechy při čtyřech způsobech užívání domu.

| K čemu nákup slouží | Zápis | Odpočet |
| --- | --- | --- |
| Jen plněním s daní nebo s nárokem na odpočet | `ucel = plny` | Celá daň |
| Jen plněním osvobozeným bez nároku na odpočet | `ucel = bezNaroku` | Žádný |
| Obojímu | `ucel = kraceny` | Daň krácená koeficientem (§ 76) |
| Zčásti soukromě nebo mimo podnikání | K účelu přidejte `pomer` | Poměrná část daně (§ 75), teprve ta se případně krátí |

| Pole | Kam patří | Hodnota |
| --- | --- | --- |
| `zalohovyKoeficient` | přímo do `dph` | Vypořádací koeficient z minulého roku. Kdo loni žádná plnění neměl, zadá vlastní odhad. |
| `pomer` | nákup | Podíl použití pro vlastní plnění, s nímž odpočet uplatňujete, třeba `75 %`. Přesnější podíl zaokrouhlete na setiny nahoru. Model pak zaokrouhlí na celé procento nahoru (§ 75 odst. 3). |
| `skutecnyPomer` | nákup | Podíl podle skutečného použití za celý rok |
| `rokPouziti` | nákup | Rok, za který se skutečnost porovnává, jinak rok uplatnění. U dlouhodobého majetku rok jeho pořízení, a pokud jste mohli odpočet uplatnit až rok poté, tento další rok. |
| `koeficientUplatneni` | nákup | Vypořádací koeficient roku, ve kterém jste odpočet uplatnili, když jste majetek pořídili až později |

- **Do `uplatneni`** zapište daň po použití poměru, ale před krácením. Koeficientem ji vynásobí výpočet.
- **Koeficient** je podíl plnění s nárokem na odpočet na všech plněních roku. Do čitatele patří prodeje s českou daní
  a hodnoty z řádků 21, 25 a 26, do jmenovatele navíc osvobozená plnění bez nároku z řádku 50. Prodeje
  s `mimoradnyProdejMajetku` a `prilezitostneDoplnkove` se nepočítají a patří i na řádek 51. Výsledek se zaokrouhluje na
  celá procenta nahoru. Od 95 % se odpočet nekrátí.
- **Během roku** se krátí zálohovým koeficientem na řádku 52. V posledním přiznání roku přibude na řádku 53 rozdíl proti
  skutečnému koeficientu. Zálohový koeficient proto mění jen to, kdy odpočet dostanete, ne jeho výši za celý rok.
  Vypořádací koeficient zadejte příští rok jako zálohový.
- **Skutečné použití** opraví odhad v posledním přiznání roku na řádku 45. Rozdíl do 10 procentních bodů včetně se
  neopravuje, u dlouhodobého majetku pořízeného od roku 2025 se opraví každý rozdíl.
- **Majetek pořizovaný déle než rok**, například budova placená zálohami, se srovná v roce pořízení. U nákupů
  z předchozích let zadejte `majetek`, `rokPouziti` a u kráceného odpočtu `koeficientUplatneni`.
- **Lhůta** je kratší než u celého odpočtu. Částečný odpočet uplatníte nejpozději za poslední období roku, ve kterém to
  bylo poprvé možné (§ 73 odst. 4).
- **Daň, kterou přiznáváte sami**, například u [služby ze zahraničí](#služby-ze-zahraničí) nebo
  [stavebních prací](#přenesení-daňové-povinnosti), přiznejte celou. Částečný odpočet zapište stejně jako u ostatních
  nákupů.
- **Osvobozené prodeje bez nároku** uvede plátce na řádku 50 včetně určitých záloh, u kterých je proto povinné `urcite`.
  Kdo se stal plátcem od roku 2025, uvede v prvním přiznání na řádcích 50 a 51 i prodeje z téhož roku před registrací,
  kromě osvobozených s nárokem. Koeficient tyto prodeje nemění, jak ukazuje
  [příklad Finanční správy](../validation/priklady/fs-dph-registrace-2025.json).

V `priznani` mají řádky 40 až 45 vedle částky v plné výši `dan` také sloupec `kraceny`. Řádek 46 je součet sloupce v
plné výši, součet kráceného sloupce najdete v řádku 52. Souhrn `kraceni` uvádí oba koeficienty, započtená plnění
s nárokem (`sNarokem`) a bez nároku (`bezNaroku`) a částku ročního vypořádání. Nákup má v `kraceni.odpocet` skutečný
odpočet za rok a v `pomer.oprava` opravu odhadu. Neodečtená daň zvyšuje náklad nebo pořizovací cenu.

Výpočet odpovídá [příkladům Finanční správy](../validation/priklady/fs-dph-castecny-odpocet.json), [článkům portálu POHODA](../validation/priklady/pohoda-dph-castecny-odpocet.json), [nezávislému modelu Jana Žáčka](../validation/priklady/zacek-dph.json) a
[formuláři EPO](../validation/formulare/dphdp3.json). [Co výpočet neposuzuje](hranice-modelu.md#krácený-a-poměrný-odpočet)

## Nákupy před registrací

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-registrace.md
```

Kdo se stane plátcem, odečte i daň z věcí, které koupil dřív a ke dni registrace je má v obchodním majetku (§ 79).
[Příklad](../examples/scenare/dph-registrace.md) porovnává registraci od března a od července u materiálu, stroje
a přestavby dílny.

| Co ke dni registrace máte | Jak starý smí být nákup | Kolik daně odečtete |
| --- | --- | --- |
| Zásoby, materiál a drobné věci | 12 měsíců | Celou |
| Dlouhodobý majetek | 12 měsíců | Podíl za roky, které zbývají z pětileté lhůty, u nemovitosti z desetileté |
| Dlouhodobý majetek vznikající postupně | 60 měsíců, pokud začal sloužit v posledních 12 měsících. Od roku 2025 i po registraci. | Stejný podíl podle roku, kdy začal sloužit |

| Pole nákupu | Hodnota |
| --- | --- |
| `zbyvaKRegistraci` | Základ bez daně té části nákupu, kterou máte ke dni registrace. Bez tohoto pole se odpočet nepočítá. |
| `majetek` | `ano` u dlouhodobého majetku |
| `nemovitost` | `ano` u stavby, jednotky, jejich technického zhodnocení a pozemku |
| `uvedenoDoUzivani` | Den, kdy majetek mohl začít sloužit, pokud se liší ode dne nákupu |

- **Celý odpočet** patří do přiznání za období registrace, na řádek 45. Později ho uplatnit nejde, `uplatneni` proto
  vynechte. Doklad musíte mít do konce tohoto období. Do kontrolního hlášení se odpočet neuvádí.
- **Rok nákupu** se do lhůty počítá. Ze stroje koupeného loni odečtete čtyři pětiny daně, z letošního všechno.
- **Částečné použití** vyjádří [`ucel` a `pomer`](#krácený-a-poměrný-odpočet) stejně jako u ostatních nákupů.
- **Náklady.** Nákup zůstane v ceně včetně daně. Odpočet náklady, výdaje nebo pořizovací cenu sníží až v roce
  registrace.

Nákup má v `registrace` odpočet, zbývající roky a případně `duvod`, proč nárok nevznikl. Výpočet odpovídá
[příkladu Finanční správy](../validation/priklady/fs-dph-registrace-2025.json) a
[článku portálu POHODA](../validation/priklady/pohoda-dph-registrace.json).
[Co výpočet neposuzuje](hranice-modelu.md#nákupy-před-registrací)

## Automobil s limitem odpočtu

U osobního automobilu, který je dlouhodobým majetkem, odečtete nejvýš 420 000 Kč daně, a to včetně jeho pozdějšího
technického zhodnocení (§ 72 odst. 3 a 4). Limit platí pro nákup od roku 2024, který začal sloužit nejpozději v roce
2026.

| Pole nákupu | Hodnota |
| --- | --- |
| `vybranyAutomobil` | `ano` u automobilu i u jeho technického zhodnocení |
| `uvedenoDoUzivani` | Den, kdy začal sloužit, pokud se liší ode dne nákupu |
| `drivejsiDanAutomobilu` | U zhodnocení celá daň z pořízení automobilu a z předchozích zhodnocení |

- **Do `dan`** zapište celou daň z dokladu, do `uplatneni` jen tu, kterou limit dovolí. Zbytek zvýší pořizovací cenu.
- **[Soukromé použití](#krácený-a-poměrný-odpočet)** sníží až omezenou daň. V přiznání je pak poměrná i část základu.
- **Bez limitu** je vozidlo sanitní, pohřební nebo pro koncesovanou dopravu, sportovní vozidlo používané od roku 2025
  a automobil, který jste koupili nebo na něj zaplatili zálohu před rokem 2024. Pole `vybranyAutomobil` u nich vynechte.
- **Automobil, který začne sloužit až v roce 2027,** limit nemá, i když jste ho koupili dřív. Pokud jste odpočet
  uplatnili omezený, zbytek doplňte dodatečným přiznáním do konce ledna 2027.

Výpočet odpovídá [příkladům Generálního finančního ředitelství](../validation/priklady/gfr-dph-automobil.json).
[Co výpočet neposuzuje](hranice-modelu.md#automobil-s-limitem-odpočtu)

## Změny u majetku

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-majetek.md
```

Odpočet z dlouhodobého majetku se sleduje pět let, u nemovité věci deset. Rok pořízení se počítá. Když ho za tu dobu
začnete používat jinak nebo ho prodáte, část daně vrátíte, nebo naopak získáte (§ 78 až § 78e).
[Příklad](../examples/scenare/dph-majetek.md) porovnává pronájem a prodej ateliéru.

| Co se stalo | Zápis u nákupu | Co výpočet udělá |
| --- | --- | --- |
| Majetek slouží jinému účelu nebo se změnil podíl použití | `vyuziti` s poli `od`, `ucel` a případně `pomer` | V posledním přiznání roku upraví pětinu daně, u nemovité věci desetinu |
| Prodej nebo darování osvobozené bez nároku na odpočet | `vyrazeno` a `duvodVyrazeni = prodejBezNaroku` | V období prodeje vrátí odpočet za všechny zbývající roky |
| Prodej s daní nebo osvobozený s nárokem na odpočet | `vyrazeno` a `duvodVyrazeni = prodejSNarokem` | V období prodeje doplní dříve neodečtenou část za zbývající roky |
| Zničení, ztráta nebo krádež, kterou nedoložíte | `vyrazeno` a `duvodVyrazeni = nedolozenaZtrata` | Stejně jako u prodeje bez daně, v období, kdy jste se o ní dozvěděli |
| Prodej nemovité věci do deseti let od opravy za víc než 200 000 Kč | u opravy `hodnotaOpravy`, `vyrazeno` a `duvodVyrazeni` | V období prodeje upraví odpočet z opravy za zbývající roky |

- **Každý rok** se porovnává zvlášť s původním odpočtem. Rozdíl do 10 procentních bodů včetně nic nemění.
- **Změna během roku** se počítá po měsících. Měsíc změny patří už k novému použití, které platí i v dalších letech.
- **Majetek z minulých let** nechte v evidenci i s `uplatneni`, dokud lhůta běží. U odpočtu kráceného dřív než loni
  doplňte `rokPouziti` s rokem pořízení a `koeficientUplatneni`.
- **Prodej** zapište navíc do `prodeje`. Úprava odpočtu daň z prodeje nenahrazuje.
- **Technické zhodnocení nemovité věci** má vlastní lhůtu. Zapište ho jako samostatný nákup s `majetek` a `nemovitost`.
- **Lhůta** běží od roku nákupu. Pokud majetek začal sloužit později nebo opravu dokončili až po vystavení dokladu,
  doplňte `uvedenoDoUzivani`.

Úprava patří na řádek 60 a do kontrolního hlášení se neuvádí. Nákup má v `uprava` částku, původní ukazatel nároku
v procentech a zbývající roky. Vrácená daň zvýší náklady nebo výdaje roku, získaná je sníží.

Výpočet odpovídá příkladům [Generálního finančního ředitelství](../validation/priklady/gfr-dph-ztrata-majetku.json),
portálu POHODA ([změny použití](../validation/priklady/pohoda-dph-uprava-odpoctu.json),
[prodej a oprava](../validation/priklady/pohoda-dph-prodej-majetku.json)),
[DAUČ](../validation/priklady/dauc-dph-uprava-odpoctu.json) a [Money.cz](../validation/priklady/money-dph-uprava-odpoctu.json).
[Co výpočet neposuzuje](hranice-modelu.md#změny-u-majetku)

## Zboží použité jinak

Když zboží, zásoby nebo drobný majetek s odpočtem poprvé použijete k jinému účelu, než jste při nákupu čekali, odpočet
vyrovnáte v období tohoto použití (§ 77). Stejně se vrací odpočet ze ztráty, zničení nebo krádeže, kterou nedoložíte.

```alenka
verze 1
rok 2026
varianta Chybějící notebooky
    dph.platceOd = 01.01.2025
    dph.nakupy.notebooky:
        datum = 10.02.2026
        doruceno = 10.02.2026
        zaklad = 60 000 Kč
        dan = 12 600 Kč
        sazba = 21 %
        ucel = plny
        uplatneni.unor:
            obdobi = 28.02.2026
            castka = 12 600 Kč
        vyuziti.ztrata:
            od = 20.04.2026
            ucel = bezNaroku
            zaklad = 24 000 Kč
```

- **`zaklad`** je cena bez daně té části nákupu, které se změna týká. Bez něj se vyrovná celý nákup.
- **`ucel`** říká, k čemu část opravdu posloužila. Nedoložená ztráta je `bezNaroku` a `od` je den, kdy jste se o ní
  dozvěděli.
- **Více částí** zapište na samostatné řádky podle dne. Zbytek nákupu zůstává u původního účelu.
- **Lhůta** je stejná jako pro uplatnění odpočtu. U stavby nebo jednotky na prodej neplatí, doplňte u ní `nemovitost`.
- **Odpočet krácený v minulých letech** potřebuje `koeficientUplatneni`, tedy vypořádací koeficient roku uplatnění.

Vyrovnání patří na řádek 45 a do kontrolního hlášení se neuvádí. Nákup ho ukáže ve `vyrovnani`. Vrácená daň zvýší
náklady nebo výdaje roku.

Výpočet odpovídá příkladům
[Generálního finančního ředitelství](../validation/priklady/gfr-dph-ztrata-majetku.json).
[Co výpočet neposuzuje](hranice-modelu.md#zboží-použité-jinak)

## Nezaplacený nákup

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-nezaplaceny-nakup.md
```

Kdo si z faktury odečetl daň a nezaplatí ji, musí odpočet po čase vrátit (§ 74b). Jakmile zaplatí, zase si ho zvýší.
[Příklad](../examples/scenare/dph-nezaplaceny-nakup.md) porovnává úhradu v červenci, v září, po částech a žádnou.

| Kdy vznikl nárok na odpočet | Do kdy zaplatit |
| --- | --- |
| Do konce roku 2024 | Odpočet se kvůli dluhu nevrací |
| V letech 2025 a 2026 | Do konce šestého měsíce po měsíci splatnosti |
| Od roku 2027 | Do konce třetího měsíce po měsíci splatnosti |

Čtvrtletnímu plátci stačí zaplatit celý dluh do konce čtvrtletí, do kterého lhůta spadá.

| Pole nákupu | Co zapsat |
| --- | --- |
| `splatnost` | Den splatnosti celé ceny |
| `splatky` | Části ceny s různou splatností, například pozastávku. Každá má `datum` a `castka` včetně daně, součet odpovídá ceně. |
| `zaplaceno` | Den, kdy jste zaplatili celou cenu |
| `platby` | Úhrady po částech, každá s `datum` a `castka`. Zápočet je také úhrada. |

- **Vrací se** část odpočtu podle nezaplacené ceny včetně daně. Kdo z 121 000 Kč zaplatí polovinu, vrátí polovinu
  odpočtu.
- **V přiznání** je změna na stejném řádku jako původní odpočet, u nákupu před registrací na řádku 45. Součet změn
  s opačným znaménkem je na řádku 34, který výslednou daň nemění.
- **V kontrolním hlášení** má změna vlastní řádek v části B.2 s příznakem P bez ohledu na částku. Den i číslo dokladu
  zůstávají z původní faktury.
- **Zvýšení po zaplacení** patří nejdřív do období úhrady. Nejpozději ho uplatníte v přiznání podaném do konce druhého
  roku po roce úhrady, den ukazuje `nejpozdeji`.
- **Sleva po lhůtě** sníží odpočet jako obvykle a o stejnou část zmenší to, co jste kvůli dluhu vrátili.
- **Další roky** potřebují tentýž nákup se splatností a všemi platbami. Co jste vrátili dřív, výpočet zjistí z nich.

Nákup má v `neuhrazeno` lhůtu, jednotlivé změny a odpočet, který kvůli dluhu chybí na začátku a na konci roku. Souhrn je
v `neuhrazeneNakupy`. Seznam `bezSplatnosti` tam připomene nákupy bez úhrady i splatnosti, u kterých už odpočet možná
vracíte. Výpočet je bere jako včas zaplacené.

Pravidlo se netýká nákupů, ze kterých daň přiznáváte sami. Výpočet odpovídá všem příkladům
[Generálního finančního ředitelství](../validation/priklady/gfr-dph-nezaplaceny-nakup.json) a příkladům z
[portálu POHODA](../validation/priklady/pohoda-dph-nezaplaceny-nakup.json).
[Co výpočet neposuzuje](hranice-modelu.md#nezaplacené-nákupy)

### Když dodavatel opraví svou daň

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-oddluzeni.md
```

Dodavatel si smí [svou daň snížit](#nezaplacený-prodej), třeba když vám soud schválí oddlužení nebo prohlásí konkurs. Vy
pak musíte snížit odpočet, i když lhůta pro zaplacení ještě běží (§ 74b odst. 1). U nákupů do konce roku 2024 je to
jediný důvod, proč se odpočet kvůli dluhu vrací (§ 74a). [Příklad](../examples/scenare/dph-oddluzeni.md) sleduje
oddlužení a pozdější výplatu od správce.

Každou opravu zapište jako řádek pole `nedobytnost` u nákupu, seřazené podle dne:

| Pole | Co zapsat |
| --- | --- |
| `datum` | Den, kdy důvod nastal, například právní moc oddlužení nebo vaše další platba |
| `zjisteno` | Den, kdy jste se o něm dozvěděli nebo měli dozvědět, pokud je pozdější |
| `neobdrzeno` | Částku včetně daně, kterou dodavatel podle opravy nedostane. Bez ní se bere celý nezaplacený zbytek. |
| `doruceno`, `cisloDokladu` | Den, kdy vám přišel opravný doklad, a jeho číslo |
| `bezDokladu = ano` | Dodavatel doklad vystavit nemusel. Jen u nákupů od roku 2025. |
| `postoupeno = ano` | Dodavatel pohledávku prodal a daň proto zase zvýšil |

- **Snížení** patří do období, kdy jste se o důvodu dozvěděli. Na opravný doklad nečeká.
- **Zvýšení** patří nejdřív do období, kdy vám přišel opravný doklad. Uplatnit ho lze do konce druhého roku po roce,
  kdy důvod nastal, u nákupů do konce roku 2024 tři roky.
- **Lhůta a oprava dodavatele se nesčítají.** Stejná část ceny sníží odpočet jen jednou.
- **Platba** hned obnoví jen odpočet, který jste ztratili kvůli lhůtě. Kolik dalšího vrátí opravný doklad, ukáže
  `cekaNaDoklad`.
- **Po prodeji pohledávky** odpočet zvyšují vaše platby novému věřiteli, nejvýš o tolik, o kolik zvýšil daň dodavatel.
- **V kontrolním hlášení** má oprava řádek v části B.2 s příznakem P. Dokud doklad nemáte, uvede se interní číslo a po
  doručení vznikne následné hlášení. U zvýšení je dnem den, kdy důvod nastal.

Změny jsou v `neuhrazeno.zmeny` s příznakem `podleDodavatele`. Výpočet odpovídá příkladům
[Generálního finančního ředitelství](../validation/priklady/gfr-dph-nedobytna-odberatel.json) a
[pokynů ke kontrolnímu hlášení](../validation/priklady/fs-kontrolni-hlaseni-nedobytna-odberatel.json).

## Nezaplacený prodej

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-nezaplaceny-prodej.md
```

Když vám odběratel nezaplatí, smíte odvedenou daň po splnění podmínek snížit (§ 46). Potřebujete zákonný důvod a
odběrateli musí dojít opravný doklad. [Příklad](../examples/scenare/dph-nezaplaceny-prodej.md) porovnává čekání, opravu
u konkursu a po dvou výzvách a pozdější výplatu od správce.

| `duvod` | Co se stalo | Od kdy lze daň opravit |
| --- | --- | --- |
| `exekuce` | Vaši pohledávku vymáhá exekutor | Rok od prvního exekučního příkazu, u prodejů do konce roku 2024 dva roky |
| `zastavenaExekuce` | Exekuce vaší pohledávky skončila pro nemajetnost | Hned |
| `insolvence` | Pohledávku jste přihlásili, soud ji zjistil a rozhodl o konkursu nebo oddlužení | Hned |
| `pozustalost` | Odběratel zemřel a dědictví na váš dluh nestačí | Hned |
| `odhad` | Některé z těchto řízení ještě trvá | Tři roky od konce období prodeje, u prodejů do konce roku 2024 pět let |
| `neprihlaseno` | Do insolvence jste se nepřihlásili | Hned |
| `zastavenaJinaExekuce` | Jiná vaše exekuce proti témuž odběrateli skončila pro nemajetnost | Po třetím měsíci od měsíce splatnosti |
| `jinaExekuce` | Jiná vaše exekuce proti témuž odběrateli trvá | Po třetím měsíci od měsíce splatnosti a rok od prvního příkazu |
| `vyzvy` | Malou fakturu odběratel nezaplatil ani po dvou písemných výzvách | Podle tabulky níže |

Poslední čtyři důvody platí jen pro prodeje od roku 2025. U starších prodejů musel být odběratel navíc plátce.

| Oprava po dvou výzvách | V letech 2025 a 2026 | Od roku 2027 |
| --- | --- | --- |
| Nejvyšší nezaplacená cena včetně daně | 10 000 Kč | 20 000 Kč |
| Doba po splatnosti | 6 měsíců | 3 měsíce |
| Roční souhrn za jednoho odběratele | 20 000 Kč včetně oprav z jiných důvodů | 100 000 Kč jen po dvou výzvách |
| Do kterého přiznání patří | Poslední v roce, kdy jste podmínky splnili | Podle dne doručení |

Pravidla od roku 2027 platí i pro nezaplacené prodeje z let 2025 a 2026.

| Pole prodeje | Co zapsat |
| --- | --- |
| `splatnost` | Den splatnosti ceny |
| `nedobytnost` | Opravy seřazené podle dne. Každá má `duvod`, `datum`, kdy důvod nastal, `doruceno`, kdy odběratel dostal doklad, a `cisloDokladu`. |
| `platby` | Všechny úhrady. K úhradě po opravě patří i `cisloDokladu` nového opravného dokladu. |
| `nahrady` | Pojistné plnění nebo cena za postoupenou pohledávku, s `datum` a `castka` |
| `rizeni` | Exekuce, insolvence, dědictví nebo soud, s `od` a `do`. Po tu dobu neběží lhůta pro opravu. |
| `dluznik` | Vaše označení odběratele bez DIČ. Podle něj se sčítají malé faktury. |
| `puvodneCtvrtletne` | `ano` u prodeje z minulých let, který jste přiznali čtvrtletně |

U jednotlivé opravy doplňte podle důvodu ještě:

- **`exekucniPrikaz`**: den prvního exekučního příkazu u `exekuce` a `jinaExekuce`.
- **`konecExekuce`**: den, kdy jiná exekuce skončila. Nejdřív to může být rok před rokem splatnosti.
- **`neobdrzeno`**: částku včetně daně, kterou podle odhadu nebo výsledku řízení nedostanete. Bez ní se bere celý
  nezaplacený zbytek.
- **`bezDokladu = ano`**: když jste doklad vystavit nemuseli, například u prodeje spotřebiteli. Daň se pak sníží ke dni
  `datum`.

Co se stane potom:

- **Úhrada nebo náhrada** daň zase zvýší ke dni, kdy peníze přišly. Další řádek v `nedobytnost` nepotřebuje. Zadali jste
  `neobdrzeno`, daň zvýší jen to, co přijde nad očekávanou částku (§ 46c odst. 2 a 3).
- **Když dostanete méně, než jste čekali**, přidejte opravu s důvodem `dodatecna` a novou částkou `neobdrzeno`.
- **Zrušený konkurs** se zapisuje jako `zruseniKonkursu` a vrátí celou opravu. Platí to jen pro důvody z § 46d odst. 1,
  tedy když soud úpadek dodatečně neosvědčil, když není žádný přihlášený věřitel a vše je uspokojeno nebo když
  s návrhem dlužníka souhlasili všichni věřitelé a správce. Konkurs zrušený po splnění rozvrhu opravu nemění.
- **Lhůta** pro opravu je tři roky od konce období prodeje, den ukazuje `opravitDo`. Další změny lze promítnout pět let
  od konce období opravy.
- **V přiznání** je změna na řádku 1 nebo 2 a daň s opačným znaménkem na řádku 33, který výslednou daň nemění.
- **V kontrolním hlášení** má změna vlastní řádek v části A.4 s příznakem P bez ohledu na částku. Prodej odběrateli bez
  DIČ zůstává v části A.5.

Výsledek je u prodeje v `nedobytnost`. Prodej, který má jen `splatnost`, tam v `moznaOprava` ukáže, odkdy by šlo daň po
dvou výzvách opravit. Výpočet odpovídá deseti příkladům
[Generálního finančního ředitelství](../validation/priklady/gfr-dph-nedobytna-pohledavka.json) a příkladu z
[pokynů ke kontrolnímu hlášení](../validation/priklady/fs-kontrolni-hlaseni-nedobytna.json). Řádky přiznání ověřil
[formulář EPO](../validation/formulare/dphdp3-nedobytna.json).
[Co výpočet neposuzuje](hranice-modelu.md#nezaplacené-prodeje)

## Zrušení registrace

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-zruseni.md
```

Kdo přestane být plátcem, vrátí v posledním přiznání část daně, kterou si odečetl z věcí, jež mu zůstaly (§ 79a).
[Příklad](../examples/scenare/dph-zruseni.md) porovnává konec v květnu, v prosinci a převod dílny do s. r. o.

Do `dph.platceDo` zapište poslední den plátcovství. Když o zrušení žádáte, je to den, kdy vám finanční úřad oznámil
rozhodnutí. Když úřad registraci ruší sám, je to den před právní mocí rozhodnutí.

| Co vám zůstalo | Zápis u nákupu | Kolik daně vrátíte |
| --- | --- | --- |
| Zásoby, nedokončený majetek a zálohy na budoucí plnění | `zbyvaKeZruseni` se základem zbylé části | Celý odpočet z této části |
| Drobný majetek, který používáte | navíc `vUzivani = ano` | Dvanáctinu odpočtu za každý celý měsíc, který do dvanácti měsíců používání chybí. Měsíc pořízení i měsíc zrušení se počítají jako používání. Odpočet pod 2 100 Kč nevracíte. |
| Dlouhodobý majetek | nic, stačí `majetek` a případně `nemovitost` | Podíl za roky, které zbývají z pětileté lhůty, u nemovitosti z desetileté. Letošní rok se počítá. |
| Nezaplacená faktura po splatnosti | `splatnost` a `platby`, nebo `dluhKeZruseni` s dluhem včetně daně | Daň z dluhu, nejvýš zbylý odpočet (§ 79e). Nic, když od konce období nákupu uplynuly tři roky nebo když registrace skončila do září 2021. |

- **Poslední přiznání** patří za měsíc nebo čtvrtletí, ve kterém plátcovství skončilo. Lhůta je obvyklá.
- **Snížení** je na řádku 45 se záporným znaménkem a do kontrolního hlášení se neuvádí. Zvýší náklady nebo výdaje roku.
- **Krácený odpočet** se vypořádá za dobu od ledna do konce registrace. Později už odpočet uplatnit nejde.
- **Prodeje po zrušení** zapisujte dál. Daň neobsahují, ale počítají se do obratu.
- **Pokračování v s. r. o.** a další případy podle § 79c vyjádří `dph.zruseniBezSnizeni = ano`. Majetek pak odpočet
  nevrací, nezaplacené faktury ano.
- **Majetek z minulých let** musí být v evidenci. Co v ní chybí, do snížení nevstoupí.

Nákup má ve `zruseni` odpočet a jeho snížení, souhrn je ve `zruseniRegistrace`. Seznam `neuvedeno` připomene nákupy, u
kterých chybí `zbyvaKeZruseni`, a výpočet je proto bere jako spotřebované.

Výpočet odpovídá příkladům portálů [POHODA](../validation/priklady/pohoda-dph-zruseni-registrace.json),
[DAUČ](../validation/priklady/dauc-dph-zruseni-registrace.json) a
[Fakturoid](../validation/priklady/fakturoid-dph-zruseni-registrace.json).
[Co výpočet neposuzuje](hranice-modelu.md#zrušení-registrace)

## Přenesení daňové povinnosti

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-stavba.md
```

U stavebních prací a dalších vybraných plnění mezi dvěma plátci přiznává daň odběratel (§ 92a). Dodavatel ji neúčtuje
a na doklad napíše „daň odvede zákazník“. [Příklad](../examples/scenare/dph-stavba.md) ukazuje opravu domu u obou firem.
Porovnává odběratele s odpočtem, bez odpočtu a neplátce.

K prodeji i nákupu doplňte druh plnění a podklady. O použití režimu rozhodne výpočet a v `preneseni.duvod` uvede proč.

| Pole | Hodnota |
| --- | --- |
| `preneseni` | Druh plnění z další tabulky |
| `odberatelPlatce` u prodeje, `dodavatelPlatce` u nákupu | `ano`, když je druhá strana ke dni plnění v registru plátců |
| `ekonomickaCinnost` | `ano`, když odběratel plnění použije pro podnikání. Obec při výkonu veřejné správy zadá `ne`. |
| `dohodaPreneseni` | `ano` při písemné dohodě o přenesení u vybraného zboží nejvýš za 100 000 Kč bez daně |
| `zdanenyZaklad` | Základ téhož vybraného zboží, který už byl zdaněný běžně na jiném dokladu |
| `nucenyProdej` | `ano` při nuceném prodeji obchodního majetku. Od roku 2025 se u něj přenesení nepoužije. |

| `preneseni` | Plnění | Kód v kontrolním hlášení |
| --- | --- | --- |
| `stavebniPrace`, `pracovnici` | Stavební a montážní práce s kódem CZ-CPA 41 až 43 a pracovníci pro ně | 4, 4a |
| `nemovitaVec` | Nemovitá věc prodaná s daní, i když mohla být osvobozená | 3, u nuceného prodeje do roku 2024 3a |
| `odpad` | Odpad a šrot z přílohy č. 5 | 5 |
| `zlato`, `zprostredkovaniZlata` | Zlato včetně investičního s daní a zprostředkování jeho prodeje | 1, 1a |
| `zaruka`, `vyhradaVlastnictvi` | Zboží při realizaci záruky a po postoupení výhrady vlastnictví | 6, 7 |
| `plodiny`, `kovy`, `mobilniTelefony`, `integrovaneObvody`, `prenosnePocitace`, `herniKonzole` | Vybrané zboží, jen nad 100 000 Kč bez daně nebo po dohodě | 12 až 17 |
| `povolenky`, `certifikaty`, `elektrina`, `plyn`, `telekomunikace` | Povolenky, certifikáty a dodávky obchodníkům podle nařízení vlády č. 361/2014 Sb. | 11, 18 až 21 |

- **Dodavatel** zadá cenu bez daně se `sDani = ne`. Hodnota se objeví na řádku 25 ke dni plnění a v části A.1.
- **Odběratel** přizná daň na řádku 10 nebo 11 ke dni `datum`, i když doklad ještě nemá. Pole `dan` vynechá.
  Odpočet je samostatný krok. Zapisuje se do `uplatneni` a patří na řádek 43 nebo 44. Při `ucel = bezNaroku` daň zaplatí
  a zahrne do nákladů.
- **Sazbu** uveďte na obou stranách. Dodavateli slouží pro případ, že se režim nepoužije.
- **Hranici 100 000 Kč** porovná výpočet se součtem vybraného zboží na celém dokladu, tedy u položek se stejným
  `cisloDokladu`. Přesně 100 000 Kč se zdaní běžně. Stavebních prací se hranice netýká.
- **Záloha** se v přenesení nedaní. Pokud strany čekaly běžný režim a dodavatel ze zálohy daň přiznal, zadejte u platby
  `ocekavanoPreneseni = ne`. Přenese se jen zbytek ceny. Odběratel zapíše zálohu jako běžný nákup a zbytek jako
  druhý nákup. U vybraného zboží dá základ ze zálohy do `zdanenyZaklad`.
- **Změna ceny** zůstává v původním režimu, i když cena klesne pod hranici. Zadává se jako u
  [služeb přes hranice](#opravy-služeb-přes-hranice). Zvýšení, kterým běžně zdaněné zboží hranici přesáhne, zapište
  jako nový prodej nebo nákup s dosavadním základem ve `zdanenyZaklad`.
- **Chybný doklad** výpočet odmítne. Platí to pro daň účtovanou v režimu přenesení i pro daň, která na běžném dokladu
  chybí.

Hranici, zálohy i změny ceny ověřují [příklady Finanční správy](../validation/priklady/fs-preneseni-danove-povinnosti.json), řádky přiznání [formulář EPO](../validation/formulare/dphdp3.json).
[Co výpočet neposuzuje](hranice-modelu.md#přenesení-daňové-povinnosti)

## Služby ze zahraničí

Koupíte software, reklamu nebo přístup k aplikaci od firmy z jiného státu. Faktura přijde bez daně,
protože ji má přiznat zákazník. To se týká i neplátce. Prvním takovým nákupem se stane identifikovanou osobou,
daň odvede a odpočet nemá. Plátce daň v témže přiznání zpravidla přizná i odečte.

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-software.md
```

[Příklad](../examples/scenare/dph-software.md) počítá stejnou licenci za 10 000 Kč s datem 12. května 2026.

| | Neplátce | Plátce |
| --- | --- | --- |
| Přihláška k registraci | Do 27. května jako identifikovaná osoba | Už je registrován |
| Přiznání za květen do 25. června | Řádek 5, daň 2 100 Kč | Řádky 5 a 43, daň i odpočet 2 100 Kč |
| Přiznání za další měsíce | Jen když v nich vznikne další daň | Každý měsíc |
| Kolik licence stojí | 12 100 Kč | 10 000 Kč |

K běžným údajům nákupu přidejte tato pole. `dan` vynechte, dopočítá se ze `zaklad` a `sazba`.

| Pole | Hodnota |
| --- | --- |
| `dodavatel` | `registrovanyVEu`, pokud má DIČ jiného členského státu a není tam v režimu pro malé podniky, jinak `ostatniNeusazeny`. Výchozí je `tuzemsky`. |
| `plneni` | `sluzbaPodleOdberatele` pro běžnou službu, jinak [výjimka z místa plnění](#místo-plnění) nebo `osvobozenaSluzba` |
| `datum` | Den poskytnutí služby. U `sluzbaPodleOdberatele` den vystavení faktury nerozhoduje. |
| `urcite` | Povinné při platbě před `datum`. Byla v den platby známa služba, sazba i místo plnění? |

- Služby od firem s DIČ z EU patří na řádky 5 a 6, od ostatních na řádky 12 a 13. Mezi ostatní patří i firmy
  z USA nebo ze Spojeného království. První řádek dvojice je pro základní sazbu, druhý pro sníženou.
- Zaplatíte-li předem, vzniká daň už dnem platby. Od roku 2025 se tím dnem neplátce stane i identifikovanou
  osobou. Prosincová platba z roku 2024 za lednovou službu ještě rozhodovala jen u toho, kdo už byl registrován.
- Pokud jste identifikovanou osobou z dřívějška nebo dobrovolně, uveďte první den v `identifikovanaOd`.
  Lhůta přihlášky se pak nepočítá. Jinak den i lhůtu vrátí `identifikovanaOsoba`.
- Obdobím identifikované osoby je vždy kalendářní měsíc. V `priznani` má takové období `podava: identifikovanaOsoba`.
  Stane-li se během měsíce plátcem, uvidíte dvě přiznání rozdělená tímto dnem.
- Odpočet zadejte v `uplatneni` jako u jiných nákupů. Doklad lze nahradit jiným důkazem, proto se `doruceno`
  nevyžaduje, a obecná lhůta pro odpočet tu neplatí (§ 73 odst. 1 písm. b) a odst. 3).
- Dodavateli zaplatíte jen `zaklad`. Daň pro stát zadejte do `vyporadani`. Firma má neodečtenou daň v nákladech spolu
  se službou. V daňové evidenci vstoupí do výdajů až dnem prvního vypořádání daného přiznání.
- Paušální režim podnikatele identifikovaná osoba neztrácí. `pausalMoznyDleDph` zůstává `true`.
- Pokud dodavatel daň na faktuře účtoval, bral vás zpravidla jako spotřebitele. Kladnou částku v `dan` výpočet odmítne.
  Nahlaste mu své DIČ a vyžádejte si opravený doklad.
- Finanční nebo pojišťovací službu osvobozenou i v Česku zapište jako `osvobozenaSluzba` bez pole `sazba`.
  Daň z ní nevzniká a neplátce se kvůli ní neregistruje.

Nákup s nulovou daní bez pole `dodavatel` počítá výpočet jako tuzemský od neplátce a upozorní na to. Potvrďte ho
zápisem `dodavatel = tuzemsky`, nebo doplňte údaje o zahraniční službě.

Stejný postup popisuje [informace GFŘ pro řidiče s mobilní aplikací, strana 4](https://financnisprava.gov.cz/assets/cs/prilohy/Informace_GFR_k_danovemu_posouzeni_povinnosti_poskytovatelu_.pdf#page=4).

## Služby do zahraničí

Programujete nebo radíte firmě z jiného státu EU. Daň přizná ona ve své zemi, vy fakturujete bez české daně.
Do obratu pro plátcovství taková služba nepatří. I neplátce se s ní ale stane identifikovanou osobou a službu
uvede v souhrnném hlášení.

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-konzultace-eu.md
```

[Příklad](../examples/scenare/dph-konzultace-eu.md) ukazuje tři květnové služby pro tutéž rakouskou firmu.

| | Konzultace za 2 000 EUR | Dohled na stavbě ve Vídni | Projekt bytu v Praze |
| --- | --- | --- | --- |
| Místo plnění | Rakousko podle zákazníka | Rakousko podle nemovitosti | Česko podle nemovitosti |
| Obrat neplátce | 0 Kč | 0 Kč | 40 000 Kč |
| Přiznání plátce | Řádek 21, hodnota 50 000 Kč | Řádek 26, hodnota 30 000 Kč | Řádek 1, daň 8 400 Kč |
| Souhrnné hlášení | 50 000 Kč do 25. června | Nepatří | Nepatří |

U prodeje doplňte `odberatel`, `plneni` a u služby do hlášení také `dic`.

| `odberatel` | Kdo to je | Služba podle odběratele |
| --- | --- | --- |
| `tuzemsky` | Zákazník z Česka, výchozí hodnota | Běžný prodej s českou daní |
| `registrovanyVEu` | Podnikatel s DIČ jiného členského státu | Řádek 21 a souhrnné hlášení |
| `neregistrovanyVEu` | Podnikatel z EU bez DIČ | Řádek 26, bez hlášení. Neplátce se přesto stane identifikovanou osobou (§ 6i). |
| `mimoEu` | Podnikatel ze třetí země | Řádek 26, bez hlášení i bez registrace |
| `spotrebitel` | Zákazník z ciziny, který nenakupuje pro podnikání | Běžný prodej s českou daní, kromě [výjimek podle druhu služby](#místo-plnění) |

- `dic` pište s kódem státu a bez mezer, například `DE123456789`. Řecko má kód `EL`. Výpočet zkontroluje kód a délku,
  platnost ověřte v systému [VIES](https://ec.europa.eu/taxation_customs/vies/).
- U služby mimo tuzemsko vynechte `rezim`, `sazba` a `sDani`. `zarazeni` a `puvod` jsou nepovinné.
- U spotřebitelů z ciziny mají jiné místo plnění například [digitální služby](#prodej-spotřebitelům-do-eu) nebo poradenství pro zákazníka mimo EU.
  Zadejte je v `plneni`. U `sluzbaPodleOdberatele` na ně výpočet upozorní.
- Hodnotu na řádku 21 nebo 26 uvádí jen plátce. Identifikovaná osoba podá přiznání, jen když v měsíci přiznává
  i daň, například ze zahraničního softwaru. Službu z řádku 21 pak v přiznání uvede také.
- Zálohu na službu, která je dost určitá, přizná plátce ke dni přijetí. Identifikovaná osoba ji hlásí od roku 2025,
  dříve ohlásila až dokončenou službu.
- `souhrnnaHlaseni` obsahuje za každé období řádek pro každé DIČ s kódem plnění, počtem, hodnotou a doklady.
  Identifikovaná osoba podává za měsíc, plátce jen s takovými službami za své zdaňovací období. Lhůta je 25 dnů po jeho
  konci. Služby mají kód 3, [zboží](#prodej-zboží-do-zahraničí) kód 0. Hodnota se zaokrouhluje na koruny nahoru a oprava se odečte. Do počtu
  vstupuje každá záloha, vyúčtování i oprava.
- Prodej zboží zákazníkovi z ciziny má [vlastní pravidla](#prodej-zboží-do-zahraničí).
- U osvobozené služby, například finanční, zadá plátce `rezim`. Hodnota `osvobozenoSNarokem` patří ke službám s nárokem
  na odpočet, třeba finančním a pojišťovacím s místem plnění mimo EU (§ 72 odst. 1), a vede na řádek 26. S hodnotou
  `osvobozenoOstatni` služba patří na řádek 50 a [krátí odpočet](#krácený-a-poměrný-odpočet).

Úřední popis řádků hlášení najdete v [pokynech k tiskopisu 25 5525](https://financnisprava.gov.cz/assets/tiskopisy/5525_7.pdf).
EPO při zkoušce 22. 12. 2026 přijalo kód 3, zápornou hodnotu i kód `EL`. Kromě součtů nic nedopočítá, všechny hodnoty
do něj opište.

## Místo plnění

Běžná služba pro podnikatele má místo plnění v jeho sídle (§ 9 odst. 1). U těchto výjimek rozhoduje něco jiného
a do pole `misto` proto zapište `tuzemsko`, `jinyStatEU` nebo `tretiZeme`.

| `plneni` | Co rozhoduje o `misto` |
| --- | --- |
| `nemovitost` | Kde nemovitost leží. Patří sem opravy, projekt, stavební dozor, ubytování i nájem (§ 10). |
| `prepravaOsob` | Kde se úsek přepravy uskuteční (§ 10a). Český úsek přepravy mezi státy je osvobozený (§ 70), nákup proto zapište jako `osvobozenaSluzba`. U vlastního prodeje zadejte `rezim = osvobozenoSNarokem`. |
| `vstupNaAkci` | Kde se koná veletrh, konference nebo koncert, na který se platí vstupné (§ 10b). Online účast podnikatele zapište od roku 2025 jako `sluzbaPodleOdberatele` (§ 10b odst. 2). |
| `stravovani` | Kde se jídlo podává. U stravování na palubě během přepravy v EU místo zahájení přepravy (§ 10c). |
| `najemVozidla` | Kde zákazník vozidlo převezme. Jen nájem do 30 dnů, u lodí do 90 dnů (§ 10d). |

Další výjimky platí jen pro prodej s `odberatel = spotrebitel`.

| `plneni` | Co rozhoduje o `misto` |
| --- | --- |
| `zprostredkovani` | Kde se uskuteční obchod, který zprostředkujete (§ 10e) |
| `prepravaZbozi` | U přepravy mezi státy EU, kde začne. Jinou přepravu rozdělte na úseky podle států (§ 10f). |
| `praceNaMoviteVeci` | Kde práci skutečně uděláte. Patří sem oprava i ocenění věci a nakládka zboží (§ 10g). |
| `poradenstvi` | Kde zákazník žije, pokud je to mimo EU (§ 10h). Patří sem i právní a účetní služby, překlady, reklama a licence. U zákazníka z EU a u služby, kterou zákazník využije v Česku, zůstává česká daň. |
| `digitalniSluzba` | Kde zákazník žije (§ 10i). Patří sem aplikace, e-knihy, předtočené kurzy, hosting i telekomunikace. V EU platí [limit 10 000 EUR](#prodej-spotřebitelům-do-eu). |

- Koupíte-li takovou službu od neusazeného dodavatele s místem v Česku, přiznáte daň vždy na řádku 12 nebo 13.
  Den určí dřívější z poskytnutí služby, vystavení dokladu a platby.
- Hotel ve Vídni nebo vstupenka na veletrh v Mnichově českou daň nemají. Vynechte `sazba` a cizí daň zahrňte do
  `zaklad`. Vrácení cizí daně výpočet neřeší.
- Vaše vlastní služba s místem v jiném státě nevstupuje do českého obratu, ani když ji koupí český zákazník.
  Může ale vyžadovat registraci v tom státě. Výpočet na to upozorní v `over` i `dph`. U spotřebitelů z EU ji nahradí
  [režim OSS](#přiznání-oss).

## Zboží přes hranice

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-zbozi.md
```

U zboží nerozhoduje jen to, odkud je obchodní partner, ale hlavně odkud a kam zboží putovalo. [Příklad](../examples/scenare/dph-zbozi.md) sleduje
truhlárnu, která nakoupí v Německu a v Číně a prodá do Rakouska a do Švýcarska.

| | Neplátce | Plátce |
| --- | --- | --- |
| Fréza z Německa za 8 000 EUR | Německá daň 1 520 EUR v ceně, v Česku nic | Řádky 3 a 43, daň i odpočet 42 000 Kč |
| Kování z Číny za 40 000 Kč | Celní úřad vyměří 9 450 Kč | Řádky 7 a 43, daň i odpočet 9 450 Kč |
| Stůl do Rakouska | Bez české daně, nic nehlásí | Řádek 20, hodnota 60 000 Kč, a souhrnné hlášení |
| Židle do Švýcarska | Bez české daně, nic nehlásí | Řádek 22, hodnota 30 000 Kč |
| Oba nákupy ho stojí | 289 450 Kč | 242 000 Kč |

### Nákup zboží ze zahraničí

K běžným údajům nákupu přidejte `plneni = zbozi`, [`dodavatel`](#služby-ze-zahraničí) a `odkud`.

| `odkud` | Co se stalo | Kdo přizná daň |
| --- | --- | --- |
| `jinyStatEU` | Zboží přijelo z jiného státu EU od firmy s tamním DIČ | Plátce na řádku 3 nebo 4, neplátce až nad limitem |
| `tretiZeme` | Dovoz ze země mimo EU | Plátce na řádku 7 nebo 8, neplátci daň vyměří celní úřad |
| `tuzemsko` | Zahraniční firma prodala zboží, které už v Česku bylo | Jen plátce na řádku 12 nebo 13 |

- **Den přiznání u zboží z EU** určuje faktura, nejpozději je to 15. den měsíce po dodání (§ 25). Proto doplňte
  `vystaveno`. Zaplacená záloha den nemění. Kurz u ceny v eurech patří ke dni přiznání.
- **Neplátce** zboží z EU do 326 000 Kč za rok nedaní. Německou nebo jinou cizí daň zapíše do `dan`, patří mu do
  nákladů. Pořízením, které limit překročí, se stane identifikovanou osobou. Zdaní je celé a s ním i všechno další do
  konce příštího roku, odpočet nemá.
- **Limit počítá výpočet z evidence**, proto do ní patří všechno zboží z EU za letošek i loňsko. Starší překročení nebo
  dobrovolné zdanění (§ 2b) zapište dnem do `porizeniZboziOd`.
- **Dovoz** má jako `datum` den propuštění zboží. Základ daně tvoří `celniHodnota` a `clo` z celního rozhodnutí,
  `spotrebniDan` a `vedlejsi`. To je doprava do prvního místa určení, která v celní hodnotě není. `zaklad` je dál cena
  od dodavatele. Fakturu dopravce zapište jako samostatný nákup.
- **Daň při dovozu** vyměřenou neplátci výpočet odhadne. Přesnou částku z celního rozhodnutí zadejte do `dan`.
- **Zboží od zahraniční firmy bez DIČ v EU**, které z jiného státu EU přijelo, se v Česku nedaní. Celní řízení proběhlo
  jinde.

### Prodej zboží do zahraničí

U prodeje s `druh = zbozi` doplňte [`odberatel`](#služby-do-zahraničí) a `kam`. Pole `plneni` vynechte.

| `kam` | `odberatel` | Co doplnit | Výsledek |
| --- | --- | --- | --- |
| `jinyStatEU` | `registrovanyVEu` | `dic` a `prepravaDolozena = ano` | Bez české daně, řádek 20 a souhrnné hlášení s kódem 0 |
| `jinyStatEU` | Spotřebitel nebo podnikatel z EU bez DIČ | `sazba` a údaje o státu zákazníka | Česká daň, nad limitem [daň státu zákazníka](#prodej-spotřebitelům-do-eu) |
| `tretiZeme` | Kdokoli, při vlastní dopravě jen kupující bez sídla, pobytu a provozovny v Česku | `vyvezeno`, den výstupu z EU | Bez české daně, řádek 22 v období výstupu |
| `tuzemsko` | Kdokoli | `sazba` jako v tuzemsku | Česká daň, zboží jste předali v Česku |

- Bez doložené přepravy nebo bez dne výstupu z EU zůstává česká daň. Pro oba případy tedy potřebujete i sazbu.
- Dodání do EU se přiznává dnem faktury, nejpozději 15. den měsíce po dodání (§ 22). Do souhrnného hlášení patří za
  stejný měsíc.
- Na rozdíl od služeb vstupuje osvobozené dodání i vývoz do [obratu pro plátcovství](#roční-evidence-a-registrace).
  Neplátce je nikam nehlásí a identifikovanou osobou se kvůli nim nestane.
- Čtvrtletní plátce začne po prvním zboží do EU podávat souhrnné hlášení každý měsíc až do konce roku. Uplynulé měsíce
  téhož čtvrtletí dohlásí ve stejné lhůtě (§ 102 odst. 7).
- Zboží ze Severního Irska a do něj se počítá jako obchod v EU. DIČ má předponu `XI`.

Řádky přiznání ověřil [formulář EPO](../validation/formulare/dphdp3.json), kód a zaokrouhlení hlášení [pokyny Finanční správy](../validation/priklady/fs-souhrnne-hlaseni-pokyny.json).
[Co výpočet neposuzuje](hranice-modelu.md#zboží-přes-hranice)

## Prodej spotřebitelům do EU

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-eshop.md
```

Posíláte zboží zákazníkům v jiných státech EU nebo jim prodáváte aplikaci? Do 10 000 EUR ročně účtujete českou daň, nad
limitem daň státu zákazníka. [Příklad](../examples/scenare/dph-eshop.md) sleduje e-shop, který limit překročí v dubnu.

- **Limit je jeden** pro zboží na dálku i digitální služby do všech států EU dohromady. Počítá se bez DPH a stačí ho
  překročit letos nebo loni. V korunách je to 256 530 Kč.
- **Prodej, který limit překročí**, patří do státu zákazníka celý, nejen částkou nad limit. Stejně tak všechny další až
  do konce příštího roku (§ 8 odst. 3, § 10i odst. 4). Prodeje z téhož dne zapište v pořadí, v jakém nastaly.
- **Součet počítá výpočet z evidence.** Zapište proto všechny takové prodeje za letošek i loňsko. Dřívější překročení
  zadejte dnem do `zdaneniVEuOd`.
- **Zahraniční daň si můžete zvolit i pod limitem.** Den volby patří také do `zdaneniVEuOd`. Zavazuje vás do konce
  druhého dalšího roku.

U prodeje zboží zadejte `kam = jinyStatEU`, u digitální služby `plneni = digitalniSluzba` a `misto = jinyStatEU`.

| Pole prodeje | Hodnota |
| --- | --- |
| `stat` | Kód státu zákazníka, například `DE`. Řecko má kód `EL`. |
| `zahranicniSazba` | Sazba DPH v tomto státě pro dané zboží v den prodeje. Najdete ji v databázi [Evropské komise](https://ec.europa.eu/taxation_customs/tedb/). |
| `sazba` | Česká sazba. Platí pod limitem, nad ním ji výpočet nepoužije. |
| `sDani` | `ano`, pokud je DPH v ceně |

Když předem nevíte, jestli limit překročíte, vyplňte obě sazby a výpočet vybere sám. Cena s daní v eurech zůstane
zákazníkovi stejná, změní se jen daň uvnitř.

- **V českém přiznání** je prodej se zahraniční daní jen hodnotou na řádku 24, do září 2021 na řádku 26. Do obratu pro
  plátcovství nepatří a v kontrolním hlášení není. Prodej pod limitem je na řádku 1 nebo 2 a do obratu patří.
- **Neplátce** pod limitem žádnou daň nepřizná a do limitu počítá celou cenu. Nad limitem odvádí zahraniční daň i on.

### Přiznání OSS

Bez další registrace byste museli podávat přiznání v každém státě zvlášť. V režimu jednoho správního místa (OSS)
podáte jedno za čtvrtletí českému úřadu a ten daň rozešle.

| Pole evidence | Hodnota |
| --- | --- |
| `ossPrihlaska` | Den podání přihlášky. Začátek registrace z něj výpočet odvodí. |
| `ossOd` | První den registrace, pokud ho už znáte. Zadejte jen jedno z obou polí. |
| `kurzyOss` | Kurzy pro prodeje v korunách nebo jiné měně, vždy jeden za čtvrtletí |
| `vyporadaniOss` | Platby a vratky v korunách podle účtu, pole `obdobi`, `datum` a `odvod` nebo `vratka` |

- **Přihlášku podejte do 10. dne měsíce po prvním prodeji** se zahraniční daní. OSS pak platí už od něj. Pozdější
  přihláška platí až od dalšího čtvrtletí a předchozí prodeje musíte přiznat přímo ve státech zákazníků. Výstup je uvede
  v `mimoOss`.
- **Neplátce** se do OSS přihlásí jako identifikovaná osoba. Doplňte `identifikovanaOd`.
- **Přiznání podáte a zaplatíte do konce měsíce po čtvrtletí**, i když jste nic neprodali. Víkend ani svátek lhůtu
  neposouvá.
- **Přiznává se v eurech.** Prodeje v korunách přepočte kurz Evropské centrální banky z posledního dne čtvrtletí. Bez
  něj zůstane částka prázdná a výpis kurz vyžádá.
- **Vrácené zboží a slevy** zapište jako běžnou [opravu](#opravy). Ve stejném čtvrtletí sníží přímo prodej, později mají
  v přiznání vlastní řádek s původním obdobím. Opravit lze tři roky od lhůty pro původní přiznání.
- **Přeplatek v jednom státě daň v jiném nesníží.** Úhrada je v `kUhrade`, vrácená částka v `kVraceni`.

```alenka
verze 1
rok 2026

varianta E-shop
    dph.platceOd = 01.01.2024
    dph.zdaneniVEuOd = 01.01.2026
    dph.ossOd = 01.01.2026
    dph.prodeje.boty:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        stat = PL
        zahranicniSazba = 23 %
        datum = 10.03.2026
        cena = 6 027 Kč
        sDani = ano
    dph.kurzyOss.prvniCtvrtleti:
        obdobi = 31.03.2026
        kurz = 24,5
        denKurzu = 31.03.2026
    dph.vyporadaniOss.prvniCtvrtleti:
        obdobi = 31.03.2026
        datum = 28.04.2026
        odvod = 1 127 Kč
```

Prodej za 4 900 Kč bez daně je v přiznání OSS jako 200 EUR a daň 46 EUR. Odvedených 1 127 Kč najdete v penězích jednou,
v poli `odvedenoOss`. Do příjmů ani výnosů zahraniční daň nepatří.

Tabulky `kurzyOss` a `vyporadaniOss` lze načíst i [z CSV](#doklady-z-csv). Limit, začátek registrace a opravy ověřily příklady Evropské
komise [k limitu](../validation/priklady/ek-dph-limit.json) a [k OSS](../validation/priklady/ek-dph-oss.json), částky za čtyři státy [článek POHODY](../validation/priklady/pohoda-dph-oss.json).
[Co výpočet neposuzuje](hranice-modelu.md#prodej-spotřebitelům-do-eu)

## Cizí měna, více plateb a dlouhé služby

Pole platí pro služby i zboží ze zahraničí a do zahraničí. U dokladu v eurech uveďte cenu v eurech a kurz.

| Pole | Hodnota |
| --- | --- |
| `mena` | Třípísmenný kód, například `EUR`. V této měně je pak cena i `castka` u plateb. |
| `kurz`, `denKurzu` | Kurz ČNB nebo ECB a den, ke kterému byl vyhlášen. U měn kotovaných po sto doplňte `jednotek = 100`. |
| `kurzPodlePredpisu` | `ano`, pokud používáte pevný kurz podle vnitřního předpisu nebo měsíční kurz ČNB u měny bez denního kurzu |
| `platby` | Skutečné platby. U nákupu nahrazují jediné datum v `zaplaceno`. |
| `castkaKc` | Skutečně zaplacené koruny, uvnitř platby. Bez nich se použije kurz platby. |
| `zahajeni`, `rocniCasti` | První den služby delší než dvanáct měsíců a části základu ke konci roku |

- Pro přiznání rozhoduje kurz ke dni povinnosti přiznat daň nebo hodnotu, ne ke dni bankovní platby (§ 4 odst. 8).
  O víkendu platí poslední vyhlášený kurz. Hodnotu kurzu výpočet neověří, jen její den.
- Každá určitá záloha má vlastní den, sazbu a kurz. Zbytek ceny se přizná ke dni uskutečnění s kurzem dokladu.
  Do příjmů a výdajů daňové evidence vstoupí skutečné koruny.
- U služby od června 2025 do března 2027 zadejte v `rocniCasti` část základu za rok 2026. První kalendářní rok se od
  roku 2025 vynechává. Rok, ve kterém proběhla zdaněná platba předem, také část nemá (§ 24 odst. 4). Pozdější platba
  nejdřív uhradí už přiznanou část, daň vznikne jen ze zbytku. Plnění s českou daní delší než rok rozepište na
  samostatné doklady ke konci každého roku (§ 21 odst. 8).

## Opravy

Pro změnu ceny plnění z let 2020 až 2024 rozhodují tři roky od konce původního zdaňovacího období dodavatele.
Při výpočtu v pozdějším roce proto v opravě prodeje vyplňte `puvodneCtvrtletne`, v opravě tuzemského nákupu
`protistranaCtvrtletne`. U nákupu je to údaj o dodavateli. Vlastní období nákupu zadáváte na původním dokladu.
[Služby přes hranice](#opravy-služeb-přes-hranice) a [přenesení daňové povinnosti](#přenesení-daňové-povinnosti) mají vlastní postup.

<!-- overit: dobropis -->
```json
{
  "id": "dobropis", "puvodni": "servis", "duvod": "sleva", "zaklad": 1000,
  "datum": "2026-04-30", "vystaveno": "2026-05-01", "usili": "2026-05-01",
  "zjisteno": "2026-04-30", "doruceno": "2026-05-04", "zaplaceno": "2026-05-11"
}
```

Takový záznam v seznamu `opravy` sníží prodej z [ukázky](../examples/dph.json) o 1 000 Kč
a daň o 210 Kč. Dodavatel vyvine úsilí k předání dokladu v květnu. Odběratel o slevě ví už v dubnu.
Při měsíčním režimu proto strany upraví různá přiznání. Pro druhou stranu lze uvést
`protistranaCtvrtletne`. Do vlastních řádků vstoupí pouze oprava odpovídající směru původního dokladu.

Zálohu na nákup, který se neuskuteční a peníze se nevrátí, opravte důvodem `storno` bez `zaplaceno`. Do `zjisteno`
patří den, kdy jste se o tom dozvěděli nebo dozvědět měli. V tomto období se odpočet sníží. Opravný doklad v takovém
případě nebývá, do `vystaveno`, `usili` a `doruceno` uveďte stejný den. Oprava nesmí předcházet dni plnění. Zruší-li se
plnění po zaplacené záloze, zapište jako původní doklad jen tuto zálohu s datem její úhrady.

V [rozhovoru o dobropisu](../examples/rozhovory.md#0017--dobropis-po-úhradě) se datum vrácení peněz zákazníkovi
liší od data předání dokladu. V `dph --json` čtěte u opravy `obdobiDodavatele`, `obdobiOdberatele` a částku
`celkem`. Datum úhrady `zaplaceno` ověřte ve vstupu přes `ukaz --json`. Vrácené peníze zákazníkovi
snižují `penize.inkaso`. Položka `penize.vraceno` patří k vypořádání s finančním úřadem.

- U `sleva`, `vraceni` a `zvyseni` uveďte kladnou velikost změny základu. `storno` ruší celý
  zbývající základ. Opravy stejného dokladu řaďte chronologicky. `datum` je den rozhodné skutečnosti,
  `usili` den doložené snahy dostat doklad k příjemci a `zjisteno` den, kdy se o změně dozvěděl
  nebo dozvědět měl a mohl. U zvýšení je doručení nejčasnější možností ke zvýšení odpočtu.
- `chyba` se `spravnaSazba` opraví chybně zdaněný původní základ. Rozpis zachová původní položku,
  odúčtuje ji a vloží správnou. `predOpravouChyb` a `zmenaDodatecnym` oddělí původní saldo
  od rozdílu. Pro chybu použijte samostatnou opravu bez souběžných změn ceny.

### Opravy služeb přes hranice

- `zaklad` uveďte v měně původního dokladu. Použije se jeho původní sazba i kurz (§ 42 odst. 7).
- U služby ze zahraničí opravíte přiznanou daň v období, do kterého patří `datum`. Plátce navíc sníží odpočet
  podle dne `zjisteno` nebo ho zvýší podle `doruceno`. Původní odpočet musí být uplatněný celý.
- Identifikované osobě může po slevě vyjít na řádku 65 daň k vrácení, i když nárok na odpočet nemá.
- U služby do zahraničí doplňte `vystaveno` a při snížení ceny i `usili`. Záporná hodnota vstoupí na řádek 21 nebo 26
  a u služby s `dic` i do souhrnného hlášení.
- Nákup bez české daně změní jen cenu.
- U služby z let 2020 až 2024 opravované v pozdějším roce zadá plátce vždy `puvodneCtvrtletne`, i když jde o nákup.
- Skládá-li se cena z částí s různou sazbou nebo kurzem, lze zadat jen `storno` celého dokladu.
- Chybu v zápisu opravte přímo u původního dokladu. Důvod `chyba` tu nelze použít.
- Stejně se opravuje [zboží z EU a do zahraničí](#zboží-přes-hranice). Změnu ceny přede dnem, ke kterému plnění přiznáváte, zapište rovnou do
  původního dokladu. Cenu dovozu opravit nejde, základ daně tam mění celní úřad.

## Kontrolní hlášení

<!-- overit -->
```bash
./alenka dph examples/scenare/dph-kontrolni-hlaseni.md
```

[Příklad](../examples/scenare/dph-kontrolni-hlaseni.md) dává firmě a živnostníkovi stejné doklady a čtvrtletní přiznání.
Firma přesto podává kontrolní hlášení za každý měsíc, živnostník za stejné období jako přiznání (§ 101e). Výpočet
hlášení sestaví z evidence, spočítá lhůty a vypíše pole, která v dokladech chybí.

| Pole | Kam patří | Hodnota |
| --- | --- | --- |
| `pravnickaOsoba` | přímo do `dph` | `ano` u firmy. V propojeném plánu pole vynechte, výpočet zná druh plátce. |
| `cisloDokladu` | prodej, nákup, platba, oprava | Evidenční číslo daňového dokladu, u nákupu číslo od dodavatele. U zálohy patří k platbě, u opravy k opravnému dokladu. |
| `dic` | prodej, nákup | DIČ druhé strany bez mezer, u českého plátce `CZ` a číslice |
| `bezDic` | prodej | `ano`, když odběratel DIČ nemá nebo ho nesdělil |

O části hlášení rozhoduje cena celého dokladu včetně daně.

| Doklad | Nejvýš 10 000 Kč | Nad 10 000 Kč |
| --- | --- | --- |
| Prodej s českou daní | A.5 souhrnně | A.4 na vlastním řádku |
| Prodej s `bezDic` nebo zákazníkovi z ciziny bez českého DIČ | A.5 souhrnně | A.5 souhrnně |
| Nákup s odpočtem | B.3 souhrnně | B.2 na vlastním řádku |
| [Služba ze zahraničí](#služby-ze-zahraničí) s českou daní | A.2 na vlastním řádku | A.2 na vlastním řádku |
| [Zboží z EU](#nákup-zboží-ze-zahraničí) a zboží zahraniční firmy koupené v Česku | A.2 na vlastním řádku | A.2 na vlastním řádku |
| [Přenesení daňové povinnosti](#přenesení-daňové-povinnosti) | A.1 u dodavatele, B.1 u odběratele | A.1 u dodavatele, B.1 u odběratele |

- Do ceny dokladu se počítají i osvobozené položky, nákupy bez odpočtu a položky v přenesení, ty bez daně. Položky
  jednoho dokladu a splátky z jednoho kalendáře spojí stejné `cisloDokladu`, u nákupů spolu s `dic`. Záloha a vyúčtování
  jsou dva doklady.
- Osvobozené prodeje, nákupy bez odpočtu, dovoz, zboží a služby do zahraničí ani odpočet daně, kterou jste sami
  přiznali, se nehlásí. Co je v přiznání, a v hlášení ne, najdete v `mimoHlaseni` s řádkem a důvodem.
- [Krácený odpočet](#krácený-a-poměrný-odpočet) se hlásí celý, koeficient do hlášení nepatří. Z poměrného odpočtu se hlásí jen uplatněná část
  základu a daně, řádek v B.2 má `pouzitPomer`. Hranici 10 000 Kč určuje vždy celý doklad.
- U firmy se čtvrtletním přiznáním určí měsíc odpočtu den `obdobi` v `uplatneni`, nejdřív však měsíc, kdy doklad došel.
- Za období bez dokladů se hlášení nepodává. Identifikovaná osoba ho nepodává vůbec.

V `dph --json` má každé hlášení v `kontrolniHlaseni` své `casti` a `kontrolniRadky`. Ty se rovnají řádkům přiznání za
období v `priznani`, u měsíčních hlášení a čtvrtletního přiznání až v součtu. Hodnota `uplne: false` znamená, že před
podáním zbývá doplnit pole ze seznamu `chybi`. Chybějící `dic` výpočet nikdy nepovažuje za `bezDic`.

### Opravy v kontrolním hlášení

- **Změna ceny** má v běžném hlášení vlastní řádek s rozdílem. Pokud do lhůty nedojde opravný doklad ke snížení
  odpočtu, řádek ponese ID opravy jako interní číslo a den `zjisteno`. Po doručení přibude následné hlášení se
  skutečným číslem a dnem.
- **Chybná sazba** (`chyba`) nahradí celý původní řádek správnými hodnotami, číslem opravného dokladu a původním dnem.
  Přiznání naproti tomu ukazuje původní položku, její odúčtování i správnou hodnotu.
- **Do lhůty** podané hlášení nahradíte opravným. Jeho obsah už výpočet uvádí v řádném hlášení. **Po lhůtě** přibude
  v `nasledna` úplné hlášení s opravou a dnem `podatDo`, tedy pět pracovních dnů od zjištění (§ 101f).

Zařazení i opravy odpovídají [příkladům Finanční správy](../validation/priklady/fs-kontrolni-hlaseni-dotazy.json)
a součty [formuláři EPO](../validation/formulare/dphkh1.json).
Co výpočet nesestaví, uvádějí [hranice modelu](hranice-modelu.md#kontrolní-hlášení).

## Evidence v propojeném plánu

V [příkladu prosincové služby](../examples/scenare/obchod.md) otevřete obě evidence najednou nebo vyberte
jediného plátce. Pro porovnání s vlastním rozpisem použijte `--json` a `varianty[].platci.<id>`.

```sh
./alenka dph examples/scenare/obchod.md --subjekt atelier --subjekt dilna
```

- Každá firma nebo osoba zadá vlastní `dph`. Evidenci chybějící u vybraného ID označí `null`.
  Výslovné `dph.potvrzenaNula = ano` znamená prázdnou evidenci. Případné plátcovství doložte i při nule.
- Společný doklad má u prodeje i nákupu shodné ID. Oba plátci uvedou `dph.vazby.servis` s ID protistrany.
  Porovná se uskutečnění plnění, sazba, základ, daň, uvedené číslo dokladu a jediná plná úhrada nebo dosud nezaplacený
  stav. V [režimu přenesení](#přenesení-daňové-povinnosti) se místo daně porovná druh plnění a použitý režim.
  Vazba slouží ke kontrole. V penězích zůstane jedna platba na každé straně.
- Propojený doklad nesmí mít opravu daně v poli `nedobytnost`. U spojených a blízkých osob ji zákon zpravidla nedovolí
  (§ 46 odst. 4).
- `dph.zauctovani.servis` určuje den výnosu či nákladu, jinak platí den plnění. Volba `dph.zahrnuto = ano`
  potvrzuje zahrnutí částek do účetního výsledku či vstupu živnostníka. Při `ne` model připočte výnosy
  a odečte náklady firmy, u živnosti doplní `osvc.zivnost` a při skutečných výdajích i `skutecneVydaje`.
  Přesný tok evidence `tokDph` ukazuje platby včetně vypořádání daně. V osobním `tok` nebo `dalsiTok`
  zadejte celý skutečný tok včetně této části. Samostatný údaj `tokDph` se k němu znovu nepřičítá.

Prosincová služba zůstává v prosincovém přiznání obou plátců. Změna úhrady na 28. prosince posune
inkaso 12 100 Kč i odpovídající výdaj z ledna do prosince. Výsledek firmy před daní se tím nezmění.

## Porovnání s podnikáním

`./alenka dph --formy` a [porovnání OSVČ a s.r.o.](plany.md#osvč-nebo-sro) používají stejnou evidenci.
V JSON pro `tools/legal_form.py` ponechte rok nahoře a místo `prijmy` a `vydaje` zadejte objekt
`dph` s evidencí bez vlastního roku. Variantu bez DPH lze zadat jako dřív. Pro jinou cenovou politiku
změňte konkrétní doklady a skutečné platby. Vyhledávání hranice podle pouhého ročního součtu
není pro doklady dostupné. Srovnání přijme prodeje v režimu `zdanitelne` a [služby do zahraničí](#služby-do-zahraničí).
Ve výstupu `alenka dph --formy --json` je výsledek za každou variantu v `varianty[].srovnani`.
U variant s [dalšími poli](gramatika/v1.md) jako `nakladySro` použijte přímo `dph --formy`.
Samostatné `over`, `ukaz`, `preloz` a `snimek vytvor` přijímají jen samotnou evidenci v `dph`.
V propojeném plánu vybírejte plátce přes `dph --subjekt ID`. Volba `--formy` patří k samostatné evidenci.

Výstup `penize` rozliší fakturaci, příjmy a výdaje OSVČ podle plateb, výnosy a náklady firmy
podle uskutečnění a pořizovací cenu majetku. Nárokovatelná daň z nákupu nevstupuje do ceny.
Peníze před přímými daněmi a pojistným odpovídají inkasu včetně DPH sníženému o platby
dodavatelům a skutečné odvody a zvýšenému o přijaté vratky. Přenos `proRocniModel`
zaokrouhlí až roční součty. Řádek firmy ukazuje také tok po dani a výplatě. Záporný tok
upozorňuje na potřebu dalších peněz i při účetním zisku.

`pausalMoznyDleDph` posuzuje jen podmínku DPH. Pokud plátcovství nebo registrační povinnost
vylučují paušální daň, srovnání vynechá její pásma. Výdajový paušál zůstává samostatnou možností.
