# Prodej cenných papírů při zaměstnání

V roce 2026 mám hrubou mzdu 600 tisíc. Zajímá mě rozdíl v roční dani.
Jde o jediný prodej za rok, podmínku délky držby nesplňuji.
Podklady k dětem a k úrokům platí pro obě ceny.

```berne
verze 1
rok 2026
pouzij "spolecne/rodina.md"
pouzij "spolecne/hypoteka.md"

varianta "Prodej za 100 000"
    zamestnani = 600 000
    ostatni.cpPrijmy = 100 000
    ostatni.cpNaklady = 50 000
```

## Může jediná koruna změnit výsledek?

```berne
varianta "O korunu víc" z "Prodej za 100 000"
    ostatni.cpPrijmy = 100 001
```
