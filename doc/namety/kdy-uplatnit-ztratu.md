# Kdy uplatnit daňovou ztrátu

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Živnostník měl při rozjezdu dílny ztrátu. Teď poprvé vydělal a chystá přiznání. I bez odpočtu ztráty mu ale
daň pokryje sleva na poplatníka. Příští rok má dostat větší zakázku. Kolik ztráty má letos uplatnit?
A co když zakázka nevyjde?

Při [výpočtu přes více let](../vstup/roky.md#výpočet-přes-více-let) nástroj přenese zůstatek ztráty a v dalším
roce zkusí odečíst celou zbývající částku. Kolik se skutečně odečte, určí roční výpočet. Kdo chce porovnat
jiný postup, musí vědět, ve kterém roce do přenosu zasáhnout.

**Před podáním přiznání chci vidět, kolik mi každá volba ušetří letos, co mi ponechá na další roky
a kdy o možnost odpočtu přijdu.** Zvlášť mě zajímá část ztráty, kterou bych spotřeboval bez úspory na dani.

## Návrh

1. **Oddělit hotová rozhodnutí od otevřených.** U každé ztráty doložit rok vzniku, stanovenou částku,
   dosavadní čerpání a možnost dalšího uplatnění. Dříve podaná přiznání ponechat podle skutečnosti.
2. **Porovnat několik částek pro letošek.** Začít nulou, nejvyšším použitelným odpočtem a částkou, při které už
   další odpočet nesníží letošní daň. Každou volbu přepočítat přes zbývající roky. Přenášet skutečný zůstatek.
3. **Zkusit různé budoucnosti.** Pro každou dnešní volbu spočítat pokračování se zakázkou i bez ní. Budoucí
   rozhodnutí se mohou lišit až od chvíle, kdy živnostník ví, jak zakázka dopadla.
4. **Ukázat cenu čekání.** Vedle součtu ročních daní uvést rok po roce čerpání, zůstatek a část, která propadne.
   Změny záloh a doplatků patří do [platebního kalendáře](../nastroje.md#platební-kalendář).
   Nižší záloha sama o sobě další úsporu na dani nepřináší.

Končí-li výhled dřív než možnost čerpání, zbývající ztráta má zatím neznámou hodnotu. Pokud se dvě možnosti liší
právě tímto zůstatkem, má smysl výhled prodloužit nebo ukázat, jaký další zisk by pořadí změnil.

## Co jsme vyzkoušeli

V [příkladu dílny](../../examples/scenare/roky-2024.md) vznikla v roce 2024 ztráta 80 000 Kč.
Pro rok 2025 jsme porovnali automatické čerpání se dvěma menšími odpočty. Pro odklad celého zůstatku jsme
pod `rok 2025 z 2024` doplnili tento řádek.

```alenka
    drivejsiZtraty = [{"rok": 2024, "zustatek": 80000, "uplatnit": 0}]
```

U prostřední možnosti jsme změnili `uplatnit` na `25000`. Pro rok 2026 jsme ponechali automatický přenos.
Příklad používá čistý model bez korekcí. Ve všech třech případech se ztráta do konce roku 2026 vyčerpá.

| Odečteno 2025 | Daň 2025 | Odečteno 2026 | Daň 2026 | Součet daní za roky 2024 až 2027 |
| ---: | ---: | ---: | ---: | ---: |
| 50 000 Kč | 0 Kč | 30 000 Kč | 47 160 Kč | 136 320 Kč |
| 25 000 Kč | 0 Kč | 55 000 Kč | 43 410 Kč | 132 570 Kč |
| 0 Kč | 0 Kč | 80 000 Kč | 39 660 Kč | 128 820 Kč |

Při automatickém přenosu dílna v roce 2025 spotřebovala 50 000 Kč ztráty, ačkoli by i bez odpočtu měla
nulovou daň. Odklad celého zůstatku snížil součet daní o **7 500 Kč**. Stejná úspora vyšla také
v [truhlárně](../../examples/scenare/roky-2023.md) při odkladu z roku 2024 do roku 2025.

**Co když zakázka nevyjde?** Snížili jsme tržby roku 2026 na úroveň výdajů, tedy na 400 000 Kč.
Do konce roku 2026 vyšly při obou volbách stejné daně. Lišily se zůstatky ztráty, 30 000 a 80 000 Kč.
Při původních tržbách roku 2027 se obě částky využily a stejná úspora se projevila až tehdy.

**Kdy vyjde lépe čerpat hned?** Vrátili jsme se k původnímu příkladu dílny a zvýšili jen tržby roku 2025
na 2 400 000 Kč.
Teď lze odečíst celou ztrátu už v roce 2025. Snižuje část základu ve vyšší sazbě, zatímco v roce 2026 by
snížila část v základní sazbě. Odklad celého zůstatku tentokrát zvýšil součet daní o **6 400 Kč**.

[Přepočet obou příkladů](../../tests/test_docs.py) porovnává vybrané možnosti. Nejlepší rozvržení každé koruny
ztráty jsme nehledali.

## Co by měl ověřit první prototyp

Pro jednu ztrátu a dva ziskové roky porovnat navržené čerpání s úplným průchodem po koruně na malých zadáních.
Zkusit i poslední rok čerpání, kdy už žádný další zisk nepomůže. Pokud více rozvržení vede ke stejné dani
a stejnému zůstatku, má je člověk dostat společně. Při výběru podle měsíců plateb se mohou lišit.

## Podklady a meze

- [§ 34 odst. 1 ZDP](../../sources/esbirka/sb-1992-586/2025-10-01.md#-34) a
  [výklad Finanční správy pro OSVČ](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/podnikatel-osvc)
  popisují uplatnění ztráty. Sledujeme jen odpočet v pěti následujících obdobích proti úhrnu dílčích základů
  podle § 7 až 10. Předpokládáme pravomocně stanovenou ztrátu a zachované právo na její budoucí uplatnění.
- [Dřívější ztráty](../vstup/prijmy.md#dřívější-ztráty) popisují roční vstup.
  [Přenosy mezi roky](../../tools/years.py) při ručním zadání seznamu ztrát ponechají celý seznam uživateli.
  V pokusu byla ztráta jediná. Zpětný odpočet ani změny už podaných přiznání jsme nezkoušeli.

## Otevřené otázky

- Kdy je pro podnikatele důležitější letošní hotovost než součet daní za několik let?
- Jak porovnat více ztrát s různými posledními roky čerpání?
- Lze pro určitý typ příjmů dokázat, že stačí vyzkoušet jen několik částek kolem hranic slev a sazeb?
