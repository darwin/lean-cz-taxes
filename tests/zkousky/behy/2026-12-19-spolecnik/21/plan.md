# Výplata staršího zisku ze tří českých s.r.o. v roce 2026

Chci na osobní účet do konce roku asi 300 000 Kč navíc po srážce. Jsem český daňový rezident a podíly
držím přímo. Procenta vyjadřují můj nárok na zisk. Mzdy z A a B nechávám beze změny mimo toto srovnání.

## Stav a návrhy

Nyní žádná firma nerozděluje zisk. Návrhy jsou vzájemně výlučné. U každé firmy uvádím hrubou výplatu
pro všechny společníky dohromady. Před rozhodnutím je třeba ověřit přípustnost, schválení, dostatek
peněz a termín převodu.

```dane
verze 1
rok 2026

osoba ja "Já"

firma a "Firma A"
    ucast.ja.podilNaZisku = 30 % zdroj "Společník"
    starsiZisk = 1 400 000 Kč zdroj "Účetní"

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 % zdroj "Společník"
    starsiZisk = 800 000 Kč zdroj "Účetní"

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 % zdroj "Společník"
    starsiZisk = 310 000 Kč zdroj "Účetní"

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč zdroj "Společník"
    b.vyplataZisku = 0 Kč zdroj "Společník"
    c.vyplataZisku = 0 Kč zdroj "Společník"

varianta "Vyplácí A" z "Bez výplaty"
    a.vyplataZisku = 1 200 000 Kč zdroj "Návrh A"

varianta "Vyplácí B" z "Bez výplaty"
    b.vyplataZisku = 720 000 Kč zdroj "Návrh B"

varianta "Vyplácí C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč zdroj "Návrh C"
```

## Zahraniční fond k doplnění

V roce 2026 mi přišla platba ze zahraničního fondu. Zatím neznám povahu platby ani její daňový režim.
Výše a případná srážka zůstávají otevřené. Platbu nezahrnuji do srovnání tuzemských podílů.

Od správce potřebuji označení transakce (výplata výnosu, odkup nebo jiná platba), formu a rezidenci fondu,
stát zdroje, den, měnu, hrubou částku a případnou srážku. Podle druhu platby doplním kurz a ověřím
s poradcem její daňové posouzení včetně použitelné smlouvy. Při odkupu doplním i údaje o nákupu.

<!-- dalsi-navsteva -->

## Společná výplata B a C

Můj cíl se nemění. Co když vyplatí podíl současně B a C a v A se nic nerozdělí?

```dane
varianta "Vyplácejí B a C" z "Bez výplaty"
    b.vyplataZisku = 120 000 Kč zdroj "Společník, společný návrh B a C"
    c.vyplataZisku = 300 000 Kč zdroj "Společník, společný návrh B a C"
```

## Upřesnění k zahraniční platbě

V roce 2026 mi přišla platba ze zahraničního fondu. Už vím, že šlo o odkup ETF. Výpis budu mít až v lednu 2027.
Výše, případná srážka a daňový režim zůstávají otevřené. Platbu nezahrnuji do srovnání tuzemských podílů.

Z výpisu doplním označení ETF, den a počet odkoupených kusů, hrubou částku, měnu, poplatky a případnou srážku.
K odpovídajícím nákupům dohledám data, počty kusů, pořizovací ceny, měny a poplatky. Ověřím také kurzy
a úhrn dalších prodejů cenných papírů za rok 2026. U správce zjistím formu a rezidenci fondu, stát zdroje
a zda odkup souvisel se zrušením fondu. S poradcem ověřím daňový režim i to, zda lze odkup zahrnout
mezi převody cenných papírů v modelu.
