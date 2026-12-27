# Příklady zápisu scénářů ve verzi 1

[Gramatika](v1.ebnf) · [Pravidla a katalog](v1.md) · [Návod ke scénářům](../scenare.md)

Každý blok níže představuje samostatný soubor se smyšlenými údaji. Pozitivní příklady procházejí
příkazem `over`. U chybných příkladů ověřují testy také druh a důvod chyby.

## Živnost a změna jedné volby

Obě částky jsou známé. Výběr způsobu uplatnění výdajů necháme až na varianty.
Komentář za hodnotou končí na konci řádku, znak `#` v uvozovkách je součástí textu.

<!-- overit -->
```alenka
verze 1
rok 2026

osvc:
    zivnost = 1 200 000 zdroj "Evidence #1" potvrzeno 15.2.2027
    skutecneVydaje = 700_000 Kč  # doložené za celý rok

varianta Paušál
    osvc.vydaje = pausal
varianta Skutečné výdaje z Paušál
    osvc.vydaje = skutecne
```

**Chyba v modelu.** Podoba příkazu je správná. Při volbě `skutecne` chybí povinná částka.

<!-- chyba: model povinné při volbě skutecne -->
```alenka
verze 1
rok 2026
varianta Výdaje
    osvc.zivnost = 1 200 000
    osvc.vydaje = skutecne
```

## Číslo, příznak a seznam

Dvojtečka před hodnotami vytváří seznam. Desetinná čárka v samostatné částce zůstane součástí čísla.
Výdaj s `~` je odhad. Seznam `osobni.deti` obsahuje dva příznaky.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta "Příjem z práce"
    zamestnani = 600 000
    osobni.deti: ne ne
    ostatni.cpPrijmy = 120 000,50
    ostatni.cpNaklady = ~100 000 zdroj Odhad pořizovací ceny
```

**Chybějící údaj.** Označení `?` je platné. Při přípravě dokumentu ho najde `otazky`.
Výpočet této varianty přes `over` počká na doplnění hodnoty.

<!-- chyba: chybi Doplňte chybějící údaj -->
```alenka
verze 1
rok 2026
varianta Čekám na banku
    odpocty.uroky = ? zdroj Banka
```

## Rozdělení nároku mezi rodiče

Každému rodiči přiřadíme jiné měsíce. Pokud nárok za všechny měsíce uplatní jediný rodič, stačí
`uplatnuje = jan`. Zápis ve skupině má stejný význam jako cesta `deti.klara.uplatnuje.jan` v domácnosti.

<!-- overit -->
```alenka
verze 1
rok 2026
osoba jan Jan
    zamestnani = 600 000
osoba eva Eva
    zamestnani = 480 000
osoba klara Klárka
    pouzeEvidence = ano
domacnost rodina Rodina
    clenove: jan eva klara
    deti.klara:
        rodice: jan eva
        poradi = 1
        uplatnuje.jan: 1..6
        uplatnuje.eva: 7..12
varianta Dvě pololetí
```

**Chyba v modelu.** Bez výslovného výčtu měsíců se předpokládá celý rok. Tady chybí přiřazení
července až prosince. Pokud nárok trvá jen první pololetí, doplňte pod dítě `mesice: 1..6`.

<!-- chyba: model nepřiřazené měsíce nároku -->
```alenka
verze 1
rok 2026
osoba jan Jan
    zamestnani = 600 000
osoba klara Klárka
    pouzeEvidence = ano
domacnost rodina Rodina
    clenove: jan klara
    deti.klara:
        rodice: jan
        poradi = 1
        uplatnuje.jan: 1..6
varianta Jen pololetí
```

## Měsíce, mzdy a průzkum

Firma může vyplácet jinou mzdu v každém měsíci. U průzkumu vkládáme do seznamu možností dvě
pololetní částky jako jeden vnořený seznam. Druhá možnost představuje stejnou mzdu po celý rok.

<!-- overit -->
```alenka
verze 1
rok 2026

osoba jan Jan
    prohlaseniU.dilna: 1..12
firma dilna Dílna
    mzda.jan: 6x60000 6x90000
    starsiZisk = 0
    vyplataZisku = 0
    vysledekPredMzdou = 2 000 000

varianta Základ

prozkoumej Odměna z Základ
    dilna.mzda.jan: [60000 90000] 75000
    subjekt = jan
    cil = nejnizsiDan
```

**Chyba v zápisu.** Dvě pololetní mzdy lze zadat `mzda.jan: 60 000; 90 000` nebo `mzda.jan: 60000 90000`.
Při oddělování položek mezerami nelze použít další mezery uvnitř čísel.

<!-- chyba: zapis Nejasné mezery -->
```alenka
verze 1
rok 2026
osoba jan Jan
    prohlaseniU = dilna
firma dilna Dílna
    mzda.jan: 60 000 90 000
    starsiZisk = 0
    vyplataZisku = 0
varianta Základ
```

## Seznam objektů

U dohod je `platce` číselná značka. Druhá varianta nahradí obě dohody jedinou.
U údajů s vlastními zdroji ukáže `ukaz` například cestu `dpp[1].odmeny`.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Dvě dohody
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 3000 4000 zdroj Leden
          prohlaseni = ano
        - platce = 1
          mesic = 2
          odmeny: 7000 zdroj Únor
          prohlaseni = ano
varianta Jen leden z Dvě dohody
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 3000 4000 zdroj Leden
          prohlaseni = ano
```

**Chyba v modelu.** Podrobný rozpis `prace` potřebuje alespoň jeden pracovní vztah.
Samotné ID člověka ani prázdný seznam výplat nestačí.

<!-- chyba: model nesmí být prázdné -->
```alenka
verze 1
rok 2026
varianta Chybí výplata
    prace.osoba = 1
    prace.vztahy = []
```

## Průzkum celých variant

Za `kdyby` stojí okolnost, která může nastat, za `volba` možnosti, ze kterých vybíráte. Vylučující se možnosti spojuje
slovo `nebo`. [Podrobná pravidla](../scenare.md#průzkum-celých-variant)

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000
    osvc.vydaje = pausal
varianta Zakázka z Dnes
    osvc.zivnost += 200 000
varianta Výpadek z Dnes
    osvc.zivnost -= 300 000
varianta První pásmo z Dnes
    pausalniRezim.pasmo = 1

prozkoumej Výhled z Dnes
    kdyby Zakázka, Výpadek
    volba První pásmo
```

**Chyba v zápisu.** Obě varianty určují příjmy jinou částkou, naráz proto platit nemůžou. Spojte je `Zakázka nebo
Výpadek`, nebo změny zapište pomocí `+=` a `-=`.

<!-- chyba: zapis nelze v průzkumu spojit -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000
varianta Zakázka z Dnes
    osvc.zivnost = 1 400 000
varianta Výpadek z Dnes
    osvc.zivnost = 900 000
prozkoumej Výhled z Dnes
    kdyby Zakázka, Výpadek
```

## Pojmenovaný doklad

Pojmenovaný řádek DPH umožní přepsat pouze cenu. Pole `id` doplní překladač ze jména `servis`.

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Nabídka
    dph.platceOd = 1.1.2025
    dph.prodeje.servis:
        druh = sluzba
        datum = 15. 3. 2026
        cena = 12 100
        sDani = ano
        sazba = 21 %
        zarazeni = Servis počítače
        puvod = Objednávka A

varianta Sleva z Nabídka
    dph.prodeje.servis.cena = 10 890
```

**Chyba v zápisu.** Překladač ověří, že datum existuje. Přestupný den lze zadat například `29.2.2024`.

<!-- chyba: zapis platné datum -->
```alenka
verze 1
rok 2026
varianta Nákup
    dph.nakupy.dily.datum = 29.2.2026
```

## Změna proti základu

Varianta uvádí, o kolik se zděděná hodnota změní. Podíl se počítá z hodnoty v základu, datum se posouvá v kalendáři.
Pole oddělená čárkou dostanou stejnou změnu. [Podrobná pravidla](../scenare.md#změny-proti-základu)

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000 zdroj Evidence
    osvc.vydaje = pausal
    tok.prijato = 1 200 000
    tok.zaplaceno = 300 000

varianta Zakázka z Dnes
    osvc.zivnost, tok.prijato += 150 000 Kč zdroj Nabídka
    tok.zaplaceno += ~2,5 %

varianta Kratší zakázka z Zakázka
    osvc.zivnost, tok.prijato -= 40 000 Kč
```

**Chyba v modelu.** V základu pole chybí. Program nulu nedoplní, první hodnotu zadejte pomocí `=`.

<!-- chyba: model v základu toto pole není -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000
varianta Pronájem z Dnes
    najem.prijmy += 120 000
```

**Chyba v zápisu.** Směr změny určuje operátor. Snížení zapište `osvc.zivnost -= 150 000`.

<!-- chyba: zapis Směr změny určuje -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000
varianta Slabší rok z Dnes
    osvc.zivnost += -150 000
```

## Změna v seznamu

Hranaté závorky vyberou řádky zděděného seznamu, `+:` přidá nový. Mzda pro celý rok se výběrem rozdělí na měsíce.
[Podrobná pravidla](../scenare.md#změny-v-seznamu)

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Dvě dohody
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 7000 zdroj Leden
          prohlaseni = ano
        - platce = 1
          mesic = 2
          odmeny: 8000 zdroj Únor
          prohlaseni = ano

varianta Tři dohody z Dvě dohody
    dpp[mesic = 2].odmeny[] += 5 %
    dpp +:
        - platce = 1
          mesic = 3
          odmeny: 7500 zdroj Březen
          prohlaseni = ano

varianta Bez ledna z Tři dohody
    odeber dpp[mesic = 1]
```

**Chyba v modelu.** Podmínce vyhovují oba měsíce, takže není jasné, kterou odměnu změnit. Doplňte `mesic`. Pro změnu
všech řádků použijte `dpp[]`.

<!-- chyba: model odpovídá víc řádků, celkem 2. Doplňte do něj mesic. -->
```alenka
verze 1
rok 2026
varianta Dvě dohody
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 7000
          prohlaseni = ano
        - platce = 1
          mesic = 2
          odmeny: 8000
          prohlaseni = ano
varianta Vyšší odměna z Dvě dohody
    dpp[platce = 1].odmeny = [9000]
```

**Chyba v zápisu.** Řádek má víc polí, znaménko `-:` proto patří jen k seznamu hodnot. Řádek odstraníte pomocí
`odeber dpp[mesic = 1]`.

<!-- chyba: zapis Řádky odeberte výběrem -->
```alenka
verze 1
rok 2026
varianta Dohoda
    dpp = [{"platce": 1, "mesic": 1, "odmeny": [7000], "prohlaseni": true}]
varianta Bez dohody z Dohoda
    dpp -:
        - mesic = 1
```

## Skládání variant

Za `+` přibudou vlastní řádky dalších variant ze stejného základu. Pevné posuny téhož pole se sečtou.
[Podrobná pravidla](../scenare.md#skládání-variant)

<!-- overit -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000 zdroj Evidence
    osvc.vydaje = pausal
    zamestnani = 480 000

varianta Zakázka z Dnes
    osvc.zivnost += 150 000 Kč zdroj Nabídka

varianta "Školení + kurzy" z Dnes
    osvc.zivnost += ~40 000 Kč

varianta Vyšší mzda z Dnes
    zamestnani += 5 %

varianta Všechno z Dnes + Zakázka + "Školení + kurzy" + Vyšší mzda
    odpocty.dary = 10 000 Kč
```

**Chyba v zápisu.** Obě varianty určují jiné příjmy. Kolik jich bude dohromady, zapište pod hlavičku varianty `Obojí`,
například `osvc.zivnost = 1 450 000`.

<!-- chyba: zapis Varianty 'Zakázka' -->
```alenka
verze 1
rok 2026
varianta Dnes
    osvc.zivnost = 1 200 000
varianta Zakázka z Dnes
    osvc.zivnost = 1 350 000
varianta Školení z Dnes
    osvc.zivnost = 1 300 000
varianta Obojí z Dnes + Zakázka + Školení
```

## Navazující roky

Základ druhého roku je předchozí rok. [Vlastní vstup a přenosy](../scenare.md#nezávislé-roky-a-řada-let)
se vyhodnocují samostatně pro každý rok.

<!-- overit -->
```alenka
verze 1
roky
rok 2025
    zamestnani = 600 000
rok 2026 z 2025
    zamestnani = 720 000
```

**Nepodporovaná verze.** Číslo za `verze` určuje gramatiku celého souboru. Zdaňovací období patří za `rok`.

<!-- chyba: verze Nepodporovaná verze -->
```alenka
verze 999
rok 2026
varianta Základ
    zamestnani = 600 000
```

## Ukázky s více soubory

- [Rodina a Ateliér](../../examples/scenare/rucne.md) spojuje domácnost, mzdy a CSV s doklady DPH.
- [Úroky](../../examples/scenare/uroky.md) načtou společné osoby a porovnají několik možností.
- [Výhled](../../examples/denik/vyhled.md) použije `prevezmi` pro jednotlivé roky.
