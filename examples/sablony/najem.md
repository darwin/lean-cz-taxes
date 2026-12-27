# Nájem v roce 2026

Porovnávám daň při paušálních a skutečných výdajích z nájmu. Počítám jen s příjmy z nájmu podle § 9
mimo obchodní majetek. Do obou variant patří stejné přijaté nájemné. Pokud mám i jiné příjmy,
doplním je do první varianty. Pro porovnání zvolím `porovnej` s volbou `--ucel dan`.

```alenka
verze 1
rok 2026

varianta "Paušální výdaje"
    najem.prijmy = ?                  # roční příjmy z nájmu v Kč
    najem.skutecneVydaje = ?          # uznatelné výdaje pro druhou variantu v Kč
    najem.vydaje = pausal

varianta "Skutečné výdaje" z "Paušální výdaje"
    najem.vydaje = skutecne
```
