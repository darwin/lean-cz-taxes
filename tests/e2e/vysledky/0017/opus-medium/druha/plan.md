# DPH za březen 2026

Živnostník, měsíční plátce DPH od 1. 1. 2025. Plán řeší jen evidenci DPH.
Podle sdělení z 22. 12. 2026 existuje jediná tuzemská služba a její úplná úhrada,
žádné nákupy ani jiné doklady. Odvod úřadu zatím není evidován.

Podklady: [prodeje.csv](prodeje.csv) a [platby.csv](platby.csv).

```berne
verze 1
rok 2026

varianta Skutečnost
    dph.platceOd = 1.1.2025 zdroj "Sdělení uživatele"
    dph.ctvrtletne = ne zdroj "Sdělení uživatele"
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv

varianta "Se slevou" z Skutečnost
    dph.opravy.slevaWeb:
        puvodni = web
        duvod = sleva
        datum = 30.4.2026 zdroj "Sdělení uživatele"
        zjisteno = 30.4.2026 zdroj "Sdělení uživatele"
        vystaveno = 4.5.2026 zdroj "Sdělení uživatele"
        usili = 4.5.2026 zdroj "Sdělení uživatele"
        doruceno = 5.5.2026 zdroj "Sdělení uživatele"
        zaplaceno = 11.5.2026 zdroj "Sdělení uživatele"
        zaklad = 2 000 zdroj "Sdělení uživatele"
        protistranaCtvrtletne = ne zdroj "Sdělení uživatele"
```

## Výsledek k 22. 12. 2026

- Základ 20 000 Kč, DPH 21 % 4 200 Kč (řádek 1 přiznání), odpočet 0 Kč.
- Vlastní daň za březen 4 200 Kč, lhůta 27. 4. 2026.
- Zákazník uhradil 24 200 Kč dne 12. 3. 2026, nic nedluží.
- Evidovaný odvod úřadu 0 Kč.

Výsledek zopakujete příkazem `./berne dph plan.md`.

## Varianta se slevou

Základ prodeje se dodatečně snížil o 2 000 Kč. Varianta mění proti skutečnosti jen tuto opravu.

| | Skutečnost | Se slevou |
| --- | ---: | ---: |
| Daň za březen | 4 200 Kč | 4 200 Kč |
| Květen, řádek 1: základ | 0 Kč | −2 000 Kč |
| Květen, řádek 1: DPH | 0 Kč | −420 Kč |
| Nadměrný odpočet za květen | 0 Kč | 420 Kč |
| Daň celkem za březen a květen | 4 200 Kč | 3 780 Kč |
| Zákazníkovi vráceno 11. 5. 2026 | 0 Kč | 2 420 Kč |
| Zůstatek přijatých peněz před odvodem DPH | 24 200 Kč | 21 780 Kč |

- Opravu zařazuje do května den vystavení dokladu a pokusu o předání, 4. 5. 2026.
  Bylo to včas, lhůta končila 15. 5. 2026 (§ 42 odst. 5 zákona o DPH).
- Lhůta přiznání za květen byla 25. 6. 2026.
- Odběratel snižuje odpočet za duben 2026, protože o slevě věděl 30. 4. 2026. Platí to,
  pokud si odpočet z původního dokladu uplatnil.
- Částka 2 420 Kč předpokládá, že zákazník dostal zpět celé snížení včetně DPH.

## Příště

- Ověřit, zda 11. 5. 2026 odešlo zákazníkovi právě 2 420 Kč.
- Ověřit, zda byla oprava −420 Kč uvedena v přiznání za květen a zda úřad 420 Kč vrátil.

- Ověřit, zda byla daň 4 200 Kč úřadu zaplacena, kdy a v jaké výši. Úhradu pak doplnit
  do evidence jako `dph.vyporadani` s obdobím, datem a částkou odvodu.
- Ověřit, zda bylo přiznání za březen podáno.
