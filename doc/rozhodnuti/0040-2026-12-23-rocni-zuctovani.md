# Rozhodnutí 0040 – Roční zúčtování zaměstnance

Datum: 2026-12-23 · Stav: přijato

## Kontext

Roční výpočet dosud vracel daň, jako by každý podal přiznání. Zaměstnanec, kterému daň vypořádá poslední
zaměstnavatel, má ale jiná pravidla. Doplatek do 50 Kč nedostane, nedoplatek neplatí a při nízkém příjmu si nechá už
vyplacené měsíční bonusy. Bez žádosti mu zůstane jen to, co se vypořádalo během roku. Roční daň tak neříká, kolik
peněz skutečně zbude.

## Rozhodnutí

1. Zúčtování zapíná samostatný objekt `rocniZuctovani` s povinným polem `zadost`. Scénáře bez něj počítají totéž co
   dřív.
2. Překážky jsou seznam. Vypíšeme všechny najednou a odděleně od nich povinnost podat přiznání podle § 38g.
3. Neznámý souběh nebo prohlášení je chyba s radou, které pole doplnit. Možnost zúčtování neodhadujeme.
4. Do odvodů i do částky, která zbude, vstupuje konečná daň. S přiznáním ji určí přiznání, bez něj sražené zálohy po
   vyplacených bonusech a doplatku.
5. Zálohy a měsíční bonusy bereme z výplat. `platbyDane` mají přednost a znamenají stav před zúčtováním, vratku
   dopočítá model.
6. Pozdější přiznání započte vratku i doplatek bonusu z téhož výpočtu. Věta `paid_once` dokládá, že po vyplaceném
   doplatku přiznání ze stejných údajů už nic nezmění.
7. Dodatečné prohlášení (§ 38k odst. 7) je seznam plátců. Jejich srážkové příjmy přejdou do základu zúčtování i
   přiznání podle § 6 odst. 4 a srážka se počítá jako záloha. Pole `priznani.prohlaseniUVsech` zůstává pro podpis
   během roku.
8. Při příjmech pod šestinásobkem minimální mzdy je rozdíl na bonusu nula, jak uvádí pokyn k řádku 30 tiskopisu 25
   5460/1.

## Zamítnuté alternativy

- Automatické zúčtování u každého zaměstnance by změnilo dosavadní výsledky a předpokládalo žádost, o které nic
  nevíme.
- Ruční zadání vratky do `platbyDane.vracenyPreplatek` funguje dál, ale překážky ani hranici 50 Kč neověří.
- Odečtení vyplacených bonusů od přeplatku u nízkých příjmů by odporovalo § 35d odst. 6, podle kterého na ně nárok
  trvá.

## Dopady

Do tabulky přibyly řádky `zuctovani`, do JSON objekty `rocniZuctovani` a `prace.zamestnavatele`. Lhůty žádosti a
provedení vrací příkaz `terminy` a používá je platební kalendář.
[Návod](../vstup/platby.md#roční-zúčtování-zaměstnavatelem) popisuje vstup, [hranice
modelu](../hranice-modelu.md#roční-daň-a-peněžní-tok) předpoklady.
