# Daň z bytu v roce 2026

Počítám daň za celý byt bez osvobození podle stavu k 1. lednu. Z prohlášení vlastníka a listu vlastnictví
zjistím plochu a podíl na pozemku. Oba koeficienty ověřím pro svůj byt a zvolený rok.

Šablona předpokládá, že byt už byl přiznaný a nic se nezměnilo. U nově koupeného bytu doplním
do skupiny `nemovitosti.jednotky.byt` řádek `zmena = nabyti`, při změně výměry `zmena = uprava`.
Po doplnění spustím příkaz `nemovitosti` a zkontroluji i údaj o podání přiznání.

```alenka
verze 1
rok 2026

varianta "Byt"
    nemovitosti.uzemi.obec:
        koeficientObce = ?
        mistniKoeficient = ?

    nemovitosti.jednotky.byt:
        uzemi = obec
        druh = byt
        podlahovaPlocha = ?           # v m², bez jednotky
        podilNaPozemku = ?            # ano, nebo ne
```
