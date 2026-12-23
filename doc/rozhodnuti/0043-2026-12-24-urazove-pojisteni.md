# Rozhodnutí 0043 – Úrazové pojištění zaměstnanců

Datum: 2026-12-24 · Stav: přijato

## Kontext

Náklad firmy na mzdy nezahrnoval zákonné pojištění odpovědnosti zaměstnavatele. Platí ho každý zaměstnavatel, ale jinak
než ostatní odvody: čtvrtletně, ze základů předchozího čtvrtletí a sazbou podle převažující činnosti firmy.

## Rozhodnutí

1. Pojištění zapíná `urazovePojisteni` u firmy. Bez něj zůstává výstup i náklad dosavadních scénářů stejný.
2. Sazbu určuje kód OKEČ, nebo přímo promile z přílohy. Kód, uvnitř kterého se sazby liší, je chyba. Výchozí sazbu
   nedoplňujeme.
3. Příloha je v modelu tabulkou skupin a každá sazba má vlastní konstantu s doslovnou citací všech svých řádků. Test čte
   úřední tabulku z uloženého znění a porovnává ji s modelem.
4. Náklad roku tvoří pojistné za jeho čtyři čtvrtletí, tedy ze základů od října do září. Měsíční náklady v
   `mzdoveMesice` zůstávají beze změny, čtvrtletní platba k jednomu měsíci nepatří.
5. Základ za poslední čtvrtletí předchozího roku je povinný, nebo uživatel potvrdí, že firma tehdy nikoho
   nezaměstnávala. Neodhadujeme ho z letošních mezd. V řadě let se přenáší.
6. Nulový základ a čtvrtletí bez zaměstnance rozlišujeme. První znamená minimum 100 Kč, druhé žádnou platbu.
7. Zákoník práce slouží jediným zněním jako opora § 365. Do období v manifestu ho nezařazujeme, protože text § 365 je
   ve všech zněních od roku 2020 stejný a celý zákoník by repozitář mnohonásobně zvětšil.

## Zamítnuté alternativy

- Převod z CZ-NACE nemá oporu ve vyhlášce a u několika kódů v převodníku pojišťovny závisí sazba na tom, kterému kódu
  OKEČ odpovídají.
- Paušální přiřazení sazby 10,5 ‰ podle převodníku pojišťovny by dalo sazbu, kterou příloha k danému kódu neuvádí.
- Rozpočítání pojistného do měsíců by vytvořilo částky, které firma neplatí.

## Dopady

[Návod](../propojene-scenare.md#úrazové-pojištění-zaměstnanců) popisuje vstup a výstup, [hranice modelu](../hranice-modelu.md#propojené-roční-plány) předpoklady. Sazby porovnáváme s převodníkem Kooperativy, výpočet a
splatnosti s příklady odborných portálů. Posun z víkendu zůstává [otevřenou otázkou](../otazky.md#22-splatnost-úrazového-pojištění-o-víkendu).
