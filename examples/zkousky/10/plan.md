# Celková daň z lednové dohody za rok 2026

Mám letos jen jednu dohodu na deset tisíc. Co se stane s daní?

Jde o jedinou DPP za leden 2026, jeden zaměstnavatel, 10 000 Kč hrubého, bez podepsaného prohlášení. Ostatní příjmy nemám. Jde mi jen o celkovou daň včetně částky mimo přiznání. Nejprve nech dohodu mimo přiznání.

Pro roční výpočet platí jen základní sleva na poplatníka. Do celkové daně započítám i daň z DPP mimo roční přiznání.

```dane
verze 1
rok 2026
varianta "DPP mimo přiznání"
    dpp = [{"platce": 1, "mesic": 1, "odmeny": [10000], "prohlaseni": false}]
    zahrnoutSrazkuDpp = false
```

<!-- dalsi-navsteva -->

## Zahrnutí všech těchto příjmů do přiznání za rok 2026

Lednová DPP je jediný takový příjem. V této variantě ji zahrnu do přiznání
a již sraženou daň započtu pouze jednou.

```dane
varianta "DPP v přiznání" z "DPP mimo přiznání"
    zahrnoutSrazkuDpp = true
```
