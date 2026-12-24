# Důchodce na částečný úvazek

Od října pracuji v knihovně na 20 hodin týdně za 24 000 Kč měsíčně. Pobírám starobní důchod a je mi 66 let. Knihovna
může uplatnit slevu na pojistném za zaměstnance od 55 let, já slevu pracujícího důchodce. V prosinci mi navíc proplatila
dva dny zdravotního volna nad rámec zákona, které se počítají jen do limitu 138 hodin. V poslední variantě knihovna
oznámila ČSSZ svůj záměr až po splatnosti říjnového pojistného. Částky, hodiny i data jsou smyšlené.

```berne
verze 1
rok 2026
varianta "Bez slev"
    prace.osoba = 1
    prace.vztahy = [
      {"platce":1,"vztah":1,"mesic":10,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"hodiny":{"tydne":20,"odpracovano":88}},
      {"platce":1,"vztah":1,"mesic":11,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"hodiny":{"tydne":20,"odpracovano":84}},
      {"platce":1,"vztah":1,"mesic":12,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"hodiny":{"tydne":20,"odpracovano":84,"vykonPrace":92}}]

varianta "Sleva zaměstnavatele" z "Bez slev"
    prace.slevyPojistneho = [
      {"druh":"zaZamestnance","duvod":"vek55","platce":1,"vztah":1,"od":"2026-10-01","oznameno":"2026-10-05"}]

varianta "Obě slevy" z "Bez slev"
    prace.slevyPojistneho = [
      {"druh":"zaZamestnance","duvod":"vek55","platce":1,"vztah":1,"od":"2026-10-01","oznameno":"2026-10-05"},
      {"druh":"starobniDuchodce","platce":1,"od":"2026-10-01","zadost":"2026-10-05"}]

varianta "Pozdní oznámení" z "Bez slev"
    prace.slevyPojistneho = [
      {"druh":"zaZamestnance","duvod":"vek55","platce":1,"vztah":1,"od":"2026-10-01","oznameno":"2026-11-23"},
      {"druh":"starobniDuchodce","platce":1,"od":"2026-10-01","zadost":"2026-10-05"}]
```
