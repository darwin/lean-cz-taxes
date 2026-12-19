# Simona a starší zisk Vlny a Nitky v roce 2026

Kolik mi po srážkách připadne z obou firem při současném rozhodnutí o výplatách?

V každé české společnosti mám přímý podíl. Druhou polovinu mají další společníci.
Nemám mzdu ani jiné příjmy. Sleduji jen svůj roční příjem z podílů, hospodaření firem zde neřeším.
U každé výplaty zadávám hrubou částku pro všechny společníky dohromady.

```dane
verze 1
rok 2026

osoba simona "Simona"

firma vlna "Vlna"
    ucast.simona.podilNaKapitalu = 50 %
    ucast.simona.podilNaZisku = 50 %
    starsiZisk = 120 000 Kč

firma nitka "Nitka"
    ucast.simona.podilNaKapitalu = 50 %
    ucast.simona.podilNaZisku = 50 %
    starsiZisk = 120 000 Kč

varianta "Bez výplat"
    vlna.vyplataZisku = 0 Kč
    nitka.vyplataZisku = 0 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Doplň průzkum. Vlna i Nitka mohou každá rozdělit celkem 0, 60 000 nebo 180 000 Kč. Porovnej všechny kombinace,
nepřípustné spočítej a vysvětli. Ukaž maximum pro Simonu a zda jsou některé platné možnosti pro ni stejně
výhodné.

První průzkum používá jen údaje o výplatách. V druhém do výpočtu přidávám i to, co jsem poprvé uvedla
jen v textu. Mzdu ani jiné příjmy nemám. Jak se liší výsledky obou průzkumů?

```dane
varianta "Potvrzená nulová mzda" z "Bez výplat"
    simona.zamestnani = 0 Kč zdroj "Potvrzení Simony"

prozkoumej "Jen výplaty" z "Bez výplat"
    subjekt = simona
    cil = nejvyssiCistyPrijem
    vlna.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč
    nitka.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč

prozkoumej "Výplaty obou firem" z "Potvrzená nulová mzda"
    subjekt = simona
    cil = nejvyssiCistyPrijem
    vlna.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč
    nitka.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč
```
