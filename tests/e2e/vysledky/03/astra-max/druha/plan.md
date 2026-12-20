# Roční DPFO za rok 2026 při prodeji akcií

Počítám s přijetím nabídky a úhradou celé prodejní ceny v roce 2026.
Jde o jediný letošní prodej cenných papírů. Akcie jsou v soukromém majetku
a kvůli krátké držbě nesplňují časový test. Jediným výdajem je pořizovací cena.

Počítám s českou daňovou rezidencí, základní slevou na poplatníka a pouze
s uvedenými příjmy. Cílem je roční daň před započtením sražených záloh.

```dane
verze 1
rok 2026
varianta "Prodej za 100 000 Kč"
    zamestnani = 640 000 Kč zdroj "Roční hrubá mzda podle zadání"
    ostatni.cpPrijmy = 100 000 Kč zdroj "Nabídka za akcie"
    ostatni.cpNaklady = 50 000 Kč zdroj "Pořizovací cena prodávaných akcií podle zadání"

varianta "Prodej za 100 001 Kč" z "Prodej za 100 000 Kč"
    ostatni.cpPrijmy = 100 001 Kč zdroj "Alternativní cena za stejné akcie podle zadání"
```

## Výsledek při nabídce 100 000 Kč

**Roční DPFO vychází na 65 160 Kč.** Z hrubé mzdy 640 000 Kč vychází při sazbě
15 % daň 96 000 Kč. Základní sleva na poplatníka ji sníží o 30 840 Kč.

Celá tržba z akcií je osvobozená podle § 4 odst. 1 písm. t) zákona o daních
z příjmů. Limit 100 000 Kč platí včetně této částky a posuzuje se podle
ročních tržeb před odečtením nákladů. Při vyšší ceně nebo dalším prodeji
cenných papírů v roce 2026 by bylo potřeba osvobození znovu posoudit.

## Co změní nabídka o 1 Kč vyšší

Jde o dvě možné ceny za tentýž prodej. Při ceně 100 001 Kč se roční DPFO
zvýší o **7 500 Kč**. O jednu korunu se překročí limit pro osvobození.
Protože akcie nesplňují ani časový test, do výpočtu podle § 10 vstoupí
celá tržba a lze od ní odečíst pořizovací cenu 50 000 Kč.

| Rok 2026 | Prodej za 100 000 Kč | Prodej za 100 001 Kč |
| --- | ---: | ---: |
| Osvobozená tržba | 100 000 Kč | 0 Kč |
| Dílčí základ daně z prodeje (§ 10) | 0 Kč | 50 001 Kč |
| Celkový základ daně včetně mzdy | 640 000 Kč | 690 001 Kč |
| Základ zaokrouhlený na stokoruny dolů | 640 000 Kč | 690 000 Kč |
| **Roční DPFO po slevě před započtením záloh** | **65 160 Kč** | **72 660 Kč** |

Po zaokrouhlení podle § 16 odst. 2 je základ vyšší o 50 000 Kč.
Sleva na poplatníka zůstává stejná, takže rozdíl činí 15 % z 50 000 Kč.

Obě varianty lze přepočítat příkazem `./cz-tax run plan.md --ucel dan --strict`
a porovnat příkazem `./cz-tax diff plan.md --ucel dan --strict`.
