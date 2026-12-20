# Daň z jediné DPP za rok 2026

Za rok 2026 mám jedinou dohodu o provedení práce u jednoho zaměstnavatele.
Odměna 10 000 Kč hrubého byla za leden 2026. Prohlášení poplatníka jsem nepodepsal(a).
Jiné příjmy, slevy ani odpočty nemám. Česká rezidence, základní sleva na poplatníka.

Zajímá mě celková daň včetně částky mimo přiznání. Nejprve nechávám dohodu mimo přiznání
(srážková daň zůstává konečná).

Zopakování výpočtu:

    ./cz-tax run plan.md --ucel dan-celkem

## Na příští návštěvu

- Případně porovnat variantu, kdy se srážková daň z dohody zahrne do přiznání
  (pole `zahrnoutSrazkuDpp`), a zjistit, zda se 1 500 Kč vrátí.

```dane
verze 1
rok 2026
varianta "DPP mimo přiznání"
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 10000 zdroj "Uživatel: hrubá odměna z DPP za leden 2026"
          prohlaseni = ne
    zahrnoutSrazkuDpp = ne
```
