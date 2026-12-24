# Rozhodnutí 0049 – Limit a úprava odpočtu u majetku

Datum: 2026-12-24 · Stav: přijato

## Kontext

Odpočet z dlouhodobého majetku se po nákupu dál mění, když se změní použití nebo se majetek prodá (§ 78 až § 78e).
Osobní automobil má navíc limit daně (§ 72 odst. 3 a 4), který se od roku 2027 ruší. Evidence znala jen nákup a jeho
odpočet.

## Rozhodnutí

1. Majetek zůstává jedním nákupem po celou lhůtu. Historii použití nese jeho seznam `vyuziti`, konec pole `vyrazeno`.
2. Úprava se nezadává. Výpočet ji odvodí pro každý rok z původního odpočtu, takže tatáž evidence platí i příští rok.
3. Prodej se zapíše do `prodeje` a zvlášť u majetku. Evidence nemá mezi oběma doklady jinou vazbu a ztráta prodej nemá.
4. Změna během roku se počítá po měsících a měsíc změny patří k novému použití. Zákon způsob neurčuje.
5. U automobilu rozhoduje den nákupu i den, kdy začal sloužit. Vyplývá to z přechodných ustanovení k roku 2027.
6. Zboží používá tentýž seznam `vyuziti`. Místo podílu nese základ části, protože se obvykle změní jen část nákupu.
7. Úprava mění náklady nebo výdaje roku, za který patří. Pořizovací cenu nemění.

## Zamítnuté alternativy

- Zadávat ukazatel za každý rok zvlášť by uživatele nutilo opisovat stejnou hodnotu až deset let.
- Dělení roku po dnech by dalo jiný výsledek než příklady, podle kterých výpočet ověřujeme.
- Odvodit prodej majetku z položky v `prodeje` podle stejného ID by svazovalo doklady, které mohou mít různé rozdělení.

## Dopady

Nákup má pole `vybranyAutomobil`, `drivejsiDanAutomobilu`, `vyuziti`, `vyrazeno`, `duvodVyrazeni` a `hodnotaOpravy`.
Přiznání doplní řádek 60 a vyrovnání na řádku 45. [Návod](../dph.md#změny-u-majetku) popisuje zápis,
[hranice modelu](../hranice-modelu.md#změny-u-majetku) nepokryté případy.
