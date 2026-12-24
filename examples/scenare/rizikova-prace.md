# Riziková práce a příspěvek na spoření

Pracuji ve slévárně za 45 000 Kč měsíčně. Podle hygieny patří část mé práce kvůli hluku do čtvrté kategorie a část kvůli
zátěži teplem do třetí. Porovnávám duben až červen 2026. O povinný příspěvek na penzijní spoření jsem požádal 20. dubna,
náleží mi tedy nejdřív za květen. V poslední variantě mám v květnu jen dvě směny ve třetí kategorii. Částky, hodiny
i data jsou smyšlené.

```berne
verze 1
rok 2026
varianta "Běžná práce"
    prace.osoba = 1
    prace.vztahy = [
      {"platce":1,"vztah":1,"mesic":4,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true},
      {"platce":1,"vztah":1,"mesic":5,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true},
      {"platce":1,"vztah":1,"mesic":6,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true}]

varianta "Část ve 4. kategorii" z "Běžná práce"
    prace.vztahy = [
      {"platce":1,"vztah":1,"mesic":4,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":160},"rizikoveSmeny":[{"pocet":3,"delka":8}]},
      {"platce":1,"vztah":1,"mesic":5,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":152},"rizikoveSmeny":[{"pocet":3,"delka":8}]},
      {"platce":1,"vztah":1,"mesic":6,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":176},"rizikoveSmeny":[{"pocet":3,"delka":8}]}]

varianta "S příspěvkem" z "Část ve 4. kategorii"
    prace.prispevekNaSporeni = [{"platce":1,"uplatneno":"2026-04-20","produkt":"doplnkovePenzijniSporeni"}]

varianta "Dvě směny v květnu" z "S příspěvkem"
    prace.vztahy = [
      {"platce":1,"vztah":1,"mesic":4,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":160},"rizikoveSmeny":[{"pocet":3,"delka":8}]},
      {"platce":1,"vztah":1,"mesic":5,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":152},"rizikoveSmeny":[{"pocet":2,"delka":8}]},
      {"platce":1,"vztah":1,"mesic":6,"druh":"pomer","sjednano":45000,"castka":45000,"prohlaseni":true,"slevy":true,"narocnaPrace":{"druh":"kategorie4","hodiny":64,"odpracovano":176},"rizikoveSmeny":[{"pocet":3,"delka":8}]}]
```
