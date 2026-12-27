# Prodej cenných papírů při zaměstnání v roce 2026

Ze zaměstnání a výpisu obchodníka chci zjistit doplatek nebo přeplatek daně. Všechny částky doplním v Kč.
Počítám s jediným prodejem za rok, který nesplnil časový test, bez dividend a dalších příjmů.
Při více obchodech s různou dobou držby potřebuji podrobnější evidenci.
Za rok 2020 doplním do varianty také `povinnePojistne` podle potvrzení zaměstnavatele.

```alenka
verze 1
rok 2026

varianta "Mzda a prodej"
    zamestnani = ?                    # roční hrubá mzda z potvrzení
    platbyDane.srazeneZalohy = ?       # zálohy na daň podle potvrzení
    ostatni.cpPrijmy = ?              # celá prodejní cena před odečtením výdajů
    ostatni.cpNaklady = ?             # pořizovací cena a související výdaje
```

Po doplnění hodnot použiji `spocitej` s volbou `--ucel doplatek`.
