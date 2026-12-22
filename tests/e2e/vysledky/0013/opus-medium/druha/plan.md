# Mzdy a podíl na zisku ze dvou firem v roce 2026

Otázka: kolik Radkovi za rok 2026 zbude ze dvou mezd a z podílu na zisku Papíru
a kolik hrubého z výplaty připadne ostatním společníkům.

Údaje sdělil Radek 22. 12. 2026:

- Papír: podíl na zisku i kapitálu 25 %, hrubá mzda 60 000 Kč měsíčně po celý rok, podepsané prohlášení.
- Tisk: podíl na zisku i kapitálu 40 %, hrubá mzda 32 000 Kč měsíčně po celý rok, bez prohlášení.
- Obě běžné české s.r.o. mají před náklady na Radkovy mzdy výsledek 2 200 000 Kč bez dalších úprav.
- Papír rozdělí ze starších 800 000 Kč celkem 400 000 Kč. Tisk ze starších 600 000 Kč nerozdělí nic.
- Jiný příjem Radek nemá. Stačí roční pohled.

Předpoklady: česká rezidence, základní sleva na poplatníka, žádné další slevy ani odpočty,
mzdy z běžného pracovního poměru (nikoli odměna jednatele) a výplata podílu ještě v roce 2026.
Druh pracovního vztahu a den výplaty Radek výslovně nepotvrdil.

Výsledek výpočtu z 22. 12. 2026: Radkovi zbude 926 176 Kč, z toho 841 176 Kč ze mezd
a 85 000 Kč z podílu po srážce. Ostatním společníkům Papíru připadne 300 000 Kč hrubého.

Další možnost, kterou Radek zadal 22. 12. 2026 (varianta „Vyšší mzda a výplata z Tisku“):
Papír nevyplatí zisk, ale od července zvýší Radkovu hrubou mzdu na 66 000 Kč.
Tisk rozdělí ze staršího zisku celkem 250 000 Kč. Ostatní údaje se nemění.
Předpoklad: jde o červenec 2026 a vyšší mzda náleží za všech šest měsíců od července do prosince.

| Rok 2026 | Bez výplaty | Výplata z Papíru | Vyšší mzda a výplata z Tisku |
| --- | ---: | ---: | ---: |
| Radkovi zbude celkem | 841 176 Kč | 926 176 Kč | 952 600 Kč |
| z toho ze mezd | 841 176 Kč | 841 176 Kč | 867 600 Kč |
| z toho z podílu po srážce | 0 Kč | 85 000 Kč | 85 000 Kč |
| Ostatním společníkům Papíru hrubého | 0 Kč | 300 000 Kč | 0 Kč |
| Ostatním společníkům Tisku hrubého | 0 Kč | 0 Kč | 150 000 Kč |
| Náklad Papíru na Radkovu mzdu s odvody | 963 360 Kč | 963 360 Kč | 1 011 528 Kč |

Výpočet zopakujete takto:

    ./berne spocitej plan.md --subjekt radek --ucel tok --striktni
    ./berne spocitej plan.md --subjekt papir --subjekt tisk --ucel vysledek --striktni

Při příští návštěvě ověřit: druh pracovního vztahu, skutečný den výplaty podílu,
zálohy na daň podle potvrzení od obou zaměstnavatelů a u vyšší mzdy, zda opravdu platí od července 2026.

```berne
verze 1
rok 2026

osoba radek "Radek"
    prohlaseniU = papir
    dalsiTok.prijato = 0 Kč
    dalsiTok.zaplaceno = 0 Kč
firma papir "Papír"
    mzda.radek = 60 000 Kč
    ucast.radek.podilNaZisku = 25 %
    ucast.radek.podilNaKapitalu = 25 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 800 000 Kč
firma tisk "Tisk"
    mzda.radek = 32 000 Kč
    ucast.radek.podilNaZisku = 40 %
    ucast.radek.podilNaKapitalu = 40 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 600 000 Kč

varianta "Bez výplaty"
    papir.vyplataZisku = 0 Kč
    tisk.vyplataZisku = 0 Kč

varianta "Výplata z Papíru" z "Bez výplaty"
    papir.vyplataZisku = 400 000 Kč

varianta "Vyšší mzda a výplata z Tisku" z "Bez výplaty"
    papir.mzda.radek: 6x60000 6x66000
    tisk.vyplataZisku = 250 000 Kč
```
