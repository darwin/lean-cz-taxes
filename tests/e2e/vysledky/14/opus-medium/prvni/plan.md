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

## Pro příští návštěvu

- Pokud bude Koruna vyplácet Daně, doplnit novou variantu `z "Výplata z Listu"` s částkou
  `koruna.vyplataZisku` a daty rozhodnutí a výplaty. U Dany jde o srážkovou daň 15 %.
  Dostupnost zisku a hotovosti model neověřuje.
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
```
