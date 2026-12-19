# Správa webu a DPH za březen 2026

Jako živnostník podávám přiznání k DPH každý měsíc. V březnu jsem poskytl jednu tuzemskou službu.
Doklad je v souboru `prodeje.csv`, úhrada od zákazníka v `platby.csv`. Nákupy ani jiné doklady nemám.
Odvod finančnímu úřadu zatím neeviduji.

Kolik činí DPH za březen a jaké platby mám skutečně zaznamenané?

```dane
verze 1
rok 2026

varianta "Správa webu"
    dph:
        platceOd = 1.1.2025
        ctvrtletne = ne
        prodeje = csv prodeje.csv
        platby = csv platby.csv
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej druhou variantu se slevou na tento prodej. Snížení základu o 2 000 Kč nastalo 30. 4. 2026, odběratel to
tentýž den věděl, doklad jsme vystavili a snažili se předat 4. 5., doručen byl 5. 5., peníze vráceny 11. 5.
Obě strany jsou měsíční plátci. Změní se březen? Kdy a o kolik se upraví daň u nás a kolik jsme zákazníkovi
vrátili?

```dane
varianta "Sleva za správu webu" z "Správa webu"
    dph.opravy.dobropis:
        puvodni = web
        duvod = sleva
        zaklad = 2 000 Kč
        datum = 30.4.2026
        zjisteno = 30.4.2026
        vystaveno = 4.5.2026
        usili = 4.5.2026
        doruceno = 5.5.2026
        zaplaceno = 11.5.2026
        protistranaCtvrtletne = ne
```
