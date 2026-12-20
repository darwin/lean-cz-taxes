# Prodej akcií v roce 2026

Dostal jsem nabídku 100 000 Kč za akcie a chci znát roční DPFO za rok 2026.
Je to jediný letošní prodej cenných papírů. Akcie držím krátce, časový test
nesplním. Nákup stál 50 000 Kč, jiné výdaje k prodeji nemám. Mám roční hrubou
mzdu 640 000 Kč a uplatňuji jen základní slevu na poplatníka.

Zajímá mě jen roční daň, zálohy sražené zaměstnavatelem ani doplatek proto
neřeším.

```dane
verze 1
rok 2026
varianta "Prodej za nabídku"
    zamestnani = 640 000                 # roční hrubá mzda
    ostatni.cpPrijmy = 100 000           # nabídnutá cena akcií
    ostatni.cpNaklady = 50 000           # pořizovací cena
```

Pro srovnání: kupec by nabídl o korunu víc, tedy 100 001 Kč.

```dane
varianta "Prodej za 100 001 Kč" z "Prodej za nabídku"
    ostatni.cpPrijmy = 100 001           # nabídka o 1 Kč vyšší
```
