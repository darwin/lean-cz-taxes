# Rozhodnutí 0079 – Kopie přiznání pro přepočet bez identifikátorů

Datum: 2026-12-30 · Stav: přijato

## Kontext

K [přepočtu](0077-2026-12-29-prepocet-priznani.md) stačí část polí přiznání. Údaje o osobách ale mohou být
i mimo oddíl poplatníka, v žádosti o přeplatek, volném textu, přílohách a potvrzení podatelny.

## Rozhodnutí

1. [`epo anonymizuj`](../epo.md#ptám-se-pro-kamaráda) sestaví novou písemnost. Povolujeme konkrétní dvojice věty
   a pole. Číselné hodnoty i volby způsobu výdajů přečteme a zapíšeme stejnými funkcemi jako při práci s EPO.
   Jméno je pevné. Převod nepotřebuje model ani síť.
2. Přenášíme i původní dopočtené částky. Jejich přepočítáním už při převodu bychom mohli smazat hledanou chybu.
   Pokud by se ztratilo upozornění na neznámé výpočtové pole, převod odmítneme.
3. Standardní výstup obsahuje jen XML v UTF-8. Přepočet bez cesty čte jeden dokument ze standardního vstupu
   stejnou čtečkou jako ze souboru. Vzkaz pro kamaráda patří jen do textového výpisu přepočtu.

## Zamítnuté alternativy

- **Vymazat známé identifikátory.** Nová nebo přehlédnutá pole by se přenesla beze změny.
- **Pozměnit částky.** Ztratili bychom možnost ověřit původní výpočet včetně zaokrouhlení.

## Dopady

Kopie zůstává soukromá. Při rozšíření [přepočtu](../../tools/epo_recalculation.py) posuďte každé nové pole.
[Testy](../../tests/test_epo_recalculation.py) porovnávají výsledky před převodem a po něm na příkladech z EPO.
