# Daňové scénáře v Markdownu

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Tahák](tahak.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Do jednoho souboru můžete napsat otázku, předpoklady i vstupy výpočtu. Příkaz `alenka` přečte označené
bloky `alenka`. Ostatní text zůstane pro vás a vašeho agenta. Výstupem překladu je běžný
[vstupní JSON](vstup.md), který dál zpracuje stejný model v Leanu.

[Šablony](podklady.md) · [Ruční zápis](#ruční-zápis) · [Změny proti základu](#změny-proti-základu) · [Verze zápisu](#verze-zápisu) · [Práce s agentem](#práce-s-agentem) · [Příkazy](#příkazy) ·
[Výstup v terminálu](#výstup-v-terminálu) · [Řešení problémů](faq.md#řešení-problémů)

## Práce s agentem

[První rozhovor, změna plánu a uzavření roku](s-agentem.md) obsahuje zadání, která můžete poslat vlastnímu agentovi. Agentovi stačí
místní [instrukce](../skills/alenka-dane/SKILL.md). Pokud používáte samostatnou kopii, přiložte i `references/` a cestu k projektu.
[Příklady rozhovorů s výsledky](pribehy.md)

Při psaní vám pomůže [gramatika verze 1](gramatika/v1.md) s [ukázkami chyb](gramatika/priklady.md).
Povolené hodnoty pole si můžete vyhledat v [katalogu](gramatika/katalog-v1.json) příkazem
`./alenka katalog varianta osvc.vydaje --json`.

## První srovnání

Po [sestavení projektu](../README.md#jak-to-spustit) si zkuste některý ze [tří rozhovorů](pribehy.md).
Příkazy níže spouštějte z kořene projektu. Používají Python 3.9 nebo novější a jeho standardní knihovnu.

<!-- overit -->
```bash
./alenka over examples/scenare/osvc.md
./alenka porovnej examples/scenare/osvc.md
./alenka spocitej examples/scenare/osvc.md
```

V [příkladu s podnikáním](../examples/scenare/osvc.md) přechod na skutečné výdaje mění jediné pole.
Peníze zaplacené za provoz zůstávají v obou variantách stejné. V tabulce `porovnej` proto uvidíte, že odvody klesnou
o 31 896 Kč a o stejnou částku zbude víc. S `--detail` dohledáte i změnu pole `osvc.vydaje`.

Pro vlastní scénář si **mimo repozitář** uložte třeba soubor `2026.md`. Včetně nadpisu a poznámky může vypadat takto.

<!-- overit -->
````markdown
# Živnost v roce 2026

Chci porovnat roční odvody při stejných tržbách a nákladech.

```alenka
verze 1
rok 2026
varianta Paušální výdaje
    osvc.zivnost = 1 500 000 Kč
    osvc.vydaje = pausal
    osvc.skutecneVydaje = 1 000 000 Kč  # doložené výdaje pro druhou variantu
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
```

## Mám všechny doklady

```alenka
varianta Skutečné výdaje z Paušální výdaje
    osvc.vydaje = skutecne
```
````

Příkaz `./alenka porovnej ~/moje-dane/2026.md` ukáže rozdíl odvodů. Kolik zbude, v tomto kratším příkladu
neuvidíte, protože jsme nezadali `tok.prijato` a `tok.zaplaceno`. Daňové výdaje se mohou od skutečných
plateb lišit. [Jak zadat přijaté a zaplacené peníze](vstup/platby.md#přijaté-a-zaplacené-peníze)

## Verze zápisu

Jako první příkaz v každém souboru uveďte **`verze 1`**. Platí pro všechny jeho bloky `alenka`.
Před příkazem může být próza, prázdné řádky i komentáře. V dalším bloku už verzi neopakujte.
Číslo je kladné celé bez teček a úvodních nul. Nyní je podporována verze 1.
**Starší soubor bez hlavičky má vždy verzi 1.** Můžete ho dál používat beze změny, i když má bloky označené
dřívější značkou `berne` nebo `dane`.

| Soubor | Co následuje po `verze 1` |
| --- | --- |
| [Roční scénář](../examples/scenare/osvc.md) včetně [DPH](../examples/scenare/dph.md) | `rok 2026`, zadání variant a případné průzkumy |
| [Řada let](../examples/denik/vyhled.md) | `roky` a jednotlivé roky |
| [Propojený plán](propojene-scenare.md) | `rok 2026`, hlavičky subjektů, varianty a případné průzkumy |
| [Sdílený podklad](../examples/scenare/spolecne/rodina.md) | Pole či další `pouzij`, v úvodu plánu také hlavičky subjektů |

Všechny propojené Markdownové soubory musí mít **stejnou verzi**. Kontrola zahrnuje i vnořené
`pouzij` a roční dokumenty převzaté přes `prevezmi`. Probíhá před výběrem variant.
Verzi zjistíte také u rozpracovaného scénáře nebo evidence DPH.

<!-- overit -->
```bash
./alenka otazky examples/denik/vyhled.md --json
```

Ve výstupu najdete `verzeScenare`. Stejné pole vracejí `over --json` a `ukaz --json`.
Příkaz `preloz` dál předává modelu samotná daňová data. `rok` vybírá zdaňovací období.
Verzi programu zjistíte přes `./alenka --version`. [Snímek](podklady.md#snímek-výpočtu)
uchovává výsledek a má vlastní schéma JSON.

Při rozdílu verzí se načítání zastaví. Chyba označí podklad i místo, odkud se načítá.
Před migrací ověřte, které další roky podklad používají a co by změna znamenala pro jejich vstupy.
Pouhá změna čísla v hlavičce může změnit význam údajů. Automatický převod při načítání neprobíhá.
[Rozhodnutí 0017 o společné verzi zápisu](rozhodnuti/0017-2026-12-15-verze-scenaru.md)

## Jak se zapisují vstupy

České názvy pište bez diakritiky. Například `investicniVypis.kontrakty = csv kontrakty.csv` načte tabulku
z místního souboru. Do sloupce `nastroj` patří `kupniOpce`, `prodejniOpce` nebo `futures`. Jméno kontraktu
si zvolíte sami. [Katalog](gramatika/v1.md#názvy-polí-a-voleb) ukáže i dosavadní platné názvy.

<!-- overit -->
```bash
./alenka katalog varianta investicniVypis.kontrakty.koupe.nastroj
./alenka preloz examples/scenare/hotovost.md --ceske-nazvy
```

Ve [výsledném JSON pro skripty](vystup.md#co-předat-dalšímu-programu) zůstávají bez této volby původní názvy.

- Dokument je v UTF-8. Označte blok kódu třemi zpětnými apostrofy a slovem `alenka`. Přípustné jsou také vlnovky. Na
  poslední řádek bloku napište jen tři stejné znaky ohrádky. Ohrádku odsaďte nejvýše třemi mezerami. Blok se čte i
  uvnitř komentáře HTML, vyřazené řádky proto označte `#`. Překladač čte bloky shora dolů. Nový blok pokračuje v
  poslední variantě nebo roce. Odsazení určuje [skupiny polí](#skupiny-polí) a [řádky seznamů](#seznamy-objektů). Za `#` mimo uvozovky je komentář.
- Jednu variantu otevírá `varianta Název`. Název musí být v dokumentu jedinečný.
  Rok je povinný i u jediného výpočtu. U DPFO lze za `rok 2026` před první variantou uvést
  `korekce = "zadne"` pro čistý výpočet. Výchozí režim je `"formulare"`.
- Každá tečka v `osvc.zivnost = 1 500 000` znamená krok do objektu. Jména, hodnoty, jednotky i
  [výchozí hodnoty polí](vstup.md#výchozí-hodnoty) se řídí JSON rozhraním. Výdajový paušál a paušální režim
  jsou různé volby. [Všech jedenáct variant v Markdownu](../examples/scenare/varianty.md)
- Za `=` napište jednu hodnotu. Můžete použít i seznam nebo objekt v JSON přes více řádků.
  V objektu se složenými závorkami platí pravidla JSON včetně uvozovek a desetinné tečky.
  Pro odstranění pole použijte `odeber`. Překladač v bloku `alenka` odmítne `null` i uvnitř objektu.
- Neznámý údaj označte `?` na pravé straně přiřazení, třeba `odpocty.uroky = ?`. `0` je známá nula.
  Vynechané pole se řídí výchozím chováním modelu. Pouhé vynechání často k vyvolání chyby nestačí.
- V jednom zadání se nesmí totéž pole objevit dvakrát ani současně s celým nadřazeným objektem.
  Překladač vypíše obě místa. Nevyhodnocuje výrazy, proměnné prostředí ani příkazy shellu.

### Ruční zápis

V [ukázce Rodina a Ateliér](../examples/scenare/rucne.md) zadáte dvě mzdy, členy domácnosti, podíl
na firmě a dvě položky z účetnictví. Doklady DPH přicházejí z CSV. Příkaz `ukaz` ukáže hodnoty po
rozbalení zkratek i místo, odkud se převzaly.

<!-- overit -->
```bash
./alenka over examples/scenare/rucne.md
./alenka ukaz examples/scenare/rucne.md --json
```

| Údaj | Příklady zápisu téže hodnoty |
| --- | --- |
| Datum | `15.03.2026`, `15.3.2026`, `15. 3. 2026`, `2026-03-15`, `"2026-03-15"` |
| Koruny | `12500`, `12 500`, `12_500`, `12 500 Kč` |
| Haléře | `12 500,50 Kč`, `12500.50` |
| Sazba nebo podíl v celých procentech | `21%`, `21 %`, `21` |
| Desetinná [smluvní sazba](../examples/scenare/zapocet.md) | `sazbaSmlouvy = 12,25` nebo `sazbaSmlouvy = 12.25`, obojí bez znaku `%` |
| Pravdivostní hodnota | `ano` pro souhlas, `ne` pro nesouhlas. Vložený objekt JSON vyžaduje `true` a `false`, obě hodnoty platí i mimo něj. |
| Text | `zarazeni = Servis počítače`, `zarazeni = "Servis počítače"` |

Tečka i čárka oddělují jen desetinná místa. Tisíce oddělte mezerou nebo podtržítkem. Zápis `600.000` by znamenal 600 Kč,
proto ho překladač odmítne. Desetinnou částku s třemi místy doplňte nulou, třeba `12,3450`. Kurzu se to netýká.

Jednotku `Kč` pište jen u částek v korunách. U dokladu, platby nebo zůstatku v jiné měně (`mena`) ji překladač odmítne.

Datum bez uvozovek musí existovat v kalendáři. Do JSON se převede na `RRRR-MM-DD`. Rok před 1900 model odmítne jako
překlep. Překladač uchová desetinné hodnoty přesně. Zda konkrétní pole přijímá haléře, zkontroluje model.

Bez uvozovek lze napsat `vydaje = pausal`, `puvod = Objednávka A` i `firma atelier Ateliér`.
Text hodnoty začněte písmenem. Uvnitř slov můžete použít i číslice, tečku, podtržítko a spojovník.
**Dvojité uvozovky vždy vynutí text.** Použijte je například u `"ano"`, `"15.3.2026"`,
`"Faktura #42"` nebo u textu obsahujícího samostatné slovo `zdroj` či `potvrzeno`.
Pole `cisloDokladu` se čte jako text i bez uvozovek, úvodní nuly proto zůstanou.

V `varianta Vyšší mzda z Základ` odděluje samostatné `z` název od základu. Pokud patří do názvu,
pište `varianta "Příjem z práce" z Základ`. Stejné pravidlo platí pro [průzkum](../examples/scenare/uroky.md).
Jednoduché cesty stačí psát jako `pouzij spolecne/novakovi.md`, `prevezmi plan.md variantu Základ`
nebo `dph.prodeje = csv dph/prodeje.csv`. Cesty s mezerami uzavřete do uvozovek.

### Seznamy hodnot

Za dvojtečkou na stejném řádku je vždy seznam. Například `spravci: petra` má jedinou položku.
Prázdný seznam zapište `spravci = []`. Samotné `spravci:` očekává odsazené řádky pod sebou.

| Co chcete zadat | Zápis |
| --- | --- |
| Tři členy domácnosti | `clenove: jan eva klara` |
| Totéž v závorkách | `clenove = [jan eva klara]`, `clenove = [jan, eva, klara]` nebo `clenove = ["jan", "eva", "klara"]` |
| Měsíce včetně obou mezí | `mesice: 1..3 5 7..12` |
| Dvě částky se skupinami tisíců | `mzda.jan: 60 000; 90 000` |
| Dvanáct měsíčních částek | `mzda.jan: 6x60000 6x90000` |

Mezerami oddělujte jednoduché hodnoty. U textu s mezerami použijte uvozovky nebo středník.
**Čárka v seznamu odděluje položky.** Zápis `cena = 1,2` je jedna částka, `ceny = [1,2]` jsou dvě.
Při oddělení středníkem můžete v částkách zachovat desetinnou čárku, například `ceny: 100,50; 200,25`.
U jedné částky v seznamu pomůže desetinná tečka a podtržítko, třeba `ceny: 1_000.50`.

Rozsah `1..12` se rozbalí na čísla měsíců ve vzestupném pořadí. Zápis `6x60000` opakuje jednoduchou
hodnotu šestkrát. Obě zkratky fungují i v hranatých závorkách. Po rozbalení zkratek smí mít seznam
nejvýše 10 000 položek. [Dvě mzdy v Ateliéru](../examples/scenare/atelier.md) ukazují, jak mezi
opakované měsíce vložit objekt s podrobnostmi o nástupu nebo skončení pracovního poměru.

### Skupiny polí

Společnou část cesty můžete napsat jednou a zakončit ji dvojtečkou. Například pod hlavičkou firmy
v [propojeném plánu](#propojený-plán) lze společně zapsat Janův podíl a mzdy dvou lidí.

<!-- overit -->
```alenka
verze 1
rok 2026
osoba jan Jan
    prohlaseniU = atelier
osoba eva Eva
    prohlaseniU = atelier
firma atelier Ateliér
    ucast.jan:
        podilNaKapitalu = 30 %
        podilNaZisku = 40 %
    mzda:
        jan = 60 000 Kč
        eva = 35 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 2 000 000 Kč

varianta "Základ"
```

První skupina znamená `ucast.jan.podilNaKapitalu = 30 %` a `ucast.jan.podilNaZisku = 40 %`.
Tečky a skupiny můžete libovolně kombinovat. V jedné úrovni zarovnejte pole pod sebe. Každá skupina
potřebuje alespoň jeden odsazený příkaz. Ukončí ji návrat na úroveň hlavičky nebo konec bloku `alenka`.
Prázdné řádky a komentáře ji neukončí. Hlavičky subjektů, variant a roků mají dosavadní rozsah.

Uvnitř skupiny lze použít i `odeber` a `pouzij`. Vložená pole dostanou stejnou předponu.
U [evidence DPH](dph.md#pojmenované-doklady) tak lze zapsat doklad i jednotlivé platby
nebo převzít údaje z [místních souborů CSV](dph.md#doklady-z-csv).

### Seznamy objektů

Každý objekt začněte pomlčkou a prvním polem. Další pole zarovnejte s tímto prvním polem.
Uvnitř lze opět použít skupiny a seznamy. Takto jsou v [Ateliéru](../examples/scenare/rucne.md)
zapsané dvě akce pro klienty.

```alenka
dppo.polozky:
    - id = jaro
      duvod = reprezentace
      castka = 10 000 zdroj Jarní setkání
    - id = podzim
      duvod = reprezentace
      castka = 5 000 zdroj Podzimní setkání
```

Příkaz `ukaz` rozliší původ každého pole, třeba `dppo.polozky[1].castka` u druhé akce.
Stejný zápis ve variantě nahradí **celý seznam**, včetně všech zdrojů a odhadů. Jednotlivé řádky změníte
[výběrem](#změny-v-seznamu), u DPH také přes [pojmenované doklady](dph.md#pojmenované-doklady).
[Dvě výplaty po změně účasti](../examples/scenare/ucasti.md) ukazují seznamy s vnořenými podíly.

## Odhady a chybějící údaje

```alenka
verze 1
rok 2026
varianta "Čekám na banku"
    zamestnani = 600 000 zdroj Potvrzení zaměstnavatele potvrzeno 8.1.2027
    odpocty.urokyMesicu = 12
    odpocty.uroky = ? zdroj "Potvrzení banky"

varianta "Plán" z "Čekám na banku"
    odpocty.uroky = ~36 000 Kč zdroj "Splátkový kalendář"

varianta "Skutečnost" z "Plán"
    odpocty.uroky = 34 500 Kč zdroj "Potvrzení banky" potvrzeno 2027-01-12
```

- **Známou hodnotu** zadejte jako dosud. **Odhad** označte `~` před hodnotou. Počítá se s ním
  i při `--striktni`, v upozorněních ho najdete pod `vstup.odhad`. **Neznámá hodnota** `?` zastaví
  výpočet varianty, dokud ji nedoplníte nebo nenahradíte v odvozené variantě.
- Za hodnotu lze připojit `zdroj Krátký popis` a u známého údaje také `potvrzeno 15.2.2027` nebo `potvrzeno 2027-02-15`.
  Obě části jsou volitelné, v uvedeném pořadí. Komentář patří až za ně. Popis je jednořádkový text,
  program podle něj neotevírá soubory. Datum označuje den potvrzení údaje, může tedy být i z dalšího roku.
- Přiřazení nese i původ a stav své hodnoty. Dědí se společně. Nové přiřazení téhož pole v potomkovi
  je nahradí i při stejné částce. U objektu se údaje vztahují na jeho zadaná pole, u seznamu na jednom
  řádku nebo v závorkách na celek. U řádků s pomlčkami má každé přiřazení vlastní původ a stav.
- `otazky --json` vrací v `oddily` pro každou variantu nebo rok zvlášť seznam `chybi` a `odhady`.
  [Volby výkladu](#porovnání-výkladů) eviduje u ročních variant samostatně v `otevreneVyklady`.
  Zahrnuje i údaje ze sdílených podkladů. Do `odhady` patří hodnoty označené `~`. Zápis, který platí pro víc polí
  seznamu, uvádí jednou pod společnou cestou, například `prace.vztahy[].castka`.
  I při prázdném seznamu může výpočet stát na [odhadu parametrů roku](vstup/roky.md#rok-bez-vyhlášených-parametrů).
  V tom případě `over` upozorní na `rok.odhad`. Věcnou úplnost a platnost
  hodnot prověřte přes [`over` s účelem](#stačí-údaje-pro-moji-otázku).
- `ukaz --json` uvádí u přiřazení v `puvod` stav `znamy` nebo `odhad` a případné `zdroj` a `potvrzeno`.
  Samotný `preloz` předává Leanu čisté hodnoty bez těchto doplňků. [Snímek](podklady.md#snímek-výpočtu)
  si údaje o zdrojích a odhadech ponechá.

### Výběr ročních variant

Bez výběru se zpracuje celý dokument. Pokud v něm zůstal otazník, vypíšou se chybějící údaje.
U předchozího příkladu uloženého jako `plan.md` můžete pokračovat i během čekání na banku.

```bash
./alenka otazky plan.md --json
./alenka spocitej plan.md --pripravene --ucel dan --striktni
./alenka ukaz plan.md --varianta "Skutečnost"
./alenka porovnej plan.md --varianta "Skutečnost" --ucel dan --striktni
```

`--pripravene` přeskočí varianty s otazníkem. **Odhady zůstanou zahrnuté.** Při běžném výpočtu přeskočí
také varianty, ve kterých ještě čeká na potvrzení [zápočet v celých Kč](vstup/prijmy.md#porovnání-celých-korun).
Chcete-li porovnat možné částky už před potvrzením, použijte [`vyklady`](#porovnání-výkladů).
U derivátů `--pripravene` za vás výklad nezvolí. Pro jediný výsledek ho zadejte výslovně.

U `over` a `spocitej` najdete vynechané varianty v `kontrola.vynechane`. Zápis celého dokumentu
a vstupy vybraných variant stále musejí být platné. Pokud nevyhoví žádná varianta, příkaz selže.

`--varianta "Název"` vybere konkrétní variantu. Volbu lze opakovat. `porovnej` k ní přibere i přímý
základ, aby mohl vyčíslit rozdíl. Když základ obsahuje nevyřešený otazník, samotného potomka
lze spočítat pomocí `spocitej`. Při výběru bez základu obsahuje přeložený JSON přímo zděděné hodnoty.
`--pripravene` a `--varianta` se vzájemně vylučují. Řada let potřebuje souvislé roky a přenosy,
proto se v ní žádný rok nepřeskakuje.

## Sdílené podklady a odvozené varianty

[Domácnost](../examples/scenare/domacnost.md) vkládá [děti](../examples/scenare/spolecne/rodina.md)
a [hypotéku](../examples/scenare/spolecne/hypoteka.md) příkazem `pouzij "spolecne/hypoteka.md"`.
Podklad je další Markdown s bloky `alenka`. Po [verzi zápisu](#verze-zápisu) následují pole, případně vnořené
`pouzij`. V úvodu [propojeného plánu](#propojený-plán) může podklad deklarovat i subjekty.
Ve změnách proti základu lze vložit také `odeber`.
Rok, název varianty a volby výpočtu patří do hlavního souboru.

**Před první variantou** platí zadaná pole pro všechny samostatné varianty. **Uvnitř varianty** platí jen
v ní a v jejích potomcích. Rozporná zadání se neřeší pořadím souborů. Změnu společné hodnoty vyjádřete
odvozenou variantou. Při opravě společného souboru se změna projeví ve všech dokumentech, které ho používají.
Podklad platný jen pro jeden rok proto pojmenujte podle roku nebo ho uložte do příslušného adresáře.

Cesta je relativní vůči dokumentu, který ji uvádí. Příkaz `pouzij` přijímá místní soubory `.md`
uvnitř adresáře hlavního dokumentu nebo výslovně zvoleného kořene. Kontrola zahrnuje i symbolické odkazy.
Cyklus nebo víc než 32 úrovní vyvolá chybu. Pro sdílení mezi ročními složkami použijte
`pouzij "../spolecne/rodina.md"` a například následující příkaz.

```bash
./alenka ukaz ~/moje-dane/2026/varianty.md --koren ~/moje-dane
```

**Odvozená varianta** smí odkázat na dřívější variantu v témže dokumentu. Do JSON přecházejí změny
a jméno rodiče v poli `zaklad`. Vnořené objekty se doplní, seznam JSON se vymění celý.
U pojmenovaných dokladů DPH můžete změnit jediné pole. Do JSON se pak přeloží celý dotčený seznam.
Příkaz `odeber pojistne`
odstraní zděděný objekt a `odeber odpocty.dary` jen jedno pole. Překladač odmítne odstranění neexistujícího
pole. [Pravidla sloučení](vstup.md#varianta-ze-základu) i výpočet rozdílů obstarává Lean.
`ukaz` ukáže původ převzaté hodnoty, `porovnej` porovná každou změnu s jejím přímým základem. Ze změněného seznamu
vypíše změněná pole a řádky, které přibyly nebo zmizely. Řádky bez jména čísluje od nuly podle nového seznamu, odebraný
řádek podle původního. `porovnej --json` vrací oba seznamy celé. Hotové změny z několika variant spojí
[skládání variant](#skládání-variant).

## Změny proti základu

Zápis s `=` říká, **na kolik** se hodnota v odvozené variantě změní. Když víte **o kolik**, napište `+=` nebo `-=`.
Po opravě základu se pak posune i odvozená varianta.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta "Současný stav"
    osvc.zivnost = 1 500 000 Kč zdroj Evidence
    osvc.vydaje = pausal
    tok.prijato = 1 500 000 Kč
    tok.zaplaceno = ~400 000 Kč

varianta "Nová zakázka" z "Současný stav"
    osvc.zivnost, tok.prijato += 200 000 Kč zdroj Návrh smlouvy

varianta "Dražší provoz" z "Nová zakázka"
    tok.zaplaceno += 5 %
```

| Co měníte | Zápis | Jak se počítá |
| --- | --- | --- |
| Částku nebo jiné číslo | `osvc.zivnost -= 200 000 Kč`, `odpocty.urokyMesicu += 2` | Změna se přičte nebo odečte. |
| Částku, kurz, hodiny nebo výměru o podíl | `osvc.zivnost += 2,5 %` | Podíl se bere ze zděděné hodnoty. Výsledek se zaokrouhlí na přesnost pole, polovina nahoru. Pole v celých korunách tedy na koruny. |
| Sazbu nebo podíl v procentech | `dilna.ucast.jan.podilNaZisku += 10` | Číslo znamená procentní body, znak `%` k němu nepatří. |
| Datum | `dph.prodeje.servis.datum += 2 mesice` | Posune se o dny, měsíce nebo roky. Když cílový měsíc takový den nemá, použije se jeho poslední. |

- **Měnit lze jen zděděnou hodnotu**, tedy ve variantě a v roce s odkazem `z`. Když pole v základu není, program nulu
  nedoplní a požádá o zápis s `=`. Text, volbu, `ano` a `ne` zadávejte také celé. Co pole dovolí, ukáže
  [`katalog`](gramatika/v1.md#najděte-pole-podle-místa-v-dokumentu).
- Velikost změny pište bez znaménka. Výsledek musí vyhovět mezím pole, například příjmy nesmějí vyjít záporné.
- **Víc polí** oddělených čárkou dostane stejnou pravou stranu. Platí to i pro `=`, `:` a `odeber`. V jedné variantě
  změňte každé pole jednou. Na pořadí řádků nezáleží, vždy se vychází ze základu.
- Odhad i otazník se přenesou do výsledku, ať stojí v základu, nebo ve změně. Zdroj a potvrzení má základ i změna
  vlastní. Výsledek je potvrzený, jen když jsou potvrzené obě části.
- V [řadě let](#nezávislé-roky-a-řada-let) je základem předchozí rok. Pole, která se do dalšího roku nepřenášejí,
  zadejte znovu.
- V [průzkumu](#průzkum-celých-variant) napište seznam změn proti jeho základu, například
  `atelier.mzda.jan += [0, 10 000, 5 %]`.

`ukaz` vypíše u výsledné hodnoty řádek se změnou a za ním hodnotu a místo v základu.

```text
osvc.zivnost = 1 700 000  (plan.md:11:5, Návrh smlouvy, +200 000 Kč k 1 500 000 z plan.md:5:5, Evidence)
tok.zaplaceno = 420 000  (plan.md:14:5, odhad, +5 % k 400 000 z plan.md:8:5, odhad)
```

V `ukaz --json` má pole v `puvod` navíc objekt `zmena`. Obsahuje `zapis`, hodnotu v základu `pred`, u části seznamu
její `vyber`, u zaokrouhleného podílu `presne`, datum `potvrzeno` samotné změny a `puvod` základu. Do výpočtu, do
`preloz` i do snímku jdou výsledné hodnoty. V přeloženém JSON už tedy vazba na základ není.
[Rozhodnutí 0067](rozhodnuti/0067-2026-12-26-zmeny-proti-zakladu.md)

### Změny v seznamu

Kvůli jednomu měsíci nebo položce nemusíte zděděný seznam opisovat celý. Řádky vyberte podmínkou v hranatých závorkách,
položky přidejte pomocí `+:` a uberte pomocí `-:`.

<!-- overit -->
```alenka
verze 1
rok 2026
osoba eva Eva
    prohlaseniU = dilna
firma dilna Dílna
    mzda.eva = 40 000 Kč zdroj Smlouva
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč

varianta "Současný stav"

varianta "Vyšší mzda od července" z "Současný stav"
    dilna.mzda.eva[mesic = 7..12] += 5 000 Kč zdroj Dodatek
```

| Co měníte | Zápis |
| --- | --- |
| Mzdu od firmy v části roku | `dilna.mzda.eva[mesic = 7..12] += 5 000 Kč`, novou celou pomocí `= 45 000 Kč` |
| Pole jednoho řádku | `prace.vztahy[platce = 1, mesic = 5].castka += 2 000 Kč` |
| Stejné pole ve více řádcích | `prace.vztahy[platce = 1, mesic = 7..12].castka += 5 %`, ve všech `prace.vztahy[].castka += 5 %` |
| Více polí řádku | Hlavička `prace.vztahy[platce = 1, mesic = 5]:` a pod ní odsazená pole |
| Nové řádky | Hlavička `prace.vztahy +:` a pod ní celé řádky s pomlčkou |
| Zrušené řádky | `odeber prace.vztahy[platce = 1, mesic = 5]` |
| Položky seznamu hodnot | `osobni.mesiceZtpp +: 7..9`, `rodina.clenove -: petr` |

- **Výběr musí určit právě jeden řádek**, u více hodnot jeden pro každou z nich. Jinak program změnu odmítne a napíše,
  co v základu je nebo které pole doplnit. Čárka odděluje podmínky i další hodnoty, takže
  `[platce = 1, mesic = 4, 5]` vybere duben a květen. Vynechané pole řádku má výchozí hodnotu z katalogu.
- Všechny změny vycházejí ze seznamu v základu a každé místo smí změnit jen jedna. Nový řádek proto zapište celý,
  v téže variantě ho už výběrem neupravíte.
- Roční a pololetní mzda se výběrem rozepíše na měsíce. Nula znamená měsíc bez smlouvy, mzdu v něm zadejte pomocí `=`.
- V seznamu bez opakování, třeba v měsících, nepřidáte položku, která už v něm je. Ubrat jde jen položku, která v něm je
  právě jednou.
- Pojmenované doklady DPH a události výpisu měňte přes jejich jméno, například `dph.prodeje.servis.cena`.
- V průzkumu nabídněte celé hodnoty. Řádky ani položky v něm vybírat nejde.

Kde se změnila jen část, `ukaz` vypíše i výběr.

```text
dilna.mzda.eva = [40000,40000,40000,40000,40000,40000,45000,45000,45000,45000,45000,45000]  (plan.md:15:5, Dodatek, [mesic = 7..12] +5 000 Kč k 40 000 z plan.md:7:5, Smlouva)
```

### Skládání variant

Každou změnu zapište jako samostatnou variantu ze stejného základu. Jak vyjde rok, když nastanou všechny naráz, pak
zjistíte bez opisování.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta "Současný stav"
    osvc.zivnost = 1 200 000 Kč zdroj Evidence
    osvc.vydaje = pausal
    zamestnani = 480 000 Kč

varianta "Nová zakázka" z "Současný stav"
    osvc.zivnost += 200 000 Kč zdroj Návrh smlouvy

varianta "Přednášky" z "Současný stav"
    osvc.zivnost += 50 000 Kč

varianta "Vyšší mzda" z "Současný stav"
    zamestnani += 5 %

varianta "Vše najednou" z "Současný stav" + "Nová zakázka" + "Přednášky" + "Vyšší mzda"
```

Pod hlavičku složené varianty můžete zapsat další změny. Vycházejí už ze složeného výsledku.

| Dvě varianty se potkají na stejném místě | Výsledek |
| --- | --- |
| Obě ho posunou o pevnou částku, počet nebo dny | Posuny se sečtou. Mezím pole musí vyhovět až součet. |
| Obě zadají stejnou hodnotu, nebo ho obě odeberou | Platí jednou. Hodnota je jistá, jen když ji žádná z nich neodhaduje. |
| Obě přidají do seznamu nové řádky nebo položky | Přibudou všechny v pořadí variant, stejný měsíc jen jednou. Stejný řádek program odmítne. |
| Jedna změní všechny řádky pomocí `[]`, druhá některý odebere | Řádek zmizí, změna platí pro zbylé. |
| Cokoli jiného, třeba dva podíly, různé hodnoty nebo změna a odebrání | Program obě místa ohlásí. Výsledek určete vlastním řádkem s `=`, případně pomocí `odeber`. |

- **Za `+` se přidávají jen vlastní řádky varianty.** Co sama dědí, musí ve výsledku už být. Chybí-li tam některý její
  předek, program napíše, kterou variantu přidat před ni.
- První skládaná varianta může stát rovnou za `z`, tedy `z "Nová zakázka" + "Vyšší mzda"`. `porovnej` pak ukáže rozdíl
  proti ní.
- Skládat lze i složené varianty. Na pořadí za `+` nezáleží, řídí se jím jen pořadí přidaných řádků.
- V řadě let má rok jediný základ. Všechny kombinace najednou složí [průzkum](#průzkum-celých-variant).

`ukaz` projde zápisy všech variant až k základu.

```text
osvc.zivnost = 1 450 000  (plan.md:13:5, +50 000 Kč k 1 400 000 z plan.md:10:5, Návrh smlouvy, +200 000 Kč k 1 200 000 z plan.md:5:5, Evidence)
zamestnani = 504 000  (plan.md:16:5, +5 % k 480 000 z plan.md:7:5)
```

### Průzkum celých variant

Když dopředu nevíte, co z toho nastane, nemusíte skládat každou možnost zvlášť. `prozkoumej` spočítá všechny kombinace
a ukáže, na čem volba závisí. Průzkum zapište za varianty, ze kterých vybírá.

```alenka
prozkoumej "Co mě letos čeká" z "Výdajový paušál"
    kdyby "Nová zakázka", "Dražší materiál"
    volba "Skutečné výdaje" nebo "První pásmo" nebo "Druhé pásmo"
```

- **`kdyby`** uvádí okolnosti, které nastat můžou a nemusí. V tabulce tvoří řádky.
- **`volba`** uvádí možnosti, ze kterých si vyberete. V tabulce tvoří sloupce. První sloupec patří základu průzkumu,
  tedy tomu, když si nevyberete žádnou.
- Čárka odděluje samostatné otázky a jejich odpovědi se kombinují. Slovo `nebo` spojuje možnosti, které se vylučují.
  `kdyby` i `volba` můžete zapsat na víc řádků.

<!-- overit -->
```bash
./alenka spocitej examples/scenare/pruzkum.md --pruzkum "Co mě letos čeká"
```

<!-- vysledek: pruzkum -->
```text
Co mě letos čeká  ·  2026  ·  Kolik zbude  ·  v Kč
Základ  Výdajový paušál

Situace                Výdajový paušál  Skutečné výdaje  První pásmo  Druhé pásmo
─────────────────────────────────────────────────────────────────────────────────
nic z toho                     417 240          403 980    490 072 *    399 064
Dražší materiál                267 240          301 406    340 072 *    249 064
Nová zakázka                   588 856          528 360    588 856      599 064 *
obojí                          438 856          435 075    438 856      449 064 *
─────────────────────────────────────────────────────────────────────────────────
Nejvyšší možná ztráta           72 832           86 092     10 208       91 008

* nejlepší výsledek v dané situaci

Nejlepší volba závisí jen na tom, jestli nastane „Nová zakázka“. Pokud ano, vychází nejlépe „Druhé
pásmo“. Pokud ne, „První pásmo“.
Když se musíte rozhodnout předem, nejméně riskujete s volbou „První pásmo“. Proti nejlepší volbě v
dané situaci můžete ztratit nejvýš 10 208 Kč.

Kolik změna přidá      Sama          S ostatními
────────────────────────────────────────────────
Nová zakázka       +171 616  +98 784 až +200 000
Dražší materiál    −150 000  −150 000 až −93 285
Skutečné výdaje     −13 260   −60 496 až +34 166
První pásmo         +72 832         0 až +72 832
Druhé pásmo         −18 176   −18 176 až +10 208
```

„Nejvyšší možná ztráta“ říká, o kolik nejvýš přijdete, když volbu uděláte předem a nastane pro ni ta nejhorší situace.
Srovnává se vždy s volbou, která by v téže situaci vyšla nejlépe. Pravděpodobnost okolností program nezná a neodhaduje.

Druhá tabulka ukazuje, o kolik výsledek změní jednotlivá změna. Sloupec „Sama“ platí, když všechno ostatní zůstane podle
základu. „S ostatními“ je rozpětí přes kombinace, ve kterých se změnilo ještě něco dalšího. Nová zakázka tu v prvním
pásmu přidá méně než sama, protože s ní tržby přerostou jeho hranici.

- Za `kdyby` a `volba` patří dřívější varianty odvozené ze stejného základu. Jediná zapnutá varianta vyjde stejně jako
  bez průzkumu, několik naráz stejně jako [složená varianta](#skládání-variant).
- **Varianty, které si odporují, zastaví celý průzkum.** Program je ohlásí ještě před výpočtem. Pokud se vylučují,
  spojte je slovem `nebo`. Dvě změny téže částky zapište pomocí `+=` nebo `-=`, ty se sečtou.
- **Kombinace, kterou nejde spočítat, má v tabulce `nelze`** a pod tabulkou důvod, třeba když by obě změny dohromady
  daly víc než dvanáct měsíců činnosti. Ostatní se spočítají a při výběru nejlepší volby se tato kombinace přeskočí.
- Vychází-li jedna možnost z jiné, zkouší se jen společně s ní. Jinde má tabulka pomlčku.
- **Vedle variant nebo místo nich můžete zkoušet hodnoty polí**, například `osvc.zivnost = [1200000, 1400000]`. Pole
  musí v základu existovat a má vždy jednu z uvedených hodnot. Patří mezi volby, se `seskupitPodle = ["osvc.zivnost"]`
  mezi okolnosti. Volby složené z více polí stojí v řádcích a okolnosti ve sloupcích. Přehled změn porovná
  hodnoty s první z nich. Mění-li pole i některá z variant, použijte na obou místech pevné posuny.
- Porovnává se [účel výpočtu](#stačí-údaje-pro-moji-otázku). Místo volby v příkazu ho můžete zapsat přímo do průzkumu
  jako `cil = nejvyssiCistyPrijem` nebo `cil = nejnizsiDan`.
- Na jeden průzkum připadá nejvýše 1 024 kombinací. Je-li voleb víc než 40, vypíše terminál jen ty nejlepší. Při víc než
  40 situacích ukáže místo tabulky největší ztrátu každé volby. Celou tabulku přidá `--detail`.

Kombinaci, se kterou chcete dál pracovat, vložte do scénáře jako další variantu. Hotovou hlavičku najdete pod tabulkou,
[v JSON](vystup.md#průzkum-celých-variant) ji má každá kombinace. Příkaz `zprava --html` připraví
[stránku s přepínači](nastroje.md#zpráva-o-průzkumu). Volbu `--pruzkum` přijme i `over`, `porovnej`, `ukaz`, `preloz`
a `snimek vytvor`. V [propojeném plánu](#propojený-plán) doplňte do průzkumu `subjekt` a `cil`.

## Porovnání výkladů

U [zahraničního zápočtu](vstup/prijmy.md#porovnání-celých-korun) vynechte potvrzení ročního úhrnu z výpisu
nebo použijte přesné částky v ruční položce. `otazky --json` oddělí `otevreneVyklady` s možnostmi v celých
Kč od `chybi` s otazníky. V [příkladu se srážkou 1 000,40 Kč](../examples/scenare/zapocet.md) zkuste
porovnat daň i zápočet.

<!-- overit -->
```bash
./alenka otazky examples/scenare/zapocet.md --json
./alenka vyklady examples/scenare/zapocet.md --ucel dan --striktni --obe-korekce
```

Postupy se stejnými částkami dostanou společnou větev. `--obe-korekce` spustí každou větev s korekcemi
i bez nich. Fungují také `porovnej --vyklady`, `zprava --vyklady` a `snimek vytvor --vyklady`.
Pro `spocitej` nebo EPO potvrďte celé Kč. [Volbu směru neukládáme](rozhodnuti/0028-2026-12-20-zapocet.md).
S kontrakty ani se skupinami derivátů porovnání zápočtu nespojíte, ani při uložené volbě. Nejprve potvrďte celé Kč u
zápočtu.

U [jednotlivých kontraktů](kontrakty.md) začněte příkazem `kontrakty`. Poté spusťte `vyklady` nebo
`porovnej --vyklady`. Uvidíte použitelné možnosti pro doložená plnění. I v [řadě let](kontrakty.md#přelom-let)
můžete vynechat `volbaVykladu.kontrakty`. Pokud chybí uzavření, doložte
[otevřený zbytek](kontrakty.md#otevřené-pozice-a-dílčí-uzávěrky) na konci roku.

Když máte [dvě vymezené skupiny derivátů](vstup/ostatni.md#porovnání-dvou-skupin) a chcete zjistit,
zda na jejich seskupení záleží, spusťte nad [příkladem](../examples/scenare/vyklady.md) oba výpočty.

<!-- overit -->
```bash
./alenka vyklady examples/scenare/vyklady.md --ucel dan --striktni --obe-korekce
```

Bez `--obe-korekce` se použije režim ze scénáře. S přepínačem dostanete u dvou skupin pro každou variantu čtyři
výsledky a rozdíly vždy při změně jediné volby. Pro zprávu použijte `zprava --vyklady`, případně
`--html`. Stejné porovnání uchová [snímek](podklady.md#snímek-výpočtu) s přepínačem `--vyklady`.

Pro `vyklady` můžete pole `volbaVykladu.seskupeni` vynechat. V `otazky --json` se pak objeví
v `otevreneVyklady`. Pro jediný výsledek v `over`, `spocitej` nebo `porovnej` uložte výslovnou volbu.
Porovnání ji označí a spočítá i druhou možnost. Varianta odvozená pomocí `z` volbu dědí.
Pomocí `odeber volbaVykladu.seskupeni` nebo `odeber volbaVykladu` ji znovu otevřete.

Výslovný `?` u částky i u volby patří mezi `chybi`. S `--pripravene` se vynechá celá dotčená varianta
a porovnání uvede důvod. V kombinaci s `--striktni` takové porovnání selže. Pro záměrný výběr použijte
`--varianta`. Pro účel `tok` doložte skutečné pohyby peněz, samotné skupiny k tomu nestačí.

## Propojený plán

Dokument bez hlaviček subjektů má stále jednoho implicitního poplatníka. Jeho zaměstnání, živnost a nájem
se sejdou v jedné DPFO. Nad první variantu můžete přidat `osoba ja "Já"`. Vznikne propojený plán se stejnou
verzí zápisu a se [samostatným vstupem JSON](vstup.md#propojený-roční-vstup). Jediná osoba může nadále
používat krátké cesty ve variantách. Pro více subjektů si vyzkoušejte [plán rodičů](propojene-scenare.md).

```text
verze 1
rok 2026
osoba jan "Jan"
    zamestnani = 600 000 Kč
osoba eva "Eva"

varianta "Kratší úvazek"
    eva.zamestnani = 120 000 Kč
varianta "Delší úvazek" z "Kratší úvazek"
    eva.zamestnani = 144 000 Kč
```

1. Hlavičku tvoří druh `osoba`, `firma`, `domacnost`, `hypoteka`, `sverenskyFond` nebo `zahranicniSubjekt`,
   potom ID a popisek. ID začíná písmenem anglické abecedy, dál dovoluje i číslice a podtržítko. Rozlišuje velikost
   písmen a musí být jedinečné napříč druhy. Řídicí slova, kořenová pole DPFO a `rovnymDilem` jsou vyhrazená.
   Popisky se smějí opakovat. Ve vazbách používejte ID, třeba `prohlaseniU = "atelier"`, i pro pozdější deklaraci.
2. Společná pole pod hlavičkou náležejí tomuto subjektu až do další hlavičky nebo varianty.
   V úvodu lze vložit celý [seznam členů](../examples/scenare/spolecne/novakovi.md) s deklaracemi.
   Uvnitř subjektu či varianty vkládejte jen pole a další `pouzij`. Návrat obnoví předchozí kontext.
   Rok, `korekce`, varianty a průzkumy patří do hlavního souboru.
3. Varianta platí pro celý plán. Například samotné `zamestnani = 144000` by bylo nejednoznačné. Uveďte
   `eva.zamestnani = 144000`. Zděděné pole smaže `odeber eva.zamestnani`. Všechny samostatné varianty přebírají společné
   hodnoty. U `podilNaZisku`, `podilNaKapitalu`, `sazbaSmlouvy` a [koeficientů DPH](dph.md#krácený-a-poměrný-odpočet) lze celé procento psát i jako
   `30 %`. Ve vnořeném JSON pište jen číslo.
4. Za varianty můžete přidat `prozkoumej "Výplaty" z "Současný stav"`. Stejně jako v ročním scénáři kombinuje
   [celé varianty i hodnoty polí](#průzkum-celých-variant), hodnotou může být i
   [změna proti základu](#změny-proti-základu). Ve [dvou firmách](../examples/scenare/spolecnik.md) je
   `[60000, [60000, 90000], 90000, 120000]` nabídka čtyř voleb. Vnořená dvojice značí dvě pololetí. Navíc uveďte
   `subjekt`, tedy ID osoby či domácnosti, a `cil` s hodnotou `nejnizsiDan` nebo `nejvyssiCistyPrijem`. První cíl
   porovná daň (`danPoBonusu`), druhý hledá, kde zbude nejvíc (`tokPoOdvodech`). Různé roční mzdy uveďte
   v `seskupitPodle`, ať se daň porovnává při stejném příjmu. Volba `--ucel` změní, co tabulka porovnává a co
   kontrolujete. Když nejde určit, [kolik za celý rok zbude](vystup.md#nula-chybějící-údaj-a-pomlčka), můžete
   s `--ucel vyplaty` porovnat aspoň výplaty.
   U [výplat ze dvou firem](../tests/e2e/zadani/0020.md) Simona potvrdila, že nemá mzdu ani jiné příjmy. Zápis
   `simona.zamestnani = 0 Kč` umožní porovnat, kolik jí za rok zbude. Pokud výši mzdy neznáte, nulu nedoplňujte.
5. Pro [nejnižší výplatu z firem](propojene-scenare.md#změní-výklad-výběr-firmy) použijte
   `cil = nejnizsiVyplata`. Zadejte osobu, o kolik víc jí má zbýt, firmy a kandidáty podle názvu.
   Příkaz `vyklady` přijímá i `--pruzkum NÁZEV` a volitelně `--subjekt ID` jediného investora s výkladem.
   Každá větev vyhodnotí průzkum zvlášť. Výklad ani původní skupiny nemohou být měněnými poli.

Bez výběru se spočítají pojmenované varianty. `--pruzkum "Výplaty"`, `--varianta` a `--pripravene` jsou vzájemně
výlučné. Příkaz `porovnej` porovnává s přímým základem. `--subjekt ID` lze opakovat a použít s `--ucel`
i `--striktni`. Výběr omezuje přehled a kontrolu úplnosti. Zdrojová data ostatních subjektů zůstávají
ve výpočtu, JSON, zprávě i snímku. [Jak číst výsledky](vystup.md#výsledky-propojeného-plánu)

Z ročních plánů lze sestavit [propojenou řadu let](#propojená-řada-let), včetně odhadu budoucích parametrů.
[DPH](dph.md#evidence-v-propojeném-plánu) zadejte u jednotlivých plátců. Spolupráci podle § 13 přiřaďte
manželům v domácnosti. Odhady vstupů se značkou `~` zůstávají dostupné.
Pro [EPO](epo.md#jedna-osoba-z-propojeného-plánu) vyberte `--subjekt ID --varianta NÁZEV`.

## Nezávislé roky a řada let

Pokud chcete použít **stejné příjmy podle pravidel dvou období**, vytvořte dva samostatné dokumenty
s různým `rok`. Shodné vstupy můžete vložit z jednoho společného podkladu. Mezi dokumenty se nic nepřenáší.

Pro **pokračování podnikání** uveďte po verzi zápisu příkaz `roky`. Následují alespoň dva po sobě jdoucí roky,
pro každý jedna varianta jednoho poplatníka. [Úplný příklad s přenosem ztráty](../examples/scenare/roky.md)

<!-- overit -->
```alenka
verze 1
roky
rok 2025
    zamestnani = 600 000
    osvc.zivnost = 120 000
    osvc.vydaje = "skutecne"
    osvc.skutecneVydaje = 200 000
rok 2026 z 2025
    osvc.zivnost = 250 000
rok 2027
    zamestnani = 650 000
```

`rok 2026 z 2025` předá nástroji [years.py](../tools/years.py) jen `zmeny`. Zápis `rok 2027` bez základu
začne vlastní vstup znovu. **V obou případech řada dál přenáší použitelné ztráty a zálohy.**
Rodinné poměry a příjmy, které se mají mezi roky změnit, upravte výslovně. Některé hodnoty, například
zaplacené zálohy, se nedědí. Podrobnosti popisuje [výpočet přes více let](vstup/roky.md#výpočet-přes-více-let).

Volba `korekce` platí pro celou řadu a patří před první rok. Pole `lhutaPriznani`, `mesicPrehledu` a [odhad parametrů](vstup/roky.md#rok-bez-vyhlášených-parametrů)
patří pod příslušný rok. Odhad budoucích tržeb označte třeba `osvc.zivnost = ~1 200 000 Kč`. `odhad` použijte jen pro
nevyhlášené parametry modelu.

### Převzetí roční varianty

Vyzkoušejte si [výhled jednoho živnostníka](../examples/denik/README.md) nad [třemi roky](../examples/denik/vyhled.md).
Máte-li pro jednotlivé roky už hotové scénáře, vyberte z každého jednu variantu.
V následujícím výhledu je rok 2025 uzavřen ve snímku. Rok 2026 se řídí aktuálním plánem.

```alenka
verze 1
roky
rok 2025
    prevezmi "2025/uzavreno.json" variantu "Finální"
rok 2026
    prevezmi "2026/plan.md" variantu "Se zakázkou"
rok 2027 z 2026
    osvc.zivnost = ~1 450 000 Kč
```

- **Roční Markdown** se při každém překladu načte znovu, včetně společných podkladů.
  Název vybírá přesně jednu variantu, i když jiná zůstala rozpracovaná. Odvozená varianta
  převezme i údaje ze základu. Otazník v převzatých údajích blokuje výpočet řady.
- **Roční [snímek](podklady.md#snímek-výpočtu)** v souboru `.json` poskytne uložené rozbalené
  vstupy pojmenované varianty. Příkaz ověří otisk snímku. Původní soubory už nepotřebuje.
  Obyčejný vstupní JSON ani snímek celé řady se sem nehodí.
- **V obou případech se rok znovu spočítá dnešním modelem** včetně přenosů z dřívějších let řady.
  Původní výsledek najdete v samotném snímku. Rok a volba `korekce` musí odpovídat řadě.
  Případné parametry `odhad` se přebírají spolu s variantou.
- Pod `rok RRRR` použijte jedno `prevezmi`. K němu lze doplnit `mesicPrehledu` a `lhutaPriznani`.
  Změny samotného zadání patří do nové varianty v ročním souboru. Příkaz nelze kombinovat
  s `rok … z …` ve stejném roce. U jednoho implicitního poplatníka může navazující rok dědit.
- [Stejně jako u `pouzij`](#sdílené-podklady-a-odvozené-varianty) platí omezení kořene a relativní
  cesty. `prevezmi` patří do hlavního souboru řady. `ukaz` dohledá jednotlivá přiřazení, u snímku
  odkazuje přímo na soubor snímku. V `ukaz --json` i `roky --json` čtěte `roky[].prevzato`.

### Propojená řada let

V [holdingu přes tři roky](../examples/scenare/roky-holdingu.md) se Most přejmenuje. Podle ID `most` poznáme,
komu patří lednová platba i loňská daň. Změnou ID vznikne nový subjekt, i kdyby se jmenoval stejně.
Stejné ID nelze později přidělit jinému druhu subjektu.

V terminálu uvidíte pro každý subjekt tabulku s roky vedle sebe. Například v řádku **Přijato po srážkách**
má Hana 85 000 Kč až v roce 2026, kdy skutečně dostala peníze. Pomlčka označuje chybějící výsledek.
Pod tabulkami najdete **Přenosy k potvrzení** včetně splatností záloh. Všechny přenosy a jednotlivé platby
zobrazíte pomocí `--detail`.

```sh
./alenka roky examples/scenare/roky-holdingu.md
./alenka roky examples/scenare/roky-holdingu.md --detail
./alenka roky examples/scenare/roky-holdingu.md --subjekt dilna --ucel dppo --json
./alenka ukaz examples/scenare/roky-holdingu.md
```

V každém roce použijte `prevezmi` s názvem jedné varianty propojeného ročního plánu. Kombinovat lze Markdown
a [roční snímky](podklady.md#snímek-výpočtu). Všechny roky musejí mít označené subjekty. Při výběru
`--subjekt` se jeho ID musí vyskytovat v každém roce. Pojmenovanou variantu lze převzít i ze souboru
s průzkumy, snímek spuštěného průzkumu k tomu použít nelze.

Při samostatném spuštění má rok jen své vlastní vstupy. V řadě se k nim přidají [přenosy z předchozího roku](vstup/roky.md#přenosy-podle-id). Rozbalený
roční vstup po všech přenosech najdete v `roky[].vstup`. Použijte ho s
`model/.lake/build/bin/alenka-model propojene SOUBOR.json` pro samostatné přepočítání. Při [odhadu](vstup/roky.md#rok-bez-vyhlášených-parametrů) najdete
předpokládané parametry i u jednotlivých subjektů.

## Stačí údaje pro moji otázku?

Zápis může být správný i v situaci, kdy z výsledku nelze určit, kolik vám zbude.
Pro kontrolu zvolte účel. Stejnou volbu použijte i při porovnání a sestavení zprávy.
Tabulka platí pro samostatnou DPFO a její řadu let. [Propojený plán](vystup.md#výsledky-propojeného-plánu)
vybírá účel pro každé ID zvlášť. U samostatné evidence DPH nechte účel bez výběru.

| Volba | Co porovnáváme | Častý důvod omezení |
| --- | --- | --- |
| `--ucel dan` | Roční daň po bonusu | Jedna ze spolupracujících osob sama nereprezentuje celou domácnost. Daň mimo roční přiznání sledujte zvlášť. |
| `--ucel dan-celkem` | Daň po bonusu včetně daně z DPP a mezd mimo přiznání | Samotná roční daň může být nulová i při srážce z dohody. |
| `--ucel duchodove` nebo `--ucel zdravotni` | Vybrané pojistné OSVČ | Potřebujete měsíce pro vybrané pojistné. Změnu účasti na důchodovém pojištění uvede i `porovnej`. |
| `--ucel doplatek` | Doplatek nebo přeplatek DPFO | Chybějí skutečné zálohy nebo se daň vypořádá v paušálním režimu. Pojistné má vlastní vypořádání. |
| `--ucel odvody` | Daň a pojistná | U OSVČ chybí počet měsíců, u zaměstnance máte [jen roční mzdu](#když-znám-jen-roční-mzdu) nebo chybí podklady k minimu u DPP s účastí. |
| `--ucel tok` | Kolik zbude po ročních odvodech | Navíc potřebujete `tok.prijato` i `tok.zaplaceno`. |
| `--ucel auto` | Výchozí volba | Je-li aspoň u jedné varianty nebo roku zadaný objekt `tok`, použije se `tok` pro všechny. Jinak se použijí `odvody`, u porovnání celých Kč pro zápočet `dan`. |

Při [porovnání výkladů kontraktů přes více let](kontrakty.md#přelom-let) vybere `auto` vždy `dan`.

<!-- overit -->
```bash
./alenka over examples/scenare/domacnost.md --ucel dan --striktni --json
./alenka porovnej examples/scenare/domacnost.md --ucel dan
```

V tomto příkladu roční mzda stačí k porovnání daně. Pro výpočet odvodů zaměstnance chybí měsíční mzdy.
Při zadání nuly měsíců zdravotního minima model zdravotní pojistné OSVČ **spočítá**. Při vynechání
skupiny ho může zcela vynechat. V úspěšném paušálním režimu už obě pojistná vyplývají z pásma.

**V pořádku** potvrzuje zápis a rozsah údajů pro zvolený účel. Správnost podkladů a nároky posuďte zvlášť.
U výsledku můžete vidět několik označení zároveň. **Odhad** se týká vstupu nebo parametrů roku.
**Výklad** označuje použitou hypotézu, **předpoklad** podmínku výpočtu. **Neověřená korekce** znamená,
že pro dané období chybí ověření konkrétní úpravy podle formuláře. **Neúplné** upozorňuje na chybějící údaje.
**Mimo pořadí** zůstane i úplný výsledek, pokud jej nelze s ostatními srovnávat.
**Zdaněno běžně** říká, že varianta nesplnila podmínky [paušální daně](vstup/pausalni-rezim.md#paušální-režim).

- `over` přijme částečný výpočet a upozorní na omezení. S `--striktni` skončí kódem `1`, když některý
  výsledek pro daný účel chybí nebo je nesrovnatelný. Předpoklady odhadu a neověřené korekce vypíše
  i při úspěchu. Otazník `?` ve vybraných variantách vždy zastaví výpočet.
- `porovnej --detail` uvede změny polí. U nesrovnatelné dvojice nechá `porovnej --json` pole `rozdily` prázdné. `zprava`
  vyčlení dotčené varianty mimo pořadí. Při otázce na daň, doplatek nebo jedno pojistné se porovnává jen zvolená
  veličina.
- `spocitej` a `roky` v terminálovém souhrnu nahradí neúplné odvody a částku, která zbude, pomlčkou. Podrobný rozpis
  i JSON obsahují také dílčí součty modelu. Bez `--striktni` je před interpretací zkontrolujte. U `ukaz` a `preloz`
  můžete přísnou kontrolou podmínit výstup, formát překladu se nemění.
- V JSON pro `over`, `spocitej` a `roky` čtěte v objektu `kontrola` pole `ucel`, `uplne`, `srovnatelne`,
  `polozky` a `upozorneni`.
  Při automatické volbě v propojeném plánu najdete konkrétní účel v `kontrola.polozky[].ucel`.
  U `over` říká `ok`, že scénář lze zpracovat. Každé upozornění má stálé `id`, `druh`, `rok`, `nazev`,
  `pole` a `zprava`. Podle hodnoty `index` z upozornění vyhledejte položku `kontrola.polozky[index]`.
  Její `oddil` označuje vstupní variantu nebo rok. Obě čísla se počítají od nuly.
- U samostatné roční DPFO vrací `porovnej --json` seznam dvojic. Každá obsahuje vlastní `upozorneni`,
  změny vstupů v `zmeny` a rozdíly výsledků v `rozdily`. [Porovnání výkladů](vystup.md#jak-číst-porovnání-výkladů)
  má vlastní formát.

Kontrola posuzuje rozsah podle zadaných činností. Nedokáže odhalit zcela opomenutý příjem, ověřit splnění
podmínek, konzistenci prózy ani to, že dvě varianty zachycují tutéž situaci. [Hranice modelu](hranice-modelu.md)

### Co výpočet předpokládá

Vynechané pole většinou znamená nulu nebo ne. Některá pole ale o vás bez zadání něco říkají, třeba že nárok na dítě
trval celý rok. Výstup to oznámí jako **předpoklad**, pokud údaj patří k vaší otázce a může změnit výsledek.
Když předpoklad platí, zapište ho do scénáře a upozornění zmizí. Jinak údaj opravte.

| Co jste vynechali | Co výpočet předpokládá |
| --- | --- |
| `mesice` u dítěte, `mesiceManzela`, `mesiceStudia`, `mesiceInvalidity` nebo `mesiceZtpp` u uplatněné slevy | Podmínky byly splněné celý rok. |
| `urokyMesicu` nebo `urokyStareMesicu` u úroků z úvěru na bydlení | Úroky jste platili celý rok. |
| `obstaranoDne` u úvěru v propojeném plánu, když úroky přesáhnou nižší strop | Bydlení jste obstarali od roku 2021. |
| `mesicu` u paušálního režimu, `cinnost` nebo `mesice` v rozpisu záloh OSVČ | Podnikali jste celý rok. |
| `prohlaseni` u mzdy po měsících | Prohlášení poplatníka je podepsané. |
| `doplatekZdravotniho` u mzdy po měsících | Doplatek do zdravotního minima se neplatil. |
| `doklady` u ročního zúčtování | Zaměstnavatel dostal doklady do 15. února. |
| `zaklad` u zápočtu zahraniční daně, když máte příjem i v samostatném základu | Příjem patří do obecného základu. |
| `pocetDomacnosti` u školkovného od roku 2027 | Dítě žije v jediné domácnosti. |
| `urazovePojisteni` u firmy, která vyplácí mzdy | Náklad firmy toto pojistné nezahrnuje. |

Předpoklad nemění výsledek ani to, jestli lze varianty porovnat. Ostatní [výchozí hodnoty](vstup.md#výchozí-hodnoty)
výstup nevypisuje. Vlastní předpoklady uvádí i [srovnání OSVČ a s.r.o.](plany.md#osvč-nebo-sro) a
[daň z nemovitých věcí](nemovitosti.md#koeficienty).

### Když znám jen roční mzdu

Z ročního úhrnu `zamestnani` Alenka pojistné zaměstnance nespočítá, celkové odvody proto zůstanou neúplné. Přesto
zjistíte, o kolik se liší dvě varianty se stejnou mzdou.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/chybejici-faktury.md --ucel odvody --striktni
```

Rozdíl platí, pokud se mezi variantami nemění ani pojistné zaměstnance. Dvojice zůstane **nesrovnatelná**, když se v ní
liší některý z těchto údajů.

- **Mzda.** Kromě `zamestnani` i úhrn základů `pojistne.zakladyZeZamestnani`.
- **Měsíce zdravotního minima** v `pojistne.zdravotniMinimumMesicu`. Zaměstnanci s nízkou mzdou odpadne doplatek
  do minima, jakmile jako podnikatel platí zálohy aspoň z něj.
- **Měsíce s důchodem** v `pojistne.starobniDuchodMesicu`. Pracující důchodce může mít slevu i na pojistném ze mzdy.

V takovém případě zadejte [mzdu po měsících](vstup/prijmy.md#měsíční-rozpis-mzdy), u důchodce i se
[slevou na pojistném](vstup/prijmy.md#slevy-na-sociálním-pojistném). Roční mzda nestačí ani tam, kde se pracuje
s celými odvody. Týká se to propojeného plánu, příkazů `roky` a `vyklady`, tabulky průzkumu a s volbou `--striktni`
i příkazů `over`, `spocitej` a `zprava`.

## Příkazy

[Přehled příkazů a voleb](prikazy.md) ukazuje, co který příkaz vrátí, jaké má volby a které druhy scénářů přijme. Výběr podle otázky
usnadní [tahák](tahak.md#který-příkaz-potřebuji).

Pro [kontrolu instalace](rychly-start.md#kontrola-instalace) bez scénáře slouží `./alenka diagnostika`.
Volba `--json` vrátí výsledky kontrol a verzi modelu.
[Doplňování pro fish, zsh a Bash](rychly-start.md#doplňování-příkazů) zapnete příkazem `doplnovani`.

Nový scénář založí [`./alenka zaloz`](podklady.md#začněte-šablonou). Příkaz se na nic neptá,
pokud zadáte `--json` nebo přesměrujete vstup či výstup. Agentovi se hodí tyto příkazy.

| Příkaz | Co vrátí |
| --- | --- |
| `katalog --json` | [Všechny kontexty, skupiny polí, typy a sloupce CSV](gramatika/v1.md). |
| `katalog firma mzda.jan --json` | Definice jedné cesty včetně přípustných typů a podmínek. |
| `zaloz --seznam --json` | V `sablony` je pro každou situaci název `sablona`, popis a podporované počáteční `roky`. |
| `zaloz --sablona osvc --rok 2026 --json` | Náhled v poli `markdown` bez zápisu na disk. |
| `zaloz --sablona osvc --rok 2026 --vystup CESTA.md --json` | Potvrzení `ok`, `sablona`, `rok` a `soubor`. Cestu můžete zadat i bez `--vystup`. |

Příkaz `over` ověří zápis i vstup v modelu, ne však pravdivost zadaných předpokladů. Stejnou kontrolou projde i překlad
přes `preloz`. Příkaz `ukaz` připojí k rozbaleným vstupům soubor, řádek a sloupec přiřazení, u řady let také původ
přenesených částek.

Původní soubory zůstávají beze změny. Výsledky se vypisují na standardní výstup. Pro [uložení výsledku a pozdější
přepočet](podklady.md#snímek-výpočtu) slouží `snimek vytvor` a `snimek porovnej`. Nový soubor vytváří `zaloz` s
cestou a volba `--vystup` u `zprava`, `dukaz`, `snimek vytvor` a příkazů `epo`. Návratový kód `0` znamená úspěch,
`1` chybu při zpracování či zakládání scénáře a `2` chybné argumenty příkazu. U [`epo over`](epo.md#kontrola-xml)
a [`epo prepocitej`](epo.md#přepočet-bez-scénáře) znamená
`1` také výsledek s rozdílem nebo neúplným ověřením. Diagnostika jde na chybový výstup. S volbou `--json`
najdete zprávu v `chyby[].zprava`. Chyba při zakládání má druh `init` a chyba v argumentech příkazu druh `prikaz`.
Nepodporovaná nebo nesouhlasící verze má druh `verze`, chybný zápis hlavičky má druh `zapis`. Druh `soubor` patří
cestě, kterou nelze přečíst nebo do ní uložit výsledek, druh `sestaveni` chybějícímu výpočtu a druh `dukaz`
výsledku, který [jádro Leanu nepotvrdilo](vystup.md#důkaz-výpočtu). Tyto tři druhy neuvádějí místo ve scénáři.

S výjimkou `zprava` podporují příkazy nad dokumentem `--json`. U chyb ve scénáři najdete v seznamu `chyby`
údaje `druh`, `soubor`, `radek`, `sloupec` a `zprava`. Pokud lze určit cestu k údaji, najdete ji v `pole`.
U chyby modelu může vedle vnitřní cesty `$.varianty[0].broker.udalosti.duben.kurz` stát v `zadano`
také `investicniVypis.udalosti.duben.kurz`. Když údaj chybí, cesta ukazuje, které pole doplnit.
Číslo řádku pak může odkazovat na nejbližší zadaný údaj nebo na hlavičku varianty.

U seznamů a objektů zadaných přímo v JSON odkazuje původ na začátek přiřazení.
U pojmenovaných dokladů a [řádků s pomlčkami](#seznamy-objektů) odkazuje na jednotlivá pole,
v CSV na řádek a pořadí sloupce od jedničky.
`ukaz` zachycuje zadaná a převzatá pole před výpočtem, interní výchozí hodnoty modelu nemají zdrojový řádek.

Příkazy pracují i mimo adresář projektu, když uvedete cestu k `alenka`. Překlad a výpočet používají
standardní vstup modelu bez ukládání pomocného souboru. Vlastní dokumenty, přesměrované výstupy a zprávy
se skutečnými částkami držte mimo veřejný repozitář. Při uložení do repozitáře Alenky se v textovém
potvrzení zobrazí upozornění. Výstup JSON ani přesměrování přes shell takové upozornění nemají.

Chybová hlášení vynechávají poznámku `zdroj`, datum potvrzení a historii úpravy pole. Při předání chyby
zkontrolujte i názvy souborů a variant, cesty k polím a částky v upozorněních. Původ údaje dohledáte
příkazem `otazky` nebo `ukaz`.

Při překlepu v poli označí příkaz problematickou část cesty. Například u `osvc.zivnsot`
navrhne `zivnost`. V JSON obsahuje `chyby[].navrh` jen navržený název. Pomůže i u příkazu, volby,
šablony, varianty, průzkumu nebo ID subjektu. Pokud se stejně dobře hodí víc názvů, návrh chybí.
Opravu zkontrolujte ve zdrojovém souboru, který je uveden u chyby. Příkaz vstup neupravuje.

Když pomůže jiný příkaz, terminál ukáže, jak ho spustit. V JSON najdete v `dalsiPrikaz` jeho český název
bez cesty a argumentů. U otazníků dostanete `otazky`, u řady let místo ročního výpočtu `roky`
a u samostatné evidence `dph` nebo `nemovitosti`.
Po úspěšném `over --json` ukazuje `dalsiPrikaz` na výpočet pro daný druh vstupu. U ročních variant je to
`spocitej`, u řady `roky` a u evidence `dph` nebo `nemovitosti`. Nejdřív ověřte, že doporučení odpovídá vaší otázce.
Pro výpočet zachovejte stejný výběr a [podporované volby](prikazy.md).

## Výstup v terminálu

Příkaz `otazky` sdružuje zděděné otázky se stejným zdrojem. Nad skupinou uvádí všechny dotčené
varianty. V JSON zůstává každá varianta samostatná. Příkaz `over` v terminálu doplní účel kontroly
a navrhne příkaz k výpočtu se stejným výběrem.

U jednoho poplatníka ukáže `roky` pod ročními výsledky tabulku [přenosů](vstup/roky.md#výpočet-přes-více-let).
Šipka vede od roku původu k roku použití. **Ztráta na vstupu** je zůstatek před uplatněním v cílovém roce.
V [příkladu dílny](../examples/scenare/roky-historie.md) zbývá ze ztráty roku 2022 na začátku roku 2023
celých 80 000 Kč. Dílna uplatní 50 000 Kč a do roku 2024 přenese zbývajících 30 000 Kč.
U pojistného je před lomítkem základ z přehledu a za ním dosavadní záloha. Pomlčka znamená, že se údaj
nepřenesl. Jednotlivá pole i zdroje částek ukáže `--detail`.

V [propojené řadě let](#propojená-řada-let) má každý vybraný subjekt vlastní tabulku a každý rok vlastní sloupec.
V ročním propojeném plánu má každý vybraný subjekt vlastní sloupec. Příkaz `spocitej` ukáže výsledky,
`porovnej` jejich změny. Číslo ve sloupci **Proti** odkazuje na výchozí variantu daného řádku.
Pomlčka označuje nedostupný rozdíl. Rozpis převodů a ostatních veličin otevřete pomocí `--detail`.
U průzkumu uvidíte rovnou i přehled voleb.

V přehledu DPH má každé období vlastní řádek s částkami v Kč a lhůtou. U samostatné evidence najdete
pod tabulkou rozpis dokladů podle období. U nemovitostí čtěte dvojice čísla řádku a hodnoty zleva doprava.
Jednotky se na [výpočtovém listu](nemovitosti.md#listy-a-řádky-přiznání) řídí příslušným řádkem tiskopisu.

Tabulka se přizpůsobí šířce okna. Při zúžení zůstane v přehledu výsledek pro [vybraný účel](#stačí-údaje-pro-moji-otázku). Pokud se nevejde ani krátká
tabulka, nástroj vypíše každou položku na samostatné řádky. Modrá zvýrazní vybranou částku, zelená úspěch, žlutá odhady
a omezení, červená chyby. Význam zůstává čitelný i bez barev. Znaménko rozdílu udává směr změny.

<!-- overit -->
```bash
./alenka spocitej examples/scenare/osvc.md --detail
./alenka porovnej examples/denik/2026/plan.md --pripravene --ucel odvody --no-color
./alenka roky examples/scenare/roky-historie.md
./alenka roky examples/denik/vyhled.md --no-progress
./alenka over examples/scenare/osvc.md --plain
```

| Volba | Chování |
| --- | --- |
| `--detail` | U `spocitej` přidá řádky výpočtu, u `porovnej` změny polí a rozklad srovnatelných odvodů, u `roky` rozpis let a přenosů a u `snimek porovnej` jednotlivé změny snímku. U `vyklady` a `porovnej --vyklady` ukáže přiřazení částek a původ polí. |
| `--vety` | U `spocitej` a `vyklady` přidá do textu [věty k použitým pravidlům](vystup.md#věty-k-použitým-pravidlům). Doklad v JSON a zpráva je obsahují vždy. |
| `--no-color` | Ponechá tabulky bez barev a zvýraznění. Stejně funguje neprázdná proměnná prostředí `NO_COLOR`. |
| `--no-progress` | Vypne ukazatel průběhu i animaci. |
| `--plain` | Použije původní textový výpis bez přizpůsobení šířce, barev a průběhu. Stejně se chová terminál s `TERM=dumb`. |

Volby `--plain`, `--no-color` a `--no-progress` lze uvést před příkazem i za ním.
Na interaktivním chybovém výstupu se po 0,4 sekundy objeví aktuální krok. U let, dokladů
a hledání hranic uvidíte počet hotových položek. Po skončení nebo přerušení se řádek smaže.
Přerušení výpočtu klávesami Ctrl+C vrací kód `130`.

Při přesměrování do souboru nebo do jiného příkazu dostanete na standardním výstupu původní formát.
Nástroj posuzuje oba výstupy zvlášť. Například při ukládání `zprava` do souboru můžete dál sledovat
průběh v terminálu. Zpráva zůstane čistým Markdownem nebo HTML.
`--json`, `preloz` a `snimek vytvor` bez `--vystup` vypnou průběh i barvy a zachovají strojový výstup.

## Další výpočty

Jednoroční scénáře DPFO přijímají i [citlivost](nastroje.md#citlivost-varianty), [rezervy](nastroje.md#rezervy-do-zákonných-hranic), [zpětný výpočet](nastroje.md#zpětný-výpočet), [profil příjmů](nastroje.md#průběh-odvodů-přes-rozsah-příjmu), [platební kalendář](nastroje.md#platební-kalendář) a
`report.py`. Víceletý Markdown přijímá `years.py`. Příklady samostatných nástrojů používají výchozí kořen podkladů.
Potřebujete-li širší kořen, předejte jim výstup `preloz --koren …` uložený vedle soukromého dokumentu.

```bash
python3 -B tools/sensitivity.py examples/scenare/domacnost.md --varianta 1 --pole ostatni.cpPrijmy
python3 -B tools/years.py examples/scenare/roky.md --presun osvc.zivnost 10000 --z-roku 2026
```

Platí [omezení jednotlivých nástrojů](nastroje.md). Například odhad parametrů roku zpracují `spocitej`
a `roky`, zpráva s hranicemi ho nepodporuje. Příkazy `sro` a [`dppo`](dppo.md) používají vlastní JSON.

Pro [DPH](dph.md) zadejte rok ve společné hlavičce a do každé varianty vložte
evidenci v poli `dph` bez dalšího roku. Zkuste [ruční zápis](../examples/scenare/dph.md)
nebo [stejnou službu z CSV](../examples/scenare/dph-csv.md). Použijte přímo `./alenka dph`. Výběr pomocí
`--varianta` nebo `--pripravene` funguje stejně jako u DPFO. Příkaz nepřijímá `--ucel` ani `--striktni`.
S volbou `--formy` můžete doplnit [údaje pro srovnání OSVČ a s.r.o.](plany.md#osvč-nebo-sro).
Příjmy a výdaje se pak odvodí z dokladů.

<!-- overit -->
```bash
./alenka dph examples/scenare/dph.md --formy --json
```

Stejně funguje [evidence nemovitostí](nemovitosti.md) v poli `nemovitosti` s příkazem `./alenka nemovitosti`. Každá
z obou evidencí patří do vlastního scénáře.
