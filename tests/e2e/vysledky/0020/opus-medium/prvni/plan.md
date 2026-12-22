# Výplata starších zisků z Vlny a Nitky v roce 2026

Simona chce za rok 2026 dostat co nejvíc čistého z podílů na zisku dvou českých firem.
Tento soubor zachycuje výchozí stav, ve kterém zatím žádná firma nic nevyplácí.

## Zadání

- Údaje jsou syntetické a uvedla je Simona 22. 12. 2026.
- Simona má v každé firmě polovinu zisku i kapitálu. Druhou polovinu mají další lidé.
- Každá firma má 120 000 Kč staršího zisku k rozdělení.
- Simona nemá mzdu ani jiné příjmy.
- Sledujeme čistou výplatu Simoně za celý rok, bez účetnictví firem.

`vyplataZisku` je hrubá částka pro všechny společníky dané firmy, ne jen pro Simonu.

```berne
verze 1
rok 2026

osoba simona "Simona"

firma vlna "Vlna"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

firma nitka "Nitka"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

varianta "Výchozí stav"
    vlna.vyplataZisku = 0 Kč
    nitka.vyplataZisku = 0 Kč
```
