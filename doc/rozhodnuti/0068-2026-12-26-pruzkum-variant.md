# Rozhodnutí 0068 – Průzkum celých variant

Datum: 2026-12-26 · Stav: přijato

## Kontext

Změny ze společného základu šlo [skládat](0067-2026-12-26-zmeny-proti-zakladu.md) jen po jedné kombinaci. U dvou
nejistých okolností a tří voleb by uživatel vypisoval deset hlaviček a výsledky srovnával sám. `prozkoumej` kombinoval
pouze hodnoty jednotlivých polí, a to jen v propojeném plánu.

## Rozhodnutí

1. `prozkoumej` kombinuje celé varianty v ročním scénáři i v propojeném plánu. `kdyby` uvádí okolnost, která může
   nastat, `volba` rozhodnutí uživatele. Výpočet je stejný, rozdíl je v otázce. U okolnosti nemá smysl radit, která je
   lepší. [Pravidla zápisu](../scenare.md#průzkum-celých-variant)
2. Každá kombinace je obyčejná složená varianta. Překladač pro ni připraví stejný zápis, jaký by uživatel napsal ručně,
   a skládání, meze i výpočet zůstávají v Leanu. Jednotlivé příkazy proto kombinace nerozlišují od ostatních variant.
3. Varianty, které si odporují, jsou chyba zápisu. Platí to i pro průzkum, který uživatel právě nespouští. Dvojici
   ohlásíme jednou a u hlavičky průzkumu, protože samy o sobě jsou obě varianty v pořádku.
4. Kombinace, kterou model odmítne, v tabulce zůstane s důvodem. Vada základu nebo samotné varianty je dál chyba
   u jejího zápisu.
5. Možnost odvozená z jiné možnosti se zkouší jen společně s ní. Samostatně by v hlavičce chyběla varianta, ze které
   vychází.
6. Hodnota zkoušeného pole nesmí přepsat zápis některé z variant. Sečíst jdou jen pevné posuny, stejně jako při
   skládání.
7. Program neporovnává pravděpodobnosti. U každé volby uvede největší ztrátu proti nejlepší volbě v téže situaci
   a nejmenší skupinu okolností, podle kterých jde nejlepší volbu určit.
8. Kombinace nemá v dokumentu vlastní zápis, dokud ji uživatel nevloží. Hlavička, kterou program nabízí, jde vložit beze
   změny. Průzkum pak pozná, že je to tatáž kombinace, a převezme její jméno.
9. Limit 1 024 kombinací zůstává společný s průzkumem hodnot polí.
10. Přínos změny je rozdíl proti téže kombinaci bez ní. Uvádíme ho samostatně i jako rozpětí se zapnutými ostatními
    změnami, protože jediné číslo by zamlčelo, že se změny navzájem ovlivňují.
11. Stránka zprávy jen přepíná hotové výsledky a sama nic nepočítá. Rozbor, který potřebuje desítky dalších výpočtů,
    dostane jen základ a nejlepší volby.
12. Stejnou podobu má i průzkum, který v propojeném plánu zkouší jen hodnoty polí. Jeho kombinace dál připravuje Lean
    a nad hotovými výsledky vznikne tatáž tabulka, závěry i přepínače. Každé pole má vlastní sloupec, protože spojený
    popis pěti hodnot by nešel přečíst. Z dlouhé nabídky ukážeme volby s nejmenší možnou ztrátou.

## Zamítnuté alternativy

- **Všechny varianty se společným základem automaticky.** Počet kombinací roste s každou přidanou variantou a mnohé
  nedávají smysl.
- **Jediné slovo pro okolnosti i volby.** Z tabulky by se nepoznalo, co má uživatel v rukou, a rada by nešla sestavit.
- **Odporující si varianty tiše vynechat.** Chybějící řádek tabulky by se nedal odlišit od chyby v zápisu.
- **Očekávaná hodnota.** Pravděpodobnosti by byly jen odhad a výsledek by působil přesněji, než je.
- **Průměrný přínos přes všechny kombinace.** Všechny situace by dostaly stejnou váhu, což je totéž jako odhad
  pravděpodobností.
- **Kombinování v modelu propojeného plánu.** Model by musel znát jména variant a jejich předky, které má překladač.
  Roční scénáře by navíc potřebovaly druhou implementaci.
- **Převést i průzkum samotných polí na složené varianty.** Změnila by se jména kombinací i `volby` a `skupiny`, na
  které se odkazují uložené snímky a skripty.

## Dopady

Úprava varianty může vyvolat střet v průzkumu, který ji používá, stejně jako u složené varianty. K průzkumu samotných
polí v propojeném plánu přibyla `matice`, ostatní části jeho výstupu v JSON zůstaly. `skupiny` a `matice` se můžou
[lišit](../vystup.md#průzkum-celých-variant), když některé kombinaci chybí úplný výsledek. Shodu s ručně složenými
variantami, rozhodování i popisy hlídají [testy](../../tests/test_matrix.py).
