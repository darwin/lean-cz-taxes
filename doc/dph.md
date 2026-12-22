# Tuzemská DPH z dokladů

[Ukázka evidence](../examples/dph.json) · [Dvě ceny stejné služby](../examples/scenare/dph.md) · [Software ze zahraničí](#služby-ze-zahraničí) · [Hranice modelu](hranice-modelu.md#obrat-pro-registraci-k-dph)

<!-- overit -->
```bash
model/.lake/build/bin/berne-model dph examples/dph.json
./berne dph examples/scenare/dph.md
./berne dph examples/scenare/dph.md --formy --json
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

## Obrat v roce 2020

Pro neplátce se začátkem evidence v roce 2020 uveďte v `obrat2019` únor až prosinec roku 2019.
Nulový obrat potvrďte prázdným seznamem. Limit je 1 000 000 Kč za nejvýše dvanáct měsíců.
Překročení limitu 29. února vede k plátcovství od 1. dubna. U sazeb 21, 15 a 10 % určete
zařazení podle znění účinného ke dni plnění, včetně změn během roku.

## Obrat v roce 2021

U neplátce se začátkem evidence v roce 2021 uveďte v `obrat2020` únor až prosinec 2020.
Nulový obrat potvrďte prázdným seznamem. Po celý rok platí limit 1 000 000 Kč.
U dokladů se sazbami 21, 15 a 10 % potvrďte zařazení podle tehdejší úpravy.

## Obrat v roce 2022

Začíná-li evidence neplátce v roce 2022, uveďte v `obrat2021` měsíce od února do prosince 2021.
Prázdný seznam potvrzuje nulový obrat. Při pokračování v dalším roce ponechte původní souhrn
i prodeje v evidenci. Sazby tuzemských plnění jsou 21, 15 a 10 %.

Do října 2022 je rozhodný obrat nad 1 000 000 Kč za nejvýše dvanáct měsíců.
Při překročení v říjnu vzniká plátcovství 1. prosince. Pro listopad a prosinec model uplatní
[přechodná ustanovení](../sources/esbirka/sb-2022-366/2022-12-03.md) s mezí 2 000 000 Kč.
Předpokládá, že osoba s obratem mezi oběma limity nepotvrdila zájem o registraci.
Dobrovolné potvrzení ani zrušení existující registrace automaticky neřeší.
Podrobnosti uvádí [Finanční správa](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/registrace-dph/informace-k-novele-zakona-dph-03122022).

## Obrat v roce 2023

Pokud evidence neplátce začíná v roce 2023, doložte v `obrat2022` měsíce od února do prosince 2022
stejně jako v ukázce níže. Zápis `dph.obrat2022 = []` potvrzuje nulový obrat. Při překročení
2 000 000 Kč v prosinci vychází přihláška do 15. ledna a plátcovství od 1. února 2024.
Při přenosu ponechte v evidenci prodeje roku 2023 a `obrat2022`. Nepřidávejte druhý souhrn
`obrat2023`. Stav za prosinec vrací `registrace2023`.

Pro rok 2023 má doklad sazby 21, 15 a 10 %. Obě snížené sazby se v přiznání sčítají.
Od roku 2024 se pro nová plnění používá 21 a 12 %. U zdaněné zálohy před změnou sazby uveďte
také její původní `sazba`. Oprava vychází ze sazby původního plnění.

## Obrat v roce 2024

U neplátce na začátku roku doložte obrat od února do prosince 2023. Totéž platí, když do pozdějšího roku
zahrnete plnění z roku 2024. V seznamu `obrat2023` uveďte za každý měsíc s kladným obratem jednu částku
a při výhradně osvobozených plněních bez nároku na odpočet také `jenBezNaroku: true`.
Vynechané měsíce v seznamu mají nulový obrat. Nulu za celé období potvrďte zápisem `dph.obrat2023 = []`.
Pokud vám už dříve vzniklo plátcovství, uveďte den v `platceOd`.

<!-- overit -->
```berne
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
```berne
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
./berne over examples/scenare/dph-csv.md
./berne ukaz examples/scenare/dph-csv.md
./berne dph examples/scenare/dph-csv.md --json
```

Každý řádek má `id` se stejnými pravidly jako jméno v Markdownu. Platby se přiřadí podle sloupce
`prodej`, uplatnění odpočtu podle `nakup`. Více plateb za jeden prodej má různé `id` a stejný `prodej`.
Například v [tabulce plateb](../examples/scenare/dph/platby.csv) je doplatek na třetím řádku.

```csv
prodej;id;datum;castka;urcite
servis;zaloha;20.05.2026;2000,00;ano
servis;doplatek;18.06.2026;10100,00;
```

| Přiřazení uvnitř varianty nebo u plátce | Co obsahuje řádek kromě `id` |
| --- | --- |
| [`dph.prodeje = csv dph/prodeje.csv`](../examples/scenare/dph/prodeje.csv) | [Prodej](#uskutečnění-a-zálohy) včetně ceny, sazby a původu |
| [`dph.platby = csv dph/platby.csv`](../examples/scenare/dph/platby.csv) | `prodej`, `datum`, `castka`, případně `urcite` a `sazba` |
| [`dph.nakupy = csv dph/nakupy.csv`](../examples/scenare/dph/nakupy.csv) | [Nákup](#odpočty-a-přiznání) s údaji o dokladu a použití, případně [zahraniční službu](#služby-ze-zahraničí) |
| [`dph.uplatneni = csv dph/uplatneni.csv`](../examples/scenare/dph/uplatneni.csv) | `nakup`, `obdobi`, `castka`, případně `podano` a `ctvrtletne` |
| `dph.opravy = csv dph/opravy.csv` | [Oprava](#opravy) s odkazem `puvodni` na ID dokladu |
| `dph.vyporadani = csv dph/vyporadani.csv` | `obdobi`, `datum` a právě jedno z polí `odvod`, `vratka` |

První řádek obsahuje názvy polí, pořadí sloupců je volné. Soubor uložte v UTF-8. Oddělovačem může být
středník nebo čárka. Částka může mít desetinnou čárku i tečku. Při oddělování čárkou vložte částku
s desetinnou čárkou do dvojitých uvozovek. Platí i [ruční zápis](scenare.md#ruční-zápis) částek a dat.
Například `20.5.2026` a `2026-05-20` jsou tentýž den. Pravdivostní hodnoty pište `ano` a `ne` nebo
`true` a `false`, sazbu jako `21` či `21 %`. Textové sloupce se vždy čtou jako text.
Prázdná buňka pole vynechá, v potomkovi tak zůstane zděděná hodnota.
Nulu zapište `0`, neznámou hodnotu `?` a odhad třeba `~1200,50`.

Cesta k souboru `.csv` je místní, relativní vůči Markdownu s příkazem a omezená stejným
[kořenem jako u `pouzij`](scenare.md#sdílené-podklady-a-odvozené-varianty).
V `ukaz` dohledáte soubor, řádek a sloupec každé hodnoty. U víceřádkové buňky se uvádí začátek záznamu.
Výstup `ukaz --json` přidá k pojmenovaným seznamům `jmenaRadku` v pořadí položek ve vstupu.
V samostatné evidenci je najdete u každé varianty, v propojeném plánu pod názvem varianty vedle `puvod`.
[Snímek](podklady.md#snímek-výpočtu) uchová otisky tabulek a přeložené hodnoty pro pozdější přepočet.

## Jeden doklad

Příkaz `dph` rozliší [původní seznam plnění](plany.md#obrat-pro-registraci-k-dph) se stejným textovým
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
  `druhaPrihlaskaDo` uvádějí lhůty. Rovnost nestačí. Pro samotná plnění bez nároku
  se uplatní zvláštní postup podle § 6 odst. 3.
- Výchozí `rezim` prodeje je `zdanitelne`. Pro osvobozená plnění vynechte sazbu a uveďte
  `osvobozenoSNarokem`, `osvobozenoObrat` pro § 4a odst. 1 písm. c), `prilezitostneDoplnkove`
  nebo `osvobozenoOstatni`. `mimoradnyProdejMajetku: true` značí dlouhodobý majetek mimo
  obvyklou činnost. U každého prodeje uvidíte příspěvek do obratu a důvod.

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

U nákupu uveďte `id`, den vzniku povinnosti dodavatele `datum`, `zaklad`, `sazba`, `dan` z dokladu
a `ucel` s hodnotou `plny`, `bezNaroku` či `reprezentace`. Smíšené využití `smiseny` výpočet odmítne.
Dárek s pořizovací cenou do 500 Kč bez daně a obchodní vzorek mají odpočet, i když jde o reprezentaci
(§ 13 odst. 7 písm. c). Zadejte u nich `plny`.
Dále lze uvést `vystaveno`, `doruceno`, `zaplaceno` a příznak pořízení `majetek`.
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
příznak `skupina`, den `nespolehlivyOd` a rok registrace. Pro další rok po registraci je nutná doložená `vyjimka`. Po
vzniku nespolehlivosti se od následujícího čtvrtletí počítá po měsících.

Každé období v `priznani` uvádí začátek a konec, řádky 1, 2, 40 a 41 s jednotlivými doklady,
součty 46 a 62 až 65, lhůtu podání a úhrady s posunem na pracovní den. [Služby ze zahraničí](#služby-ze-zahraničí)
přidají řádky 5, 6, 12, 13, 43 a 44. I prázdné období plátce
má přiznání. Do `vyporadani` patří skutečné platby s dnem uvnitř příslušného `obdobi`,
dnem platby `datum` a buď částkou `odvod`, nebo `vratka`. Platba za prosinec může přijít
v lednu. U přiznání je přiřazená prosinci, v toku připadne na leden.

## Služby ze zahraničí

Koupíte software, reklamu nebo přístup k aplikaci od firmy z jiného státu. Faktura přijde bez daně,
protože ji má přiznat zákazník. To se týká i neplátce. Prvním takovým nákupem se stane identifikovanou osobou,
daň odvede a odpočet nemá. Plátce daň v témže přiznání zpravidla přizná i odečte.

<!-- overit -->
```bash
./berne dph examples/scenare/dph-software.md
```

[Příklad](../examples/scenare/dph-software.md) počítá stejnou licenci za 10 000 Kč s datem 12. května 2026.

| | Neplátce | Plátce |
| --- | --- | --- |
| Přihláška k registraci | Do 27. května jako identifikovaná osoba | Už je registrován |
| Přiznání za květen do 25. června | Řádek 5, daň 2 100 Kč | Řádky 5 a 43, daň i odpočet 2 100 Kč |
| Přiznání za další měsíce | Jen když v nich vznikne další daň | Každý měsíc |
| Kolik licence stojí | 12 100 Kč | 10 000 Kč |

K běžným údajům nákupu přidejte tato pole. `dan` vynechte, dopočítá se ze `zaklad` v Kč a `sazba`.

| Pole | Hodnota |
| --- | --- |
| `dodavatel` | `registrovanyVEu`, pokud má DIČ jiného členského státu, jinak `ostatniNeusazeny`. Výchozí je `tuzemsky`. |
| `plneni` | `sluzbaPodleOdberatele`, tedy služba s místem plnění v sídle podnikatele, který ji koupil (§ 9 odst. 1) |
| `datum` | Den poskytnutí služby. Den vystavení faktury nerozhoduje. |
| `urcite` | Povinné při platbě před `datum`. Byla v den platby známa služba, sazba i místo plnění? |

- Služby od firem s DIČ z EU patří na řádky 5 a 6, od ostatních na řádky 12 a 13. Mezi ostatní patří i firmy
  z USA nebo ze Spojeného království. První řádek dvojice je pro základní sazbu, druhý pro sníženou.
- Nejčastější služby pro podnikatele se řídí § 9 odst. 1. Zvláštní místo plnění mají například ubytování,
  služby k nemovitosti, vstupné, přeprava osob nebo krátkodobý nájem auta (§ 10 až 10d). Ty výpočet odmítne
  stejně jako zboží a osvobozené služby, třeba finanční nebo pojišťovací.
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

Nákup s nulovou daní bez pole `dodavatel` počítá výpočet jako tuzemský od neplátce a upozorní na to. Potvrďte ho
zápisem `dodavatel = tuzemsky`, nebo doplňte údaje o zahraniční službě.

Stejný postup popisuje [informace GFŘ pro řidiče s mobilní aplikací, strana 4](https://financnisprava.gov.cz/assets/cs/prilohy/Informace_GFR_k_danovemu_posouzeni_povinnosti_poskytovatelu_.pdf#page=4).

## Opravy

Pro změnu ceny plnění z let 2020 až 2024 rozhodují tři roky od konce původního zdaňovacího období dodavatele.
Při výpočtu v pozdějším roce proto v opravě prodeje vyplňte `puvodneCtvrtletne`, v opravě nákupu
`protistranaCtvrtletne`. U nákupu je to údaj o dodavateli. Vlastní období nákupu zadáváte na původním dokladu.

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
případě nebývá, do `vystaveno`, `usili` a `doruceno` uveďte stejný den.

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

## Evidence v propojeném plánu

V [příkladu prosincové služby](../examples/scenare/obchod.md) otevřete obě evidence najednou nebo vyberte
jediného plátce. Pro porovnání s vlastním rozpisem použijte `--json` a `varianty[].platci.<id>`.

```sh
./berne dph examples/scenare/obchod.md --subjekt atelier --subjekt dilna
```

- Každá firma nebo osoba zadá vlastní `dph`. Evidenci chybějící u vybraného ID označí `null`.
  Výslovné `dph.potvrzenaNula = ano` znamená prázdnou evidenci. Případné plátcovství doložte i při nule.
- Společný doklad má u prodeje i nákupu shodné ID. Oba plátci uvedou `dph.vazby.servis` s ID protistrany.
  Porovná se uskutečnění plnění, sazba, základ, daň a jediná plná úhrada nebo dosud nezaplacený stav.
  Vazba slouží ke kontrole. V penězích zůstane jedna platba na každé straně.
- `dph.zauctovani.servis` určuje den výnosu či nákladu, jinak platí den plnění. Volba `dph.zahrnuto = ano`
  potvrzuje zahrnutí částek do účetního výsledku či vstupu živnostníka. Při `ne` model připočte výnosy
  a odečte náklady firmy, u živnosti doplní `osvc.zivnost` a při skutečných výdajích i `skutecneVydaje`.
  Přesný tok evidence `tokDph` ukazuje platby včetně vypořádání daně. V osobním `tok` nebo `dalsiTok`
  zadejte celý skutečný tok včetně této části. Samostatný údaj `tokDph` se k němu znovu nepřičítá.

Prosincová služba zůstává v prosincovém přiznání obou plátců. Změna úhrady na 28. prosince posune
inkaso 12 100 Kč i odpovídající výdaj z ledna do prosince. Výsledek firmy před daní se tím nezmění.

## Porovnání s podnikáním

`./berne dph --formy` a [porovnání OSVČ a s.r.o.](plany.md#osvč-nebo-sro) používají stejnou evidenci.
V JSON pro `tools/legal_form.py` ponechte rok nahoře a místo `prijmy` a `vydaje` zadejte objekt
`dph` s evidencí bez vlastního roku. Variantu bez DPH lze zadat jako dřív. Pro jinou cenovou politiku
změňte konkrétní doklady a skutečné platby. Vyhledávání hranice podle pouhého ročního součtu
není pro doklady dostupné. Srovnání vyžaduje, aby všechny prodeje byly v režimu `zdanitelne`.
Ve výstupu `berne dph --formy --json` je výsledek za každou variantu v `varianty[].srovnani`.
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
