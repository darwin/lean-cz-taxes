# Mzdy a výplata zisku z Papíru a Tisku v roce 2026

Radek („já“) je společníkem dvou běžných českých s.r.o. a v obou má celoročně
běžnou mzdu. Kromě toho nemá žádné jiné příjmy, slevy ani odpočty. Počítá se
jen se základní slevou na poplatníka a s českou rezidencí.

- Papír: podíl na zisku i kapitálu 25 %, mzda 60 000 Kč hrubého měsíčně s prohlášením.
  Ze staršího zisku 800 000 Kč rozdělí všem společníkům celkem 400 000 Kč.
- Tisk: podíl na zisku i kapitálu 40 %, mzda 32 000 Kč hrubého měsíčně bez prohlášení.
  Ze staršího zisku 600 000 Kč nerozdělí nic.
- Obě firmy mají výsledek před náklady na Radkovy mzdy 2 200 000 Kč, bez dalších úprav.

Zdroj: údaje od uživatele z 20. 12. 2026. Roční pohled, termíny převodů se neřeší.

```dane
verze 1
rok 2026

osoba ja "Radek"
    prohlaseniU = papir
firma papir "Papír"
    mzda.ja = 60000 Kč
    ucast.ja.podilNaZisku = 25 %
    ucast.ja.podilNaKapitalu = 25 %
    vysledekPredMzdou = 2200000 Kč
    starsiZisk = 800000 Kč
firma tisk "Tisk"
    mzda.ja = 32000 Kč
    ucast.ja.podilNaZisku = 40 %
    ucast.ja.podilNaKapitalu = 40 %
    vysledekPredMzdou = 2200000 Kč
    starsiZisk = 600000 Kč

varianta "Rozhodnutí 2026"
    papir.vyplataZisku = 400000 Kč
    tisk.vyplataZisku = 0 Kč
```
