# Rozhodnutí 0046 – Přenesení daňové povinnosti z podkladů obou stran

Datum: 2026-12-24 · Stav: přijato

## Kontext

U stavebních prací a dalších plnění podle § 92a až § 92f přiznává daň odběratel. Dosavadní evidence takový doklad
neuměla a ve vlastním kontrolním hlášení chyběly části A.1 a B.1. O režimu rozhoduje víc podmínek najednou: status obou
stran, druh plnění, použití a u vybraného zboží i hranice 100 000 Kč na celém dokladu.

## Rozhodnutí

1. Vstup uvádí skutečnosti, ne výsledek. Uživatel zadá druh plnění, plátcovství druhé strany a použití. Režim určí
   výpočet a u dokladu vysvětlí proč.
2. Zákonné podmínky mají jednu funkci společnou pro prodej i nákup. Obě strany tak ze stejných podkladů dojdou ke
   stejnému režimu.
3. Daň odběratele používá stejný postup jako služby ze zahraničí. Přiznání daně a uplatnění odpočtu jsou dva záznamy,
   odpočet nikdy nevznikne sám.
4. Hranice se počítá z položek jednoho dokladu. Základ z jiných dokladů se přidá výslovně ve `zdanenyZaklad`.
5. Záloha si ponechá režim, který strany v její den čekaly. Už zdaněnou část výpočet zpětně nepřevádí.
6. Doklad, na kterém daň odporuje určenému režimu, výpočet odmítne a neopravuje ho.
7. Zvýšení ceny přes hranici se zapíše jako nový doklad. Jedna oprava tak nikdy nemění režim původního plnění.
8. Kódy předmětu plnění nemají `law_rule`, protože je uvádějí jen pokyny k tiskopisu.

## Zamítnuté alternativy

- Přepínač „použít přenesení“ by přenesl posouzení na uživatele a nesoulad stran by zůstal skrytý.
- Povinný druh plnění u každého prodeje by zneplatnil dosavadní evidence. Bez pole `preneseni` se proto nic nemění.
- Automatický odpočet při plném nároku by skryl, že odběratel volí období a může mít nárok jen částečný.
- Odvození druhu z textu `zarazeni` by hádalo ze slov. Zatřídění podle CZ-CPA nebo celního sazebníku dokládá uživatel.

## Dopady

Výstup prodeje a nákupu má u těchto dokladů pole `preneseni`, přiznání řádky 10, 11 a 25 a kontrolní hlášení části A.1
a B.1. [Návod](../dph.md#přenesení-daňové-povinnosti) popisuje vstup a výstup,
[hranice modelu](../hranice-modelu.md#přenesení-daňové-povinnosti) nepokryté případy.
