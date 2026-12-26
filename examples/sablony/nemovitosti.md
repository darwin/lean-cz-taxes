# Daň z bytu v roce 2026

Počítám daň za celý byt bez osvobození podle stavu k 1. lednu. Z prohlášení vlastníka a listu vlastnictví
zjistím plochu a podíl na pozemku. Oba koeficienty ověřím pro svůj byt a zvolený rok.
Po doplnění spustím příkaz `nemovitosti`.

```berne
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
