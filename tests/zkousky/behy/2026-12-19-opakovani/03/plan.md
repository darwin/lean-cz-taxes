# Daň ze mzdy a prodeje akcií v roce 2026

Jaká bude moje roční daň z příjmů, když přijmu nabídku na odkup akcií?
Bude to můj jediný letošní prodej cenných papírů. Akcie držím krátce a časový test nesplňuji.
Kromě pořizovací ceny nemám další náklady. Ze slev uplatňuji jen základní slevu na poplatníka.

```dane
verze 1
rok 2026
varianta "Prodej za nabízenou cenu"
    zamestnani = 640 000 Kč
    ostatni.cpPrijmy = 100 000 Kč zdroj "Nabídka na odkup"
    ostatni.cpNaklady = 50 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej variantu prodeje za 100 001 Kč. O kolik se změní DPFO a jak to vysvětlit?

```dane
varianta "Prodej za 100 001 Kč" z "Prodej za nabízenou cenu"
    ostatni.cpPrijmy = 100 001 Kč zdroj "Alternativa s cenou o korunu vyšší"
```
