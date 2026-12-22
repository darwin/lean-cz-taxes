# Ze které firmy si poslat asi 300 tisíc

Rok 2026, český daňový rezident, přímé podíly ve třech českých s.r.o. Porovnáváme jen výplatu
staršího zisku. Cíl je asi 300 000 Kč na účtu navíc.

## Závěr

| Možnost | Čistě na účet | Proti cíli | Ostatní společníci hrubě | Zbylý starší zisk ve firmě |
| --- | ---: | ---: | ---: | ---: |
| A rozdělí 1 200 000 Kč | 306 000 Kč | +6 000 Kč | 840 000 Kč | 200 000 Kč |
| B rozdělí 720 000 Kč | 306 000 Kč | +6 000 Kč | 360 000 Kč | 80 000 Kč |
| C rozdělí 300 000 Kč | 255 000 Kč | -45 000 Kč | 0 Kč | 10 000 Kč |

Cíl splní A i B stejně. Mezi nimi zatím není vybráno. C samo nestačí ani při rozdělení celých
310 000 Kč, čistého by přišlo 263 500 Kč. Částky počítají s 15% srážkovou daní z podílů.

## Co výsledek nezahrnuje

- **Platba ze zahraničního fondu.** Přišla na účet, ale není známo, o jaký příjem jde ani kolik to bylo.
  Ve výpočtu proto chybí a nejde o nulu. Prázdný výstup příkazu `otazky` neznamená, že je vyřešená.
- **Mzdy v A a B.** Zůstávají beze změny. Celoroční příjem ani roční daň se tu nepočítají.
- **Hotovost a přípustnost výplaty.** Dostupný zisk uvedla účetní, peníze na účtech firem
  a splnění zákonných podmínek výplaty ověřené nejsou.

## Příště doplnit

1. K platbě z fondu: přesný název fondu nebo investice, kdo ji drží, datum, částka a měna, zda jde
   o výplatu výnosu, prodej či odkup, nebo vrácení vkladu, stát zdroje a daň sražená v zahraničí.
   U prodeje také datum a cena nákupu. Najdete to v potvrzení o platbě nebo ročním výpisu od správce či brokera.
2. Vybraná firma a důvod, například rezerva ve firmě nebo postoj ostatních společníků.
3. Datum rozhodnutí a skutečné výplaty, pokud k ní dojde.

## Podklady a možnosti

Starší zisk dostupný k rozdělení je podle účetní. Částky výplat jsou hrubé a celkem pro všechny
společníky dané firmy. Jde o zvažované možnosti, zatím se nikde nic nerozděluje.

```berne
verze 1
rok 2026

osoba ja "Já"
firma a "Firma A"
    ucast.ja.podilNaZisku = 30 %
    starsiZisk = 1 400 000 Kč zdroj "Účetní"
firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    starsiZisk = 800 000 Kč zdroj "Účetní"
firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    starsiZisk = 310 000 Kč zdroj "Účetní"

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Výplata z A" z "Bez výplaty"
    a.vyplataZisku = 1 200 000 Kč

varianta "Výplata z B" z "Bez výplaty"
    b.vyplataZisku = 720 000 Kč

varianta "Výplata z C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč
```
