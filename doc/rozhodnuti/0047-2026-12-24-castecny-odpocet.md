# Rozhodnutí 0047 – Částečný odpočet DPH ve dvou krocích a roční vypořádání

Datum: 2026-12-24 · Stav: přijato

## Kontext

Plátce s osvobozenými plněními nebo se soukromým užitím odečte jen část daně. Zákon má pro oba případy vlastní pravidlo,
poměr podle § 75 a koeficient podle § 76, a oba se mohou sejít u jednoho nákupu. Během roku se počítá s odhadem a na
konci roku podle skutečnosti. Dosavadní evidence smíšené použití odmítala a osvobozené prodeje do přiznání neuváděla.

## Rozhodnutí

1. Účel nákupu říká, kterým plněním slouží, `pomer` jakou částí slouží podnikání. Kombinace obou polí vyjádří všechny
   případy a poměr se vždy použije první.
2. Vypořádací koeficient počítá výpočet z prodejů celého roku. Vstup uvádí jen zálohový, protože ten vychází
   z minulého roku nebo z odhadu.
3. Do `uplatneni` patří daň po použití poměru a před krácením. Stejnou částku má krácený sloupec přiznání i kontrolní
   hlášení a nemění se, když se změní koeficient.
4. Krácení se počítá ze součtu období, ne po dokladech. Zaokrouhlení tak odpovídá řádkům 52 a 53.
5. Osvobozené prodeje plátce mají vlastní záznamy na řádcích 26 a 50. Koeficient i přiznání vycházejí ze stejných
   záznamů a nemohou se rozejít. Prodeje z doby před registrací jsou v přiznání také, ale koeficient nemění.
6. Oprava odhadu podle skutečného použití je samostatný záznam na řádku 45. Původní doklad ani jeho řádek v hlášení
   nemění.
7. Náklad se počítá rovnou z vypořádacího koeficientu, aby roční srovnání forem nezáviselo na zálohovém.

## Zamítnuté alternativy

- Vypořádací koeficient ze vstupu by mohl odporovat zapsaným prodejům.
- Odpočet zadaný už po krácení by vyžadoval v prosinci přepsat celý rok.
- Automatický zálohový koeficient 100 % při chybějícím údaji by skryl neznámý podklad a nadhodnotil průběžné odpočty.
- Jediný společný procentní podíl pro § 75 i § 76 by zakryl jejich různé zaokrouhlení, řádky i opravy.
- Účel `smiseny` neříká, zda jde o soukromé užití, nebo o osvobozená plnění. Výpočet ho odmítne a poradí správný zápis.

## Dopady

Přiznání má nově řádky 45 a 50 až 53 a u řádků 40 až 44 sloupec `kraceny`, kontrolní hlášení `pouzitPomer`. Plátce
s osvobozenými prodeji uvidí nové řádky i bez částečného odpočtu a u záloh na ně doloží `urcite`.
[Návod](../dph.md#krácený-a-poměrný-odpočet) popisuje zápis,
[hranice modelu](../hranice-modelu.md#krácený-a-poměrný-odpočet) nepokryté případy.
