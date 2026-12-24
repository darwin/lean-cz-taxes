# Rozhodnutí 0045 – Kontrolní hlášení z evidence DPH

Datum: 2026-12-24 · Stav: přijato

## Kontext

Evidence DPH uměla přiznání a souhrnné hlášení. Plátce ale z týchž dokladů podává i kontrolní hlášení, často za jiné
období. Firma se čtvrtletním přiznáním hlásí každý měsíc. Zákon určuje, kdo, za co a do kdy hlásí. Rozdělení na části,
hranici 10 000 Kč a zápis oprav popisují jen pokyny k tiskopisu a metodika Finanční správy.

## Rozhodnutí

1. Hlášení vychází ze stejných záznamů jako přiznání. Věty v Leanu dokládají, že se jeho kontrolní řádky rovnají
   řádkům přiznání při jakémkoli rozdělení dokladů.
2. Povinnost, období, lhůty a druh opravného podání mají citaci zákona. Hranice pro samostatný řádek je konstanta bez
   `law_rule`, protože ji zákon neuvádí. Dokládá ji vnější případ.
3. Doklad určuje `cisloDokladu`, u nákupů spolu s `dic`. Záznam bez čísla je samostatný doklad.
4. Chybějící `dic` a `cisloDokladu` výpočet nezastaví. Hlášení se označí jako neúplné a vyjmenuje pole k doplnění.
   Odběratele bez DIČ je nutné výslovně označit `bezDic`, aby se zapomenutý údaj neschoval v souhrnné části.
5. Obsah hlášení závisí na dni. Řádné hlášení ukazuje stav ke konci lhůty, každá pozdější oprava nebo doručený opravný
   doklad založí následné hlášení s úplným obsahem.
6. Bez `pravnickaOsoba` počítáme období jako u fyzické osoby. U čtvrtletního plátce na to výstup upozorní, u měsíčního
   je výsledek stejný. V propojeném plánu formu určuje druh subjektu.
7. `cisloDokladu` se v Markdownu čte vždy jako text, aby nepřišlo o úvodní nuly.

## Zamítnuté alternativy

- Povinné DIČ a číslo dokladu by zneplatnily dosavadní evidence i u uživatele, kterého zajímá jen přiznání.
- Odvození `bezDic` z chybějícího DIČ by dalo hlášení, které vypadá úplně, a přitom nesedí s odběratelem.
- Storno interního čísla v dalším řádném hlášení Finanční správa připouští. Následné hlášení je ale rovnocenné
  a zachovává opravu v jejím období.
- Soubor pro nahrání do EPO by vyžadoval osobní údaje plátce a rozsah dokladů, který evidence nepokrývá.

## Dopady

Výstup `dph` má navíc `kontrolniHlaseni`, přiznání ani souhrnná hlášení se nemění. Prodej, nákup, platba a oprava
přijmou nová nepovinná pole. [Návod](../dph.md#kontrolní-hlášení) popisuje vstup a výstup,
[hranice modelu](../hranice-modelu.md#kontrolní-hlášení) nepokryté případy.
