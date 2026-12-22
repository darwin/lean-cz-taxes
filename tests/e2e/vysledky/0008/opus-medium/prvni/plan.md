# Kolik mi zbude z platu za rok 2026

Chci vědět, kolik mi ze mzdy zbude za celý rok po dani a pojistném zaměstnance.

Zadání podle sdělení z 22. 12. 2026:

- pracovní poměr u jediného zaměstnavatele, hrubá mzda 50 000 Kč v každém z dvanácti měsíců,
- podepsané prohlášení, bez doplatku zdravotního pojištění do minima,
- žádné další pohyby peněz.

Počítám s českou daňovou rezidencí, základní slevou na poplatníka a bez dalších příjmů, slev a odpočtů.

```berne
verze 1
rok 2026

varianta "Zaměstnání 2026"
    mzdyPoMesicich:
        - mesic = 1
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 2
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 3
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 4
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 5
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 6
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 7
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 8
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 9
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 10
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 11
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
        - mesic = 12
          hrubaMzda = 50 000
          prohlaseni = ano
          platce = 1
          doplatekZdravotniho = zadny
    tok.prijato = 600 000    # dvanáct hrubých mezd, odvody odečte výpočet
    tok.zaplaceno = 0        # žádné další pohyby peněz
```

## Výsledek z 22. 12. 2026

Za rok zbude **471 240 Kč**, tedy 39 270 Kč měsíčně.
Z hrubých 600 000 Kč odejde 59 160 Kč na dani, 42 600 Kč na sociálním
a 27 000 Kč na zdravotním pojištění zaměstnance.

Výpočet zopakuje příkaz `./berne spocitej plan.md --ucel tok --striktni`.

## Při příští návštěvě

- Porovnat prosincovou mzdu a roční úhrny s potvrzením zaměstnavatele.
- Doplnit případné odměny, nemoc, další příjmy, slevy nebo odpočty.
