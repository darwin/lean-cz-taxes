# Rozhodnutí 0039 – Služby přes hranice

Datum: 2026-12-22 · Stav: přijato

## Kontext

Konzultaci pro německou firmu evidence neplátci započetla do obratu a plátci z ní spočítala českou daň. Správně
do obratu nepatří a uvádí se v souhrnném hlášení. Oprava střechy pražského domu pro stejnou firmu se přitom daní
v Česku. Nestačí tedy vědět, kde má zákazník sídlo. U obou směrů navíc vzniká povinnost po částech, v den každé určité
zálohy, a každá část může mít vlastní sazbu a kurz.

## Rozhodnutí

1. Prodej i nákup sdílejí pole `plneni`. Základní pravidlo určí místo ze sídla odběratele, u výjimek § 10 až 10d ho
   uživatel zadá v `misto`. Místo v rozporu se základním pravidlem zapsat nejde.
2. Služba se rozloží na události, tedy zálohy, konce let a dokončení. Každá má den, hodnotu, sazbu a kurz. Přiznání,
   odpočet, souhrnné hlášení i opravy vycházejí z těchto událostí a jejich součet vždy odpovídá ceně.
3. Prodej s místem mimo tuzemsko nemá sazbu ani režim a nikdy nevstoupí do obratu. Prodej s místem v tuzemsku
   zůstává běžným prodejem, i když ho koupí zahraniční firma.
4. Den vzniku identifikované osoby se hledá ve všech přijatých i poskytnutých službách najednou.
5. Souhrnné hlášení je samostatný výstup `souhrnnaHlaseni` s vlastním obdobím. DIČ je povinné jen u služby, která do
   něj patří. Kontrolujeme kód státu a délku, ne registraci.
6. Kurz dokládá uživatel a výpočet ověří jeho den. Částky v daňové evidenci vycházejí ze skutečných korun.
7. Oprava použije sazbu a kurz původního dokladu. Při různých sazbách nebo kurzech přijmeme jen storno celku.
8. Nejistotu nezakrýváme. U místa v jiném státě vypíšeme předpoklad, že tamní registraci a daň někdo ověřil.
   U prodeje spotřebiteli z ciziny upozorníme na výjimky § 10e až 10i, které výpočet nepozná.

## Zamítnuté alternativy

- Zvláštní seznam zahraničních dokladů by rozdělil evidenci a znemožnil společné platby, opravy a číslování.
- Odvození místa plnění z adresy zákazníka by dalo chybný výsledek u nemovitostí, vstupenek a nájmu vozidel.
- Stahování kurzů by výpočet navázalo na síť. Doložený kurz a jeho den lze zkontrolovat i zpětně.
- Rozdělení opravy mezi části s různým kurzem by vyžadovalo pravidlo, které zákon neurčuje.

## Dopady

`denDane` a `obdobiDane` u nákupu nahradil seznam `udalosti`. Dosavadní scénáře počítají totéž. Zboží přes hranice,
prodej spotřebitelům v EU a krácený odpočet zůstávají v samostatných úkolech [backlogu](../../BACKLOG.md#další-případy-dph).
