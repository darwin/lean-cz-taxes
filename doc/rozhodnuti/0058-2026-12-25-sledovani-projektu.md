# Rozhodnutí 0058 – Sledování příbuzných projektů

Datum: 2026-12-25 · Stav: přijato

## Kontext

Daňové modely v Leanu přibývají a mění se po dnech. Jednorázová rešerše brzy zastará a příště by se dělala celá znovu.
[Lean Law Map](https://lszoszk.github.io/lean-law-map/) tyto projekty eviduje, dvakrát denně obnovuje a má strojová data
se stálými ID. Neříká však, co z cizí práce se hodí nám.

## Rozhodnutí

1. [Nástroj](../../tools/related_projects.py) dělá vše, co lze určit bez úsudku. Stáhne mapu a repozitáře, vybere
   kandidáty, sestaví podklad o změnách od posouzené revize a ověří hotovou zprávu. Agent rozhoduje o kandidátech
   a hledá techniky podle [společného postupu](../sledovani/README.md#postup-pro-agenta).
2. [Evidence projektů](../sledovani/projekty.json) drží rozhodnutí, důvod a posouzenou revizi pod ID z mapy. Přesun
   repozitáře ani přepsaná historie tak na sledování nic nemění.
3. Revize se posune teprve poté, co zpráva projde kontrolou. Přerušený běh nic nepřeskočí.
4. Klony nemají pracovní strom a cizí kód se nespouští. Samostatně spuštěný agent smí jen číst, zapsat zprávu,
   rozhodnutí o kandidátech a [přehled technik](../sledovani/techniky.md).
5. Odkaz do cizího kódu nese úplnou revizi. Ukázka za ním musí být doslovná, stejně jako u
   [citací zákona](0006-2026-12-09-citace-pravidel.md).
6. Zprávy zůstávají místně v `report/`. Do repozitáře patří evidence a výsledek, tedy co jsme převzali a co ne.

## Zamítnuté alternativy

- Samotná mapa a její souhrny nestačí. Popisují, co projekt tvrdí, a nesrovnávají ho s naším modelem.
- Submoduly nebo běžné klony by do našeho stromu vložily cizí pokyny pro agenty a skripty.
- Sledování přes hvězdičky nebo oznámení GitHubu nepozná, zda se změnil přístup, nebo jen přibyla data.
- Automatické přebírání technik by obešlo výběr z [backlogu](../../BACKLOG.md). Zpráva končí návrhem.

## Dopady

Běh potřebuje síť, místo na disku pro klony a pro zprávu i přihlášeného klienta. Není součástí `just check`,
[testy nástroje](../../tests/test_related_projects.py) pracují s místními repozitáři bez sítě. Výběr závisí na tom, co mapa
eviduje a jak projekty popisuje. Správnost úsudku o přínosu techniky žádná kontrola nezaručí.
