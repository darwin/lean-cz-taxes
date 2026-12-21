# Poměr, dohody a vedlejší živnost

V lednu si k běžné mzdě přivydělám 12 000 Kč na dvou DPP. Celý rok podnikám
a v lednu mám výjimku ze zdravotního minima OSVČ. Částky i čísla jsou smyšlené.

```berne
verze 1
rok 2026
varianta "Stejný plátce"
    prace.osoba = 1
    prace.vztahy = [{"platce":1,"vztah":1,"mesic":1,"druh":"pomer","sjednano":30000,"castka":30000,"prohlaseni":true,"slevy":true},{"platce":2,"vztah":1,"mesic":1,"druh":"dpp","castka":6000,"prohlaseni":false},{"platce":2,"vztah":2,"mesic":1,"druh":"dpp","castka":6000,"prohlaseni":false}]
    osvc.zivnost = 300 000 Kč
    pojistne.duchodoveVedlejsiMesicu = 1
    pojistne.duchodoveHlavniMesicu = 11
    pojistne.zdravotniZalohy.zahajeni = true
    tok.prijato = 342 000 Kč
    tok.zaplaceno = 0 Kč

varianta "Dva plátci" z "Stejný plátce"
    prace.vztahy = [{"platce":1,"vztah":1,"mesic":1,"druh":"pomer","sjednano":30000,"castka":30000,"prohlaseni":true,"slevy":true},{"platce":2,"vztah":1,"mesic":1,"druh":"dpp","castka":6000,"prohlaseni":false},{"platce":3,"vztah":2,"mesic":1,"druh":"dpp","castka":6000,"prohlaseni":false}]
```
