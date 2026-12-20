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
```

## Výsledek při nabídce 100 000 Kč

**Roční DPFO vychází na 65 160 Kč.** Z hrubé mzdy 640 000 Kč vychází při sazbě
15 % daň 96 000 Kč. Základní sleva na poplatníka ji sníží o 30 840 Kč.

Celá tržba z akcií je osvobozená podle § 4 odst. 1 písm. t) zákona o daních
z příjmů. Limit 100 000 Kč platí včetně této částky a posuzuje se podle
ročních tržeb před odečtením nákladů. Při vyšší ceně nebo dalším prodeji
cenných papírů v roce 2026 by bylo potřeba osvobození znovu posoudit.

Výpočet lze zopakovat příkazem `./cz-tax run plan.md --ucel dan --strict`.
