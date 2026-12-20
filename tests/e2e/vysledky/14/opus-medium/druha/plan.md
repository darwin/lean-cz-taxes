# Holding Dana – Koruna – List v roce 2026

Syntetické údaje. Dana (česká daňová rezidentka) vlastní 100 % Koruny. Koruna drží od 1. 2. 2023
nepřetržitě 100 % Listu, shodně podíl na kapitálu i na zisku. Obě společnosti jsou běžná česká s.r.o.
Podle uživatelky jsou ostatní podmínky osvobození mezi Korunou a Listem doložené, včetně skutečného
vlastnictví příjmu.

List má starší zisk 500 000 Kč. Dne 1. 6. 2026 schválí závěrku i rozdělení 360 000 Kč a zaplatí 18. 6. 2026.
Koruna má vlastní starší zisk 240 000 Kč a zatím nic nevyplácí.

Rozsah: jen tyto převody a srážky. Mzdy, výsledky hospodaření ani DPPO nejsou zadané.

## Výsledek ke dni 20. 12. 2026

Opakování: `./cz-tax run plan.md --ucel vyplaty --strict --json`

- List → Koruna: hrubě 360 000 Kč, osvobozeno (§ 19 odst. 1 písm. ze ZDP), srážka 0 Kč, čistě 360 000 Kč.
- Koruna → Dana: 0 Kč. Dana v roce 2026 z holdingu nic nedostává.
- Ve skupině zůstává celých 360 000 Kč. U Listu zbývá starší zisk 140 000 Kč, u Koruny její vlastní
  starší zisk 240 000 Kč. Přijatý podíl je výnosem Koruny za rok 2026 a do staršího zisku přejde až po závěrce.

## Varianta „Výplata Daně“ (doplněno 20. 12. 2026)

Navazuje na „Výplata z Listu“. Koruna schválí 3. 9. 2026 závěrku i rozdělení 180 000 Kč ze svého
staršího zisku a 10. 9. 2026 je vyplatí Daně.

Opakování: `./cz-tax run plan.md --varianta "Výplata Daně" --ucel vyplaty --strict --json`

- Koruna → Dana: hrubě 180 000 Kč, srážková daň 15 % = 27 000 Kč (sražena 10. 9. 2026, odvod
  do 2. 11. 2026), čistě na účet Dany 153 000 Kč. Srážkou je daň u Dany vyřízená, do přiznání nepatří.
- Peníze Koruny za rok 2026 z těchto převodů: +360 000 Kč od Listu, −153 000 Kč Daně,
  −27 000 Kč srážka finančnímu úřadu, celkem **+180 000 Kč**.
- Skupina List + Koruna: vnitřní převod 360 000 Kč se jen přesouvá uvnitř a nepočítá se znovu.
  Ven odchází 180 000 Kč (153 000 Kč Daně, 27 000 Kč státu), tedy List −360 000 Kč, Koruna +180 000 Kč.
- Zbývající starší zisk: List 140 000 Kč, Koruna 60 000 Kč (240 000 − 180 000). Přijatých 360 000 Kč
  je výnos Koruny za rok 2026, rozdělit je lze až po schválení závěrky za rok 2026.

## Pro příští návštěvu

- Dostupnost zisku k rozdělení a hotovosti model neověřuje. Ověřit, že Koruna má 180 000 Kč
  ze starších let skutečně schválené jako nerozdělený zisk a že odvedla srážku 27 000 Kč do 2. 11. 2026.
- Pro daň a výsledek firem doplnit `vysledekPredMzdou`, případné mzdy, `vynosyZahrnuty` a `primeNaklady` Koruny.

```dane
verze 1
rok 2026

osoba dana Dana
firma koruna Koruna
    ucast.dana.podilNaZisku = 100 %
    ucast.dana.podilNaKapitalu = 100 %
    starsiZisk = 240 000 Kč
firma list List
    ucast.koruna.podilNaZisku = 100 %
    ucast.koruna.podilNaKapitalu = 100 %
    ucast.koruna.drzbaOd = 1.2.2023
    ucast.koruna.podminkyOsvobozeni = ano
    starsiZisk = 500 000 Kč

varianta "Výplata z Listu"
    list.vyplataZisku = 360 000 Kč
    list.zaverkaDne = 1.6.2026
    list.rozhodnutoDne = 1.6.2026
    list.vyplacenoDne = 18.6.2026
    koruna.vyplataZisku = 0 Kč

varianta "Výplata Daně" z "Výplata z Listu"
    koruna.vyplataZisku = 180 000 Kč
    koruna.zaverkaDne = 3.9.2026
    koruna.rozhodnutoDne = 3.9.2026
    koruna.vyplacenoDne = 10.9.2026
```
