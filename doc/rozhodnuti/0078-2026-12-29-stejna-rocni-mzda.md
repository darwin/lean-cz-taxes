# Rozhodnutí 0078 – Rozdíl odvodů při stejné roční mzdě

Datum: 2026-12-29 · Stav: přijato

## Kontext

U zaměstnaného klienta má poradce často jen potvrzení s roční mzdou. Pojistné zaměstnance z ní nespočítáme, protože
neznáme mzdy v jednotlivých měsících. [Kontrola úplnosti](0013-2026-12-12-uplnost-vstupu.md) proto odmítla porovnat
i dvě varianty, které se lišily jen jednou fakturou z podnikání.

## Rozhodnutí

1. [Rozdíl odvodů](../scenare.md#když-znám-jen-roční-mzdu) ukážeme, když oběma variantám chybí jen pojistné z roční mzdy
   a zadání neříká, že by se mezi nimi lišilo. V rozdílu se odečte, ať je jakékoli.
2. K rozdílu vždy připíšeme podmínku, že je pojistné zaměstnance stejné. Výjimky, které se ze zadání poznat nedají,
   musí posoudit uživatel.
3. Samotné odvody zůstanou neúplné a varianty mimo pořadí. Přísnou kontrolou projde jen `porovnej`, ostatní příkazy
   ukazují i celé částky.
4. Stejné pravidlo platí pro `porovnej`, `spocitej` i zprávu. Rozhoduje o dvojici variant, ne o variantě samotné.

## Zamítnuté alternativy

- **Rozdělit roční mzdu na dvanáct stejných měsíců.** Dostali bychom i celé odvody, ale z údajů, které uživatel nezadal.
  Neplatily by třeba pro člověka zaměstnaného jen část roku.
- **Označit obě varianty za srovnatelné.** Zpráva by je seřadila a neúplné odvody vydávala za výsledek.
- **Porovnat bez podmínky všechny varianty se stejnou mzdou.** Když zdravotní minimum začne místo zaměstnance platit
  podnikatel, rozdíl by nevyšel správně.

## Dopady

[Test](../../tests/test_scenarios.py) porovnává povolené i odmítnuté dvojice s úplným výpočtem po měsících. Přibude-li
vstup, který mění pojistné zaměstnance, doplňte ho do [podmínky pro dvojici](../../tools/review.py). Tabulka průzkumu
a propojený plán ukazují celé odvody, proto dál vyžadují mzdu po měsících.
