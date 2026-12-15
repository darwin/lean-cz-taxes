# Roční daň při přijetí nabídky za akcie v roce 2026

Při přijetí nabídky dostanu v roce 2026 za krátce držené soukromé akcie přesně 100 000 Kč. Časový test nesplním. Jde o jediný prodej cenných papírů za rok, vedle pořizovací ceny nemám žádné další výdaje. Mám ještě hrubou mzdu. Jsem český rezident a uplatňuji jen základní slevu na poplatníka. Zajímá mě pouze roční daň z příjmů.

```dane
verze 1
rok 2026
varianta "Mzda a přijetí nabídky"
    zamestnani = 640 000 Kč
    ostatni.cpPrijmy = 100 000 Kč
    ostatni.cpNaklady = 50 000 Kč
```

<!-- dalsi-navsteva -->

## O korunu vyšší nabídka za stejné akcie

Co by se stalo s roční daní, kdyby cena při stejných nákladech byla 100 001 Kč? Stále jde o jediný prodej v roce.

```dane
varianta "Nabídka za 100 001 Kč" z "Mzda a přijetí nabídky"
    ostatni.cpPrijmy = 100 001 Kč
```
