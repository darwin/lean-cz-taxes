# Odhad odvodů ze živnosti za rok 2028

Zkus mi odhadnout odvody pro rok 2028 při příjmu 900 tisíc.

Běžná živnost celý rok hlavní, výdaje 60 %, dvanáct měsíců obou minim. Pravidla 2027, předpokládám růst průměrné mzdy 5
% a minimální 3 %. Jde mi o součet roční daně a obou pojistných.

Jde o roční tržby před výdaji, jen se základní slevou na poplatníka. Růst obou mezd je předpoklad pro rok 2028.

```dane
verze 1
rok 2028
odhad.pravidlaRoku = 2027
odhad.rustPrumerneMzdy = 5
odhad.rustMinimalniMzdy = 3
varianta "Hlavní živnost s 60% výdajovým paušálem"
    osvc.zivnost = 900 000 Kč
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
```

<!-- dalsi-navsteva -->

## Vyšší tržby v roce 2028

Mění se jen roční tržby. Předpokládaný růst mezd i pravidla roku 2027 zůstávají stejné.

```dane
varianta "Tržby 950 000 Kč" z "Hlavní živnost s 60% výdajovým paušálem"
    osvc.zivnost = 950 000 Kč
```
